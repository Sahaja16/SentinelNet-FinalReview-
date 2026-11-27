# -*- coding: utf-8 -*-
"""
Robustly fix all tables and remove Appendix A from SentinelNet LaTeX manuscript.
"""
import os
import re

TEX_PATH = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\SentinelNet_IEEE_Transactions.tex"

with open(TEX_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# -------------------------------------------------------------
# 1. REMOVE APPENDIX A FROM THE LAST
# -------------------------------------------------------------
appendix_start = text.find(r"\appendices")
if appendix_start != -1:
    text = text[:appendix_start].rstrip() + "\n\n\\end{document}\n"
    print("Removed Appendix A and Table 8 successfully.")
else:
    print("Warning: appendices tag not found!")

# Update references to Appendix in text
text = text.replace(
    r"(detailed in Appendix~\ref{tab:feature_appendix})",
    r"(spanning lexical scale, delimiter frequencies, deceptive markers, character distributions, domain topologies, obfuscation flags, keyword semantics, information-theoretic Shannon entropy, and structural depth metrics)"
)
text = text.replace(
    r"detailed in Appendix~\ref{tab:feature_appendix}",
    r"spanning lexical scale, delimiter frequencies, deceptive markers, character distributions, domain topologies, obfuscation flags, keyword semantics, Shannon entropy, and structural depth metrics"
)

# -------------------------------------------------------------
# Helper function to wrap a table's tabular in a resizebox
# -------------------------------------------------------------
def wrap_tabular(tex_str, table_label, box_width, new_col_spec=None, replacements=None):
    idx_label = tex_str.find(table_label)
    if idx_label == -1:
        print(f"Label {table_label} not found!")
        return tex_str
    
    # find \begin{tabular} after label
    idx_beg_tab = tex_str.find(r"\begin{tabular}", idx_label)
    # find matching \end{tabular}
    idx_end_tab = tex_str.find(r"\end{tabular}", idx_beg_tab) + len(r"\end{tabular}")
    
    tabular_code = tex_str[idx_beg_tab:idx_end_tab]
    
    if new_col_spec:
        # replace the column spec { ... } right after \begin{tabular}
        idx_brace_open = tabular_code.find("{")
        idx_brace_close = tabular_code.find("}")
        tabular_code = tabular_code[:idx_brace_open+1] + new_col_spec + tabular_code[idx_brace_close:]
    
    if replacements:
        for old_s, new_s in replacements:
            tabular_code = tabular_code.replace(old_s, new_s)
            
    # Check if already wrapped
    before_tab = tex_str[idx_beg_tab-40:idx_beg_tab]
    if "resizebox" in before_tab:
        print(f"Table {table_label} already wrapped.")
        return tex_str
        
    wrapped = f"\\resizebox{{{box_width}}}{{!}}{{\n{tabular_code}%\n}}"
    tex_str = tex_str[:idx_beg_tab] + wrapped + tex_str[idx_end_tab:]
    print(f"Successfully wrapped {table_label} in \\resizebox{{{box_width}}}.")
    return tex_str

# Table 1: Related Work
text = wrap_tabular(text, r"\label{tab:related_work}", r"\textwidth")

# Table 2: Benchmark Dataset Composition
text = wrap_tabular(
    text, 
    r"\label{tab:dataset}", 
    r"\columnwidth",
    replacements=[
        ("Google CrUX / Tranco Top List (Sampled Sept 2026)", "Tranco / CrUX Enterprise Top List")
    ]
)

# Table 3: Benchmark Holdout Set
text = wrap_tabular(text, r"\label{tab:benchmark}", r"\textwidth")

# Table 4: Workload Crosstab
text = wrap_tabular(text, r"\label{tab:crosstab}", r"0.92\textwidth")

# Table 5: Ablation Study
text = wrap_tabular(text, r"\label{tab:ablation}", r"0.92\textwidth")

# Table 6: Latency Breakdown (Single column table!)
text = wrap_tabular(text, r"\label{tab:latency}", r"\columnwidth")

# Table 7: Residual Errors
text = wrap_tabular(
    text,
    r"\label{tab:errors}",
    r"\textwidth",
    new_col_spec=r"l c p{8.0cm} p{5.5cm}"
)

with open(TEX_PATH, "w", encoding="utf-8") as f:
    f.write(text)

print("\nAll tables successfully processed and saved to SentinelNet_IEEE_Transactions.tex.")
