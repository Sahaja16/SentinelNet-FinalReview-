import pytest
from app.services.preprocessing import preprocess_url, generate_scan_id

def test_generate_scan_id_format():
    sid = generate_scan_id()
    assert sid.startswith("SN-2026-")
    assert len(sid) == 13

def test_preprocess_valid_https_url():
    url = "https://www.example.com/login?session=active#top"
    res = preprocess_url(url)
    assert res.scheme == "https"
    assert res.hostname == "www.example.com"
    assert res.domain == "example.com"
    assert res.subdomain_count == 1
    assert res.path == "/login"
    assert res.query == "session=active"
    assert res.scan_id.startswith("SN-2026-")

def test_preprocess_valid_http_ip():
    url = "http://192.168.1.1:8080/admin"
    res = preprocess_url(url)
    assert res.scheme == "http"
    assert res.hostname == "192.168.1.1"
    assert res.port == 8080
    assert res.subdomain_count == 0

def test_preprocess_omitted_scheme():
    url = "github.com/torvalds/linux"
    res = preprocess_url(url)
    assert res.scheme == "http"
    assert res.hostname == "github.com"
    assert res.domain == "github.com"

def test_preprocess_unsupported_schemes():
    for bad in ["chrome://settings", "edge://extensions", "about:blank", "file:///C:/passwords.txt", "javascript:alert(1)"]:
        with pytest.raises(ValueError) as exc:
            preprocess_url(bad)
        assert "Unsupported URL scheme" in str(exc.value)

def test_preprocess_empty_url():
    with pytest.raises(ValueError):
        preprocess_url("")

def test_preprocess_invalid_bare_hostnames():
    for invalid in ["htm", "test", "google", "http://", "not-a-domain", "xyz."]:
        with pytest.raises(ValueError) as exc:
            preprocess_url(invalid)
        err = str(exc.value)
        assert "Invalid target URL" in err or "valid host" in err or "missing valid hostname" in err
