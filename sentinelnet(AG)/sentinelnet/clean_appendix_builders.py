# -*- coding: utf-8 -*-
import os

DOCX_PY = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\build_q1_paper_final_v10.py"
MD_PY = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\generate_final_markdown_v10.py"

# Clean DOCX builder
with open(DOCX_PY, "r", encoding="utf-8") as f:
    d = f.read()

idx_d = d.find('add_h1("APPENDIX: COMPREHENSIVE SPECIFICATION')
if idx_d != -1:
    comment_idx = d.rfind('# ===', 0, idx_d)
    idx_end = d.find('doc.save(OUTPUT_PATH)')
    d = d[:comment_idx] + "\n    " + d[idx_end:]
    print("DOCX: Removed Appendix successfully.")

d = d.replace("(detailed in Appendix Table VII)", "(detailed across 10 structural categories)")

with open(DOCX_PY, "w", encoding="utf-8") as f:
    f.write(d)

# Clean Markdown builder
with open(MD_PY, "r", encoding="utf-8") as f:
    m = f.read()

idx_m = m.find('lines.append("## Appendix: Comprehensive Specification')
if idx_m != -1:
    comment_idx = m.rfind('# Appendix', 0, idx_m)
    idx_end_m = m.find('with open(OUTPUT_PATH', idx_m)
    m = m[:comment_idx] + "\n    " + m[idx_end_m:]
    print("MD: Removed Appendix successfully.")

m = m.replace("(fully specified in Table VIII of the Appendix)", "(spanning 10 structural feature categories)")

with open(MD_PY, "w", encoding="utf-8") as f:
    f.write(m)

print("Done cleaning both.")
