import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.models.schemas import StaticAnalysisResult, SandboxResult
from app.services.decision_agent import DecisionAgent

static_res = StaticAnalysisResult(
    prediction="BENIGN",
    benign_probability=0.98,
    phishing_probability=0.02,
    initial_risk_score=0.02,
    features={"url_length": 22}
)
sandbox_res = SandboxResult(
    executed=True,
    execution_engine="local_playwright_fallback",
    page_title="Example Domain",
    forms_detected=0,
    password_fields=0,
    external_forms=0,
    redirect_count=0,
    network_request_count=4
)

agent = DecisionAgent(
    scan_id="SN-2026-TEST-DA1",
    url="https://example.com",
    static_result=static_res,
    sandbox_result=sandbox_res
)
decision = agent.run()
print("Decision:", decision)
