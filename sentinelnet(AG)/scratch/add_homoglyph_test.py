from pathlib import Path

path = Path(r"c:\Users\thall\Downloads\sentinelnet(AG)\sentinelnet\tests\test_decision_agent.py")
content = path.read_text(encoding="utf-8")

new_test = """

def test_decision_agent_homoglyph_typosquatting_malicious():
    from app.services.static_ml import run_static_analysis

    url = "https://www.paypa1.com"
    static_res, _ = run_static_analysis(url)
    sandbox_res = SandboxResult(
        executed=False,
        execution_engine="none",
        error="Browser sandbox navigation timed out",
        page_title="Timeout"
    )

    agent = DecisionAgent(
        scan_id="SN-2026-TEST-HOMOGLYPH",
        url=url,
        static_result=static_res,
        sandbox_result=sandbox_res
    )
    decision = agent.run()

    assert decision.final_decision == "MALICIOUS"
    assert decision.classification == "MALICIOUS"
    assert decision.routing_path == "EVIDENCE_AGENT_ESCALATED"
    assert decision.risk_score >= 0.85
    assert "homoglyph" in decision.reasoning_summary.lower() or "typosquatting" in decision.reasoning_summary.lower()
"""

if "test_decision_agent_homoglyph_typosquatting_malicious" not in content:
    content += new_test
    path.write_text(content, encoding="utf-8")
    print("Added test_decision_agent_homoglyph_typosquatting_malicious")
else:
    print("Test already present")
