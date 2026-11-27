import csv
import sys
import time
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

# Ensure backend/ml is on sys.path
ML_DIR = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from dataset import extract_static_features, features_to_vector, FEATURE_NAMES

DATA_CSV = ML_DIR / "data" / "real_world_urls.csv"
MODEL_PATH = ML_DIR / "model.pkl"

def load_real_world_dataset():
    """Loads URLs and labels from the compiled real-world dataset CSV."""
    if not DATA_CSV.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_CSV}. Run 'python fetch_real_dataset.py' first."
        )

    print(f"Loading real-world dataset from: {DATA_CSV}")
    urls = []
    labels = []

    with open(DATA_CSV, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            u = row.get("url", "").strip()
            l = row.get("label", "").strip()
            if u and l in ["0", "1"]:
                urls.append(u)
                labels.append(int(l))

    print(f"Loaded {len(urls)} samples (Benign: {labels.count(0)}, Phishing: {labels.count(1)})")
    return urls, labels

def extract_features_batch(urls, labels):
    """Extracts 33 static lexical and structural features for all dataset URLs."""
    print("Extracting 33 static features across real-world URLs...")
    t0 = time.time()
    X = []
    y = []

    for i, (url, lbl) in enumerate(zip(urls, labels)):
        try:
            feats = extract_static_features(url)
            vec = features_to_vector(feats)
            X.append(vec)
            y.append(lbl)
        except Exception as e:
            # Skip any corrupt or unparseable URLs
            continue

        if (i + 1) % 5000 == 0 or (i + 1) == len(urls):
            elapsed = time.time() - t0
            print(f"Processed {i + 1}/{len(urls)} URLs ({elapsed:.2f}s, {(i+1)/elapsed:.0f} URLs/s)...")

    X = np.array(X, dtype=np.float32)
    y = np.array(y, dtype=np.int32)
    print(f"Feature matrix constructed: shape {X.shape}, {time.time() - t0:.2f}s total.")
    return X, y

def train_and_evaluate():
    """Trains the Random Forest model on 80% train split and evaluates on 20% test split."""
    urls, labels = load_real_world_dataset()
    X, y = extract_features_batch(urls, labels)

    # 80/20 Stratified Split
    print("\nSplitting into 80% train and 20% hold-out test set...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Train samples: {len(X_train)} | Test samples: {len(X_test)}")

    # Initialize production Random Forest
    print("\nTraining Random Forest Classifier on Real-World Data...")
    t_train_start = time.time()
    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=16,
        min_samples_split=4,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    train_time = time.time() - t_train_start
    print(f"Model training complete in {train_time:.2f}s.")

    # Evaluate on held-out test set
    print("\nEvaluating on unseen test set...")
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    cm = confusion_matrix(y_test, y_pred)

    print("=" * 60)
    print("REAL-WORLD TEST SET PERFORMANCE METRICS:")
    print(f"Accuracy:  {acc * 100:.2f}%")
    print(f"Precision: {prec * 100:.2f}%")
    print(f"Recall:    {rec * 100:.2f}%")
    print(f"F1-Score:  {f1 * 100:.2f}%")
    print(f"ROC-AUC:   {auc * 100:.2f}%")
    print("Confusion Matrix:")
    print(f"  TN: {cm[0,0]} | FP: {cm[0,1]}")
    print(f"  FN: {cm[1,0]} | TP: {cm[1,1]}")
    print("=" * 60)

    # Benchmark real-time inference latency
    bench_urls = [
        "https://www.google.com/search?q=machine+learning",
        "https://en.wikipedia.org/wiki/Phishing",
        "http://secure-login-verify-account.update-profile.xyz/login",
        "http://paypa1-secure-login.verify-account.com/signin"
    ]
    t_bench_start = time.time()
    n_iters = 500
    for _ in range(n_iters):
        for bu in bench_urls:
            f = extract_static_features(bu)
            v = features_to_vector(f)
            _ = model.predict_proba([v])[0]
    total_latency = (time.time() - t_bench_start) / (n_iters * len(bench_urls)) * 1000
    print(f"\nReal-Time Static Inference Latency: {total_latency:.3f} ms per URL")

    # Serialize Model Artifact
    artifact = {
        "model": model,
        "feature_names": FEATURE_NAMES,
        "classes": ["benign", "phishing"],
        "version": "2.0.0-realworld",
        "dataset_info": {
            "source": "PhishTank + OpenPhish + UNB Benign Corpus",
            "total_samples": int(len(X)),
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "test_accuracy": float(round(acc, 4)),
            "test_f1": float(round(f1, 4)),
            "test_precision": float(round(prec, 4)),
            "test_recall": float(round(rec, 4)),
            "test_roc_auc": float(round(auc, 4)),
            "inference_latency_ms": float(round(total_latency, 3))
        }
    }

    joblib.dump(artifact, MODEL_PATH)
    print(f"\nModel artifact successfully saved to: {MODEL_PATH}")
    print(f"Artifact size: {MODEL_PATH.stat().st_size / (1024 * 1024):.2f} MB")
    return artifact

if __name__ == "__main__":
    train_and_evaluate()
