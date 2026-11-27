# SentinelNet LaTeX Submission Package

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
