import subprocess

for p in range(1, 8):
    res = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = res.stdout.decode('utf-8', errors='ignore')
    non_empty = [l for l in txt.splitlines() if l.strip()]
    print(f"Page {p}: {len(non_empty)} non-empty lines, chars={len(txt)}")
