import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.services.orchestrator import run_investigation_pipeline

print("--- Testing second scan of https://www.paypa1.com (should hit cache) ---")
t0 = time.time()
rec = run_investigation_pipeline("https://www.paypa1.com")
duration = time.time() - t0
print(f"Time taken: {duration:.4f}s")
print(f"Scan ID: {rec.scan_id}")
print(f"Final Decision: {rec.decision_agent.final_decision}")
print(f"Risk Score: {rec.decision_agent.risk_score}")
print(f"Routing Path: {rec.routing_path}")
print(f"Cache status: {rec.notes}")
