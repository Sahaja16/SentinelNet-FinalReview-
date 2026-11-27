import subprocess

subprocess.run(['pdftotext', '-f', '5', '-l', '5', '-layout', 'SentinelNet_6Page.pdf', 'p5_layout.txt'])
with open('p5_layout.txt', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()
print(f"Total lines in p5_layout.txt: {len(lines)}")
for i, l in enumerate(lines):
    if l.strip():
        print(f"Line {i:2d}: {l[:80].rstrip()}")
