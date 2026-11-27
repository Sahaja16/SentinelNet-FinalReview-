import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "sentinelnet" / "backend"))

from app.services.static_ml import get_model_artifact
from ml.dataset import extract_static_features, features_to_vector, FEATURE_NAMES

artifact = get_model_artifact()
model = artifact["model"]

features = extract_static_features("https://www.paypa1.com")
vec_orig = features_to_vector(features)
p_orig = model.predict_proba(np.array([vec_orig]))[0]

features_with_brand = dict(features)
features_with_brand["brand_word_count"] = 1
vec_brand = features_to_vector(features_with_brand)
p_brand = model.predict_proba(np.array([vec_brand]))[0]

print(f"Original p: {p_orig}")
print(f"With brand_word_count=1 p: {p_brand}")
