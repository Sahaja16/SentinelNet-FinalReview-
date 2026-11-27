import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.services.orchestrator import run_investigation_pipeline

print("--- Testing scan of http://inconclusive-target-site.example.org ---")
rec = run_investigation_pipeline("http://inconclusive-target-site.example.org")
print(f"Scan ID: {rec.scan_id}")
print(f"Final Decision: {rec.decision_agent.final_decision}")
print(f"Risk Score: {rec.decision_agent.risk_score}")
print(f"Agreement: {rec.decision_agent.evidence_agreement}")
print(f"Routing Path: {rec.routing_path}")
print(f"Reasoning: {rec.decision_agent.reasoning_summary}")
