"""Evidence scoring and availability-aware risk fusion."""

import math
from typing import Any, Dict, List, Optional, Tuple

from app.config import RISK_WEIGHTS
from app.models.schemas import (
    EvidenceFusionResult,
    FinalAssessment,
    SandboxResult,
    StaticAnalysisResult,
)
from app.services.evidence import save_final_artifact
from app.services.preprocessing import detect_brand_spoofing


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def _add_factor(
    factors: List[Dict[str, Any]],
    name: str,
    value: Any,
    explanation: str,
    contribution: float,
    source: str,
) -> None:
    factors.append({
        "name": name,
        "observed_value": value,
        "explanation": explanation,
        "risk_contribution": round(contribution, 4),
        "source": source,
    })


def score_url_features(
    features: Dict[str, Any],
    url: str,
) -> Tuple[float, List[Dict[str, Any]]]:
    """Score only URL properties that were actually extracted."""
    score = 0.0
    factors: List[Dict[str, Any]] = []

    def add(name: str, value: Any, explanation: str, contribution: float) -> None:
        nonlocal score
        score += contribution
        _add_factor(factors, name, value, explanation, contribution, "URL features")

    length = int(features.get("length_url", 0) or 0)
    if length >= 100:
        add("Long URL", length, "The submitted URL is at least 100 characters long.", 0.08)
    if length >= 180:
        add("Very long URL", length, "The submitted URL is at least 180 characters long.", 0.08)

    host_length = int(features.get("length_hostname", 0) or 0)
    if host_length >= 40:
        add("Long hostname", host_length, "The hostname is unusually long.", 0.08)

    if features.get("ip"):
        add("IP address hostname", features["ip"], "The URL uses a literal IP address instead of a domain.", 0.28)
    if features.get("is_suspicious_tld"):
        add("TLD signal", features["is_suspicious_tld"], "The hostname uses a TLD present in SentinelNet's local risk-signal list.", 0.14)

    credentials = int(features.get("credential_word_count", 0) or 0)
    if credentials:
        contribution = min(0.24, credentials * 0.06)
        add("Credential-related URL terms", credentials, "Credential-related terms occur in the URL.", contribution)

    spoofed, brand, spoof_type, _ = detect_brand_spoofing(url)
    if spoofed:
        add(
            "Brand impersonation pattern",
            {"brand": brand, "pattern": spoof_type},
            "The hostname resembles a protected brand but is not one of its configured official domains.",
            0.32,
        )
    elif int(features.get("brand_word_count", 0) or 0) > 0:
        add(
            "Brand term in URL",
            features["brand_word_count"],
            "A protected brand name occurs in the URL; hostname impersonation was not confirmed.",
            0.04,
        )

    urgency = int(features.get("urgency_word_count", 0) or 0)
    if urgency:
        contribution = min(0.16, urgency * 0.05)
        add("Urgency-related URL terms", urgency, "Urgency-related terms occur in the URL.", contribution)

    digit_ratio = float(features.get("ratio_digits_host", 0.0) or 0.0)
    if digit_ratio >= 0.25:
        add("Digits in hostname", digit_ratio, "At least one quarter of hostname characters are digits.", 0.08)

    subdomains = int(features.get("subdomain_count", 0) or 0)
    if subdomains >= 3:
        add("Many subdomains", subdomains, "The hostname contains at least three subdomain labels.", 0.07)

    if int(features.get("nb_at", 0) or 0) > 0:
        add("At-sign in URL", features["nb_at"], "An at-sign occurs in the submitted URL and can obscure its host/path boundary.", 0.10)

    if int(features.get("has_port", 0) or 0) > 0:
        add("Non-standard port", features["has_port"], "The URL specifies a non-standard HTTP(S) port.", 0.06)

    if url.lower().startswith("https://"):
        _add_factor(
            factors,
            "HTTPS scheme",
            "https",
            "The submitted URL uses HTTPS; encryption does not establish that the site is trustworthy.",
            -0.02,
            "URL preprocessing",
        )
        score -= 0.02

    return _clamp(score), factors


def score_html_features(
    features: Dict[str, Any],
) -> Tuple[float, List[Dict[str, Any]]]:
    """Score observed DOM features when HTML was captured."""
    score = 0.0
    factors: List[Dict[str, Any]] = []

    def add(name: str, value: Any, explanation: str, contribution: float) -> None:
        nonlocal score
        score += contribution
        _add_factor(factors, name, value, explanation, contribution, "Rendered HTML")

    password_fields = int(features.get("html_password_field_count", 0) or 0)
    external_form = int(features.get("html_has_external_form_action", 0) or 0)
    payment_fields = int(features.get("html_has_credit_card_field", 0) or 0)

    if password_fields:
        add("Password inputs", password_fields, "Password input fields were present in the captured DOM.", 0.18)
    if external_form:
        add("External form action", external_form, "A captured form submits to a different hostname.", 0.30)
    if password_fields and external_form:
        add("Credential form sends off-domain", True, "A password form and off-domain form destination were observed together.", 0.28)
    if payment_fields:
        add("Payment input", payment_fields, "A payment-card field was present in the captured DOM.", 0.18)

    if int(features.get("html_has_eval_or_exec", 0) or 0):
        add("Dynamic code evaluation", True, "An inline script contains a recognized dynamic-code evaluation pattern.", 0.10)
    if int(features.get("html_has_js_redirect", 0) or 0):
        add("JavaScript redirect pattern", True, "An inline script contains a recognized location-assignment pattern.", 0.07)

    refreshes = int(features.get("html_meta_refresh_count", 0) or 0)
    if refreshes:
        add("Meta refresh", refreshes, "A meta-refresh navigation was present in the captured DOM.", 0.05)

    hidden = int(features.get("html_hidden_element_count", 0) or 0)
    if hidden >= 3:
        add("Hidden elements", hidden, "Three or more elements use hidden-state attributes or styles.", 0.05)

    credential_terms = int(features.get("html_credential_keyword_count", 0) or 0)
    if credential_terms:
        add("Credential-related page text", credential_terms, "Credential-related terms occur in captured visible page text.", 0.04)

    return _clamp(score), factors


def _sandbox_observed(sandbox: Optional[SandboxResult]) -> bool:
    if not sandbox or not sandbox.executed:
        return False
    return bool(
        sandbox.status in {"SUCCESS", "PARTIAL"}
        or sandbox.page_content_captured
        or sandbox.network_capture_available
        or sandbox.network_request_count
        or sandbox.password_fields
        or sandbox.forms_detected
    )


def score_sandbox(
    sandbox: SandboxResult,
) -> Tuple[float, List[Dict[str, Any]]]:
    """Score only browser telemetry captured during this investigation."""
    score = 0.0
    factors: List[Dict[str, Any]] = []

    def add(name: str, value: Any, explanation: str, contribution: float) -> None:
        nonlocal score
        score += contribution
        _add_factor(factors, name, value, explanation, contribution, "Dynamic sandbox")

    if sandbox.password_fields:
        add("Password fields", sandbox.password_fields, "Password fields were observed in the rendered page.", 0.18)
    if sandbox.payment_fields:
        add("Payment fields", sandbox.payment_fields, "Payment-related fields were observed in the rendered page.", 0.18)
    if sandbox.external_forms:
        add("Off-domain form destinations", sandbox.external_forms, "A form action targets a hostname different from the landing page.", 0.30)
    if sandbox.password_fields and sandbox.external_forms:
        add("Credential form sends off-domain", True, "A password field and off-domain form destination were observed together.", 0.28)
    if sandbox.redirect_count >= 4:
        add("Long redirect chain", sandbox.redirect_count, "Four or more navigation redirects were observed.", 0.10)

    if sandbox.page_content_captured and not sandbox.password_fields and not sandbox.external_forms:
        _add_factor(
            factors,
            "No credential-harvesting form observed",
            {"password_fields": 0, "external_forms": 0},
            "The captured DOM contained no password fields or off-domain form actions.",
            -0.03,
            "Dynamic sandbox",
        )
        score -= 0.03

    return _clamp(score), factors


def _classification(score: Optional[float]) -> str:
    if score is None:
        return "INSUFFICIENT_EVIDENCE"
    if score >= 0.70:
        return "MALICIOUS"
    if score >= 0.30:
        return "SUSPICIOUS"
    return "BENIGN"


def fuse_available_evidence(
    url: str,
    static_result: Optional[StaticAnalysisResult],
    sandbox_result: Optional[SandboxResult],
    hybrid_analysis: Optional[Dict[str, Any]] = None,
) -> EvidenceFusionResult:
    """Fuse available risk channels and renormalize weights over evaluated channels."""
    hybrid = hybrid_analysis or {}
    channels: Dict[str, Dict[str, Any]] = {}
    factors: List[Dict[str, Any]] = []

    static_features = static_result.features if static_result else {}
    if static_features:
        url_score, url_factors = score_url_features(static_features, url)
        factors.extend(url_factors)
        channels["url_features"] = {
            "status": "EVALUATED",
            "score": url_score,
            "configured_weight": RISK_WEIGHTS["url_features"],
            "source": "33 extracted URL features",
        }
    else:
        channels["url_features"] = {
            "status": "UNAVAILABLE",
            "score": None,
            "configured_weight": RISK_WEIGHTS["url_features"],
            "reason": "URL feature extraction did not produce features.",
        }

    model_score = (
        static_result.phishing_probability
        if static_result and static_result.model_available
        else None
    )
    if model_score is not None and math.isfinite(float(model_score)):
        channels["static_ml"] = {
            "status": "EVALUATED",
            "score": _clamp(float(model_score)),
            "configured_weight": RISK_WEIGHTS["static_ml"],
            "source": "Random Forest predict_proba",
        }
    else:
        channels["static_ml"] = {
            "status": "FAILED" if static_result and static_result.model_error else "UNAVAILABLE",
            "score": None,
            "configured_weight": RISK_WEIGHTS["static_ml"],
            "reason": (static_result.model_error if static_result else None) or "No model prediction is available.",
        }

    html_features = hybrid.get("html_features") or {}
    html_captured = bool(hybrid.get("html_content_available") and html_features)
    if html_captured:
        heuristic_html_score, html_factors = score_html_features(html_features)
        factors.extend(html_factors)
        html_model_score = hybrid.get("html_phishing_probability")
        if hybrid.get("html_model_available") and html_model_score is not None:
            html_score = _clamp(0.7 * float(html_model_score) + 0.3 * heuristic_html_score)
            source = "HTML model probability and extracted DOM indicators"
        else:
            html_score = heuristic_html_score
            source = "Extracted DOM indicators; HTML model unavailable"
        channels["html_analysis"] = {
            "status": "EVALUATED",
            "score": html_score,
            "configured_weight": RISK_WEIGHTS["html_analysis"],
            "source": source,
            "model_available": bool(hybrid.get("html_model_available")),
        }
    else:
        channels["html_analysis"] = {
            "status": "UNAVAILABLE",
            "score": None,
            "configured_weight": RISK_WEIGHTS["html_analysis"],
            "reason": "No rendered page HTML was captured.",
        }

    if _sandbox_observed(sandbox_result):
        dynamic_score, dynamic_factors = score_sandbox(sandbox_result)
        factors.extend(dynamic_factors)
        channels["dynamic_analysis"] = {
            "status": sandbox_result.status if sandbox_result.status != "UNAVAILABLE" else "PARTIAL",
            "score": dynamic_score,
            "configured_weight": RISK_WEIGHTS["dynamic_analysis"],
            "source": "Captured Playwright browser telemetry",
            "request_count": sandbox_result.network_request_count,
            "successful_requests": sandbox_result.successful_network_requests,
            "failed_requests": sandbox_result.failed_network_requests,
        }
    else:
        status = sandbox_result.status if sandbox_result else "UNAVAILABLE"
        channels["dynamic_analysis"] = {
            "status": "FAILED" if status == "FAILED" else "UNAVAILABLE",
            "score": None,
            "configured_weight": RISK_WEIGHTS["dynamic_analysis"],
            "reason": (sandbox_result.error if sandbox_result else None) or "Sandbox telemetry was not captured.",
        }

    available = [
        (name, data)
        for name, data in channels.items()
        if data.get("score") is not None and data.get("configured_weight", 0) > 0
    ]
    total_weight = sum(float(data["configured_weight"]) for _, data in available)
    risk_score = None
    if total_weight > 0:
        risk_score = sum(
            float(data["score"]) * float(data["configured_weight"])
            for _, data in available
        ) / total_weight
        for _, data in available:
            data["normalized_weight"] = float(data["configured_weight"]) / total_weight
            data["contribution"] = data["score"] * data["normalized_weight"]
    for data in channels.values():
        data.setdefault("normalized_weight", 0.0)
        data.setdefault("contribution", 0.0)

    credential_url_terms = int(static_features.get("credential_word_count", 0) or 0)
    brand_impersonation = any(
        factor["name"] == "Brand impersonation pattern"
        for factor in factors
    )
    homoglyph_typosquatting = any(
        factor["name"] == "Brand impersonation pattern"
        and factor["observed_value"].get("pattern") == "homoglyph_typosquatting"
        for factor in factors
    )
    credential_exfiltration = bool(
        sandbox_result
        and _sandbox_observed(sandbox_result)
        and sandbox_result.password_fields > 0
        and sandbox_result.external_forms > 0
    )
    html_credential_exfiltration = bool(
        html_captured
        and int(html_features.get("html_password_field_count", 0) or 0) > 0
        and int(html_features.get("html_has_external_form_action", 0) or 0) > 0
    )
    corroborated_phishing = bool(
        homoglyph_typosquatting
        or (
            model_score is not None
            and (
                (float(model_score) >= 0.85 and credential_url_terms >= 2)
                or (float(model_score) >= 0.75 and brand_impersonation)
                or (
                    float(model_score) >= 0.75
                    and (credential_exfiltration or html_credential_exfiltration)
                )
            )
        )
    )

    decisive: List[Tuple[str, str]] = []
    for name, data in available:
        value = float(data["score"])
        if value >= 0.65:
            decisive.append((name, "risk"))
        elif value <= 0.25:
            decisive.append((name, "low"))

    decisive_directions = [direction for _, direction in decisive]
    if len(decisive_directions) >= 2 and len(set(decisive_directions)) == 1:
        agreement = "AGREE"
        agreement_quality = 1.0
    elif len(set(decisive_directions)) > 1:
        agreement = "CONFLICT"
        agreement_quality = 0.15
    elif decisive_directions:
        agreement = "PARTIAL"
        agreement_quality = 0.55
    else:
        agreement = "INSUFFICIENT"
        agreement_quality = 0.30

    feature_coverage = min(1.0, len(static_features) / 33.0)
    html_coverage = 1.0 if html_captured else 0.0
    sandbox_quality = 0.0
    if _sandbox_observed(sandbox_result):
        sandbox_quality = 1.0 if sandbox_result.status == "SUCCESS" else 0.55
        if sandbox_result.page_content_captured:
            sandbox_quality = max(sandbox_quality, 0.75)
    components = {
        "url_feature_coverage": round(feature_coverage, 3),
        "static_model_available": bool(model_score is not None),
        "html_capture_available": bool(html_captured),
        "sandbox_quality": round(sandbox_quality, 3),
        "network_telemetry_available": bool(sandbox_result and sandbox_result.network_capture_available),
        "redirect_analysis_available": bool(sandbox_result and sandbox_result.page_content_captured),
        "channel_agreement": agreement_quality,
    }

    confidence = 0.0
    if available:
        confidence = (
            0.08
            + 0.14 * feature_coverage
            + 0.12 * float(model_score is not None)
            + 0.15 * html_coverage
            + 0.20 * sandbox_quality
            + 0.08 * float(bool(sandbox_result and sandbox_result.network_capture_available))
            + 0.07 * float(bool(sandbox_result and sandbox_result.page_content_captured))
            + 0.16 * agreement_quality
        )
        if sandbox_result and sandbox_result.status in {"FAILED", "UNAVAILABLE"}:
            confidence -= 0.08
        confidence = max(0.05, min(0.98, confidence))

    model_is_decisive = model_score is not None and not 0.35 <= float(model_score) <= 0.65
    evidence_sufficient = risk_score is not None and (
        feature_coverage >= 0.5
        or html_captured
        or sandbox_quality > 0
        or model_is_decisive
        or homoglyph_typosquatting
    )
    if evidence_sufficient and corroborated_phishing and risk_score is not None:
        escalation = max(0.0, 0.70 - risk_score)
        risk_score = max(risk_score, 0.70)
        _add_factor(
            factors,
            "Corroborated phishing indicators",
            {
                "model_probability": round(float(model_score), 4),
                "credential_url_terms": credential_url_terms,
                "brand_impersonation": brand_impersonation,
                "homoglyph_typosquatting": homoglyph_typosquatting,
                "credential_exfiltration": credential_exfiltration or html_credential_exfiltration,
            },
            (
                "A homoglyph/typosquatting pattern matches a protected brand on a non-official hostname."
                if homoglyph_typosquatting
                else "A strong phishing model score is corroborated by credential-focused URL, brand impersonation, or off-domain credential form evidence."
            ),
            escalation,
            "Evidence fusion",
        )
        reasons_for_escalation = (
            "Corroborated phishing indicators raised the fused risk to the malicious threshold."
        )
    else:
        reasons_for_escalation = None
    classification = (
        _classification(risk_score)
        if evidence_sufficient
        else "INSUFFICIENT_EVIDENCE"
    )
    reasons = [
        f"{name}: {data['score']:.1%} risk, normalized weight {data['normalized_weight']:.1%}."
        for name, data in channels.items()
        if data.get("score") is not None
    ]
    if sandbox_result and sandbox_result.error:
        reasons.append(f"Dynamic analysis {sandbox_result.status.lower()}: {sandbox_result.error}")
    if reasons_for_escalation:
        reasons.append(reasons_for_escalation)
    if not available:
        reasons.append("No usable evidence channels were available for a risk estimate.")
    elif not evidence_sufficient:
        reasons.append(
            "Available static evidence is incomplete and its model probability is ambiguous; "
            "no rendered HTML or usable sandbox telemetry is available."
        )

    return EvidenceFusionResult(
        static_contribution={"url_features": channels["url_features"], "static_ml": channels["static_ml"]},
        dynamic_contribution={"html_analysis": channels["html_analysis"], "dynamic_analysis": channels["dynamic_analysis"]},
        evidence_agreement=agreement,
        conflicting_evidence=[
            f"{name} produced a different directional assessment."
            for name, direction in decisive
            if direction != (decisive_directions[0] if decisive_directions else direction)
        ],
        fused_risk_score=risk_score,
        confidence=round(confidence, 4),
        channels=channels,
        confidence_components=components,
        threat_factors=factors,
        final_classification=classification,
        investigation_status="COMPLETED" if evidence_sufficient else "INSUFFICIENT_EVIDENCE",
        major_reasons=reasons,
        supporting_evidence=[factor["name"] for factor in factors],
    )


def fuse_evidence(
    scan_id: str,
    static_result: StaticAnalysisResult,
    sandbox_result: Optional[SandboxResult],
    forensic_result: Any = None,
    sandbox_executed: bool = False,
) -> FinalAssessment:
    """Compatibility wrapper for offline callers of the legacy fusion API."""
    sandbox = sandbox_result if sandbox_executed else None
    fused = fuse_available_evidence(
        url="",
        static_result=static_result,
        sandbox_result=sandbox,
    )
    channel_weights = fused.channels
    assessment = FinalAssessment(
        classification=fused.final_classification,
        risk_score=(
            sum(float(c.get("contribution", 0.0)) for c in channel_weights.values())
            if fused.investigation_status == "COMPLETED"
            else None
        ),
        confidence=fused.confidence,
        static_contribution=sum(
            float(channel_weights[name].get("contribution", 0.0))
            for name in ("url_features", "static_ml")
        ),
        dynamic_contribution=sum(
            float(channel_weights[name].get("contribution", 0.0))
            for name in ("html_analysis", "dynamic_analysis")
        ),
        risk_channels=channel_weights,
        threat_factors=fused.threat_factors,
        evidence_agreement=fused.evidence_agreement,
        major_reasons=fused.major_reasons,
        supporting_evidence=fused.supporting_evidence,
    )
    save_final_artifact(scan_id, "decision.json", assessment.model_dump())
    return assessment
