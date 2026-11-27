from pathlib import Path
from typing import Dict, Any, Tuple, List
import joblib
import numpy as np

from app.config import MODEL_PATH
from app.models.schemas import StaticAnalysisResult
from ml.dataset import extract_static_features, features_to_vector, FEATURE_NAMES
from app.utils.logger import logger

import warnings

_model_artifact = None

def get_model_artifact():
    global _model_artifact
    if _model_artifact is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Static ML model not found at {MODEL_PATH}. Run ml/train_model.py first.")
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")
            _model_artifact = joblib.load(MODEL_PATH)
    return _model_artifact

def run_static_analysis(url: str) -> Tuple[StaticAnalysisResult, List[float]]:
    """
    Executes fast static feature extraction and model inference.
    Returns the StaticAnalysisResult and the numeric feature vector for XAI.
    """
    features = extract_static_features(url)
    vector = features_to_vector(features)

    benign_prob = None
    phishing_prob = None
    prediction = "MODEL_UNAVAILABLE"
    model_error = None
    try:
        artifact = get_model_artifact()
        if artifact.get("feature_names") != FEATURE_NAMES:
            raise ValueError("Model feature names or ordering do not match the current URL feature extractor.")
        model = artifact.get("model")
        if model is None or not hasattr(model, "predict_proba"):
            raise ValueError("Loaded model artifact does not provide predict_proba().")
        if getattr(model, "n_features_in_", None) != len(FEATURE_NAMES):
            raise ValueError(
                f"Model expects {getattr(model, 'n_features_in_', 'unknown')} features; "
                f"the extractor provides {len(FEATURE_NAMES)}."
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
            raise ValueError(f"Model classes are not the expected benign/phishing pair: {classes!r}.")

        probabilities = model.predict_proba(np.asarray([vector], dtype=float))[0]
        benign_prob = round(float(probabilities[benign_indices[0]]), 4)
        phishing_prob = round(float(probabilities[phishing_indices[0]]), 4)
        if not (np.isfinite(benign_prob) and np.isfinite(phishing_prob)):
            raise ValueError("Model returned a non-finite probability.")
        prediction = "phishing" if phishing_prob >= 0.5 else "benign"
    except Exception as exc:
        model_error = str(exc)
        logger.error(f"Static ML inference unavailable for {url}: {model_error}", exc_info=True)

    result = StaticAnalysisResult(
        prediction=prediction,
        benign_probability=benign_prob,
        phishing_probability=phishing_prob,
        initial_risk_score=phishing_prob,
        features=features,
        model_available=phishing_prob is not None,
        model_error=model_error,
        feature_count=len(features),
    )
    
    return result, vector
