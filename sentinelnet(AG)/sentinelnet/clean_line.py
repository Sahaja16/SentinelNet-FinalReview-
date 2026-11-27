import os

path = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\build_q1_paper_final_v10.py"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

new_lines = []
for i, line in enumerate(lines):
    if i == 836 and 'and zero dynamic execution' in line:
        continue
    new_lines.append(line)

with open(path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)
print(f"Cleaned lines: {len(lines)} -> {len(new_lines)}")
