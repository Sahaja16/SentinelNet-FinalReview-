import re

with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Compact Table IV rows
tab4_old = r'''\begin{tabularx}{\linewidth}{@{}X r r r@{}}
\toprule
\textbf{Grouped Pipeline Stage} & \textbf{Full Forensic} & \textbf{Fast Path} & \textbf{Resource Delta} \\
\midrule
Layer 1--2A: Preprocessing \& Static ML & 0.03 s & 0.03 s & Identical (0.0\%) \\
Layer 2B: Docker Sandbox Execution & 2.60 s & 2.60 s & Unconditional (0.0\%) \\
Layer 3: Decision Triage Loop & 0.15 s & 0.15 s & Bounded triage (0.0\%) \\
Layer 4: Automated Forensic Engine & 8.50 s & 0.00 s & -100\% bypassed \\
Layer 5--7: Fusion, XAI \& Persistence & 0.92 s & 0.19 s & -79.3\% compute \\
\midrule
\textbf{Total Mean Wall-Clock Latency} & \textbf{12.20 s} & \textbf{2.97 s} & \textbf{-75.6\% Latency} \\
\textbf{Measured Compute Utilization} & \textbf{100.0\%} & \textbf{21.6\%} & \textbf{-78.4\% CPU / -74.6\% RAM} \\
\bottomrule
\end{tabularx}'''

tab4_new = r'''\begin{tabularx}{\linewidth}{@{}p{2.9cm} r r r@{}}
\toprule
\textbf{Grouped Pipeline Stage} & \textbf{Forensic} & \textbf{Fast Path} & \textbf{Resource Delta} \\
\midrule
Layer 1--2A: Static ML & 0.03 s & 0.03 s & Identical (0.0\%) \\
Layer 2B: Docker Sandbox & 2.60 s & 2.60 s & Unconditional (0.0\%) \\
Layer 3: Decision Triage & 0.15 s & 0.15 s & Bounded triage (0.0\%) \\
Layer 4: Forensic Engine & 8.50 s & 0.00 s & -100\% bypassed \\
Layer 5--7: Fusion \& XAI & 0.92 s & 0.19 s & -79.3\% compute \\
\midrule
\textbf{Total Mean Wall-Clock} & \textbf{12.20 s} & \textbf{2.97 s} & \textbf{-75.6\% Latency} \\
\textbf{Compute Utilization} & \textbf{100.0\%} & \textbf{21.6\%} & \textbf{-78.4\% CPU / -74.6\% RAM} \\
\bottomrule
\end{tabularx}'''

if tab4_old in text:
    text = text.replace(tab4_old, tab4_new)
    print("Updated Table IV!")
else:
    print("Table IV old string not found!")

# 2. Update Figure 1 width
text = text.replace(r'\includegraphics[width=0.76\textwidth]{figures/fig0_architecture.pdf}', r'\includegraphics[width=0.70\textwidth]{figures/fig0_architecture.pdf}')

# 3. IEEE et al. for bibitems with >3 authors
text = text.replace(
    r'P.~Zhang, A.~Oest, H.~Cho, Z.~Sun, R.~Johnson, B.~Wardman, S.~Sarker, A.~Kapravelos, T.~Bao, R.~Wang, Y.~Shoshitaishvili, A.~Doupe, and G.-J.~Ahn',
    r'P.~Zhang \textit{et al.}'
)
text = text.replace(
    r'O.~Alrawi, M.~Y.~Wong, A.~Avgetidis, K.~Valakuzhy, B.~V.~Adjibi, K.~Karakatsanis, M.~Ahamad, D.~Blough, F.~Monrose, and M.~Antonakakis',
    r'O.~Alrawi \textit{et al.}'
)
text = text.replace(
    r'Y.~Lin, R.~Liu, D.~M.~Divakaran, J.~Y.~Ng, Q.~Z.~Chan, Y.~Lu, Y.~Si, F.~Zhang, and J.~S.~Dong',
    r'Y.~Lin \textit{et al.}'
)
text = text.replace(
    r'Y.~Li, C.~Huang, S.~Deng, M.~L.~Lock, T.~Cao, N.~Oo, H.~W.~Lim, and B.~Hooi',
    r'Y.~Li \textit{et al.}'
)
text = text.replace(
    r'S.~M.~Lundberg, G.~Erion, H.~Chen, A.~DeGrave, J.~M.~Prutkin, B.~Nair, R.~Katz, M.~Himmelfarb, N.~Bansal, and S.-I.~Lee',
    r'S.~M.~Lundberg \textit{et al.}'
)
text = text.replace(
    r'A.~Agache, M.~Marc, A.~Voinescu, F.~Sauer, S.~Radu, and M.~Lupu',
    r'A.~Agache \textit{et al.}'
)
text = text.replace(
    r'A.~Oest, Y.~Safei, A.~Doupe, G.-J.~Ahn, B.~Wardman, and G.~Warner',
    r'A.~Oest \textit{et al.}'
)

with open('SentinelNet_6Page.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved SentinelNet_6Page.tex successfully!")
