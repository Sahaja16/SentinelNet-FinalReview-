"""Explain model features and observed runtime evidence without synthetic fallbacks."""

from typing import Any, Dict, List, Optional

import numpy as np
import shap

from app.models.schemas import (
    DecisionAgentResult,
    DynamicXaiFactor,
    SandboxResult,
    StaticAnalysisResult,
    XaiCrossCheck,
    XaiFeature,
    XaiResult,
)
from app.services.static_ml import get_model_artifact
from app.utils.logger import logger
from ml.dataset import FEATURE_NAMES

_explainer = None


def get_explainer():
    global _explainer
    if _explainer is None:
        artifact = get_model_artifact()
        _explainer = shap.TreeExplainer(artifact["model"])
    return _explainer


def compute_dynamic_xai_factors(sandbox: SandboxResult) -> List[DynamicXaiFactor]:
    """Return factors only when corresponding browser observations exist."""
    page_observed = bool(
        sandbox.page_content_captured
        or sandbox.status in {"SUCCESS", "PARTIAL"}
        or sandbox.password_fields
        or sandbox.payment_fields
        or sandbox.external_forms
        or sandbox.forms_detected
        or sandbox.network_request_count
    )
    if not page_observed:
        return []

    factors: List[DynamicXaiFactor] = []
    if sandbox.password_fields:
        factors.append(DynamicXaiFactor(
            behavior="Password fields",
            observed_value=sandbox.password_fields,
            weight=0.18,
            impact="increases_risk",
            detail="Password inputs were present in the captured page DOM.",
        ))
    elif sandbox.page_content_captured:
        factors.append(DynamicXaiFactor(
            behavior="Password fields",
            observed_value=0,
            weight=-0.03,
            impact="reduces_risk",
            detail="No password input was found in the captured page DOM.",
        ))

    if sandbox.payment_fields:
        factors.append(DynamicXaiFactor(
            behavior="Payment fields",
            observed_value=sandbox.payment_fields,
            weight=0.18,
            impact="increases_risk",
            detail="Payment-related fields were present in the captured page DOM.",
        ))

    if sandbox.external_forms:
        factors.append(DynamicXaiFactor(
            behavior="Off-domain form actions",
            observed_value=sandbox.external_forms,
            weight=0.30,
            impact="increases_risk",
            detail="Captured form actions target a hostname different from the landing page.",
        ))
    elif sandbox.forms_detected and sandbox.page_content_captured:
        factors.append(DynamicXaiFactor(
            behavior="Forms captured",
            observed_value=sandbox.forms_detected,
            weight=0.0,
            impact="neutral",
            detail="Forms were found; the captured form actions were not off-domain.",
        ))

    if sandbox.redirect_count >= 4:
        factors.append(DynamicXaiFactor(
            behavior="Long redirect chain",
            observed_value=sandbox.redirect_count,
            weight=0.10,
            impact="increases_risk",
            detail="Four or more main-frame redirects were recorded.",
        ))
    elif sandbox.redirect_count and sandbox.page_content_captured:
        factors.append(DynamicXaiFactor(
            behavior="Redirects observed",
            observed_value=sandbox.redirect_count,
            weight=0.0,
            impact="neutral",
            detail="Main-frame redirects were recorded; a redirect alone is not evidence of maliciousness.",
        ))

    suspicious_scripts = sandbox.scripts_with_suspicious_patterns
    if suspicious_scripts:
        patterns = sorted({
            pattern
            for script in suspicious_scripts
            for pattern in script.get("suspicious_patterns", [])
        })
        factors.append(DynamicXaiFactor(
            behavior="Script patterns",
            observed_value=patterns,
            weight=0.10,
            impact="increases_risk",
            detail="The captured script source contains recognized dynamic-code or redirect patterns.",
        ))

    if sandbox.external_network_requests > 15:
        factors.append(DynamicXaiFactor(
            behavior="External network requests",
            observed_value=sandbox.external_network_requests,
            weight=0.05,
            impact="increases_risk",
            detail="More than 15 requests to hostnames other than the submitted hostname were recorded.",
        ))
    return factors


def synthesize_cross_check(
    static: StaticAnalysisResult,
    sandbox: SandboxResult,
    decision: Optional[DecisionAgentResult] = None,
) -> XaiCrossCheck:
    static_p = static.phishing_probability
    harvesting = bool(sandbox.password_fields or sandbox.external_forms or sandbox.payment_fields)
    page_observed = bool(
        sandbox.page_content_captured
        or sandbox.status in {"SUCCESS", "PARTIAL"}
        or sandbox.network_request_count
        or harvesting
    )

    if static_p is None:
        status = "PARTIAL"
        supports_ml = False
        static_finding = f"Static ML unavailable: {static.model_error or 'no probability was returned'}."
        behavioral_finding = (
            f"Sandbox captured {sandbox.network_request_count} request(s), "
            f"{sandbox.forms_detected} form(s), and {sandbox.redirect_count} redirect(s)."
            if page_observed
            else f"Sandbox telemetry unavailable: {sandbox.error or sandbox.status}."
        )
        rationale = "Only available evidence channels are used; a static-model conclusion cannot be made."
    elif not page_observed:
        status = "PARTIAL"
        supports_ml = False
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = f"Sandbox telemetry unavailable: {sandbox.error or sandbox.status}."
        rationale = "The assessment is based on static evidence because no browser observations were captured."
    elif harvesting and static_p < 0.35:
        status = "CONFLICT"
        supports_ml = False
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = (
            f"Captured DOM contains {sandbox.password_fields} password field(s), "
            f"{sandbox.payment_fields} payment field(s), and {sandbox.external_forms} off-domain form(s)."
        )
        rationale = "Observed dynamic fields differ from the low static-model score."
    elif harvesting and static_p >= 0.65:
        status = "AGREEMENT"
        supports_ml = True
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = (
            f"Captured DOM contains {sandbox.password_fields} password field(s), "
            f"{sandbox.payment_fields} payment field(s), and {sandbox.external_forms} off-domain form(s)."
        )
        rationale = "Static and rendered-page evidence both contain risk indicators."
    elif static_p >= 0.65:
        status = "PARTIAL"
        supports_ml = True
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = (
            f"Page captured with {sandbox.network_request_count} request(s); "
            "no credential or payment fields were observed."
        )
        rationale = "The page was captured, but the inspected credential/payment indicators did not corroborate the static score."
    elif static_p <= 0.25:
        status = "AGREEMENT"
        supports_ml = True
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = (
            f"Page captured with {sandbox.network_request_count} request(s), "
            f"{sandbox.forms_detected} form(s), and no credential-harvesting fields."
        )
        rationale = "The available static and rendered-page observations are consistent with a lower-risk assessment."
    else:
        status = "PARTIAL"
        supports_ml = True
        static_finding = f"Static ML phishing probability: {static_p:.1%}."
        behavioral_finding = (
            f"Sandbox captured {sandbox.network_request_count} request(s) and "
            f"{sandbox.forms_detected} form(s)."
        )
        rationale = "The model score is not decisive; the captured behavioral observations are included separately."

    return XaiCrossCheck(
        status=status,
        supports_ml=supports_ml,
        static_finding=static_finding,
        behavioral_finding=behavioral_finding,
        synthesis_rationale=rationale,
    )


def explain_investigation(
    feature_vector: List[float],
    features_dict: Dict[str, Any],
    sandbox_result: SandboxResult,
    static_result: StaticAnalysisResult,
    decision_result: Optional[DecisionAgentResult] = None,
    top_n: int = 8,
) -> XaiResult:
    top_features: List[XaiFeature] = []
    base_value = None

    if static_result.model_available and static_result.phishing_probability is not None:
        try:
            artifact = get_model_artifact()
            classes = list(artifact["model"].classes_)
            phishing_index = next(
                index for index, label in enumerate(classes)
                if label == 1 or str(label).strip().lower() in {"1", "phishing", "malicious"}
            )
            explainer = get_explainer()
            shap_values = explainer.shap_values(np.asarray([feature_vector], dtype=float))
            if isinstance(shap_values, list):
                phishing_shap = shap_values[phishing_index][0]
            elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
                phishing_shap = shap_values[0, :, phishing_index]
            elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 2:
                phishing_shap = shap_values[0]
            else:
                raise ValueError(f"Unsupported SHAP output shape: {getattr(shap_values, 'shape', None)}")

            expected = getattr(explainer, "expected_value", None)
            if expected is not None:
                expected_array = np.asarray(expected)
                base_value = float(expected_array[phishing_index] if expected_array.ndim else expected_array)

            for name, value, contribution in zip(FEATURE_NAMES, feature_vector, phishing_shap):
                shap_value = round(float(contribution), 4)
                top_features.append(XaiFeature(
                    feature=name,
                    value=features_dict.get(name, value),
                    shap_value=shap_value,
                    direction="towards_phishing" if shap_value > 0 else "towards_benign",
                ))
            top_features.sort(key=lambda feature: abs(feature.shap_value), reverse=True)
            top_features = top_features[:top_n]
        except Exception as exc:
            logger.error(f"Could not calculate SHAP explanation: {exc}", exc_info=True)
    else:
        logger.info("Skipping SHAP because no static-model prediction is available.")

    if top_features:
        top_drivers = ", ".join(
            f"{feature.feature} (SHAP {feature.shap_value:+0.3f})"
            for feature in top_features[:3]
        )
        static_summary = f"Static ML drivers: {top_drivers}."
    elif static_result.model_available:
        static_summary = "No SHAP feature contributions were available."
    else:
        static_summary = f"Static ML unavailable: {static_result.model_error or 'no model probability was returned'}."

    dynamic_factors = compute_dynamic_xai_factors(sandbox_result)
    cross_check = synthesize_cross_check(static_result, sandbox_result, decision_result)
    summary = f"{static_summary} Cross-check: {cross_check.synthesis_rationale}"

    return XaiResult(
        important_features=top_features,
        dynamic_factors=dynamic_factors,
        cross_check=cross_check,
        base_value=round(base_value, 4) if base_value is not None else None,
        explanation_summary=summary,
    )


def explain_static_prediction(
    feature_vector: List[float],
    features_dict: Dict[str, Any],
    top_n: int = 8,
) -> XaiResult:
    dummy_sandbox = SandboxResult(executed=False, status="UNAVAILABLE")
    dummy_static = StaticAnalysisResult(
        prediction="MODEL_UNAVAILABLE",
        features=features_dict,
        model_available=False,
        model_error="Standalone static explanation does not include model inference.",
    )
    return explain_investigation(feature_vector, features_dict, dummy_sandbox, dummy_static, top_n=top_n)
