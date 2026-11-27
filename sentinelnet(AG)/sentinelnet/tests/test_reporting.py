import pytest
from app.models.schemas import (
    ScanRecord,
    URLPreprocessingResult,
    StaticAnalysisResult,
    SandboxResult,
    DecisionAgentResult,
    FinalAssessment,
    EvidenceResult
)
from app.services.reporting import generate_security_report

def test_reporting_benign_clearance_summary():
    scan_id = 'SN-2026-REP01'
    pre = URLPreprocessingResult(
        scan_id=scan_id,
        original_url='https://example.com',
        normalized_url='https://example.com/',
        scheme='https',
        hostname='example.com',
        domain='example.com',
        subdomain_count=0,
        path='/',
        query='',
        fragment='',
        url_length=19
    )
    decision = DecisionAgentResult(
        classification='BENIGN',
        confidence=0.98,
        risk_score=0.01,
        evidence_agreement='AGREE',
        reasoning='Clean lexical URL and verified standard web rendering.',
        routing_path='BENIGN_FAST_PATH'
    )
    record = ScanRecord(
        scan_id=scan_id,
        url='https://example.com',
        status='COMPLETED',
        created_at='2026-09-17T20:00:00Z',
        duration_seconds=2.0,
        preprocessing=pre,
        decision_agent=decision,
        routing_path='BENIGN_FAST_PATH',
        sandbox=SandboxResult(executed=True, page_title='Example Domain')
    )

    report = generate_security_report(record)
    assert report.status == 'COMPLETED'
    assert report.report_type == 'concise_clearance_summary'
    assert 'Clearance Summary' in report.markdown_content
    assert 'BENIGN' in report.markdown_content
    assert 'This is an automated assessment, not a guarantee' in report.markdown_content

def test_reporting_11_sections_escalated():
    scan_id = 'SN-2026-REP02'
    pre = URLPreprocessingResult(
        scan_id=scan_id,
        original_url='http://paypa1-verify.com',
        normalized_url='http://paypa1-verify.com/',
        scheme='http',
        hostname='paypa1-verify.com',
        domain='paypa1-verify.com',
        subdomain_count=0,
        path='/',
        query='',
        fragment='',
        url_length=23
    )
    decision = DecisionAgentResult(
        classification='MALICIOUS',
        confidence=0.95,
        risk_score=0.92,
        evidence_agreement='AGREE',
        reasoning='Active credential harvesting observed in dynamic sandbox.',
        routing_path='EVIDENCE_AGENT_ESCALATED'
    )
    record = ScanRecord(
        scan_id=scan_id,
        url='http://paypa1-verify.com',
        status='COMPLETED',
        created_at='2026-09-17T20:00:00Z',
        duration_seconds=5.0,
        preprocessing=pre,
        decision_agent=decision,
        routing_path='EVIDENCE_AGENT_ESCALATED',
        sandbox=SandboxResult(executed=True, password_fields=1, external_forms=1)
    )

    report = generate_security_report(record)
    assert report.status == 'COMPLETED'
    assert report.report_type == 'full_forensic_report'
    md = report.markdown_content
    assert '1. Executive Summary' in md
    assert '2. Target Identification & Scope' in md
    assert '3. Static Machine Learning Analysis' in md
    assert '4. Dynamic Sandbox Telemetry' in md
    assert '5. Decision Agent Audit & Evidence Agreement' in md
    assert '7. Chronological Attack Timeline' in md
    assert '8. Verified Indicators of Compromise (IOCs)' in md
    assert '10. Multi-Channel Synthesis & Final Verdict' in md
    assert '11. Remediation Guidance & Actionable Next Steps' in md

def test_reporting_insufficient_evidence_summary():
    scan_id = 'SN-2026-REP03'
    pre = URLPreprocessingResult(
        scan_id=scan_id,
        original_url='https://inconclusive-target.example.org',
        normalized_url='https://inconclusive-target.example.org/',
        scheme='https',
        hostname='inconclusive-target.example.org',
        domain='example.org',
        subdomain_count=1,
        path='/',
        query='',
        fragment='',
        url_length=38
    )
    decision = DecisionAgentResult(
        classification='INSUFFICIENT_EVIDENCE',
        final_decision='INSUFFICIENT_EVIDENCE',
        confidence=0.50,
        risk_score=0.50,
        evidence_agreement='INSUFFICIENT',
        reasoning='Sandbox timed out and static risk score is ambiguous.',
        routing_path='INSUFFICIENT_EVIDENCE_REVIEW'
    )
    record = ScanRecord(
        scan_id=scan_id,
        url='https://inconclusive-target.example.org',
        status='COMPLETED',
        created_at='2026-09-17T20:00:00Z',
        duration_seconds=30.0,
        preprocessing=pre,
        decision_agent=decision,
        routing_path='INSUFFICIENT_EVIDENCE_REVIEW',
        sandbox=SandboxResult(executed=False, error='Timeout 30000ms')
    )

    report = generate_security_report(record)
    assert report.status == 'COMPLETED'
    assert report.report_type == 'inconclusive_investigation_report'
    assert 'received classification INSUFFICIENT_EVIDENCE' in report.markdown_content
    assert 'cleared' not in report.markdown_content.lower()


def test_reporting_suspicious_is_routed_to_review():
    decision = DecisionAgentResult(
        classification='SUSPICIOUS',
        final_decision='SUSPICIOUS',
        confidence=0.62,
        risk_score=0.38,
        evidence_agreement='PARTIAL',
        reasoning='Available evidence is concerning but not conclusive.',
        routing_path='SUSPICIOUS_REVIEW'
    )
    record = ScanRecord(
        scan_id='SN-2026-REP04',
        url='https://review-target.example',
        status='COMPLETED',
        created_at='2026-09-17T20:00:00Z',
        decision_agent=decision,
        routing_path='SUSPICIOUS_REVIEW'
    )

    report = generate_security_report(record)

    assert report.report_type == 'suspicious_review_report'
    assert report.routing_path == 'SUSPICIOUS_REVIEW'
    assert 'Verdict**: **SUSPICIOUS**' in report.markdown_content


def test_reporting_does_not_invent_missing_risk_score():
    record = ScanRecord(
        scan_id='SN-2026-REP05',
        url='https://unknown-target.example',
        status='COMPLETED',
        created_at='2026-09-17T20:00:00Z',
        decision_agent=DecisionAgentResult(
            classification='INSUFFICIENT_EVIDENCE',
            final_decision='INSUFFICIENT_EVIDENCE',
            confidence=0.0,
            risk_score=None,
            evidence_agreement='INSUFFICIENT',
            routing_path='INSUFFICIENT_EVIDENCE_REVIEW'
        )
    )

    report = generate_security_report(record)

    assert 'Risk Score**: Unavailable' in report.markdown_content
    assert 'Risk Score**: 0.0%' not in report.markdown_content
