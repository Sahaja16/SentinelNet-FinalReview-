import pytest
from app.services.orchestrator import run_investigation_pipeline

def test_end_to_end_benign_investigation():
    from unittest.mock import patch
    from app.models.schemas import SandboxResult

    url = 'https://en.wikipedia.org/wiki/Computer_security'
    sandbox = SandboxResult(
        executed=True,
        status="SUCCESS",
        browser_started=True,
        page_content_captured=True,
        network_capture_available=True,
        execution_engine="local_playwright_fixture",
        page_title="Computer security",
        network_request_count=1,
        successful_network_requests=1,
    )
    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", return_value=sandbox):
        record = run_investigation_pipeline(url=url)
    
    assert record.status == 'COMPLETED'
    # Layer 1
    assert record.preprocessing is not None
    assert record.preprocessing.domain == 'wikipedia.org'

    # Layer 2: Both static and dynamic sandbox ran!
    assert record.static_analysis is not None
    assert record.static_analysis.prediction.lower() == 'benign'
    assert record.sandbox is not None
    assert record.sandbox.executed is True

    # Layer 3: Decision Agent
    assert record.decision_agent is not None
    assert record.decision_agent.classification == 'BENIGN'
    assert record.decision_agent.evidence_agreement == 'AGREE'
    assert record.routing_path == 'BENIGN_FAST_PATH'
    assert len(record.decision_agent.trace) > 0

    # Layer 4: Forensics Routing (Benign Fast Path skips Evidence Agent)
    assert record.forensics is not None
    assert record.forensics.evidence_agent_executed is False

    # Layer 4: XAI 3-tier
    assert record.xai is not None
    assert record.xai.cross_check is not None
    assert record.xai.cross_check.supports_ml is True

    # Layer 4: AI Reporting
    assert record.report is not None
    assert record.report.report_type == 'concise_clearance_summary'
    assert 'Clearance Summary' in record.report.markdown_content

    # Layer 5: Evidence Vault
    assert record.evidence is not None
    assert len(record.evidence.artifacts) > 0

def test_end_to_end_malicious_investigation(capsys):
    from unittest.mock import patch
    from app.db.repository import get_investigation_document
    from app.services.evidence import get_scan_dir
    from app.models.schemas import SandboxResult

    url = "http://paypa1-secure-login.verify-account.com/signin"
    sandbox = SandboxResult(
        executed=True,
        status="SUCCESS",
        browser_started=True,
        page_content_captured=True,
        network_capture_available=True,
        execution_engine="local_playwright_fixture",
        page_title="Secure Account Verification",
        forms_detected=1,
        password_fields=1,
        external_forms=1,
        payment_fields=1,
        network_request_count=5,
        successful_network_requests=5,
    )
    def capture_fixture(scan_id, _target_url):
        raw_dir = get_scan_dir(scan_id) / "raw"
        (raw_dir / "page.html").write_text("<html><body>fixture evidence</body></html>", encoding="utf-8")
        (raw_dir / "network.json").write_text('[{"url":"https://collector.example/","response_status":200}]', encoding="utf-8")
        return sandbox

    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", side_effect=capture_fixture):
        record = run_investigation_pipeline(url=url)

    assert record.status == "COMPLETED"
    assert record.static_analysis is not None
    assert record.static_analysis.phishing_probability >= 0.70
    assert record.sandbox is not None

    # Decision Agent output
    assert record.decision_agent is not None
    assert record.decision_agent.final_decision == "MALICIOUS"
    assert record.decision_agent.classification == "MALICIOUS"

    # Post-Decision Routing for Malicious:
    # 1. evidence_agent_input generated with file paths and SHA-256 hashes
    assert record.evidence_agent_input is not None
    assert record.evidence_agent_input.decision == "MALICIOUS"
    assert record.evidence_agent_input.investigation_id == record.investigation_id
    assert len(record.evidence_agent_input.integrity_hashes) > 0
    # Every artifact in integrity_hashes must be a valid 64-char SHA256 hex string
    for art, h in record.evidence_agent_input.integrity_hashes.items():
        assert len(h) == 64

    # 2. stdout prints "Proceed to Evidence Agent"
    captured = capsys.readouterr()
    assert "Proceed to Evidence Agent" in captured.out

    # 3. run_evidence_agent is NOT executed
    assert record.forensics is not None
    assert record.forensics.evidence_agent_executed is False

    # 4. Single MongoDB document verified
    doc = get_investigation_document(record.investigation_id)
    assert doc is not None
    assert doc.get("decision_agent", {}).get("final_decision") == "MALICIOUS"
    assert "evidence_agent_input" in doc

def test_end_to_end_sandbox_failure_graceful():
    from unittest.mock import patch
    from app.db.repository import get_investigation_document
    
    url = "https://example.com/test-sb-fail"
    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", side_effect=RuntimeError("Browser sandbox crashed")):
        record = run_investigation_pipeline(url=url)
        
        # Pipeline must handle error gracefully without crashing
        assert record.status == "COMPLETED"
        assert record.static_analysis is not None
        
        # Sandbox failure recorded
        assert record.sandbox is not None
        assert record.sandbox.executed is False
        assert "Browser sandbox crashed" in record.sandbox.error
        
        # Decision agent received context and evaluated
        assert record.decision_agent is not None
        assert record.decision_agent.final_decision is not None
        
        # MongoDB document exists
        doc = get_investigation_document(record.investigation_id)
        assert doc is not None
        assert doc["sandbox"]["executed"] is False

def test_end_to_end_controlled_redirect():
    from unittest.mock import patch
    from app.models.schemas import SandboxResult
    
    url = "http://shortlink.example.org/go"
    mock_sb = SandboxResult(
        executed=True,
        execution_engine="local_playwright_fallback",
        page_title="Redirected Destination",
        forms_detected=0,
        password_fields=0,
        external_forms=0,
        redirect_count=3,
        final_url="https://legitimate-landing.example.com",
        network_request_count=10
    )
    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", return_value=mock_sb):
        record = run_investigation_pipeline(url=url)
        assert record.status == "COMPLETED"
        assert record.sandbox.redirect_count == 3
        assert record.sandbox.final_url == "https://legitimate-landing.example.com"

def test_end_to_end_controlled_form():
    from unittest.mock import patch
    from app.models.schemas import SandboxResult
    
    url = "http://portal-login-secure.example.com/login"
    mock_sb = SandboxResult(
        executed=True,
        execution_engine="local_playwright_fallback",
        page_title="Secure Login",
        forms_detected=1,
        password_fields=1,
        external_forms=1,
        redirect_count=0,
        network_request_count=8
    )
    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", return_value=mock_sb):
        record = run_investigation_pipeline(url=url)
        assert record.status == "COMPLETED"
        assert record.sandbox.forms_detected == 1
        assert record.sandbox.password_fields == 1
        assert record.decision_agent.final_decision == "MALICIOUS"
        assert record.decision_agent.routing_path == "EVIDENCE_AGENT_ESCALATED"

def test_end_to_end_insufficient_evidence_investigation():
    from unittest.mock import patch
    from app.models.schemas import SandboxResult, StaticAnalysisResult
    
    url = "https://ambiguous-and-failed.example.org"
    mock_sb = SandboxResult(
        executed=False,
        execution_engine="none",
        error="Browser sandbox execution timed out after 25 seconds",
        page_title="Timeout"
    )
    # Borderline static score that requires dynamic verification
    mock_static = StaticAnalysisResult(
        prediction="BENIGN",
        benign_probability=0.45,
        phishing_probability=0.55,
        initial_risk_score=0.55,
        features={"url_length": 35}
    )
    with patch("app.services.orchestrator.get_cached_url_scan", return_value=None), \
         patch("app.services.orchestrator.execute_dynamic_sandbox", return_value=mock_sb), \
         patch("app.services.orchestrator.run_static_analysis", return_value=(mock_static, [0.0]*33)):
        record = run_investigation_pipeline(url=url)
        assert record.status == "COMPLETED"
        assert record.decision_agent is not None
        assert record.decision_agent.final_decision == "INSUFFICIENT_EVIDENCE"
        assert record.decision_agent.routing_path == "INSUFFICIENT_EVIDENCE_REVIEW"
        assert record.decision_agent.evidence_agreement == "PARTIAL"
        assert record.report is not None
        assert record.report.report_type == "inconclusive_investigation_report"
        assert "received classification INSUFFICIENT_EVIDENCE" in record.report.markdown_content
        assert "The target is not verified safe" in record.report.markdown_content
        assert "cleared" not in record.report.markdown_content.lower()

