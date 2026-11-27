import pytest
from app.models.schemas import StaticAnalysisResult, SandboxResult
from app.services.decision_agent import DecisionAgent, MAX_ITER

def test_decision_agent_benign_agreement():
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

    assert decision.classification == "BENIGN"
    assert decision.evidence_agreement == "AGREE"
    assert decision.routing_path == "BENIGN_FAST_PATH"
    assert 0.0 < decision.confidence < 1.0
    assert decision.confidence != decision.risk_score
    assert len(decision.trace) > 0
    stages = [s.stage for s in decision.trace]
    assert "OBSERVE" in stages
    assert "REASON" in stages
    assert "EVALUATE" in stages

def test_decision_agent_malicious_agreement():
    static_res = StaticAnalysisResult(
        prediction="PHISHING",
        benign_probability=0.05,
        phishing_probability=0.95,
        initial_risk_score=0.95,
        features={"credential_word_count": 2, "nb_hyphens": 4}
    )
    sandbox_res = SandboxResult(
        executed=True,
        execution_engine="local_playwright_fallback",
        page_title="Sign In - Security Verification",
        forms_detected=2,
        password_fields=1,
        external_forms=1,
        redirect_count=3,
        external_network_requests=8
    )

    agent = DecisionAgent(
        scan_id="SN-2026-TEST-DA2",
        url="http://paypa1-secure-login.verify-account.com/signin",
        static_result=static_res,
        sandbox_result=sandbox_res
    )
    decision = agent.run()

    assert decision.classification == "MALICIOUS"
    assert decision.evidence_agreement == "AGREE"
    assert decision.routing_path == "EVIDENCE_AGENT_ESCALATED"
    assert decision.risk_score >= 0.70

def test_decision_agent_false_negative_override():
    # Static model missed novel URL (predicted benign)
    static_res = StaticAnalysisResult(
        prediction="BENIGN",
        benign_probability=0.85,
        phishing_probability=0.15,
        initial_risk_score=0.15,
        features={"url_length": 18}
    )
    # But dynamic sandbox caught active credential harvesting
    sandbox_res = SandboxResult(
        executed=True,
        execution_engine="local_playwright_fallback",
        page_title="Login Required",
        forms_detected=1,
        password_fields=1,
        external_forms=1,
        redirect_count=0
    )

    agent = DecisionAgent(
        scan_id="SN-2026-TEST-DA3",
        url="https://portal.secure-auth-internal.net",
        static_result=static_res,
        sandbox_result=sandbox_res
    )
    decision = agent.run()

    # High-risk dynamic evidence prevents a benign fast-path conclusion.
    assert decision.classification == "SUSPICIOUS"
    assert decision.evidence_agreement == "CONFLICT"
    assert decision.routing_path == "SUSPICIOUS_REVIEW"

def test_decision_agent_insufficient_evidence():
    static_res = StaticAnalysisResult(
        prediction="BENIGN",
        benign_probability=0.45,
        phishing_probability=0.55,
        initial_risk_score=0.55,
        features={"url_length": 45}
    )
    sandbox_res = SandboxResult(
        executed=False,
        execution_engine="none",
        error="Browser sandbox execution timed out after 30 seconds",
        page_title="Timeout"
    )

    agent = DecisionAgent(
        scan_id="SN-2026-TEST-DA4",
        url="https://inconclusive-target-site.example.org",
        static_result=static_res,
        sandbox_result=sandbox_res
    )
    decision = agent.run()

    assert decision.final_decision == "INSUFFICIENT_EVIDENCE"
    assert decision.evidence_agreement == "PARTIAL"
    assert decision.routing_path == "INSUFFICIENT_EVIDENCE_REVIEW"
    assert "insufficient to make a meaningful classification" in decision.reasoning_summary.lower()

def test_decision_agent_from_mongodb():
    import uuid
    from app.db.repository import create_investigation, get_investigation_document
    
    test_scan_id = f"SN-2026-TEST-MONGO-DA-{uuid.uuid4().hex[:8]}"
    static_res = StaticAnalysisResult(
        prediction="BENIGN",
        benign_probability=0.95,
        phishing_probability=0.05,
        initial_risk_score=0.05,
        features={"url_length": 20}
    )
    sandbox_res = SandboxResult(
        executed=True,
        execution_engine="local_playwright_fallback",
        page_title="Example Test",
        forms_detected=0,
        password_fields=0,
        external_forms=0,
        redirect_count=0
    )

    doc_id = create_investigation({
        "scan_id": test_scan_id,
        "url": "https://example.com/test-mongo",
        "created_at": "2026-09-18T12:00:00Z",
        "status": "DECISION_PENDING",
        "static_analysis": static_res.model_dump(),
        "sandbox_analysis": sandbox_res.model_dump()
    })
    assert doc_id is not None

    # Decision Agent fetches directly via investigation_id
    agent = DecisionAgent(investigation_id=doc_id)
    decision = agent.run()

    assert decision.final_decision == "BENIGN"
    assert decision.classification == "BENIGN"

    # Confirm the MongoDB document was updated in place
    updated_doc = get_investigation_document(doc_id)
    assert updated_doc is not None
    assert updated_doc.get("decision_agent", {}).get("final_decision") == "BENIGN"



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
    assert decision.risk_score >= 0.70
    assert "homoglyph" in decision.reasoning_summary.lower() or "typosquatting" in decision.reasoning_summary.lower()
