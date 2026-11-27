import re

with open('p5_layout.txt', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

clean = re.sub(r'[^\x20-\x7E\n]', '', text)
lines = [l.strip() for l in clean.splitlines() if l.strip()]
print(f"Total lines in p5_layout: {len(lines)}")
for i, l in enumerate(lines):
    if any(k in l for k in ['TABLE', 'Fig', 'Algorithm', 'Section', 'VI.', 'VII.', 'A.', 'B.', 'C.', 'D.', 'E.']):
        print(f"Line {i:2d}: {l[:80].rstrip()}")
