import time
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.schemas import SandboxResult
from app.services.orchestrator import run_investigation_pipeline
from app.services.cache_normalizer import normalize_url
from app.db.cache_repository import get_cached_url_scan, clear_url_cache
from app.db.database import get_url_cache_collection

client = TestClient(app)

def test_e2e_user_a_and_user_b_caching_workflow():
    """
    Verifies Section 2 requirements:
    1. User A submits a URL.
    2. URL undergoes static analysis & dynamic sandbox analysis.
    3. Decision agent generates risk score and classification.
    4. Stored in MongoDB url_scan_cache.
    5. User B submits the same URL (with variant casing).
    6. Backend checks MongoDB before launching sandbox.
    7. Valid cached result returned without repeating sandbox execution.
    """
    target_url = "https://example.com/unique-caching-test-path"
    norm = normalize_url(target_url)
    clear_url_cache(norm.url_hash)

    sandbox_execution_count = 0

    def mock_sandbox(scan_id, target):
        nonlocal sandbox_execution_count
        sandbox_execution_count += 1
        return SandboxResult(
            executed=True,
            execution_engine="mock_playwright_test",
            duration_seconds=1.2,
            final_url=target,
            page_title="Example Test Domain",
            forms_detected=0,
            password_fields=0,
            payment_fields=0,
            external_forms=0,
            redirect_count=0,
            network_request_count=3,
            external_network_requests=0,
            screenshot_file="screenshot.png"
        )

    with patch("app.services.orchestrator.execute_dynamic_sandbox", side_effect=mock_sandbox):
        # 1. User A submits URL
        record_user_a = run_investigation_pipeline(target_url, custom_scan_id="SN-2026-USERA")

        assert record_user_a.status == "COMPLETED"
        assert record_user_a.cached is False
        assert record_user_a.classification == "BENIGN"
        assert sandbox_execution_count == 1, "Sandbox should have executed exactly once for User A"

        # Verify record exists in url_scan_cache
        cached_entry = get_cached_url_scan(norm.url_hash)
        assert cached_entry is not None
        assert cached_entry["classification"] == "BENIGN"
        assert cached_entry["url_hash"] == norm.url_hash

        # 2. User B submits equivalent URL with uppercase hostname
        equivalent_url = "https://EXAMPLE.COM/unique-caching-test-path"
        record_user_b = run_investigation_pipeline(equivalent_url, custom_scan_id="SN-2026-USERB")

        assert record_user_b.status == "COMPLETED"
        assert record_user_b.cached is True
        assert record_user_b.cache_hit is True
        assert record_user_b.classification == "BENIGN"
        assert record_user_b.risk_score == record_user_a.risk_score

        # Verify sandbox was NOT executed for User B
        assert sandbox_execution_count == 1, (
            f"Sandbox execution count should remain 1 on cache hit, but was {sandbox_execution_count}"
        )

    clear_url_cache(norm.url_hash)

def test_api_reputation_caching_flow():
    """
    Tests API routes /api/scans, /api/scans/cache/lookup, and cache invalidation.
    """
    target_url = "https://example.com/api-cache-integration-test"
    norm = normalize_url(target_url)
    clear_url_cache(norm.url_hash)

    # 1. First submission via API (sync mode)
    with patch("app.services.orchestrator.execute_dynamic_sandbox") as mock_sb:
        mock_sb.return_value = SandboxResult(
            executed=True,
            execution_engine="mock_test",
            final_url=target_url,
            page_title="API Cache Test",
            forms_detected=0,
            password_fields=0,
            external_forms=0,
            redirect_count=0
        )
        res1 = client.post("/api/scans?sync=true", json={"url": target_url})
        assert res1.status_code in (200, 202)
        data1 = res1.json()
        assert data1["status"] == "COMPLETED"
        assert data1["cached"] is False
        assert mock_sb.call_count == 1

        # 2. Query cache endpoint
        lookup_res = client.get(f"/api/scans/cache/lookup?url={target_url}")
        assert lookup_res.status_code == 200
        cached_info = lookup_res.json()
        assert cached_info["url_hash"] == norm.url_hash
        assert cached_info["classification"] == "BENIGN"

        # 3. Second submission via API (sync mode) with variant query param order
        variant_url = "https://example.com/api-cache-integration-test?b=2&a=1"
        # First test identical URL
        res2 = client.post("/api/scans?sync=true", json={"url": target_url})
        assert res2.status_code in (200, 202)
        data2 = res2.json()
        assert data2["status"] == "COMPLETED"
        assert data2["cached"] is True
        assert data2["cache_hit"] is True
        # Sandbox must NOT be called again
        assert mock_sb.call_count == 1

        # 4. Third submission via API (async mode)
        res_async = client.post("/api/scans", json={"url": target_url})
        assert res_async.status_code == 202
        async_data = res_async.json()
        assert async_data["status"] == "COMPLETED"
        assert async_data["cached"] is True
        assert "retrieved from URL reputation cache" in async_data["message"]
        assert mock_sb.call_count == 1

        # 5. Bypass cache flag forces fresh execution
        res_bypass = client.post("/api/scans?sync=true", json={"url": target_url, "bypass_cache": True})
        assert res_bypass.status_code in (200, 202)
        data_bypass = res_bypass.json()
        assert data_bypass["cached"] is False
        assert mock_sb.call_count == 2

        # 6. Delete cache via API
        del_res = client.delete(f"/api/scans/cache?url={target_url}")
        assert del_res.status_code == 200
        assert del_res.json()["deleted"] >= 1

        # 7. Lookup after deletion returns 404
        lookup_after = client.get(f"/api/scans/cache/lookup?url={target_url}")
        assert lookup_after.status_code == 404

    clear_url_cache(norm.url_hash)

def test_query_param_order_insensitivity_cache_hit():
    """
    Verifies that URLs with same query parameters in different order share cache.
    """
    url_a = "https://example.com/shop?cat=electronics&sort=asc&page=1"
    url_b = "https://example.com/shop?page=1&sort=asc&cat=electronics"

    norm_a = normalize_url(url_a)
    norm_b = normalize_url(url_b)
    assert norm_a.url_hash == norm_b.url_hash

    clear_url_cache(norm_a.url_hash)

    with patch("app.services.orchestrator.execute_dynamic_sandbox") as mock_sb:
        mock_sb.return_value = SandboxResult(
            executed=True,
            execution_engine="mock_test",
            final_url=url_a,
            forms_detected=0,
            password_fields=0
        )
        # Scan URL A
        rec_a = run_investigation_pipeline(url_a, custom_scan_id="SN-2026-PARAM-A")
        assert rec_a.cached is False
        assert mock_sb.call_count == 1

        # Scan URL B (different param order)
        rec_b = run_investigation_pipeline(url_b, custom_scan_id="SN-2026-PARAM-B")
        assert rec_b.cached is True
        assert rec_b.cache_hit is True
        assert mock_sb.call_count == 1, "Sandbox should not run for reordered query parameters"

    clear_url_cache(norm_a.url_hash)
