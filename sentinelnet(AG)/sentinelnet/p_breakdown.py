import subprocess, re

for p in range(1, 8):
    res = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    txt = res.stdout.decode('utf-8', errors='ignore')
    clean = re.sub(r'[^\x20-\x7E\n]', '', txt)
    lines = [l.strip() for l in clean.splitlines() if l.strip()]
    headings = [l for l in lines if any(h in l for h in ['INTRODUCTION', 'RELATED WORK', 'THREAT MODEL', 'SYSTEM ARCHITECTURE', 'EXPERIMENTAL SETUP', 'RESULTS AND EMPIRICAL', 'DISCUSSION', 'CONCLUSION', 'DECLARATIONS', 'REFERENCES', 'TABLE', 'Fig.', 'Algorithm'])]
    print(f"Page {p} (Total lines {len(lines)}): Headings/Floats = {headings}")
