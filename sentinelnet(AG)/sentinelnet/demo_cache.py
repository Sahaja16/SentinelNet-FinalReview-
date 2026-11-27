"""
SentinelNet — Intelligent URL Reputation Cache Demo Script
Simulates User A (initial scan with sandbox analysis) and User B (cached instant lookup).
"""
import sys
import time
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from app.services.orchestrator import run_investigation_pipeline
from app.services.cache_normalizer import normalize_url
from app.db.cache_repository import get_cached_url_scan, clear_url_cache

def main():
    test_url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    norm = normalize_url(test_url)
    
    print("\n" + "=" * 70)
    print("  SENTINELNET INTELLIGENT URL REPUTATION CACHE DEMO")
    print("=" * 70)
    print(f"Target URL:         {test_url}")
    print(f"Normalized URL:     {norm.normalized_url}")
    print(f"SHA-256 URL Hash:   {norm.url_hash}")
    print("=" * 70)

    # Step 0: Ensure fresh state for demo
    clear_url_cache(norm.url_hash)
    print("\n[Step 0] Cleared previous cache entry for fresh demonstration.")

    # Step 1: User A submits the URL (Cold Cache Miss)
    print("\n[Step 1] User A submits URL for the first time...")
    print("         -> Executing Static ML analysis")
    print("         -> Executing Dynamic Playwright/Docker Sandbox analysis")
    print("         -> Evaluating via Layer 3 Decision Agent")
    t0 = time.time()
    record_a = run_investigation_pipeline(test_url, custom_scan_id="SN-DEMO-USERA")
    duration_a = time.time() - t0

    print(f"\n[Result A] Scan ID:        {record_a.scan_id}")
    print(f"           Verdict:        {record_a.classification}")
    print(f"           Risk Score:     {record_a.risk_score}")
    print(f"           Cache Hit:      {record_a.cached}")
    print(f"           Execution Time: {duration_a:.3f} seconds")

    # Step 2: Inspect MongoDB Cache Collection
    cached_doc = get_cached_url_scan(norm.url_hash)
    print("\n[Step 2] MongoDB Cache State ('url_scan_cache' collection):")
    if cached_doc:
        print(f"         URL Hash:       {cached_doc['url_hash']}")
        print(f"         Verdict:        {cached_doc['classification']}")
        print(f"         Scanned At:     {cached_doc['scanned_at']}")
        print(f"         Expires At:     {cached_doc['expires_at']} (TTL: {cached_doc.get('ttl_seconds')}s)")
        print(f"         Model Version:  {cached_doc['model_version']}")
    else:
        print("         ERROR: Cache document not found!")

    # Step 3: User B submits equivalent URL (Cache Hit)
    # Using variant casing and explicit default port to demonstrate normalization
    if test_url.startswith("https://"):
        variant_url = test_url.replace("https://", "HTTPS://").replace("example.com", "EXAMPLE.COM:443")
    else:
        variant_url = test_url.replace("http://", "HTTP://").replace("example.com", "EXAMPLE.COM:80")
    print(f"\n[Step 3] User B submits equivalent URL: '{variant_url}'...")
    print("         -> Normalizing URL and generating SHA-256 hash")
    print("         -> Checking MongoDB 'url_scan_cache' before sandbox")
    print("         -> SKIPPING Dynamic Sandbox!")
    t1 = time.time()
    record_b = run_investigation_pipeline(variant_url, custom_scan_id="SN-DEMO-USERB")
    duration_b = time.time() - t1

    print(f"\n[Result B] Scan ID:        {record_b.scan_id}")
    print(f"           Verdict:        {record_b.classification}")
    print(f"           Risk Score:     {record_b.risk_score}")
    print(f"           Cache Hit:      {record_b.cached} (cache_hit={record_b.cache_hit})")
    print(f"           Cached At:      {record_b.cached_at}")
    print(f"           Expires At:     {record_b.expires_at}")
    print(f"           Execution Time: {duration_b:.4f} seconds ({duration_b * 1000:.2f} ms)")

    speedup = (duration_a / duration_b) if duration_b > 0 else 1.0
    print("\n" + "=" * 70)
    print("  PERFORMANCE SUMMARY")
    print("=" * 70)
    print(f"  User A (Sandbox Executed): {duration_a:.3f}s")
    print(f"  User B (Cached Lookup):    {duration_b * 1000:.2f} ms")
    print(f"  Latency Reduction:         {speedup:.1f}x speedup")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
