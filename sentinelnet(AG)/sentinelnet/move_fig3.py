import re

with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    c = f.read()

# find figure 3
fig3_match = re.search(r'(\\begin\{figure\*\}\[b\].*?\\label\{fig:xai_and_resources\}.*?\\end\{figure\*\})', c, re.DOTALL)
if fig3_match:
    fig3_str = fig3_match.group(1)
    # remove fig3 from current location
    c = c.replace(fig3_str, '')
    # find end of table 3 (\label{tab:routing_and_errors})
    m = re.search(r'(\\label\{tab:routing_and_errors\}.*?\\end\{table\*\})', c, re.DOTALL)
    if m:
        end_pos = m.end()
        c = c[:end_pos] + '\n\n' + fig3_str + c[end_pos:]
        with open('SentinelNet_6Page.tex', 'w', encoding='utf-8') as f:
            f.write(c)
        print('Successfully moved Figure 3 right after Table III!')
    else:
        print('Table 3 not found!')
else:
    print('Figure 3 not found!')
