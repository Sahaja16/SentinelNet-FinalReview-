"""
Feature extractor for the Web Page Phishing Detection dataset (87 features).
Takes a raw URL and returns a dict of feature_name -> value, in the exact
order the model expects.

Usage:
    from feature_extractor import extract_features
    features = extract_features("https://www.google.com")
"""

import re
import socket
import string
from urllib.parse import urlparse

import requests
import tldextract

# ---------------------------------------------------------------------------
# Optional libraries - used for the "external lookup" features.
# If these aren't installed, those specific features fall back to safe defaults.
# ---------------------------------------------------------------------------
try:
    import whois  # pip install python-whois
except ImportError:
    whois = None

try:
    import dns.resolver  # pip install dnspython
except ImportError:
    dns = None

try:
    from bs4 import BeautifulSoup  # pip install beautifulsoup4
except ImportError:
    BeautifulSoup = None


SHORTENERS = [
    "bit.ly", "goo.gl", "shorte.st", "go2l.ink", "x.co", "ow.ly", "t.co",
    "tinyurl.com", "tr.im", "is.gd", "cli.gs", "yfrog.com", "migre.me",
    "ff.im", "tiny.cc", "url4.eu", "twit.ac", "su.pr", "twurl.nl", "snipurl.com",
]

SUSPICIOUS_TLDS = ["zip", "cricket", "link", "work", "party", "gq", "kim",
                    "country", "science", "tk", "ml", "ga", "cf"]

PHISH_HINT_WORDS = ["login", "signin", "verify", "secure", "account", "update",
                     "confirm", "banking", "password", "webscr", "ebayisapi"]

BRANDS = ["google", "facebook", "apple", "amazon", "microsoft", "paypal",
          "netflix", "instagram", "whatsapp", "bankofamerica", "chase"]


def _word_stats(words):
    if not words:
        return 0, 0, 0
    lengths = [len(w) for w in words]
    return min(lengths), max(lengths), sum(lengths) / len(lengths)


def extract_features(url: str, fetch_page: bool = True, timeout: int = 5) -> dict:
    """
    Extract all 87 features for a given URL.
    fetch_page=False skips downloading the HTML (faster, but ~24 content
    features will default to 0 - useful for a quick lexical-only check).
    """
    parsed = urlparse(url if "://" in url else "http://" + url)
    ext = tldextract.extract(url)
    hostname = parsed.hostname or ""
    path = parsed.path or ""
    full = url

    domain = f"{ext.domain}.{ext.suffix}" if ext.suffix else ext.domain

    f = {}

    # ---------------- URL-text (lexical) features ----------------
    f["length_url"] = len(full)
    f["length_hostname"] = len(hostname)
    f["ip"] = 1 if re.match(r"^(\d{1,3}\.){3}\d{1,3}$", hostname) else 0

    for char, name in [(".", "nb_dots"), ("-", "nb_hyphens"), ("@", "nb_at"),
                        ("?", "nb_qm"), ("&", "nb_and"), ("|", "nb_or"),
                        ("=", "nb_eq"), ("_", "nb_underscore"), ("~", "nb_tilde"),
                        ("%", "nb_percent"), ("/", "nb_slash"), ("*", "nb_star"),
                        (":", "nb_colon"), (",", "nb_comma"), (";", "nb_semicolumn"),
                        ("$", "nb_dollar"), (" ", "nb_space")]:
        f[name] = full.count(char)

    f["nb_www"] = 1 if "www" in hostname else 0
    f["nb_com"] = full.count(".com")
    f["nb_dslash"] = full.count("//")
    f["http_in_path"] = 1 if "http" in path else 0
    f["https_token"] = 1 if "https" in hostname else 0

    digits_url = sum(c.isdigit() for c in full)
    digits_host = sum(c.isdigit() for c in hostname)
    f["ratio_digits_url"] = round(digits_url / len(full), 4) if full else 0
    f["ratio_digits_host"] = round(digits_host / len(hostname), 4) if hostname else 0

    f["punycode"] = 1 if hostname.startswith("xn--") else 0
    f["port"] = 1 if parsed.port else 0
    f["tld_in_path"] = 1 if ext.suffix and ext.suffix in path else 0
    f["tld_in_subdomain"] = 1 if ext.suffix and ext.suffix in ext.subdomain else 0
    f["abnormal_subdomain"] = 1 if re.match(r"^w[w]?\d", ext.subdomain) else 0
    f["nb_subdomains"] = len(ext.subdomain.split(".")) if ext.subdomain else 0
    f["prefix_suffix"] = 1 if "-" in domain else 0
    f["random_domain"] = 0  # heuristic placeholder - hard to detect reliably without a language model
    f["shortening_service"] = 1 if any(s in hostname for s in SHORTENERS) else 0
    f["path_extension"] = 1 if re.search(r"\.\w{2,4}$", path) else 0
    f["nb_redirection"] = full.count("//") - 1 if full.count("//") > 1 else 0
    f["nb_external_redirection"] = 0  # needs live redirect-chain tracing, see notes below

    words_raw = re.split(r"[/\-._?=&]", full)
    words_raw = [w for w in words_raw if w]
    words_host = re.split(r"[.-]", hostname)
    words_host = [w for w in words_host if w]
    words_path = re.split(r"[/\-._?=&]", path)
    words_path = [w for w in words_path if w]

    f["length_words_raw"] = len(words_raw)
    f["char_repeat"] = max([full.count(c) for c in set(full)], default=0)

    shortest_raw, longest_raw, avg_raw = _word_stats(words_raw)
    shortest_host, longest_host, avg_host = _word_stats(words_host)
    shortest_path, longest_path, avg_path = _word_stats(words_path)

    f["shortest_words_raw"] = shortest_raw
    f["shortest_word_host"] = shortest_host
    f["shortest_word_path"] = shortest_path
    f["longest_words_raw"] = longest_raw
    f["longest_word_host"] = longest_host
    f["longest_word_path"] = longest_path
    f["avg_words_raw"] = round(avg_raw, 2)
    f["avg_word_host"] = round(avg_host, 2)
    f["avg_word_path"] = round(avg_path, 2)

    lower_url = full.lower()
    f["phish_hints"] = sum(1 for w in PHISH_HINT_WORDS if w in lower_url)
    f["domain_in_brand"] = 1 if ext.domain.lower() in BRANDS else 0
    f["brand_in_subdomain"] = 1 if any(b in ext.subdomain.lower() for b in BRANDS) else 0
    f["brand_in_path"] = 1 if any(b in path.lower() for b in BRANDS) else 0
    f["suspecious_tld"] = 1 if ext.suffix in SUSPICIOUS_TLDS else 0
    f["statistical_report"] = 0  # requires an external blocklist API - defaulted

    # ---------------- Webpage-content features ----------------
    content_features = [
        "nb_hyperlinks", "ratio_intHyperlinks", "ratio_extHyperlinks",
        "ratio_nullHyperlinks", "nb_extCSS", "ratio_intRedirection",
        "ratio_extRedirection", "ratio_intErrors", "ratio_extErrors",
        "login_form", "external_favicon", "links_in_tags", "submit_email",
        "ratio_intMedia", "ratio_extMedia", "sfh", "iframe", "popup_window",
        "safe_anchor", "onmouseover", "right_clic", "empty_title",
        "domain_in_title", "domain_with_copyright",
    ]
    for name in content_features:
        f[name] = 0  # safe defaults, overwritten below if fetch_page succeeds

    if fetch_page and BeautifulSoup is not None:
        try:
            resp = requests.get(full, timeout=timeout,
                                 headers={"User-Agent": "Mozilla/5.0"})
            html = resp.text
            soup = BeautifulSoup(html, "html.parser")

            links = soup.find_all("a", href=True)
            total_links = len(links)
            f["nb_hyperlinks"] = total_links

            int_links = [a for a in links if hostname in a.get("href", "") or a["href"].startswith("/")]
            ext_links = [a for a in links if a["href"].startswith("http") and hostname not in a["href"]]
            null_links = [a for a in links if a["href"] in ("#", "", "javascript:void(0)")]

            f["ratio_intHyperlinks"] = round(len(int_links) / total_links, 4) if total_links else 0
            f["ratio_extHyperlinks"] = round(len(ext_links) / total_links, 4) if total_links else 0
            f["ratio_nullHyperlinks"] = round(len(null_links) / total_links, 4) if total_links else 0

            css_links = soup.find_all("link", rel="stylesheet")
            f["nb_extCSS"] = sum(1 for c in css_links if c.get("href", "").startswith("http") and hostname not in c.get("href", ""))

            f["login_form"] = 1 if soup.find("input", {"type": "password"}) else 0
            favicon = soup.find("link", rel=lambda x: x and "icon" in x.lower())
            f["external_favicon"] = 1 if favicon and favicon.get("href", "").startswith("http") and hostname not in favicon.get("href", "") else 0

            tags_with_src = soup.find_all(["img", "script", "link"])
            ext_tag_links = [t for t in tags_with_src if (t.get("src") or t.get("href", "")).startswith("http") and hostname not in (t.get("src") or t.get("href", ""))]
            f["links_in_tags"] = round(len(ext_tag_links) / len(tags_with_src), 4) if tags_with_src else 0

            f["submit_email"] = 1 if "mailto:" in html else 0

            media = soup.find_all(["img", "audio", "video"])
            int_media = [m for m in media if hostname in (m.get("src") or "")]
            ext_media = [m for m in media if (m.get("src") or "").startswith("http") and hostname not in (m.get("src") or "")]
            f["ratio_intMedia"] = round(len(int_media) / len(media), 4) if media else 0
            f["ratio_extMedia"] = round(len(ext_media) / len(media), 4) if media else 0

            form = soup.find("form")
            f["sfh"] = 1 if form and (not form.get("action") or form.get("action") == "about:blank") else 0
            f["iframe"] = 1 if soup.find("iframe") else 0
            f["popup_window"] = 1 if "window.open(" in html else 0

            anchors = soup.find_all("a")
            safe = [a for a in anchors if a.get("href") in (None, "#", "")]
            f["safe_anchor"] = round(len(safe) / len(anchors), 4) if anchors else 0

            f["onmouseover"] = 1 if "onmouseover" in html else 0
            f["right_clic"] = 1 if "event.button==2" in html or "contextmenu" in html else 0

            title = soup.find("title")
            title_text = title.text.strip() if title else ""
            f["empty_title"] = 1 if not title_text else 0
            f["domain_in_title"] = 1 if ext.domain.lower() in title_text.lower() else 0
            f["domain_with_copyright"] = 1 if "©" in html and ext.domain.lower() in html.lower() else 0

        except Exception:
            # page unreachable/blocked - keep the safe defaults set above
            pass

    # ---------------- External-lookup features ----------------
    # These need outside services. Free/best-effort where possible,
    # safe defaults where the original data source is no longer public.
    f["whois_registered_domain"] = 0
    f["domain_registration_length"] = -1
    f["domain_age"] = -1
    f["web_traffic"] = 0          # requires a paid API (e.g. SimilarWeb) - defaulted
    f["dns_record"] = 0
    f["google_index"] = 1         # Google no longer exposes this publicly - defaulted to "indexed"
    f["page_rank"] = 0            # classic Google PageRank was discontinued - defaulted

    if whois is not None:
        try:
            w = whois.whois(domain)
            f["whois_registered_domain"] = 1 if w.domain_name else 0
            if w.creation_date and w.expiration_date:
                import datetime
                creation = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
                expiration = w.expiration_date[0] if isinstance(w.expiration_date, list) else w.expiration_date
                if creation and expiration:
                    f["domain_registration_length"] = (expiration - creation).days
                    f["domain_age"] = (datetime.datetime.now() - creation).days
        except Exception:
            pass

    if dns is not None:
        try:
            dns.resolver.resolve(hostname, "A")
            f["dns_record"] = 1
        except Exception:
            f["dns_record"] = 0

    return f


# v2 feature order - matches the retrained model, which DROPS 6 unreliable
# features: whois_registered_domain, domain_registration_length, domain_age,
# web_traffic, google_index, page_rank. 81 features total.
FEATURE_ORDER = [
    'length_url', 'length_hostname', 'ip', 'nb_dots', 'nb_hyphens', 'nb_at',
    'nb_qm', 'nb_and', 'nb_or', 'nb_eq', 'nb_underscore', 'nb_tilde',
    'nb_percent', 'nb_slash', 'nb_star', 'nb_colon', 'nb_comma',
    'nb_semicolumn', 'nb_dollar', 'nb_space', 'nb_www', 'nb_com',
    'nb_dslash', 'http_in_path', 'https_token', 'ratio_digits_url',
    'ratio_digits_host', 'punycode', 'port', 'tld_in_path',
    'tld_in_subdomain', 'abnormal_subdomain', 'nb_subdomains',
    'prefix_suffix', 'random_domain', 'shortening_service',
    'path_extension', 'nb_redirection', 'nb_external_redirection',
    'length_words_raw', 'char_repeat', 'shortest_words_raw',
    'shortest_word_host', 'shortest_word_path', 'longest_words_raw',
    'longest_word_host', 'longest_word_path', 'avg_words_raw',
    'avg_word_host', 'avg_word_path', 'phish_hints', 'domain_in_brand',
    'brand_in_subdomain', 'brand_in_path', 'suspecious_tld',
    'statistical_report', 'nb_hyperlinks', 'ratio_intHyperlinks',
    'ratio_extHyperlinks', 'ratio_nullHyperlinks', 'nb_extCSS',
    'ratio_intRedirection', 'ratio_extRedirection', 'ratio_intErrors',
    'ratio_extErrors', 'login_form', 'external_favicon', 'links_in_tags',
    'submit_email', 'ratio_intMedia', 'ratio_extMedia', 'sfh', 'iframe',
    'popup_window', 'safe_anchor', 'onmouseover', 'right_clic',
    'empty_title', 'domain_in_title', 'domain_with_copyright',
    'dns_record',
]


def features_to_row(features: dict) -> list:
    """Convert the features dict into a list in the exact order the model expects."""
    return [features.get(name, 0) for name in FEATURE_ORDER]


if __name__ == "__main__":
    test_url = "https://www.google.com"
    feats = extract_features(test_url)
    print(f"Extracted {len(feats)} features for {test_url}")
    for k, v in feats.items():
        print(f"  {k}: {v}")