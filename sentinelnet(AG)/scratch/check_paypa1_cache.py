import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.db.database import get_url_cache_collection, get_investigations_collection

cache_col = get_url_cache_collection()
for doc in cache_col.find({"normalized_url": {"$regex": "paypa1"}}):
    print("Found cache doc for paypa1:")
    print("  normalized_url:", doc.get("normalized_url"))
    print("  classification:", doc.get("classification"))
    print("  risk_score:", doc.get("risk_score"))

inv_col = get_investigations_collection()
for doc in inv_col.find({"url": {"$regex": "paypa1"}}):
    print("Found investigation doc for paypa1:")
    print("  scan_id:", doc.get("scan_id"))
    final = doc.get("final_assessment", {}) or {}
    print("  final_assessment:", final.get("classification"), final.get("risk_score"))
