import subprocess

for p in range(1, 8):
    res = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = res.stdout.decode('utf-8', errors='ignore')
    for name in ['TABLE I', 'TABLE II', 'TABLE III', 'TABLE IV', 'Fig. 1', 'Fig. 2', 'Fig. 3', 'Algorithm 1']:
        if name in txt:
            print(f"{name} is on Page {p}")
