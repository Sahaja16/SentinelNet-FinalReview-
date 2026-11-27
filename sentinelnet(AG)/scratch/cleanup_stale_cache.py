import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.db.database import get_url_cache_collection, get_investigations_collection

cache_col = get_url_cache_collection()
inv_col = get_investigations_collection()

# Remove paypa1 cache
r1 = cache_col.delete_many({"normalized_url": {"$regex": "paypa1"}})
print(f"Deleted {r1.deleted_count} paypa1 docs from url_scan_cache.")

# Remove inconclusive / example.org cache
r2 = cache_col.delete_many({"normalized_url": {"$regex": "inconclusive-target-site"}})
print(f"Deleted {r2.deleted_count} inconclusive docs from url_scan_cache.")

# Also purge any cached BENIGN with paypa1 in url
r3 = cache_col.delete_many({"original_url": {"$regex": "paypa1"}})
print(f"Deleted {r3.deleted_count} paypa1 original_url docs from url_scan_cache.")

print("MongoDB cache cleaned.")
