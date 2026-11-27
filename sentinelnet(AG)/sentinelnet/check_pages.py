import subprocess

with open('page_summary.txt', 'w', encoding='utf-8') as out:
    for p in range(1, 8):
        res = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'SentinelNet_6Page.pdf', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        txt = res.stdout.decode('utf-8', errors='ignore')
        lines = [line.strip() for line in txt.split('\n') if line.strip()]
        out.write(f"=== PAGE {p} (Total lines: {len(lines)}) ===\n")
        if lines:
            out.write(f"  Top:    {lines[:3]}\n")
            out.write(f"  Bottom: {lines[-3:]}\n\n")
print("Done writing page_summary.txt")
