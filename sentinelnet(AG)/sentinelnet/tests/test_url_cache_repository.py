import time
from datetime import datetime, timezone, timedelta
import pytest
from app.db.cache_repository import (
    calculate_cache_ttl_seconds,
    is_cacheable_verdict,
    get_cached_url_scan,
    save_cached_url_scan,
    clear_url_cache
)
from app.db.database import get_url_cache_collection
from app.config import (
    CACHE_TTL_MALICIOUS_SECONDS,
    CACHE_TTL_SUSPICIOUS_SECONDS,
    CACHE_TTL_BENIGN_SECONDS,
    MODEL_VERSION,
    FEATURE_SCHEMA_VERSION
)

def test_calculate_adaptive_cache_ttl():
    # High-risk phishing results: 1 hour (3600 seconds)
    assert calculate_cache_ttl_seconds("MALICIOUS") == CACHE_TTL_MALICIOUS_SECONDS
    assert calculate_cache_ttl_seconds("phishing") == CACHE_TTL_MALICIOUS_SECONDS

    # Suspicious results: 30 minutes (1800 seconds)
    assert calculate_cache_ttl_seconds("SUSPICIOUS") == CACHE_TTL_SUSPICIOUS_SECONDS

    # Legitimate results: 24 hours (86400 seconds)
    assert calculate_cache_ttl_seconds("BENIGN") == CACHE_TTL_BENIGN_SECONDS
    assert calculate_cache_ttl_seconds("legitimate") == CACHE_TTL_BENIGN_SECONDS

    # Inconclusive or unknown results must not have TTL (ineligible for caching)
    assert calculate_cache_ttl_seconds("INSUFFICIENT_EVIDENCE") is None
    assert calculate_cache_ttl_seconds("UNKNOWN") is None
    assert calculate_cache_ttl_seconds("") is None

def test_is_cacheable_verdict_eligibility():
    # Only COMPLETED scans with definitive verdicts are cacheable
    assert is_cacheable_verdict("BENIGN", "COMPLETED") is True
    assert is_cacheable_verdict("MALICIOUS", "COMPLETED") is True
    assert is_cacheable_verdict("SUSPICIOUS", "COMPLETED") is True

    # Inconclusive or failed scans must NOT be cached as completed security verdicts
    assert is_cacheable_verdict("INSUFFICIENT_EVIDENCE", "COMPLETED") is False
    assert is_cacheable_verdict("BENIGN", "FAILED") is False
    assert is_cacheable_verdict("MALICIOUS", "QUEUED") is False
    assert is_cacheable_verdict("MALICIOUS", "PROCESSING") is False

def test_cache_store_and_retrieve_in_mongodb():
    test_hash = "test_hash_abc123_repository_unit_test"
    clear_url_cache(test_hash)

    now = datetime.now(timezone.utc)
    saved_id = save_cached_url_scan(
        normalized_url="https://example.com/login",
        url_hash=test_hash,
        original_url="https://EXAMPLE.com/login",
        final_url="https://example.com/login",
        classification="BENIGN",
        risk_score=0.05,
        confidence_score=0.95,
        static_features={"length_url": 25, "nb_dots": 1},
        dynamic_features={"executed": True, "password_fields": 0},
        decision_reasons=["Concordant benign static and dynamic evidence"],
        evidence_references={"screenshot_file": "screenshot.png"},
        scan_status="COMPLETED",
        scanned_at=now,
        scan_id="SN-2026-TEST1"
    )
    assert saved_id is not None

    # Retrieve from cache
    cached = get_cached_url_scan(test_hash)
    assert cached is not None
    assert cached["normalized_url"] == "https://example.com/login"
    assert cached["url_hash"] == test_hash
    assert cached["original_url"] == "https://EXAMPLE.com/login"
    assert cached["classification"] == "BENIGN"
    assert cached["risk_score"] == 0.05
    assert cached["confidence_score"] == 0.95
    assert cached["static_features"]["length_url"] == 25
    assert cached["dynamic_features"]["executed"] is True
    assert cached["model_version"] == MODEL_VERSION
    assert cached["feature_schema_version"] == FEATURE_SCHEMA_VERSION
    assert cached["scan_status"] == "COMPLETED"
    assert "expires_at" in cached

    # Cleanup
    clear_url_cache(test_hash)

def test_explicit_expiration_validation():
    """
    CRITICAL: Expired results must NEVER be presented as fresh results,
    even before MongoDB background TTL deletes them.
    """
    test_hash = "test_expired_hash_xyz999"
    clear_url_cache(test_hash)


@pytest.mark.parametrize("cached_model_version", ["3.0.0-evidence-fusion", None])
def test_stale_model_version_cache_is_invalidated(cached_model_version):
    test_hash = f"test_stale_model_version_{cached_model_version or 'missing'}"
    clear_url_cache(test_hash)
    now = datetime.now(timezone.utc)
    col = get_url_cache_collection()
    document = {
        "normalized_url": "https://stale-cache.example/login",
        "url_hash": test_hash,
        "original_url": "https://stale-cache.example/login",
        "final_url": "https://stale-cache.example/login",
        "classification": "SUSPICIOUS",
        "risk_score": 0.6,
        "confidence_score": 0.8,
        "static_features": {},
        "dynamic_features": {},
        "decision_reasons": ["Old fusion result"],
        "evidence_references": {},
        "scanned_at": now,
        "expires_at": now + timedelta(hours=1),
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "scan_status": "COMPLETED",
    }
    if cached_model_version is not None:
        document["model_version"] = cached_model_version
    col.insert_one(document)

    assert get_cached_url_scan(test_hash) is None
    assert col.count_documents({"url_hash": test_hash}) == 0

    col = get_url_cache_collection()
    past_time = datetime.now(timezone.utc) - timedelta(hours=2)

    # Manually insert a document that expired 1 hour ago
    col.insert_one({
        "normalized_url": "https://expired-site.com/",
        "url_hash": test_hash,
        "original_url": "https://expired-site.com/",
        "final_url": "https://expired-site.com/",
        "classification": "MALICIOUS",
        "risk_score": 0.95,
        "confidence_score": 0.92,
        "static_features": {},
        "dynamic_features": {},
        "decision_reasons": ["Old phishing scan"],
        "evidence_references": {},
        "scanned_at": past_time - timedelta(hours=1),
        "expires_at": past_time,  # Already expired!
        "model_version": MODEL_VERSION,
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "scan_status": "COMPLETED"
    })

    # Should be rejected as expired (returns None)
    cached = get_cached_url_scan(test_hash)
    assert cached is None, "Expired cache record was returned instead of being rejected!"

    # Cleanup
    clear_url_cache(test_hash)

def test_inconclusive_verdict_not_stored():
    test_hash = "test_inconclusive_hash_456"
    clear_url_cache(test_hash)

    res = save_cached_url_scan(
        normalized_url="https://inconclusive.com/",
        url_hash=test_hash,
        original_url="https://inconclusive.com/",
        final_url="https://inconclusive.com/",
        classification="INSUFFICIENT_EVIDENCE",
        risk_score=0.5,
        confidence_score=0.5,
        static_features={},
        dynamic_features={},
        decision_reasons=["Borderline signals"],
        evidence_references={},
        scan_status="COMPLETED"
    )
    assert res is None, "Inconclusive scan should not have been cached!"

    cached = get_cached_url_scan(test_hash)
    assert cached is None

def test_upsert_unique_index():
    test_hash = "test_upsert_unique_hash_789"
    clear_url_cache(test_hash)

    now = datetime.now(timezone.utc)
    # First save
    save_cached_url_scan(
        normalized_url="https://example.com/account",
        url_hash=test_hash,
        original_url="https://example.com/account",
        final_url="https://example.com/account",
        classification="SUSPICIOUS",
        risk_score=0.6,
        confidence_score=0.8,
        static_features={},
        dynamic_features={},
        decision_reasons=["Initial scan"],
        evidence_references={},
        scan_status="COMPLETED",
        scanned_at=now
    )

    # Second save with updated score (should upsert, not create duplicate)
    save_cached_url_scan(
        normalized_url="https://example.com/account",
        url_hash=test_hash,
        original_url="https://example.com/account",
        final_url="https://example.com/account",
        classification="MALICIOUS",
        risk_score=0.95,
        confidence_score=0.98,
        static_features={},
        dynamic_features={},
        decision_reasons=["Revalidated as malicious"],
        evidence_references={},
        scan_status="COMPLETED",
        scanned_at=now
    )

    col = get_url_cache_collection()
    count = col.count_documents({"url_hash": test_hash})
    assert count == 1, f"Expected 1 document due to unique index/upsert, got {count}"

    updated = get_cached_url_scan(test_hash)
    assert updated["classification"] == "MALICIOUS"
    assert updated["risk_score"] == 0.95

    clear_url_cache(test_hash)
