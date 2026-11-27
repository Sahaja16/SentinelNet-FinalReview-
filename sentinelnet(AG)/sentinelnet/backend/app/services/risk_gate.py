"""
[LEGACY / DEPRECATED]
This module represents the legacy Risk-Adaptive Gate.
In the modern SentinelNet architecture, the Risk Gate routing has been removed,
and Dynamic Sandbox analysis executes unconditionally for all URLs.
Retained solely for backward compatibility with older offline test fixtures.
"""
from app.models.schemas import RiskGateResult

DEFAULT_LOW_THRESHOLD = 0.35
DEFAULT_HIGH_THRESHOLD = 0.70

def evaluate_risk_gate(
    initial_risk_score: float, 
    force_sandbox: bool = False,
    custom_low_threshold: float = None,
    custom_high_threshold: float = None
) -> RiskGateResult:
    """Legacy helper: evaluates static score against legacy thresholds."""
    low_th = custom_low_threshold if custom_low_threshold is not None else DEFAULT_LOW_THRESHOLD
    high_th = custom_high_threshold if custom_high_threshold is not None else DEFAULT_HIGH_THRESHOLD

    if initial_risk_score < low_th:
        risk_level = "LOW"
        requires_sandbox = False
        reason = (
            f"Initial static risk ({initial_risk_score:.4f}) is below the low-risk threshold ({low_th:.2f}). "
            f"Bypassing dynamic sandbox to optimize resource utilization and latency."
        )
    elif initial_risk_score < high_th:
        risk_level = "MEDIUM"
        requires_sandbox = True
        reason = (
            f"Initial static risk ({initial_risk_score:.4f}) indicates an ambiguous or borderline pattern "
            f"between {low_th:.2f} and {high_th:.2f}. Escalating to dynamic sandbox for behavioural evidence."
        )
    else:
        risk_level = "HIGH"
        requires_sandbox = True
        reason = (
            f"Initial static risk ({initial_risk_score:.4f}) meets or exceeds the high-risk threshold ({high_th:.2f}). "
            f"Escalating to dynamic sandbox for deep behavioural observation and forensic collection."
        )

    # Override if researcher/caller requested forced dynamic execution
    if force_sandbox and not requires_sandbox:
        requires_sandbox = True
        reason = f"Dynamic sandbox execution explicitly forced by caller/research configuration (override for risk level {risk_level})."

    return RiskGateResult(
        risk_level=risk_level,
        initial_risk_score=round(initial_risk_score, 4),
        requires_dynamic_analysis=requires_sandbox,
        reason=reason,
        low_threshold=low_th,
        high_threshold=high_th
    )
