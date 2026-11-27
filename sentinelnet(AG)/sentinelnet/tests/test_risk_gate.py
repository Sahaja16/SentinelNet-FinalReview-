import pytest
from app.services.risk_gate import evaluate_risk_gate

def test_risk_gate_low_risk_bypass():
    result = evaluate_risk_gate(initial_risk_score=0.15, force_sandbox=False)
    assert result.risk_level == 'LOW'
    assert result.requires_dynamic_analysis is False
    assert 'bypassing dynamic sandbox' in result.reason.lower()

def test_risk_gate_medium_risk_escalate():
    result = evaluate_risk_gate(initial_risk_score=0.55, force_sandbox=False)
    assert result.risk_level == 'MEDIUM'
    assert result.requires_dynamic_analysis is True

def test_risk_gate_high_risk_escalate():
    result = evaluate_risk_gate(initial_risk_score=0.88, force_sandbox=False)
    assert result.risk_level == 'HIGH'
    assert result.requires_dynamic_analysis is True

def test_risk_gate_force_sandbox_override():
    result = evaluate_risk_gate(initial_risk_score=0.05, force_sandbox=True)
    assert result.risk_level == 'LOW'
    assert result.requires_dynamic_analysis is True
    assert 'override' in result.reason.lower()
