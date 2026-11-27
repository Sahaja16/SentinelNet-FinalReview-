import subprocess
import json
import joblib
import pandas as pd
from pathlib import Path

from app.feature_extractor import extract_features, features_to_row
from database import (
    save_investigation,
    build_evidence_integrity
)

# ============================================================
# PATHS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

APP_DIR = PROJECT_DIR / "app"

SANDBOX_DIR = PROJECT_DIR / "phishing-sandbox"

EVIDENCE_DIR = SANDBOX_DIR / "evidence"


# ============================================================
# LOAD FRIEND'S STATIC MODEL
# ============================================================

model = joblib.load(
    APP_DIR / "phishing_model_v2.pkl"
)

label_encoder = joblib.load(
    APP_DIR / "label_encoder_v2.pkl"
)

feature_names = joblib.load(
    APP_DIR / "feature_names_v2.pkl"
)

# ============================================================
# STATIC ANALYSIS
# ============================================================

def run_static_analysis(url):

    print("\n========== STATIC ANALYSIS ==========")

    features = extract_features(url)

    row = features_to_row(features)

    row_df = pd.DataFrame(
        [row],
        columns=feature_names
        )

    prediction = model.predict(row_df)

    probability = model.predict_proba(row_df)

    label = label_encoder.inverse_transform(prediction)[0]

    benign_prob = round(
        float(probability[0][0]),
        4
    )

    phishing_prob = round(
        float(probability[0][1]),
        4
    )

    result = {
        "url": url,
        "prediction": str(label),
        "benign_probability": benign_prob,
        "phishing_probability": phishing_prob
    }

    print("URL:", url)
    print("Prediction:", label)
    print("Benign probability:", benign_prob)
    print("Phishing probability:", phishing_prob)

    return result


# ============================================================
# SANDBOX ANALYSIS
# ============================================================

def run_sandbox(url):

    print("\n========== SANDBOX ANALYSIS ==========")

    # Make sure the evidence directory exists.
    EVIDENCE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Remember existing scan folders.
    # This lets us identify the new scan after Docker finishes.
    # --------------------------------------------------------

    existing_scans = {
        folder.name
        for folder in EVIDENCE_DIR.iterdir()
        if folder.is_dir()
    }

    # --------------------------------------------------------
    # Docker command
    # --------------------------------------------------------

    docker_command = [
        "docker",
        "run",
        "--rm",
        "--name",
        "phishing-sandbox-integration",

        # Mount host evidence folder into Docker.
        "-v",
        f"{EVIDENCE_DIR}:/app/evidence",

        # Sandbox image.
        "phishing-sandbox-image",

        # URL passed to sandbox/main.py.
        url
    ]

    print("Starting Docker sandbox...")
    print("URL:", url)

    process = subprocess.run(
        docker_command,
        capture_output=True,
        text=True
    )

    print("\n----- SANDBOX OUTPUT -----")
    print(process.stdout)

    if process.stderr:

        print(
            "\n----- SANDBOX ERRORS / LOGS -----"
        )

        print(process.stderr)

    if process.returncode != 0:

        raise RuntimeError(
            f"Sandbox failed with exit code "
            f"{process.returncode}"
        )

    # --------------------------------------------------------
    # Find the new scan directory.
    # --------------------------------------------------------

    new_scans = [
        folder
        for folder in EVIDENCE_DIR.iterdir()
        if folder.is_dir()
        and folder.name not in existing_scans
    ]

    if not new_scans:

        raise FileNotFoundError(
            "Sandbox finished, but no new "
            "scan evidence directory was created."
        )

    # There should normally be exactly one.
    scan_dir = max(
        new_scans,
        key=lambda folder: folder.stat().st_mtime
    )

    result_file = scan_dir / "scan_result.json"

    if not result_file.exists():

        raise FileNotFoundError(
            f"Sandbox created {scan_dir.name}, "
            "but scan_result.json was not found."
        )

    # --------------------------------------------------------
    # Read sandbox result.
    # --------------------------------------------------------

    with open(
        result_file,
        "r",
        encoding="utf-8"
    ) as f:

        sandbox_result = json.load(f)

    # --------------------------------------------------------
    # Add evidence location.
    # --------------------------------------------------------

    sandbox_result["evidence_directory"] = (
        str(scan_dir)
    )

    print(
        "\nSandbox evidence successfully received."
    )

    print(
        "Evidence directory:",
        scan_dir
    )

    return sandbox_result


# ============================================================
# COMBINED INVESTIGATION
# ============================================================

def investigate(url):

    print("\n")
    print("=" * 60)
    print("          THREAT INVESTIGATION")
    print("=" * 60)

    print("\nSubmitted URL:", url)

    # --------------------------------------------------------
    # 1. Static ML
    # --------------------------------------------------------

    static_result = run_static_analysis(url)

    # --------------------------------------------------------
    # 2. Dynamic sandbox
    # --------------------------------------------------------

    sandbox_result = run_sandbox(url)

    # --------------------------------------------------------
    # 3. Combine results
    # --------------------------------------------------------

    evidence_directory = sandbox_result.get(
    "evidence_directory"
    )

    evidence_integrity = {}

    if evidence_directory:
        evidence_integrity = build_evidence_integrity(
            evidence_directory
    )

    combined_result = {
    "url": url,
    "static_analysis": static_result,
    "sandbox_analysis": sandbox_result,
    "evidence_integrity": evidence_integrity
    }
    save_investigation(combined_result)

    print("\n")
    print("=" * 60)
    print("          COMBINED RESULTS")
    print("=" * 60)

    print(json.dumps(combined_result, indent=4, default=str))

    return combined_result


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    url = input(
        "\nEnter URL to investigate: "
    ).strip()

    if not url:

        print("No URL provided.")

        exit(1)

    investigate(url)