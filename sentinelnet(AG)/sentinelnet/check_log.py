with open('SentinelNet_6Page.log', 'r', encoding='utf-8', errors='ignore') as f:
    for line in f:
        if 'figure' in line.lower() or 'table' in line.lower() or 'float' in line.lower() or 'page ' in line.lower() or '[' in line and ']' in line:
            if any(k in line for k in ['[1]', '[2]', '[3]', '[4]', '[5]', '[6]', '[7]', '<./figures/']):
                print(line.strip())
