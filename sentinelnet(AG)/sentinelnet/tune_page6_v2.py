import re

with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Figure 1 width to 0.65\textwidth
text = text.replace(r'\includegraphics[width=0.70\textwidth]{figures/fig0_architecture.pdf}', r'\includegraphics[width=0.65\textwidth]{figures/fig0_architecture.pdf}')

# 2. Figure 2 minipages
fig2_old = r'''\begin{minipage}[b]{0.36\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig1_roc_pr_curves.pdf}
  \centerline{\footnotesize (a) ROC and PR curves}
\end{minipage}\hfill
\begin{minipage}[b]{0.26\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig5_confusion_matrix.pdf}
  \centerline{\footnotesize (b) Confusion matrix}
\end{minipage}\hfill
\begin{minipage}[b]{0.35\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig2_adversarial_cloaking.pdf}
  \centerline{\footnotesize (c) Adversarial cloaking recall}
\end{minipage}'''

fig2_new = r'''\begin{minipage}[b]{0.33\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig1_roc_pr_curves.pdf}
  \centerline{\footnotesize (a) ROC and PR curves}
\end{minipage}\hfill
\begin{minipage}[b]{0.24\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig5_confusion_matrix.pdf}
  \centerline{\footnotesize (b) Confusion matrix}
\end{minipage}\hfill
\begin{minipage}[b]{0.33\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig2_adversarial_cloaking.pdf}
  \centerline{\footnotesize (c) Adversarial cloaking recall}
\end{minipage}'''
text = text.replace(fig2_old, fig2_new)

# 3. Figure 3 minipages
fig3_old = r'''\begin{minipage}[b]{0.48\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig4_xai_shap_and_dynamic.pdf}
  \centerline{\footnotesize (a) Tree-SHAP and dynamic behavioral weights}
\end{minipage}\hfill
\begin{minipage}[b]{0.48\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig3_latency_compute_breakdown.pdf}
  \centerline{\footnotesize (b) Latency breakdown and compute savings}
\end{minipage}'''

fig3_new = r'''\begin{minipage}[b]{0.45\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig4_xai_shap_and_dynamic.pdf}
  \centerline{\footnotesize (a) Tree-SHAP and dynamic behavioral weights}
\end{minipage}\hfill
\begin{minipage}[b]{0.45\textwidth}
  \centering
  \includegraphics[width=\linewidth]{figures/fig3_latency_compute_breakdown.pdf}
  \centerline{\footnotesize (b) Latency breakdown and compute savings}
\end{minipage}'''
text = text.replace(fig3_old, fig3_new)

# 4. Table IV fix overfull hbox
text = text.replace(r'\begin{tabularx}{\linewidth}{@{}p{2.9cm} r r r@{}}', r'\begin{tabularx}{\linewidth}{@{}p{2.6cm} r r r@{}}')

# 5. Additional author abbreviation
text = text.replace(
    r'A.~Joshi, L.~Lloyd, P.~Westin, and S.~Seethapathy',
    r'A.~Joshi \textit{et al.}'
)
text = text.replace(
    r'A.~Raza, M.~Hussain, H.~Tahir, M.~Zeeshan, M.~A.~Raja, and K.-H.~Jung',
    r'A.~Raza \textit{et al.}'
)
text = text.replace(
    r'Advances in Neural Information Processing Systems (NeurIPS)',
    r'Proc. NeurIPS'
)
text = text.replace(
    r'Proc. 15th ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)',
    r'Proc. ACM SIGKDD'
)
text = text.replace(
    r'Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)',
    r'Proc. ACM SIGKDD'
)
text = text.replace(
    r'Proc. 17th USENIX Symp. Networked Systems Design and Implementation (NSDI)',
    r'Proc. USENIX NSDI'
)
text = text.replace(
    r'Journal of Information Security and Applications',
    r'J. Inf. Secur. Appl.'
)
text = text.replace(
    r'Forensic Science International: Digital Investigation',
    r'Forensic Sci. Int. Digit. Investig.'
)

with open('SentinelNet_6Page.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved optimizations to SentinelNet_6Page.tex!")
