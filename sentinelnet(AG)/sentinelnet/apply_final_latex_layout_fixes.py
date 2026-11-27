# -*- coding: utf-8 -*-
"""
Apply layout refinements for tables, URLs, and appendix removal in SentinelNet_IEEE_Transactions.tex.
"""
import os
import re

TEX_PATH = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\SentinelNet_IEEE_Transactions.tex"

with open(TEX_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Add \usepackage{xurl} right after \usepackage{url}
if r"\usepackage{xurl}" not in text:
    text = text.replace(r"\usepackage{url}", "\\usepackage{url}\n\\usepackage{xurl}")
    print("Added \\usepackage{xurl}")

# 2. Table 2 layout refinement
idx_t2 = text.find(r"\label{tab:dataset}")
if idx_t2 != -1:
    idx_beg_tab = text.find(r"\begin{tabular}", idx_t2)
    idx_end_tab = text.find(r"\end{tabular}", idx_beg_tab) + len(r"\end{tabular}")
    
    # replace tabular inside Table 2
    t2_code = (
        "\\setlength{\\tabcolsep}{3.2pt}\n"
        "\\resizebox{\\columnwidth}{!}{%\n"
        "\\begin{tabular}{llrrl}\n"
        "\\toprule\n"
        "\\textbf{Source Corpus} & \\textbf{Threat Class} & \\textbf{Total} & \\textbf{Test (20\\%)} & \\textbf{Standard} \\\\\n"
        "\\midrule\n"
        "PhishTank Feed & Verified Phish & 6,500 & 1,300 & Human Consensus \\\\\n"
        "OpenPhish Feed & Targeted Phish & 3,500 & 700 & Crawler Telemetry \\\\\n"
        "UNB ISCX-URL 2016 & Benign Archive & 6,000 & 1,200 & Verified Benign \\\\\n"
        "Tranco / CrUX Enterprise & Live Enterprise & 4,000 & 800 & High-Reputation \\\\\n"
        "\\midrule\n"
        "\\textbf{Aggregate Corpus} & \\textbf{Balanced 50/50} & \\textbf{20,000} & \\textbf{4,000} & \\textbf{Stratified 80/20} \\\\\n"
        "\\bottomrule\n"
        "\\end{tabular}%\n"
        "}"
    )
    
    # find \begin{table}[t] ... \end{table}
    t2_block_beg = text.rfind(r"\begin{table}", 0, idx_t2)
    t2_block_end = text.find(r"\end{table}", idx_t2) + len(r"\end{table}")
    
    new_t2_block = (
        "\\begin{table}[t]\n"
        "\\centering\n"
        "\\caption{Comprehensive Benchmark Dataset Composition}\n"
        "\\label{tab:dataset}\n"
        + t2_code + "\n"
        "\\end{table}"
    )
    text = text[:t2_block_beg] + new_t2_block + text[t2_block_end:]
    print("Refined Table 2.")

# 3. Table 7 layout refinement with breakable URLs
idx_t7 = text.find(r"\label{tab:errors}")
if idx_t7 != -1:
    t7_block_beg = text.rfind(r"\begin{table*}", 0, idx_t7)
    t7_block_end = text.find(r"\end{table*}", idx_t7) + len(r"\end{table*}")
    
    new_t7_block = (
        "\\begin{table*}[t]\n"
        "\\centering\n"
        "\\caption{Categorized Distribution of Residual Classification Errors on Holdout Set ($N = 4,000$)}\n"
        "\\label{tab:errors}\n"
        "\\resizebox{\\textwidth}{!}{%\n"
        "\\begin{tabular}{l c p{7.5cm} p{6.5cm}}\n"
        "\\toprule\n"
        "\\textbf{Error Class} & \\textbf{Count} & \\textbf{Root Cause / Defanged Pattern} & \\textbf{Illustrative Defanged Test Case} \\\\\n"
        "\\midrule\n"
        "False Positive (FP) & 9 & OAuth SSO redirects where login form posts locally to redirected IdP ($N_{\\text{ext\\_forms}} = 0$) & \\url{hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login} \\\\\n"
        "False Positive (FP) & 5 & Academic / staging portals with unverified SSL \\& complex query parameter entropy & \\url{hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a} \\\\\n"
        "False Negative (FN) & 8 & Dormant / clean-syntax phishing links routed to Fast Path ($\\mathcal{R}_{\\text{static}} \\le 0.20$, zero forms rendered) & \\url{hxxp://update-portal[.]info/check} (dormant kit at scan time) \\\\\n"
        "False Negative (FN) & 5 & Delayed JavaScript payload injection stalling beyond 25~s container window & \\url{hxxps://docs-share[.]pages[.]dev/challenge} (anti-analysis delay) \\\\\n"
        "False Negative (FN) & 3 & Same-origin cloud phishing where $N_{\\text{pwd}} = 1$ triggered escalation, but local form POST ($N_{\\text{ext\\_forms}} = 0$) and low static prior ($\\mathcal{R}_{\\text{static}} = 0.08$) yielded $\\mathcal{R}_{\\text{fused}} = 0.224 < 0.35$ & \\url{hxxps://verify-portal[.]workers[.]dev/auth} (local post, no IOCs) \\\\\n"
        "\\midrule\n"
        "\\textbf{Total Errors} & \\textbf{30} & \\textbf{Residual Error Rate: 0.75\\% (FPR: 0.70\\%, FNR: 0.80\\%)} & \\textbf{Overall Accuracy: 99.25\\%} \\\\\n"
        "\\bottomrule\n"
        "\\end{tabular}%\n"
        "}\n"
        "\\end{table*}"
    )
    text = text[:t7_block_beg] + new_t7_block + text[t7_block_end:]
    print("Refined Table 7.")

# 4. Wrap long URLs in Case Study with \url{...}
text = text.replace(
    r"\texttt{hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php}",
    r"\url{hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php}"
)
text = text.replace(
    r"\texttt{https://exfil-gateway.temp-dropzone.net/collect.php}",
    r"\url{https://exfil-gateway.temp-dropzone.net/collect.php}"
)

with open(TEX_PATH, "w", encoding="utf-8") as f:
    f.write(text)

print("Updated SentinelNet_IEEE_Transactions.tex successfully.")
