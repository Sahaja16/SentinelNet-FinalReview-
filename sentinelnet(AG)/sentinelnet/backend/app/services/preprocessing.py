import re
import socket
import ipaddress
import secrets
from urllib.parse import urlparse, urlunparse
from typing import Tuple, Optional, List
from app.models.schemas import URLPreprocessingResult

ALLOWED_SCHEMES = {"http", "https"}
DISALLOWED_SCHEMES = {"chrome", "edge", "about", "file", "data", "javascript", "view-source", "ftp"}

RESERVED_IPV4_NETWORKS = [
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),       # Cloud metadata & Link-Local (e.g. 169.254.169.254)
    ipaddress.ip_network("172.16.0.0/12"),       # RFC1918 & Docker bridges (172.17.0.0/16, etc.)
    ipaddress.ip_network("192.0.0.0/24"),
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("192.88.99.0/24"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("198.18.0.0/15"),
    ipaddress.ip_network("198.51.100.0/24"),
    ipaddress.ip_network("203.0.113.0/24"),
    ipaddress.ip_network("224.0.0.0/4"),         # Multicast
    ipaddress.ip_network("240.0.0.0/4"),         # Reserved / Future use
    ipaddress.ip_network("255.255.255.255/32"),  # Broadcast
]

def generate_scan_id() -> str:
    """Generate a unique scan ID formatted like SN-2026-XXXXX."""
    random_part = secrets.token_hex(3).upper()[:5]
    return f"SN-2026-{random_part}"

def is_ip_private_or_restricted(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> Tuple[bool, str]:
    """Evaluates whether an IP address is private, loopback, link-local, cloud metadata, or reserved."""
    if ip_obj.is_loopback:
        return True, f"Loopback address ({ip_obj}) is restricted to prevent SSRF."
    if ip_obj.is_private:
        return True, f"Private address ({ip_obj}) is restricted to prevent SSRF."
    if ip_obj.is_link_local:
        return True, f"Link-local / cloud metadata address ({ip_obj}) is restricted."
    if ip_obj.is_multicast:
        return True, f"Multicast address ({ip_obj}) is restricted."
    if ip_obj.is_reserved:
        return True, f"Reserved address ({ip_obj}) is restricted."
    if ip_obj.is_unspecified:
        return True, f"Unspecified address ({ip_obj}) is restricted."
    
    if isinstance(ip_obj, ipaddress.IPv4Address):
        for net in RESERVED_IPV4_NETWORKS:
            if ip_obj in net:
                return True, f"IP address ({ip_obj}) resides within restricted range ({net})."
    return False, ""

def validate_ssrf_and_dns(hostname: str) -> None:
    """
    Server-side SSRF and DNS rebinding protection.
    Blocks localhost, private networks, cloud metadata, Docker internal networks,
    and resolves hostnames to verify they do not point to internal destinations.
    """
    host_lower = hostname.strip().lower().strip("[]")
    
    # 1. Block prohibited local and internal names
    blocked_hostnames = {
        "localhost", "localhost.localdomain", "ip6-localhost", "ip6-loopback",
        "metadata.google.internal", "instance-data"
    }
    if host_lower in blocked_hostnames:
        raise ValueError(f"SSRF Protection: Access to local or internal host '{hostname}' is blocked.")

    blocked_suffixes = (".local", ".internal", ".lan", ".home.arpa", ".docker.internal", ".corp")
    if any(host_lower.endswith(suffix) for suffix in blocked_suffixes):
        raise ValueError(f"SSRF Protection: Access to private/internal domain suffix in '{hostname}' is blocked.")

    # 2. Check if hostname is directly a literal IP address (IPv4 or IPv6)
    try:
        ip_obj = ipaddress.ip_address(host_lower)
        is_restricted, reason = is_ip_private_or_restricted(ip_obj)
        if is_restricted:
            raise ValueError(f"SSRF Protection: Access to restricted IP address '{hostname}' blocked. {reason}")
        return
    except ValueError as e:
        if "SSRF Protection" in str(e):
            raise
        # Not a literal IP address, proceed to DNS resolution check
        pass

    # 3. DNS Rebinding validation: resolve hostname to inspect destination IPs
    try:
        addr_info = socket.getaddrinfo(host_lower, None)
        for family, _, _, _, sockaddr in addr_info:
            ip_str = sockaddr[0]
            try:
                ip_obj = ipaddress.ip_address(ip_str)
                is_restricted, reason = is_ip_private_or_restricted(ip_obj)
                if is_restricted:
                    raise ValueError(
                        f"SSRF Protection: Hostname '{hostname}' resolves to restricted internal IP address ({ip_str}). "
                        f"Scanning internal or private infrastructure is strictly prohibited. ({reason})"
                    )
            except ValueError as e:
                if "SSRF Protection" in str(e):
                    raise
    except socket.gaierror:
        # Non-resolving domains are allowed to proceed to static ML and sandbox for standard threat evaluation
        pass

def extract_domain_and_subdomains(hostname: str) -> Tuple[str, int]:
    """
    Extracts the registrable domain and counts the subdomains.
    Example: 'login.verify.example.com' -> ('example.com', 2 subdomains: login, verify)
    """
    if not hostname:
        return "", 0
    
    # Check if raw IP
    if re.match(r"^(\d{1,3}\.){3}\d{1,3}$", hostname):
        return hostname, 0
    
    parts = hostname.split(".")
    if len(parts) <= 2:
        return hostname, 0
    
    # Common two-part TLD handling (e.g. co.uk, com.au, co.in)
    known_two_part_tlds = {"co.uk", "gov.uk", "ac.uk", "com.au", "co.in", "net.au", "co.nz", "org.uk"}
    last_two = f"{parts[-2]}.{parts[-1]}".lower()
    
    if last_two in known_two_part_tlds and len(parts) >= 3:
        registrable_domain = f"{parts[-3]}.{last_two}"
        subdomain_parts = parts[:-3]
    else:
        registrable_domain = f"{parts[-2]}.{parts[-1]}"
        subdomain_parts = parts[:-2]
        
    return registrable_domain, len(subdomain_parts)

def get_domain_registration_age(hostname: str, domain: str) -> Tuple[Optional[int], str, str]:
    """
    Non-fabricated domain age representation.
    If external registration data (RDAP/WHOIS) is unavailable, returns UNKNOWN with explanation
    rather than fabricating synthetic dates (per Section 10).
    """
    return None, "UNKNOWN", "Domain registration data unavailable"

def is_valid_hostname(hostname: str) -> bool:
    """
    Validates that a hostname is a valid FQDN or IP address.
    Rejects invalid bare words like 'htm', 'google', or malformed labels.
    """
    if not hostname:
        return False
    # Allow valid IPv4 address
    if re.match(r"^(\d{1,3}\.){3}\d{1,3}$", hostname):
        parts = hostname.split(".")
        return all(0 <= int(p) <= 255 for p in parts)
    # Must contain at least one dot for a valid domain name
    if "." not in hostname:
        return False
    # Check domain format: labels separated by dots, each label alphanumeric with hyphens
    domain_pattern = r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))+$"
    if not re.match(domain_pattern, hostname):
        return False
    # TLD must be at least 2 alphabetic characters
    tld = hostname.split(".")[-1]
    if len(tld) < 2 or not tld.isalpha():
        return False
    return True

def preprocess_url(raw_url: str, custom_scan_id: str = None, validate_ssrf: bool = False) -> URLPreprocessingResult:
    """
    Validates, normalizes, inspects SSRF constraints, and extracts structured components from raw URL input.
    """
    if not raw_url or not isinstance(raw_url, str):
        raise ValueError("URL cannot be empty.")

    cleaned_url = raw_url.strip()

    # Check if a scheme is present (e.g. scheme: or scheme://)
    scheme_match = re.match(r"^([a-zA-Z][a-zA-Z0-9+\-.]*):", cleaned_url)
    if scheme_match:
        detected_scheme = scheme_match.group(1).lower()
        if detected_scheme in DISALLOWED_SCHEMES or detected_scheme not in ALLOWED_SCHEMES:
            raise ValueError(f"Unsupported URL scheme '{detected_scheme}'. SentinelNet only accepts HTTP and HTTPS protocols.")
    else:
        # Prepend http:// if scheme is completely omitted
        cleaned_url = f"http://{cleaned_url}"

    parsed = urlparse(cleaned_url)
    scheme = parsed.scheme.lower()
    if scheme not in ALLOWED_SCHEMES:
        raise ValueError(f"Unsupported protocol '{scheme}'. Please provide an http:// or https:// URL.")

    netloc = parsed.netloc
    if not netloc:
        raise ValueError("URL must include a valid host / domain name.")

    # Parse port if present
    port = parsed.port
    hostname = parsed.hostname or ""
    if not hostname or not is_valid_hostname(hostname):
        raise ValueError(f"Invalid target URL or domain '{raw_url.strip()}'. A valid fully qualified domain name (e.g. 'example.com') or public IP address is required.")

    # Validate against SSRF, loopback, private networks, cloud metadata, and DNS rebinding if requested
    if validate_ssrf:
        validate_ssrf_and_dns(hostname)

    # Reconstruct normalized netloc
    if port and ((scheme == "http" and port != 80) or (scheme == "https" and port != 443)):
        normalized_netloc = f"{hostname}:{port}"
    else:
        normalized_netloc = hostname

    path = parsed.path or ""
    query = parsed.query or ""
    fragment = parsed.fragment or ""

    normalized_url = urlunparse((
        scheme,
        normalized_netloc,
        path,
        parsed.params,
        query,
        fragment
    ))

    registrable_domain, subdomain_count = extract_domain_and_subdomains(hostname)
    scan_id = custom_scan_id or generate_scan_id()
    age_days, age_text, age_reason = get_domain_registration_age(hostname, registrable_domain)

    return URLPreprocessingResult(
        scan_id=scan_id,
        original_url=raw_url.strip(),
        normalized_url=normalized_url,
        scheme=scheme,
        hostname=hostname,
        domain=registrable_domain,
        port=port,
        path=path,
        query=query,
        fragment=fragment,
        subdomain_count=subdomain_count,
        url_length=len(normalized_url),
        domain_age_days=age_days,
        domain_age_text=age_text,
        domain_age_reason=age_reason
    )

# Protected brand domains dictionary for typosquatting / homoglyph spoofing detection
PROTECTED_BRANDS = {
    "paypal": ["paypal.com", "paypal.me"],
    "google": ["google.com", "google.co.in", "google.co.uk", "google.de", "google.fr", "google.ca", "google.com.au"],
    "apple": ["apple.com", "icloud.com"],
    "amazon": ["amazon.com", "amazon.co.uk", "amazon.de", "amazon.in", "amazon.co.jp", "amazon.ca", "aws.amazon.com"],
    "microsoft": ["microsoft.com", "live.com", "office.com", "office365.com", "outlook.com", "windows.net", "azure.com"],
    "netflix": ["netflix.com"],
    "facebook": ["facebook.com", "fb.com", "meta.com"],
    "instagram": ["instagram.com"],
    "whatsapp": ["whatsapp.com"],
    "bankofamerica": ["bankofamerica.com", "bofa.com"],
    "chase": ["chase.com"],
    "wellsfargo": ["wellsfargo.com"],
}

HOMOGLYPH_MAP = {
    '1': 'l',
    '|': 'l',
    '0': 'o',
    '3': 'e',
    '4': 'a',
    '@': 'a',
    '5': 's',
    '$': 's',
    '8': 'b',
    'vv': 'w',
    'rn': 'm',
}

def detect_brand_spoofing(url: str) -> Tuple[bool, Optional[str], Optional[str], str]:
    """
    Evaluates whether a URL attempts adversarial brand impersonation or typosquatting
    via character homoglyphs (e.g. 'paypa1.com' -> 'paypal.com', 'g00gle.com' -> 'google.com')
    or unauthorized brand keyword presence on non-official domains.

    Returns:
        (is_spoofing: bool, brand_name: Optional[str], match_type: Optional[str], explanation: str)
    """
    if not url:
        return False, None, None, ""

    cleaned = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://", cleaned):
        cleaned = "http://" + cleaned

    parsed = urlparse(cleaned)
    raw_host = (parsed.hostname or "").lower()
    if not raw_host:
        return False, None, None, ""

    clean_host = raw_host
    if clean_host.startswith("www."):
        clean_host = clean_host[4:]

    # De-homoglyph visual substitutions
    dehomoglyphed = clean_host
    for src, dst in HOMOGLYPH_MAP.items():
        dehomoglyphed = dehomoglyphed.replace(src, dst)

    parts = clean_host.split(".")
    reg_domain, _ = extract_domain_and_subdomains(clean_host)

    for brand, official_domains in PROTECTED_BRANDS.items():
        matched = False
        match_type = ""

        if brand in clean_host:
            matched = True
            match_type = "unauthorized_brand_domain"
        elif brand in dehomoglyphed:
            matched = True
            match_type = "homoglyph_typosquatting"

        if matched:
            is_official = False
            for off in official_domains:
                if reg_domain == off or clean_host == off or clean_host.endswith("." + off):
                    is_official = True
                    break
            if not is_official:
                return (
                    True,
                    brand,
                    match_type,
                    f"Target host '{raw_host}' deceptive mimics protected brand '{brand}' ({match_type}) on an unverified domain."
                )

    return False, None, None, ""

