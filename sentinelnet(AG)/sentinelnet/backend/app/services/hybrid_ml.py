"""
SentinelNet: Hybrid ML Inference Service (URL + Static HTML/DOM)
Combines the fast static URL lexical model with the Static HTML/DOM classifier
for unified multi-modal threat scoring and adversarial cloaking detection.
"""

from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
import joblib
import numpy as np
import warnings

from ml.dataset import extract_static_features, features_to_vector, FEATURE_NAMES
from ml.html_extractor import extract_static_html_features, html_features_to_vector, HTML_FEATURE_NAMES

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "ml" / "models"
HTML_MODEL_PATH = MODELS_DIR / "html_model.pkl"
HYBRID_MODEL_PATH = MODELS_DIR / "hybrid_model.pkl"

_html_model_artifact = None
_hybrid_model_artifact = None


def get_html_model_artifact():
    global _html_model_artifact
    if _html_model_artifact is None:
        if not HTML_MODEL_PATH.exists():
            return None
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=UserWarning)
            _html_model_artifact = joblib.load(HTML_MODEL_PATH)
    return _html_model_artifact


def get_hybrid_model_artifact():
    global _hybrid_model_artifact
    if _hybrid_model_artifact is None:
        if not HYBRID_MODEL_PATH.exists():
            return None
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=UserWarning)
            _hybrid_model_artifact = joblib.load(HYBRID_MODEL_PATH)
    return _hybrid_model_artifact


def score_html_content(html_content: str, url: str = "") -> Dict[str, Any]:
    """
    Extracts 27 static HTML features and runs inference using the trained HTML model.
    """
    html_feats = extract_static_html_features(html_content, url=url)
    artifact = None
    model_error = None
    try:
        artifact = get_html_model_artifact()
    except Exception as exc:
        model_error = str(exc)
    
    if artifact is None or not html_content:
        return {
            "available": False,
            "phishing_probability": None,
            "benign_probability": None,
            "prediction": "MODEL_UNAVAILABLE",
            "features": html_feats,
            "error": model_error or ("HTML model artifact is unavailable." if html_content else "No HTML was captured."),
        }

    try:
        if artifact.get("feature_names") != HTML_FEATURE_NAMES:
            raise ValueError("HTML model feature names or ordering do not match the current HTML extractor.")
        model = artifact.get("model")
        if model is None or not hasattr(model, "predict_proba"):
            raise ValueError("HTML model artifact does not provide predict_proba().")
        if getattr(model, "n_features_in_", None) != len(HTML_FEATURE_NAMES):
            raise ValueError(
                f"HTML model expects {getattr(model, 'n_features_in_', 'unknown')} features; "
                f"the extractor provides {len(HTML_FEATURE_NAMES)}."
            )
        classes = list(model.classes_)
        phishing_indices = [
            index for index, label in enumerate(classes)
            if label == 1 or str(label).strip().lower() in {"1", "phishing", "malicious"}
        ]
        benign_indices = [
            index for index, label in enumerate(classes)
            if label == 0 or str(label).strip().lower() in {"0", "benign", "legitimate"}
        ]
        if len(phishing_indices) != 1 or len(benign_indices) != 1:
            raise ValueError(f"HTML model classes are not the expected benign/phishing pair: {classes!r}.")

        vector = html_features_to_vector(html_feats)
        probabilities = model.predict_proba(np.asarray([vector], dtype=float))[0]
        benign_p = round(float(probabilities[benign_indices[0]]), 4)
        phish_p = round(float(probabilities[phishing_indices[0]]), 4)
        if not (np.isfinite(benign_p) and np.isfinite(phish_p)):
            raise ValueError("HTML model returned a non-finite probability.")
        return {
            "available": True,
            "phishing_probability": phish_p,
            "benign_probability": benign_p,
            "prediction": "phishing" if phish_p >= 0.5 else "benign",
            "features": html_feats,
            "error": None,
        }
    except Exception as exc:
        return {
            "available": False,
            "phishing_probability": None,
            "benign_probability": None,
            "prediction": "MODEL_UNAVAILABLE",
            "features": html_feats,
            "error": str(exc),
        }


def score_hybrid(url: str, html_content: Optional[str] = None, url_phishing_p: Optional[float] = None) -> Dict[str, Any]:
    """
    Computes unified hybrid scoring combining:
    1. Static URL Lexical Prior
    2. Static HTML/DOM Structural Prior
    3. Multi-modal Hybrid Ensemble & Cloaking Detection
    """
    # 1. URL Analysis
    url_feats = extract_static_features(url)
    if url_phishing_p is None:
        from app.services.static_ml import run_static_analysis
        static_res, _ = run_static_analysis(url)
        u_p = static_res.phishing_probability
    else:
        u_p = float(url_phishing_p) if url_phishing_p is not None else None

    u_pred = "phishing" if u_p is not None and u_p >= 0.50 else ("benign" if u_p is not None else "MODEL_UNAVAILABLE")

    # 2. HTML Analysis
    if html_content:
        html_eval = score_html_content(html_content, url=url)
        h_p = html_eval["phishing_probability"]
        h_pred = html_eval["prediction"]
        h_feats = html_eval["features"]
    else:
        h_p = None
        h_pred = "unavailable"
        h_feats = {}

    # 3. Hybrid Synthesis; unavailable models are excluded rather than treated as zero risk.
    model_scores = []
    if u_p is not None:
        model_scores.append((0.45, u_p))
    if h_p is not None:
        model_scores.append((0.55, h_p))

    if model_scores:
        total_weight = sum(weight for weight, _ in model_scores)
        hybrid_p = round(sum(weight * score for weight, score in model_scores) / total_weight, 4)
        hybrid_pred = "phishing" if hybrid_p >= 0.5 else "benign"
    else:
        hybrid_p = None
        hybrid_pred = "MODEL_UNAVAILABLE"

    if html_content:
        # Check if the page contains actual actionable input/form or exploit payloads
        has_threat_payload = bool(
            h_feats.get("html_password_field_count", 0) > 0
            or h_feats.get("html_has_external_form_action", 0) > 0
            or h_feats.get("html_has_eval_or_exec", 0) > 0
            or h_feats.get("html_has_credit_card_field", 0) > 0
            or (h_feats.get("html_has_form", 0) > 0 and h_feats.get("html_credential_keyword_count", 0) > 0)
        )

        # Check for adversarial cloaking (low URL risk + high HTML threat with verified payload)
        is_cloaked = bool(
            u_p is not None and h_p is not None
            and u_p < 0.40 and h_p >= 0.65 and has_threat_payload
        )
        if is_cloaked:
            agreement = "CLOAKED_RECOVERED"
            hybrid_p = round(max(hybrid_p, h_p), 4)
            hybrid_pred = "phishing"
        elif u_p is not None and h_p is not None and ((u_p >= 0.5) == (h_p >= 0.5)):
            agreement = "AGREE"
        elif u_p is not None and h_p is not None:
            agreement = "CONFLICT"
        else:
            agreement = "PARTIAL"
    else:
        agreement = "URL_ONLY"
        is_cloaked = False

    return {
        "url_phishing_probability": u_p,
        "url_prediction": u_pred,
        "html_phishing_probability": h_p,
        "html_prediction": h_pred,
        "html_model_available": bool(html_content and html_eval.get("available")),
        "html_model_error": html_eval.get("error") if html_content else None,
        "html_content_available": bool(html_content),
        "hybrid_phishing_probability": hybrid_p,
        "hybrid_prediction": hybrid_pred,
        "agreement": agreement,
        "is_cloaked_detected": is_cloaked,
        "url_features": url_feats,
        "html_features": h_feats
    }
