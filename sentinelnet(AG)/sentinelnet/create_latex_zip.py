# -*- coding: utf-8 -*-
"""
Build and copy SentinelNet LaTeX Submission ZIP package.
"""
import os
import shutil
import zipfile

BASE_DIR = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet"
ZIP_PATH = os.path.join(BASE_DIR, "SentinelNet_LaTeX_Package.zip")

TEX_PATH = os.path.join(BASE_DIR, "SentinelNet_IEEE_Transactions.tex")
PDF_PATH = os.path.join(BASE_DIR, "SentinelNet_IEEE_Transactions.pdf")
CLS_PATH = r"C:\Users\Nitya\OneDrive\Documents\Downloads\tex\latex\ieeetran\IEEEtran.cls"
FIG_DIR = os.path.join(BASE_DIR, "figures")

README_CONTENT = """# SentinelNet LaTeX Submission Package

This archive contains the complete, standalone LaTeX source, class files, and all publication-grade figures for:
"SentinelNet: An Explainable Dual-Channel Framework for URL Threat Intelligence with Sub-Three-Second Latency and Adversarial Cloaking Resilience"

## Archive Structure

- `SentinelNet_IEEE_Transactions.tex`: Main LaTeX source file (IEEE Transactions journal format).
- `SentinelNet_IEEE_Transactions.pdf`: Compiled 15-page publication-ready PDF document.
- `IEEEtran.cls`: Official IEEE document class file (ensures self-contained compilation on Overleaf or local TeX environments).
- `README.txt`: This guide.
- `figures/`: High-resolution figures referenced in the manuscript:
  - `fig0_architecture.png` / `fig0_architecture.pdf`: Dual-channel pipeline & 7-layer architecture overview.
  - `fig1_roc_pr_curves.pdf` / `fig1_roc_pr_curves.png`: ROC and Precision-Recall evaluation across 4,000 URLs.
  - `fig2_adversarial_cloaking.pdf` / `fig2_adversarial_cloaking.png`: Adversarial cloaking recall comparison (250 cloaked URLs).
  - `fig3_latency_compute_breakdown.pdf` / `fig3_latency_compute_breakdown.png`: Latency, CPU, and RAM consumption profile.
  - `fig4_xai_shap_and_dynamic.pdf` / `fig4_xai_shap_and_dynamic.png`: Explainable AI SHAP feature importance & dynamic behavioral indicators.
  - `fig5_confusion_matrix.pdf` / `fig5_confusion_matrix.png`: Normalized confusion matrix (1,986 TN, 14 FP, 16 FN, 1,984 TP).
  - `fig6_decision_agent_convergence.pdf` / `fig6_decision_agent_convergence.png`: Decision Triage iteration convergence & boundary resolution.

## How to Compile

### 1. Overleaf
1. Upload this `.zip` file directly to Overleaf (New Project -> Upload Project).
2. Set compiler to `pdfLaTeX` or `XeLaTeX`.
3. Click `Recompile`.

### 2. Local Machine (Command Line)
```bash
pdflatex SentinelNet_IEEE_Transactions.tex
pdflatex SentinelNet_IEEE_Transactions.tex
```
(Run twice to resolve cross-references and table numbering).
"""

README_PATH = os.path.join(BASE_DIR, "README_LATEX_PACKAGE.txt")
with open(README_PATH, "w", encoding="utf-8") as f:
    f.write(README_CONTENT)

with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(TEX_PATH, arcname="SentinelNet_IEEE_Transactions.tex")
    z.write(PDF_PATH, arcname="SentinelNet_IEEE_Transactions.pdf")
    z.write(CLS_PATH, arcname="IEEEtran.cls")
    z.write(README_PATH, arcname="README.txt")

    for f in sorted(os.listdir(FIG_DIR)):
        f_path = os.path.join(FIG_DIR, f)
        if os.path.isfile(f_path):
            z.write(f_path, arcname=f"figures/{f}")

print(f"Successfully created: {ZIP_PATH} ({os.path.getsize(ZIP_PATH):,} bytes)")

# Copy zip, pdf, and tex to Downloads and Desktop
destinations = [
    r"C:\Users\Nitya\Downloads",
    r"C:\Users\Nitya\OneDrive\Desktop"
]

for dst in destinations:
    dst_zip = os.path.join(dst, "SentinelNet_LaTeX_Package.zip")
    dst_pdf = os.path.join(dst, "SentinelNet_IEEE_Transactions.pdf")
    dst_tex = os.path.join(dst, "SentinelNet_IEEE_Transactions.tex")
    shutil.copy2(ZIP_PATH, dst_zip)
    shutil.copy2(PDF_PATH, dst_pdf)
    shutil.copy2(TEX_PATH, dst_tex)
    print(f"Copied to {dst}:")
    print(f"  - {dst_zip} ({os.path.getsize(dst_zip):,} bytes)")
    print(f"  - {dst_pdf} ({os.path.getsize(dst_pdf):,} bytes)")
    print(f"  - {dst_tex} ({os.path.getsize(dst_tex):,} bytes)")

# List files inside the zip
print("\n--- ZIP ARCHIVE CONTENTS ---")
with zipfile.ZipFile(ZIP_PATH, "r") as z:
    for info in z.infolist():
        print(f"  {info.filename:40} | {info.file_size:10,} bytes -> {info.compress_size:10,} bytes")
