import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.services.sandbox import execute_dynamic_sandbox
from app.services.static_ml import run_static_analysis
from app.services.decision_agent import DecisionAgent

url = "https://www.paypa1.com"
static_res, vec = run_static_analysis(url)
print("Running sandbox on paypa1.com...")
sb_res = execute_dynamic_sandbox("SN-TEST-PAYPA1", url)
print(f"Sandbox result:")
print(f"  executed: {sb_res.executed}")
print(f"  error: {sb_res.error}")
print(f"  forms: {sb_res.forms_detected}")
print(f"  pwd: {sb_res.password_fields}")
print(f"  scripts: {sb_res.scripts_detected}")
print(f"  redirects: {sb_res.redirect_chain}")
print(f"  external_domains: {sb_res.external_domains}")

agent = DecisionAgent(
    scan_id="SN-TEST-PAYPA1",
    url=url,
    static_result=static_res,
    sandbox_result=sb_res
)
res = agent.run()
print("Decision agent result:")
print(f"  classification: {res.classification}")
print(f"  risk_score: {res.risk_score}")
print(f"  confidence: {res.confidence_score}")
print(f"  reasoning: {res.reasoning}")
