import pytest
from app.services.cache_normalizer import normalize_url, is_routing_fragment, normalize_path, compute_url_hash

def test_hostname_casing_normalization():
    res1 = normalize_url("https://EXAMPLE.COM/login")
    res2 = normalize_url("https://example.com/login")
    res3 = normalize_url("hTTps://ExAmPlE.cOm/login")

    assert res1.normalized_url == "https://example.com/login"
    assert res1.url_hash == res2.url_hash == res3.url_hash

def test_default_http_and_https_ports():
    # Default HTTP port 80 should be stripped
    res_http_80 = normalize_url("http://example.com:80/path")
    res_http_plain = normalize_url("http://example.com/path")
    assert res_http_80.normalized_url == "http://example.com/path"
    assert res_http_80.url_hash == res_http_plain.url_hash

    # Default HTTPS port 443 should be stripped
    res_https_443 = normalize_url("https://example.com:443/path")
    res_https_plain = normalize_url("https://example.com/path")
    assert res_https_443.normalized_url == "https://example.com/path"
    assert res_https_443.url_hash == res_https_plain.url_hash

    # Custom ports must be preserved
    res_custom = normalize_url("https://example.com:8443/path")
    assert res_custom.normalized_url == "https://example.com:8443/path"
    assert res_custom.url_hash != res_https_plain.url_hash

def test_root_path_and_trailing_slash_handling():
    # Root path should canonicalize to '/'
    res_bare = normalize_url("http://example.com")
    res_slash = normalize_url("http://example.com/")
    assert res_bare.normalized_url == "http://example.com/"
    assert res_slash.normalized_url == "http://example.com/"
    assert res_bare.url_hash == res_slash.url_hash

    # Non-root trailing slashes MUST NOT be blindly stripped or conflated
    # /api/users vs /api/users/ are distinct resources
    res_dir = normalize_url("https://example.com/api/users/")
    res_file = normalize_url("https://example.com/api/users")
    assert res_dir.normalized_url == "https://example.com/api/users/"
    assert res_file.normalized_url == "https://example.com/api/users"
    assert res_dir.url_hash != res_file.url_hash

def test_query_parameter_preservation_and_deterministic_ordering():
    # Query parameters must be preserved and sorted deterministically
    u1 = "https://example.com/search?q=phishing&page=2&sort=desc"
    u2 = "https://example.com/search?sort=desc&q=phishing&page=2"
    u3 = "https://example.com/search?page=2&sort=desc&q=phishing"

    res1 = normalize_url(u1)
    res2 = normalize_url(u2)
    res3 = normalize_url(u3)

    assert res1.url_hash == res2.url_hash == res3.url_hash
    assert "page=2" in res1.normalized_url
    assert "q=phishing" in res1.normalized_url
    assert "sort=desc" in res1.normalized_url

    # Meaningful query parameters must never be dropped
    diff_val = normalize_url("https://example.com/search?q=malware")
    assert diff_val.url_hash != res1.url_hash

def test_fragment_normalization():
    # Standard document anchors do not affect server response and must be stripped
    res_anchor1 = normalize_url("https://example.com/index.html#section2")
    res_anchor2 = normalize_url("https://example.com/index.html#top")
    res_clean = normalize_url("https://example.com/index.html")

    assert res_anchor1.normalized_url == "https://example.com/index.html"
    assert res_anchor2.normalized_url == "https://example.com/index.html"
    assert res_anchor1.url_hash == res_anchor2.url_hash == res_clean.url_hash

    # SPA routing fragments affect destination and must be preserved
    res_spa1 = normalize_url("https://example.com/app/#!/login")
    res_spa2 = normalize_url("https://example.com/app/#/dashboard")

    assert "#!/login" in res_spa1.normalized_url
    assert "#/dashboard" in res_spa2.normalized_url
    assert res_spa1.url_hash != res_spa2.url_hash

def test_dot_segment_normalization():
    # Relative path dot segments should be resolved safely
    res_dot = normalize_url("https://example.com/a/b/../c/./d")
    res_resolved = normalize_url("https://example.com/a/c/d")
    assert res_dot.normalized_url == "https://example.com/a/c/d"
    assert res_dot.url_hash == res_resolved.url_hash

def test_safe_rejection_of_malformed_urls():
    # Empty or whitespace URLs
    with pytest.raises(ValueError):
        normalize_url("")
    with pytest.raises(ValueError):
        normalize_url("   ")

    # Unsupported schemes
    for bad in ["ftp://example.com", "javascript:alert(1)", "file:///etc/passwd"]:
        with pytest.raises(ValueError):
            normalize_url(bad)

    # Invalid port numbers
    with pytest.raises(ValueError):
        normalize_url("http://example.com:999999")

    # Invalid characters in hostname
    with pytest.raises(ValueError):
        normalize_url("http://exa mple.com")
