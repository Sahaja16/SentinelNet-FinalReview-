import subprocess, re

res = subprocess.run(['pdftotext', '-f', '6', '-l', '6', 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
text = res.stdout.decode('utf-8', errors='ignore')
# filter non-ascii characters
clean_text = re.sub(r'[^\x20-\x7E\n]', '', text)
lines = [l.strip() for l in clean_text.splitlines() if l.strip()]
print(f"Page 6 total lines: {len(lines)}")
for l in lines[:15]:
    print("  TOP: ", l)
for l in lines[-15:]:
    print("  BOT: ", l)
