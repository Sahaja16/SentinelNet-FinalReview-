with open('SentinelNet_6Page.log', 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l for k in ['[1]', '[2]', '[3]', '[4]', '[5]', '[6]', '[7]']):
        print(f"Line {i}: {l.strip()}")
    if 'too wide' in l or 'too high' in l:
        print(f"Warning at {i}: {l.strip()}")
