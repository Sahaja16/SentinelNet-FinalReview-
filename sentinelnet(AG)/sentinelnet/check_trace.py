import sys
sys.path.append(r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\backend")
from app.db.repository import get_investigation_document

doc = get_investigation_document("6ae5c22ca9bc6fdd087db532")
if doc:
    print("Hybrid analysis in doc:")
    print(doc.get("hybrid_analysis"))
    print("\nDecision trace:")
    for step in doc.get("decision_agent", {}).get("trace", []):
        print(f"[{step['stage']}] {step['thought']}")
else:
    print("Doc not found")
