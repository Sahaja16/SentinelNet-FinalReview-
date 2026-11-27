import pytest
from app.services.forensics import analyze_forensic_evidence
from app.models.schemas import SandboxResult

def test_forensics_reconstruction():
    scan_id = 'SN-2026-TESTF'
    url = 'http://phishing-portal.com/login'
    
    sandbox = SandboxResult(
        executed=True,
        execution_engine='local_playwright_fallback',
        duration_seconds=2.5,
        final_url='http://phishing-portal.com/auth',
        redirect_chain=['http://phishing-portal.com/login', 'http://phishing-portal.com/auth'],
        redirect_count=1,
        page_title='Suspicious Login',
        forms_detected=1,
        password_fields=1,
        payment_fields=0,
        external_forms=1,
        scripts_detected=4,
        network_request_count=12,
        external_domains=['phishing-portal.com', 'evil-cdn.com'],
        screenshot_file='screenshot.png',
        html_file='page.html'
    )

    forensics = analyze_forensic_evidence(scan_id, url, sandbox)
    
    assert len(forensics.timeline) >= 2
    assert len(forensics.iocs) >= 1
    assert any('evil-cdn.com' in ioc.value or 'phishing-portal.com' in ioc.value for ioc in forensics.iocs)
    assert any('Credential' in obj for obj in forensics.attack_objectives)
