"""
SentinelNet: Train Separate and Hybrid Phishing Detection Models
Trains and evaluates three distinct architectures on aligned paired datasets:
1. URL-Only Baseline Model (33 Lexical Features)
2. Static HTML-Only Model (27 Structural & Content Features)
3. Unified Hybrid Model (60 Combined Features)
4. Dual-Priors Stacking Fusion (Calibrated URL + HTML Agreement)
"""

import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

# Setup directories
ML_DIR = Path(__file__).resolve().parent
DATA_DIR = ML_DIR / "data"
MODELS_DIR = ML_DIR / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from dataset import FEATURE_NAMES
from html_extractor import HTML_FEATURE_NAMES

URL_FEATURES = [f"url_{name}" for name in FEATURE_NAMES]
HTML_FEATURES = HTML_FEATURE_NAMES
HYBRID_FEATURES = URL_FEATURES + HTML_FEATURES


def evaluate_model_performance(name: str, y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    try:
        auc = roc_auc_score(y_true, y_prob)
    except Exception:
        auc = 0.5
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    
    metrics = {
        "model": name,
        "accuracy": round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "auc_roc": round(float(auc), 4),
        "confusion_matrix": {
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)
        }
    }
    return metrics


def train_and_benchmark():
    train_file = DATA_DIR / "hybrid_paired_train.parquet"
    test_file = DATA_DIR / "hybrid_paired_test.parquet"
    
    if not train_file.exists() or not test_file.exists():
        raise FileNotFoundError(f"Missing paired datasets in {DATA_DIR}. Run compile_hybrid_dataset.py first.")
        
    print(f"Loading training data: {train_file}")
    df_train = pd.read_parquet(train_file)
    print(f"Loading test data: {test_file}")
    df_test = pd.read_parquet(test_file)
    
    print(f"Train samples: {len(df_train)} (Benign: {(df_train['label']==0).sum()}, Phish: {(df_train['label']==1).sum()})")
    print(f"Test samples:  {len(df_test)} (Benign: {(df_test['label']==0).sum()}, Phish: {(df_test['label']==1).sum()})")
    
    y_train = df_train["label"].values
    y_test = df_test["label"].values
    
    results = {}
    
    # ----------------------------------------------------
    # 1. MODEL 1: URL-Only Baseline (33 features)
    # ----------------------------------------------------
    print("\n--- Training Model 1: URL-Only Baseline (33 Features) ---")
    X_train_url = df_train[URL_FEATURES].fillna(0).values
    X_test_url = df_test[URL_FEATURES].fillna(0).values
    
    model_url = RandomForestClassifier(
        n_estimators=100, max_depth=14, min_samples_split=4,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    t0 = time.time()
    model_url.fit(X_train_url, y_train)
    print(f"Trained in {time.time()-t0:.2f}s")
    
    prob_url = model_url.predict_proba(X_test_url)[:, 1]
    pred_url = (prob_url >= 0.5).astype(int)
    results["url_only"] = evaluate_model_performance("URL-Only Baseline (33 features)", y_test, pred_url, prob_url)
    
    # Save URL model artifact
    joblib.dump({
        "model": model_url,
        "feature_names": URL_FEATURES,
        "type": "url_only"
    }, MODELS_DIR / "url_baseline_model.pkl")
    
    # ----------------------------------------------------
    # 2. MODEL 2: Static HTML-Only (27 features)
    # ----------------------------------------------------
    print("\n--- Training Model 2: Static HTML-Only (27 Features) ---")
    X_train_html = df_train[HTML_FEATURES].fillna(0).values
    X_test_html = df_test[HTML_FEATURES].fillna(0).values
    
    model_html = RandomForestClassifier(
        n_estimators=100, max_depth=14, min_samples_split=4,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    t0 = time.time()
    model_html.fit(X_train_html, y_train)
    print(f"Trained in {time.time()-t0:.2f}s")
    
    prob_html = model_html.predict_proba(X_test_html)[:, 1]
    pred_html = (prob_html >= 0.5).astype(int)
    results["html_only"] = evaluate_model_performance("Static HTML-Only (27 features)", y_test, pred_html, prob_html)
    
    # Save HTML model artifact
    joblib.dump({
        "model": model_html,
        "feature_names": HTML_FEATURES,
        "type": "html_only"
    }, MODELS_DIR / "html_model.pkl")
    
    # ----------------------------------------------------
    # 3. MODEL 3: Unified Hybrid Model (60 features)
    # ----------------------------------------------------
    print("\n--- Training Model 3: Unified Hybrid (60 Features) ---")
    X_train_hybrid = df_train[HYBRID_FEATURES].fillna(0).values
    X_test_hybrid = df_test[HYBRID_FEATURES].fillna(0).values
    
    model_hybrid = RandomForestClassifier(
        n_estimators=150, max_depth=16, min_samples_split=4,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    t0 = time.time()
    model_hybrid.fit(X_train_hybrid, y_train)
    print(f"Trained in {time.time()-t0:.2f}s")
    
    prob_hybrid = model_hybrid.predict_proba(X_test_hybrid)[:, 1]
    pred_hybrid = (prob_hybrid >= 0.5).astype(int)
    results["hybrid_concatenated"] = evaluate_model_performance("Unified Hybrid Model (60 features)", y_test, pred_hybrid, prob_hybrid)
    
    # Save Hybrid model artifact
    joblib.dump({
        "model": model_hybrid,
        "feature_names": HYBRID_FEATURES,
        "type": "hybrid_concatenated"
    }, MODELS_DIR / "hybrid_model.pkl")
    
    # ----------------------------------------------------
    # 4. MODEL 4: Soft-Voting Stacking Ensemble
    # ----------------------------------------------------
    # Weighted combination: 0.45 URL prior + 0.55 HTML prior
    prob_ensemble = 0.45 * prob_url + 0.55 * prob_html
    pred_ensemble = (prob_ensemble >= 0.5).astype(int)
    results["hybrid_ensemble"] = evaluate_model_performance("Hybrid Ensemble (URL 0.45 + HTML 0.55)", y_test, pred_ensemble, prob_ensemble)
    
    # ----------------------------------------------------
    # 5. Cloaked / Evasion Analysis
    # ----------------------------------------------------
    # Identify samples that are TRUE PHISHING, but the URL-only model misclassified as BENIGN
    lexically_cloaked_idx = np.where((y_test == 1) & (pred_url == 0))[0]
    num_cloaked = len(lexically_cloaked_idx)
    
    if num_cloaked > 0:
        html_recovered = int((pred_html[lexically_cloaked_idx] == 1).sum())
        hybrid_recovered = int((pred_hybrid[lexically_cloaked_idx] == 1).sum())
        ensemble_recovered = int((pred_ensemble[lexically_cloaked_idx] == 1).sum())
        
        results["cloaking_recovery"] = {
            "total_url_misses_phish": num_cloaked,
            "recovered_by_html_only": html_recovered,
            "html_recovery_rate": round(html_recovered / num_cloaked, 4),
            "recovered_by_hybrid": hybrid_recovered,
            "hybrid_recovery_rate": round(hybrid_recovered / num_cloaked, 4),
            "recovered_by_ensemble": ensemble_recovered,
            "ensemble_recovery_rate": round(ensemble_recovered / num_cloaked, 4)
        }
    
    # Save full metrics JSON
    metrics_path = MODELS_DIR / "hybrid_benchmark_results.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        
    print(f"\nSaved benchmark metrics to: {metrics_path}")
    print("\n" + "="*80)
    print(f"{'Model Architecture':<36} | {'Accuracy':<8} | {'Precision':<9} | {'Recall':<8} | {'F1':<8} | {'AUC':<6}")
    print("="*80)
    for key in ["url_only", "html_only", "hybrid_concatenated", "hybrid_ensemble"]:
        m = results[key]
        print(f"{m['model']:<36} | {m['accuracy']*100:>6.2f}% | {m['precision']*100:>7.2f}% | {m['recall']*100:>6.2f}% | {m['f1_score']*100:>6.2f}% | {m['auc_roc']:>6.4f}")
    print("="*80)
    
    if "cloaking_recovery" in results:
        cr = results["cloaking_recovery"]
        print(f"\n[Adversarial Cloaking Catch Rate on {cr['total_url_misses_phish']} Lexical Misses]:")
        print(f"  * Static HTML Alone Recovered: {cr['recovered_by_html_only']}/{cr['total_url_misses_phish']} ({cr['html_recovery_rate']*100:.1f}%)")
        print(f"  * Hybrid Model Recovered:      {cr['recovered_by_hybrid']}/{cr['total_url_misses_phish']} ({cr['hybrid_recovery_rate']*100:.1f}%)")
        print(f"  * Ensemble Model Recovered:    {cr['recovered_by_ensemble']}/{cr['total_url_misses_phish']} ({cr['ensemble_recovery_rate']*100:.1f}%)")


if __name__ == "__main__":
    train_and_benchmark()
