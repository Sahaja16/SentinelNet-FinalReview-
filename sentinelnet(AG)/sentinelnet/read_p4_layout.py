import subprocess

subprocess.run(['pdftotext', '-f', '4', '-l', '4', '-layout', 'SentinelNet_6Page.pdf', 'p4_layout.txt'])
with open('p4_layout.txt', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()
print(f"Total lines in p4_layout.txt: {len(lines)}")
for i, l in enumerate(lines):
    if any(k in l for k in ['TABLE', 'Fig', 'Algorithm', 'Section', 'Architecture']):
        print(f"Line {i:2d}: {l[:80].rstrip()}")
