with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# remove \balance from before bibliography
text = text.replace(r'''\balance
\begin{thebibliography}{24}''', r'''\begin{thebibliography}{24}''')

# insert \balance before Section VII (Discussion and Limitations)
text = text.replace(r'\section{Discussion and Limitations}', r'\balance' + '\n' + r'\section{Discussion and Limitations}')

with open('SentinelNet_6Page.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Moved \balance before Section VII!")
