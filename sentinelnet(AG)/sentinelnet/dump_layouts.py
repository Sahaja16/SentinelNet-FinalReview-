import subprocess

for p in range(2, 8):
    subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', 'SentinelNet_6Page.pdf', f'page{p}_layout.txt'])
print("Done dumping layouts")
