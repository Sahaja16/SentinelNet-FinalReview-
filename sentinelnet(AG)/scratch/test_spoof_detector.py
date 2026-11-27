import re
from urllib.parse import urlparse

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

def detect_brand_spoofing(url: str):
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

    # De-homoglyph
    dehomoglyphed = clean_host
    for src, dst in HOMOGLYPH_MAP.items():
        dehomoglyphed = dehomoglyphed.replace(src, dst)

    parts = clean_host.split(".")
    reg_domain = ".".join(parts[-2:]) if len(parts) >= 2 else clean_host
    known_two_part = {"co.uk", "gov.uk", "com.au", "co.in", "org.uk"}
    if len(parts) >= 3 and ".".join(parts[-2:]) in known_two_part:
        reg_domain = ".".join(parts[-3:])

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
                return True, brand, match_type, f"Hostname '{raw_host}' mimics protected brand '{brand}' without authorization."

    return False, None, None, ""

test_cases = [
    "https://www.paypa1.com",
    "https://www.paypal.com",
    "https://www.google.com",
    "https://g00gle.com",
    "http://paypa1-secure-login.verify-account.com/signin",
    "https://github.com",
    "https://apple.com",
    "https://app1e-support.com"
]

for tc in test_cases:
    spoof, brand, stype, msg = detect_brand_spoofing(tc)
    print(f"{tc:55} -> spoof={spoof}, brand={brand}, type={stype}")
