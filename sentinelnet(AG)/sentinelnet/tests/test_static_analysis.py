import pytest
from app.services.static_ml import run_static_analysis
from ml.dataset import FEATURE_NAMES

def test_static_feature_extraction_completeness():
    url = "https://www.google.com/search?q=test"
    res, vec = run_static_analysis(url)
    assert len(vec) == len(FEATURE_NAMES)
    assert len(res.features) == len(FEATURE_NAMES)
    for name in FEATURE_NAMES:
        assert name in res.features

def test_static_benign_prediction():
    url = "https://en.wikipedia.org/wiki/Computer_security"
    res, vec = run_static_analysis(url)
    assert res.prediction == "benign"
    assert res.benign_probability >= 0.80
    assert res.phishing_probability <= 0.20
    assert res.initial_risk_score == res.phishing_probability

def test_static_phishing_prediction():
    url = "http://paypa1-secure-login.verify-account.com/signin"
    res, vec = run_static_analysis(url)
    assert res.prediction == "phishing"
    assert res.phishing_probability >= 0.70
    assert res.benign_probability <= 0.30
