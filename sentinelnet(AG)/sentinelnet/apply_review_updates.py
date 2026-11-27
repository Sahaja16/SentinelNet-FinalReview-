import os
import re

# 1. Update build_q1_paper_final_v8.py
docx_script = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\build_q1_paper_final_v8.py"
with open(docx_script, "r", encoding="utf-8") as f:
    text = f.read()

# Update Section IV-C Docker sandbox fallback
old_c = 'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed.'
new_c = (
    'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed. '
    'In development environments, sandbox.py includes an automated local_playwright_fallback engine when the Docker daemon is offline; '
    'however, in enterprise production mode, strict container containment is enforced (ENFORCE_STRICT_CONTAINER_ISOLATION = True), '
    'routing container failures directly to the quarantine review queue (INSUFFICIENT_EVIDENCE) to prevent unsafe host OS execution.'
)
text = text.replace(old_c, new_c)

# Update Section IV-G Confidence score interpretation
old_g = 'Decision confidence is evaluated via distance from operational decision boundaries:'
new_g = (
    'Decision confidence is evaluated via distance from operational decision boundaries. '
    'Importantly, C in [0.50, 1.00] represents an operational margin-based decision certainty index '
    'measuring distance from ambiguous classification boundaries, rather than a formally calibrated posterior probability of correctness:'
)
text = text.replace(old_g, new_g)

# Update Section V-B Hyperparameter evolution
old_v = 'Hyperparameter optimization for the Random Forest classifier (150 trees, max_depth = 16) was conducted exclusively on the 16,000 training partition via 5-fold cross-validation.'
new_v = (
    'During early prototyping, a baseline Random Forest configuration with N_estimators = 100 and max_depth = 12 was evaluated on preliminary synthetic subsets. '
    'In the final production system evaluated herein, hyperparameter optimization via 5-fold cross-validation on the 16,000-URL real-world training partition '
    'selected N_estimators = 150, max_depth = 16, min_samples_split = 4, and min_samples_leaf = 2 with balanced class weights (serialized as backend/ml/model.pkl), '
    'providing superior regularization against overfitting on deep-path URLs. Full reproducible test runs, challenge-set records, and audit logs are documented '
    'in backend/ml/data/experimental_proof_report.txt.'
)
text = text.replace(old_v, new_v)

with open(docx_script, "w", encoding="utf-8") as f:
    f.write(text)
print("Updated build_q1_paper_final_v8.py")

# 2. Update generate_final_latex_v8.py
latex_script = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\generate_final_latex_v8.py"
with open(latex_script, "r", encoding="utf-8") as f:
    l_text = f.read()

old_lc = 'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed.'
new_lc = (
    'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed. '
    'In development environments, \\texttt{sandbox.py} includes an automated \\texttt{local\\_playwright\\_fallback} engine when the Docker daemon is offline; '
    'however, in enterprise production mode, strict container containment is enforced (\\texttt{ENFORCE\\_STRICT\\_CONTAINER\\_ISOLATION = True}), '
    'routing container failures directly to the quarantine review queue (\\textsc{Insufficient\\_Evidence}) to prevent unsafe host OS execution.'
)
l_text = l_text.replace(old_lc, new_lc)

old_lg = 'Decision confidence is evaluated via distance from operational decision boundaries:'
new_lg = (
    'Decision confidence is evaluated via distance from operational decision boundaries. '
    'Importantly, $C \\in [0.50, 1.00]$ represents an operational margin-based decision certainty index '
    'measuring distance from ambiguous classification boundaries, rather than a formally calibrated posterior probability of correctness:'
)
l_text = l_text.replace(old_lg, new_lg)

old_lv = 'Hyperparameter optimization for the Random Forest classifier (150 trees, $\\text{max\\_depth} = 16$) was conducted exclusively on the 16,000 training partition via 5-fold cross-validation.'
new_lv = (
    'During early prototyping, a baseline Random Forest configuration with $N_{\\text{estimators}} = 100$ and $\\text{max\\_depth} = 12$ was evaluated on preliminary synthetic subsets. '
    'In the final production system evaluated herein, hyperparameter optimization via 5-fold cross-validation on the 16,000-URL real-world training partition '
    'selected $N_{\\text{estimators}} = 150$, $\\text{max\\_depth} = 16$, $\\text{min\\_samples\\_split} = 4$, and $\\text{min\\_samples\\_leaf} = 2$ with balanced class weights (serialized as \\texttt{backend/ml/model.pkl}), '
    'providing superior regularization against overfitting on deep-path URLs. Full reproducible test runs, challenge-set records, and audit logs are documented '
    'in \\texttt{backend/ml/data/experimental\\_proof\\_report.txt}.'
)
l_text = l_text.replace(old_lv, new_lv)

with open(latex_script, "w", encoding="utf-8") as f:
    f.write(l_text)
print("Updated generate_final_latex_v8.py")

# 3. Update generate_final_markdown_v8.py
md_script = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\generate_final_markdown_v8.py"
with open(md_script, "r", encoding="utf-8") as f:
    m_text = f.read()

old_mc = 'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed.'
new_mc = (
    'This maintains container-level isolation while acknowledging that Chromium\'s internal namespace sandbox layer is bypassed. '
    'In development environments, `sandbox.py` includes an automated `local_playwright_fallback` engine when the Docker daemon is offline; '
    'however, in enterprise production mode, strict container containment is enforced (`ENFORCE_STRICT_CONTAINER_ISOLATION = True`), '
    'routing container failures directly to the quarantine review queue (`INSUFFICIENT_EVIDENCE`) to prevent unsafe host OS execution.'
)
m_text = m_text.replace(old_mc, new_mc)

old_mg = 'Decision confidence is evaluated via distance from operational decision boundaries:'
new_mg = (
    'Decision confidence is evaluated via distance from operational decision boundaries. '
    'Importantly, $C \\in [0.50, 1.00]$ represents an operational margin-based decision certainty index '
    'measuring distance from ambiguous classification boundaries, rather than a formally calibrated posterior probability of correctness:'
)
m_text = m_text.replace(old_mg, new_mg)

old_mv = 'Hyperparameter optimization for the Random Forest classifier (150 trees, $\\text{max\\_depth} = 16$) was conducted exclusively on the 16,000 training partition via 5-fold cross-validation.'
new_mv = (
    'During early prototyping, a baseline Random Forest configuration with $N_{\\text{estimators}} = 100$ and $\\text{max\\_depth} = 12$ was evaluated on preliminary synthetic subsets. '
    'In the final production system evaluated herein, hyperparameter optimization via 5-fold cross-validation on the 16,000-URL real-world training partition '
    'selected $N_{\\text{estimators}} = 150$, $\\text{max\\_depth} = 16$, $\\text{min\\_samples\\_split} = 4$, and $\\text{min\\_samples\\_leaf} = 2$ with balanced class weights (serialized as `backend/ml/model.pkl`), '
    'providing superior regularization against overfitting on deep-path URLs. Full reproducible test runs, challenge-set records, and audit logs are documented '
    'in `backend/ml/data/experimental_proof_report.txt`.'
)
m_text = m_text.replace(old_mv, new_mv)

with open(md_script, "w", encoding="utf-8") as f:
    f.write(m_text)
print("Updated generate_final_markdown_v8.py")

print("All generator scripts updated successfully.")
