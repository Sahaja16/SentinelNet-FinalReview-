"""
SentinelNet: Compile Paired Hybrid Dataset (URL + Static HTML)
Extracts both 33 URL features and 27 Static HTML features for each paired sample
from PhreshPhish, building clean, aligned datasets for:
1. URL-Only Baseline Model
2. Static HTML Model
3. Unified Hybrid Classification Model
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from huggingface_hub import hf_hub_download

# Setup path
CURRENT_DIR = Path(__file__).resolve().parent
DATA_DIR = CURRENT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from dataset import extract_static_features, FEATURE_NAMES
from html_extractor import extract_static_html_features, HTML_FEATURE_NAMES


def process_single_row(row_tuple) -> Dict[str, Any]:
    """Worker function for multiprocessing."""
    idx, url, html, label_str, sha256 = row_tuple
    try:
        label = 1 if label_str.lower() == "phish" else 0
        
        # 1. Extract 33 URL features
        url_feats = extract_static_features(url)
        
        # 2. Extract 27 HTML features
        html_feats = extract_static_html_features(html, url=url)
        
        # Combine into unified flat record
        record: Dict[str, Any] = {
            "sha256": sha256,
            "url": url,
            "label": label
        }
        
        # Prefix URL features with url_ for clarity
        for fname in FEATURE_NAMES:
            record[f"url_{fname}"] = float(url_feats.get(fname, 0.0))
            
        # HTML features already prefixed with html_
        for hname in HTML_FEATURE_NAMES:
            record[hname] = float(html_feats.get(hname, 0.0))
            
        return record
    except Exception as e:
        return None


def extract_paired_features_from_parquet(
    parquet_filenames: List[str],
    max_samples: int = 5000,
    max_workers: int = 6
) -> pd.DataFrame:
    """Downloads parquet chunks and processes paired samples."""
    all_rows = []
    
    for fname in parquet_filenames:
        print(f"Loading chunk: {fname}...")
        p = hf_hub_download(
            repo_id="phreshphish/phreshphish",
            filename=fname,
            repo_type="dataset"
        )
        df_chunk = pd.read_parquet(p)
        for _, row in df_chunk.iterrows():
            all_rows.append((
                len(all_rows),
                row["url"],
                row["html"],
                row["label"],
                row.get("sha256", f"sample_{len(all_rows)}")
            ))
            if len(all_rows) >= max_samples:
                break
        if len(all_rows) >= max_samples:
            break
            
    print(f"Extracting features across {len(all_rows)} samples using {max_workers} processes...")
    t0 = time.time()
    
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        records = list(executor.map(process_single_row, all_rows, chunksize=50))
        
    records = [r for r in records if r is not None]
    df_out = pd.DataFrame(records)
    
    el = time.time() - t0
    print(f"Extraction complete: {len(df_out)} valid samples in {el:.2f}s ({len(df_out)/el:.1f} samples/s)")
    print(f"Class distribution: {df_out['label'].value_counts().to_dict()}")
    return df_out


def main():
    print("=== Building SentinelNet Paired Hybrid Dataset ===")
    
    # 1. Training Set (4,000 paired samples)
    train_chunks = [f"data/train-{i:03d}.parquet" for i in range(4)]
    print("\n--- Processing Training Partition (4,000 samples) ---")
    df_train = extract_paired_features_from_parquet(train_chunks, max_samples=4000)
    train_path = DATA_DIR / "hybrid_paired_train.parquet"
    df_train.to_parquet(train_path, index=False)
    print(f"Saved training dataset: {train_path} ({df_train.shape})")
    
    # 2. Testing Set (1,500 paired samples from independent test split)
    test_chunks = [f"data/test-{i:03d}.parquet" for i in range(2)]
    print("\n--- Processing Independent Test Partition (1,500 samples) ---")
    df_test = extract_paired_features_from_parquet(test_chunks, max_samples=1500)
    test_path = DATA_DIR / "hybrid_paired_test.parquet"
    df_test.to_parquet(test_path, index=False)
    print(f"Saved test dataset: {test_path} ({df_test.shape})")
    
    print("\nDataset compilation successfully completed!")


if __name__ == "__main__":
    main()
