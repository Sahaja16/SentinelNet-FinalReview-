import re

with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# remove comments
text = re.sub(r'%.*?\n', '\n', text)

sections = [
    ('Abstract', r'\\begin\{abstract\}(.*?)\\end\{abstract\}'),
    ('Intro', r'\\section\{Introduction\}(.*?)\\section\{Related Work\}'),
    ('Related Work', r'\\section\{Related Work\}(.*?)\\section\{Threat Model'),
    ('Threat Model', r'\\section\{Threat Model.*?\}(.*?)\\section\{SentinelNet System Architecture\}'),
    ('Architecture', r'\\section\{SentinelNet System Architecture\}(.*?)\\section\{Experimental Setup'),
    ('Setup', r'\\section\{Experimental Setup.*?\}(.*?)\\section\{Results and Empirical Evaluation\}'),
    ('Results', r'\\section\{Results and Empirical Evaluation\}(.*?)\\section\{Discussion and Limitations\}'),
    ('Discussion + Conclusion', r'\\section\{Discussion and Limitations\}(.*?)\\section\*\{Declarations\}'),
]

for name, pattern in sections:
    m = re.search(pattern, text, re.DOTALL)
    if m:
        sec_text = m.group(1)
        # strip equations, figures, tables, algorithms
        sec_clean = re.sub(r'\\begin\{(figure\*?|table\*?|algorithm|equation)\}.*?\\end\{\1\}', '', sec_text, flags=re.DOTALL)
        sec_clean = re.sub(r'\\[a-zA-Z]+(\[.*?\])?(\{.*?\})?', '', sec_clean)
        words = re.findall(r'\b[a-zA-Z0-9_\-\./]+\b', sec_clean)
        print(f"{name:25s}: {len(words)} words")
    else:
        print(f"{name:25s}: NOT FOUND")
