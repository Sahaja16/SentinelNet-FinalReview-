import re
from urllib.parse import urlparse
from typing import Dict, Any, List

FEATURE_NAMES: List[str] = [
    "length_url",
    "length_hostname",
    "length_path",
    "nb_dots",
    "nb_hyphens",
    "nb_at",
    "nb_qm",
    "nb_and",
    "nb_eq",
    "nb_underscore",
    "nb_tilde",
    "nb_percent",
    "nb_slash",
    "nb_star",
    "nb_colon",
    "nb_comma",
    "nb_semicolumn",
    "nb_dollar",
    "nb_space",
    "nb_www",
    "nb_com",
    "nb_dslash",
    "http_in_path",
    "https_token",
    "ratio_digits_url",
    "ratio_digits_host",
    "ip",
    "subdomain_count",
    "is_suspicious_tld",
    "has_port",
    "credential_word_count",
    "brand_word_count",
    "urgency_word_count",
]

SUSPICIOUS_TLDS = {
    "zip", "tk", "ml", "ga", "cf", "gq", "top", "click", "work", "loan", 
    "cricket", "kim", "country", "science", "party", "link", "info", "buzz"
}

CREDENTIAL_WORDS = [
    "login", "signin", "verify", "verification", "account", "update", 
    "banking", "password", "webscr", "ebayisapi", "auth", "credential", 
    "wallet", "recover", "authenticate", "secure", "client"
]

BRAND_WORDS = [
    "google", "facebook", "apple", "amazon", "microsoft", "paypal", 
    "netflix", "instagram", "whatsapp", "bankofamerica", "chase", "wellsfargo"
]

URGENCY_WORDS = [
    "urgent", "suspend", "suspended", "immediately", "immediate", "alert", 
    "action", "required", "expire", "expires", "warning", "locked", "penalty"
]

def extract_static_features(url: str) -> Dict[str, Any]:
    cleaned = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://", cleaned):
        cleaned = "http://" + cleaned

    parsed = urlparse(cleaned)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or "/"
    full = cleaned.lower()

    features: Dict[str, Any] = {}

    features["length_url"] = len(full)
    features["length_hostname"] = len(hostname)
    features["length_path"] = len(path)

    for char, name in [
        (".", "nb_dots"), ("-", "nb_hyphens"), ("@", "nb_at"),
        ("?", "nb_qm"), ("&", "nb_and"), ("=", "nb_eq"),
        ("_", "nb_underscore"), ("~", "nb_tilde"), ("%", "nb_percent"),
        ("/", "nb_slash"), ("*", "nb_star"), (":", "nb_colon"),
        (",", "nb_comma"), (";", "nb_semicolumn"), ("$", "nb_dollar"),
        (" ", "nb_space")
    ]:
        features[name] = full.count(char)

    features["nb_www"] = 1 if "www" in hostname else 0
    features["nb_com"] = full.count(".com")
    features["nb_dslash"] = full.count("//") - (1 if "://" in full else 0)
    features["nb_dslash"] = max(0, features["nb_dslash"])
    features["http_in_path"] = 1 if "http" in path else 0
    features["https_token"] = 1 if "https" in hostname else 0

    digits_url = sum(c.isdigit() for c in full)
    digits_host = sum(c.isdigit() for c in hostname)
    features["ratio_digits_url"] = round(digits_url / len(full), 4) if full else 0.0
    features["ratio_digits_host"] = round(digits_host / len(hostname), 4) if hostname else 0.0

    features["ip"] = 1 if re.match(r"^(\d{1,3}\.){3}\d{1,3}$", hostname) else 0

    # Subdomains
    host_parts = hostname.split(".")
    features["subdomain_count"] = max(0, len(host_parts) - 2) if len(host_parts) > 2 else 0

    # Suspicious TLD
    tld = host_parts[-1] if host_parts else ""
    features["is_suspicious_tld"] = 1 if tld in SUSPICIOUS_TLDS else 0

    # Port
    try:
        features["has_port"] = 1 if parsed.port and parsed.port not in [80, 443] else 0
    except (ValueError, Exception):
        features["has_port"] = 0

    # Keyword frequencies
    features["credential_word_count"] = sum(1 for w in CREDENTIAL_WORDS if w in full)

    dehomoglyphed_full = full
    for src, dst in [("1", "l"), ("|", "l"), ("0", "o"), ("3", "e"), ("4", "a"), ("@", "a"), ("5", "s"), ("$", "s"), ("8", "b"), ("vv", "w"), ("rn", "m")]:
        dehomoglyphed_full = dehomoglyphed_full.replace(src, dst)

    features["brand_word_count"] = sum(1 for w in BRAND_WORDS if w in full or w in dehomoglyphed_full)
    features["urgency_word_count"] = sum(1 for w in URGENCY_WORDS if w in full)

    return features

def features_to_vector(features: Dict[str, Any]) -> List[float]:
    return [float(features.get(name, 0)) for name in FEATURE_NAMES]
