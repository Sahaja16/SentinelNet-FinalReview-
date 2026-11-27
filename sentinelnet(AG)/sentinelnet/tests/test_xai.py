import pytest
from app.services.static_ml import run_static_analysis
from app.models.schemas import SandboxResult
from app.services.xai import explain_investigation

def test_xai_explanation_generation():
    url = 'http://bank-security-verification.update-account.com/login'
    static_res, vec = run_static_analysis(url)
    
    xai_res = explain_investigation(
        vec,
        static_res.features,
        SandboxResult(status="UNAVAILABLE"),
        static_res,
        top_n=8
    )
    assert len(xai_res.important_features) > 0
    
    for item in xai_res.important_features:
        assert item.feature is not None
        assert item.direction in ['towards_phishing', 'towards_benign']
        assert isinstance(item.shap_value, float)
    
    assert len(xai_res.explanation_summary) > 0
