"""
SentinelNet: Static HTML & JavaScript Feature Extractor
Extracts structural, lexical, and behavioral indicators directly from HTML/JS source code
without executing the page in a browser (Static HTML Analysis).
"""

import re
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse
from bs4 import BeautifulSoup

HTML_FEATURE_NAMES: List[str] = [
    # Forms and Action Endpoints
    "html_form_count",
    "html_has_form",
    "html_has_external_form_action",
    "html_has_empty_or_js_form_action",
    
    # Input Elements and Sensitive Fields
    "html_input_count",
    "html_password_field_count",
    "html_has_password_field",
    "html_hidden_field_count",
    "html_text_field_count",
    "html_has_credit_card_field",
    
    # Scripts and Dynamic Execution Signatures
    "html_script_count",
    "html_inline_script_count",
    "html_external_script_count",
    "html_has_eval_or_exec",
    "html_has_js_redirect",
    
    # Structural Elements & Hidden Content
    "html_iframe_count",
    "html_hidden_element_count",
    "html_meta_refresh_count",
    "html_has_title",
    "html_title_length",
    "html_body_length",
    "html_tag_count",
    
    # Anchors and Hyperlink Relationships
    "html_anchor_count",
    "html_null_anchor_ratio",
    "html_external_anchor_ratio",
    
    # Lexical and Linguistic Indicators
    "html_credential_keyword_count",
    "html_brand_keyword_count"
]

HTML_CREDENTIAL_WORDS = [
    "login", "signin", "sign-in", "log-in", "password", "passcode", 
    "credential", "verify", "verification", "account", "banking", 
    "authenticate", "security-check", "recover", "unlock"
]

HTML_BRAND_WORDS = [
    "microsoft", "office365", "google", "apple", "paypal", 
    "netflix", "chase", "wellsfargo", "bankofamerica", "amazon", "adobe", "dropbox"
]

CC_KEYWORDS = ["card", "credit", "cvv", "cvc", "expir", "cardnumber"]


def extract_static_html_features(html_content: str, url: str = "") -> Dict[str, Any]:
    """
    Parses raw HTML/JS source code using BeautifulSoup/lxml and extracts
    structural, input, script, and link topology features.
    
    Args:
        html_content: Raw HTML text of the page.
        url: Optional originating URL for cross-domain form and link comparison.
    """
    features: Dict[str, Any] = {name: 0 for name in HTML_FEATURE_NAMES}
    
    if not html_content or not isinstance(html_content, str):
        return features

    # Extract domain from originating URL for cross-origin checks
    base_domain = ""
    if url:
        parsed_url = urlparse(url if "://" in url else f"http://{url}")
        base_domain = (parsed_url.hostname or "").lower()

    # Parse with lxml if available, fallback to html.parser
    try:
        soup = BeautifulSoup(html_content, "lxml")
    except Exception:
        soup = BeautifulSoup(html_content, "html.parser")

    # 1. Page Scale Metrics
    features["html_body_length"] = len(html_content)
    all_tags = soup.find_all()
    features["html_tag_count"] = len(all_tags)

    # 2. Title Analysis
    title_tag = soup.find("title")
    if title_tag and title_tag.string:
        clean_title = title_tag.string.strip()
        features["html_has_title"] = 1
        features["html_title_length"] = len(clean_title)

    # 3. Form and Action Analysis
    forms = soup.find_all("form")
    features["html_form_count"] = len(forms)
    features["html_has_form"] = 1 if len(forms) > 0 else 0

    has_ext_action = 0
    has_empty_action = 0
    for f in forms:
        action = (f.get("action") or "").strip().lower()
        if not action or action in ["#", "about:blank"] or action.startswith("javascript:"):
            has_empty_action = 1
        elif action.startswith("http://") or action.startswith("https://"):
            action_host = (urlparse(action).hostname or "").lower()
            if base_domain and action_host and action_host != base_domain:
                # Check if it is a cross-origin form post
                if not action_host.endswith(f".{base_domain}") and not base_domain.endswith(f".{action_host}"):
                    has_ext_action = 1
                    
    features["html_has_external_form_action"] = has_ext_action
    features["html_has_empty_or_js_form_action"] = has_empty_action

    # 4. Input Fields & Sensitive Information
    inputs = soup.find_all("input")
    features["html_input_count"] = len(inputs)
    
    pwd_count = 0
    hidden_count = 0
    text_count = 0
    cc_field_detected = 0

    for inp in inputs:
        itype = (inp.get("type") or "text").strip().lower()
        iname = (inp.get("name") or "").strip().lower()
        iid = (inp.get("id") or "").strip().lower()

        if itype == "password":
            pwd_count += 1
        elif itype == "hidden":
            hidden_count += 1
        elif itype in ["text", "email", "tel"]:
            text_count += 1

        # Check for payment/credit card keywords in input attributes
        if any(kw in iname or kw in iid for kw in CC_KEYWORDS):
            cc_field_detected = 1

    features["html_password_field_count"] = pwd_count
    features["html_has_password_field"] = 1 if pwd_count > 0 else 0
    features["html_hidden_field_count"] = hidden_count
    features["html_text_field_count"] = text_count
    features["html_has_credit_card_field"] = cc_field_detected

    # 5. Script & JavaScript Obfuscation Analysis
    scripts = soup.find_all("script")
    features["html_script_count"] = len(scripts)
    
    inline_scripts = 0
    external_scripts = 0
    has_eval = 0
    has_js_redir = 0

    eval_pattern = re.compile(r"\b(eval|execScript|unescape|String\.fromCharCode)\s*\(", re.IGNORECASE)
    redir_pattern = re.compile(r"(window\.location|location\.href|location\.replace)\s*=", re.IGNORECASE)

    for s in scripts:
        src = s.get("src")
        if src:
            external_scripts += 1
        else:
            inline_scripts += 1
            script_text = s.string or s.text or ""
            if eval_pattern.search(script_text):
                has_eval = 1
            if redir_pattern.search(script_text):
                has_js_redir = 1

    features["html_inline_script_count"] = inline_scripts
    features["html_external_script_count"] = external_scripts
    features["html_has_eval_or_exec"] = has_eval
    features["html_has_js_redirect"] = has_js_redir

    # 6. Structural & Hidden Elements
    features["html_iframe_count"] = len(soup.find_all("iframe"))
    
    # Meta refresh
    meta_tags = soup.find_all("meta")
    features["html_meta_refresh_count"] = sum(
        1 for m in meta_tags if (m.get("http-equiv") or "").lower() == "refresh"
    )

    # Hidden elements via style attributes
    hidden_elems = 0
    hidden_style_pattern = re.compile(r"(display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0|width\s*:\s*0|height\s*:\s*0)", re.IGNORECASE)
    for tag in all_tags:
        style = tag.get("style", "")
        if style and hidden_style_pattern.search(style):
            hidden_elems += 1
        elif tag.get("hidden") is not None:
            hidden_elems += 1
    features["html_hidden_element_count"] = hidden_elems

    # 7. Anchor & Hyperlink Ratios
    anchors = soup.find_all("a")
    features["html_anchor_count"] = len(anchors)
    if anchors:
        null_anchors = 0
        ext_anchors = 0
        for a in anchors:
            href = (a.get("href") or "").strip().lower()
            if not href or href in ["#", "about:blank"] or href.startswith("javascript:"):
                null_anchors += 1
            elif href.startswith("http://") or href.startswith("https://"):
                a_host = (urlparse(href).hostname or "").lower()
                if base_domain and a_host and a_host != base_domain:
                    ext_anchors += 1
        features["html_null_anchor_ratio"] = round(null_anchors / len(anchors), 4)
        features["html_external_anchor_ratio"] = round(ext_anchors / len(anchors), 4)

    # 8. Visible Text Keyword Counts
    visible_text = soup.get_text(separator=" ").lower()
    features["html_credential_keyword_count"] = sum(
        1 for kw in HTML_CREDENTIAL_WORDS if kw in visible_text
    )
    features["html_brand_keyword_count"] = sum(
        1 for kw in HTML_BRAND_WORDS if kw in visible_text
    )

    return features


def html_features_to_vector(features: Dict[str, Any]) -> List[float]:
    """Converts the extracted dictionary to a fixed-order numeric float vector."""
    return [float(features.get(name, 0.0)) for name in HTML_FEATURE_NAMES]
