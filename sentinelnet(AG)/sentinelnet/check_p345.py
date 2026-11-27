import subprocess, re

for p in [3, 4, 5]:
    res = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    text = res.stdout.decode('utf-8', errors='ignore')
    clean_text = re.sub(r'[^\x20-\x7E\n]', '', text)
    lines = [l.strip() for l in clean_text.splitlines() if l.strip()]
    print(f"=== Page {p}: {len(lines)} lines ===")
    for l in lines[:5]:
        print(f"  P{p} TOP: ", l)
    for l in lines[-5:]:
        print(f"  P{p} BOT: ", l)
