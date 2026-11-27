import pytest
from app.services.fusion import fuse_available_evidence, fuse_evidence
from app.models.schemas import StaticAnalysisResult, SandboxResult, ForensicResult

def test_fusion_benign_verdict():
    static = StaticAnalysisResult(
        prediction='benign',
        phishing_probability=0.04,
        benign_probability=0.96,
        initial_risk_score=0.04,
        features={}
    )
    assessment = fuse_evidence('SN-2026-FUS01', static, None, None, sandbox_executed=False)
    assert assessment.classification == 'BENIGN'
    assert assessment.risk_score < 0.35
    assert 0.0 <= assessment.confidence <= 1.0
    assert assessment.confidence != assessment.risk_score

def test_fusion_malicious_verdict():
    static = StaticAnalysisResult(
        prediction='phishing',
        phishing_probability=0.92,
        benign_probability=0.08,
        initial_risk_score=0.92,
        features={}
    )
    sandbox = SandboxResult(
        executed=True,
        execution_engine='local_playwright_fallback',
        duration_seconds=3.0,
        final_url='http://evil.com',
        redirect_chain=[],
        redirect_count=0,
        page_title='Phish',
        forms_detected=1,
        password_fields=1,
        payment_fields=0,
        external_forms=1,
        scripts_detected=5,
        network_request_count=10,
        external_domains=['evil.com'],
        screenshot_file='screenshot.png',
        html_file='page.html'
    )
    forensics = ForensicResult(
        timeline=[],
        iocs=[],
        attack_objectives=['Credential Harvesting'],
        impact_assessment='High'
    )
    
    assessment = fuse_evidence('SN-2026-FUS02', static, sandbox, forensics, sandbox_executed=True)
    assert assessment.classification in ['MALICIOUS', 'INSUFFICIENT_EVIDENCE']
    assert assessment.risk_score >= 0.60


def test_fusion_renormalizes_weights_and_excludes_unavailable_sandbox():
    static = StaticAnalysisResult(
        prediction='PHISHING',
        phishing_probability=0.80,
        benign_probability=0.20,
        features={'length_url': 25}
    )

    fused = fuse_available_evidence(
        url='https://example.test',
        static_result=static,
        sandbox_result=SandboxResult(status='FAILED', error='Browser unavailable'),
    )

    weights = [
        channel['normalized_weight']
        for channel in fused.channels.values()
        if channel['score'] is not None
    ]
    assert sum(weights) == pytest.approx(1.0)
    assert fused.channels['dynamic_analysis']['score'] is None
    assert fused.channels['dynamic_analysis']['normalized_weight'] == 0.0
    assert fused.fused_risk_score is not None
    assert fused.confidence < fused.fused_risk_score


def test_fusion_risk_increases_with_observed_url_signals():
    benign = StaticAnalysisResult(
        prediction='BENIGN',
        phishing_probability=0.05,
        benign_probability=0.95,
        features={'length_url': 20}
    )
    suspicious = StaticAnalysisResult(
        prediction='PHISHING',
        phishing_probability=0.85,
        benign_probability=0.15,
        features={'length_url': 220, 'ip': 1, 'credential_word_count': 2}
    )

    low = fuse_available_evidence('https://example.test', benign, None)
    high = fuse_available_evidence('http://192.0.2.1/login', suspicious, None)

    assert high.fused_risk_score > low.fused_risk_score
    assert high.threat_factors


def test_fusion_escalates_high_model_score_with_credential_exfiltration():
    static = StaticAnalysisResult(
        prediction="PHISHING",
        phishing_probability=0.9171,
        benign_probability=0.0829,
        features={"credential_word_count": 2, "length_url": 44},
    )
    sandbox = SandboxResult(
        executed=True,
        status="SUCCESS",
        browser_started=True,
        page_content_captured=True,
        network_capture_available=True,
        forms_detected=1,
        password_fields=1,
        external_forms=1,
        network_request_count=5,
    )

    fused = fuse_available_evidence(
        "http://portal-login-secure.example.com/login",
        static,
        sandbox,
    )

    assert fused.final_classification == "MALICIOUS"
    assert fused.fused_risk_score == pytest.approx(0.70)
    assert any(factor["name"] == "Corroborated phishing indicators" for factor in fused.threat_factors)
    assert any("raised the fused risk" in reason for reason in fused.major_reasons)


def test_fusion_escalates_strong_model_with_multiple_credential_url_terms():
    static = StaticAnalysisResult(
        prediction="PHISHING",
        phishing_probability=0.9011,
        benign_probability=0.0989,
        features={"credential_word_count": 3, "length_url": 41},
    )
    sandbox = SandboxResult(
        executed=False,
        status="FAILED",
        error="Browser unavailable",
    )

    fused = fuse_available_evidence(
        "http://secure-bank-verify.example.com/login",
        static,
        sandbox,
    )

    assert fused.final_classification == "MALICIOUS"
    assert fused.fused_risk_score >= 0.70


def test_fusion_escalates_protected_brand_homoglyph_impersonation():
    static = StaticAnalysisResult(
        prediction="BENIGN",
        phishing_probability=0.362,
        benign_probability=0.638,
        features={"brand_word_count": 1, "length_url": 22},
    )
    sandbox = SandboxResult(
        executed=False,
        status="FAILED",
        error="Browser unavailable",
    )

    fused = fuse_available_evidence("https://www.paypa1.com", static, sandbox)

    assert fused.final_classification == "MALICIOUS"
    assert fused.fused_risk_score >= 0.70
    assert any(
        factor["name"] == "Corroborated phishing indicators"
        and factor["observed_value"]["homoglyph_typosquatting"]
        for factor in fused.threat_factors
    )


def test_fusion_does_not_escalate_unconfirmed_brand_similarity():
    static = StaticAnalysisResult(
        prediction="BENIGN",
        phishing_probability=0.362,
        benign_probability=0.638,
        features={"brand_word_count": 1, "length_url": 22},
    )
    sandbox = SandboxResult(
        executed=False,
        status="FAILED",
        error="Browser unavailable",
    )

    fused = fuse_available_evidence("https://paypal-support.example.com", static, sandbox)

    assert fused.final_classification != "MALICIOUS"
    assert not any(factor["name"] == "Corroborated phishing indicators" for factor in fused.threat_factors)
