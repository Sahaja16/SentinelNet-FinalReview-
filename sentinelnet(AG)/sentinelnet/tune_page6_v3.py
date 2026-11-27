import re

with open('SentinelNet_6Page.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Compact Algorithm 1
alg_old = r'''\begin{algorithm}[t]
\caption{Deterministic Decision Triage Procedure}
\label{alg:triage}
\small
\begin{algorithmic}[1]
\REQUIRE Candidate URL $u$, static vector $\mathbf{x} \in \mathbb{R}^{33}$, sandbox report $\mathcal{D}$
\ENSURE Routing path, operational state $\mathcal{S}(u)$, triage confidence $\mathcal{C}_{\text{DA}}$
\STATE \textbf{if} $\mathcal{D}.\text{status} \in \{\text{TIMEOUT}, \text{HTTP\_ERROR}, \text{REFUSED}\}$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{INSUFFICIENT\_EVIDENCE}, 0.50$)
\STATE $\mathcal{R}_{\text{static}} \leftarrow \text{StaticInference}(\mathbf{x})$; $\mathcal{R}_{\text{dyn}} \leftarrow \mathcal{D}.\text{risk}$; $N_{\text{pwd}} \leftarrow \mathcal{D}.\text{pwd}$; $N_{\text{ext}} \leftarrow \mathcal{D}.\text{ext}$
\STATE \textbf{// Iteration 1: High-Confidence Concordance Check}
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (N_{\text{pwd}} = 0) \land (N_{\text{ext}} = 0) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.95$)
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} > 0.70) \lor (N_{\text{pwd}} > 0) \lor (N_{\text{ext}} > 0) \lor (\mathcal{R}_{\text{dyn}} > 0.40)$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.98$)
\STATE \textbf{// Iterations 2 \& 3: Bounded Probe Loop ($0.20 < \mathcal{R}_{\text{static}} \le 0.70$)}
\FOR{$k \leftarrow 2$ \TO $3$}
\STATE $\text{evidence}_k \leftarrow \text{ExecuteProbe}(k, \mathcal{D}.\text{net}, \mathcal{D}.\text{dom})$
\STATE \textbf{if} $\text{HasCredentialKeywords}(\text{evidence}_k) \lor \text{HasCrossOriginPost}(\text{evidence}_k)$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.90$)
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (\mathcal{R}_{\text{dyn}} \le 0.20) \land (N_{\text{pwd}} = 0) \land (N_{\text{ext}} = 0)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.85$)
\ENDFOR
\STATE \textbf{// Iteration 3 Boundary Fallback}
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.35) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.75$)
\STATE \textbf{else} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.75$)
\end{algorithmic}
\end{algorithm}'''

alg_new = r'''\begin{algorithm}[t]
\caption{Deterministic Decision Triage Procedure}
\label{alg:triage}
\small
\begin{algorithmic}[1]
\REQUIRE URL $u$, static vector $\mathbf{x} \in \mathbb{R}^{33}$, sandbox report $\mathcal{D}$
\ENSURE Routing path, state $\mathcal{S}(u)$, triage confidence $\mathcal{C}_{\text{DA}}$
\STATE \textbf{if} $\mathcal{D}.\text{status} \in \{\text{TIMEOUT}, \text{HTTP\_ERROR}, \text{REFUSED}\}$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{INSUFFICIENT\_EVIDENCE}, 0.50$)
\STATE $\mathcal{R}_{\text{static}} \leftarrow \text{StaticInference}(\mathbf{x})$; $\mathcal{R}_{\text{dyn}} \leftarrow \mathcal{D}.\text{risk}$; $N_{\text{pwd}} \leftarrow \mathcal{D}.\text{pwd}$; $N_{\text{ext}} \leftarrow \mathcal{D}.\text{ext}$
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (N_{\text{pwd}} = 0) \land (N_{\text{ext}} = 0) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.95$)
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} > 0.70) \lor (N_{\text{pwd}} > 0) \lor (N_{\text{ext}} > 0) \lor (\mathcal{R}_{\text{dyn}} > 0.40)$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.98$)
\FOR{$k \leftarrow 2$ \TO $3$}
\STATE $\text{evidence}_k \leftarrow \text{ExecuteProbe}(k, \mathcal{D}.\text{net}, \mathcal{D}.\text{dom})$
\STATE \textbf{if} $\text{HasCredentialKeywords}(\text{evidence}_k) \lor \text{HasCrossOriginPost}(\text{evidence}_k)$ \textbf{then} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.90$)
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (\mathcal{R}_{\text{dyn}} \le 0.20) \land (N_{\text{pwd}} = 0) \land (N_{\text{ext}} = 0)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.85$)
\ENDFOR
\STATE \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.35) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then} \textbf{return} ($\text{FAST\_PATH}, \text{COMPLETED}, 0.75$)
\STATE \textbf{else} \textbf{return} ($\text{ESCALATED}, \text{COMPLETED}, 0.75$)
\end{algorithmic}
\end{algorithm}'''
text = text.replace(alg_old, alg_new)

# 2. Table I compact names
text = text.replace('PhishTank Feed (June--Aug 2026)', 'PhishTank (June--Aug 2026)')
text = text.replace('OpenPhish Feed (Aug--Sept 2026)', 'OpenPhish (Aug--Sept 2026)')
text = text.replace('Tranco / Google CrUX Enterprise', 'Tranco / Google CrUX')

# 3. Figure 1 width to 0.60\textwidth
text = text.replace(r'\includegraphics[width=0.65\textwidth]{figures/fig0_architecture.pdf}', r'\includegraphics[width=0.60\textwidth]{figures/fig0_architecture.pdf}')

# 4. Declarations compact
decl_old = r'''\section*{Declarations}
\textbf{Data \& Code Availability:} Benchmark corpora and Docker evaluation scripts are available at: \url{https://anonymous.4open.science/r/sentinelnet-investigation/}.
\textbf{Ethical Considerations:} Sandbox testing was conducted in isolated non-interactive containers with restricted outbound egress ports (80, 443, 53).'''

decl_new = r'''\section*{Declarations}
\textbf{Data \& Code Availability:} Benchmark corpora and Docker evaluation scripts: \url{https://anonymous.4open.science/r/sentinelnet-investigation/}. \textbf{Ethical Considerations:} Sandbox testing ran in isolated containers with egress ports 80, 443, 53.'''
text = text.replace(decl_old, decl_new)

# 5. More author/venue compact in references
text = text.replace(
    r'J.~Ma, L.~K.~Saul, S.~Savage, and G.~M.~Voelker',
    r'J.~Ma \textit{et al.}'
)
text = text.replace(
    r'D.~Sahoo, C.~Liu, and S.~C.~H.~Hoi',
    r'D.~Sahoo \textit{et al.}'
)
text = text.replace(
    r'D.~Canali, M.~Cova, G.~Vigna, and C.~Kruegel',
    r'D.~Canali \textit{et al.}'
)
text = text.replace(
    r'N.~Provos, P.~Mavrommatis, M.~A.~Rajab, and F.~Monrose',
    r'N.~Provos \textit{et al.}'
)
text = text.replace(
    r'H.~Le, Q.~Pham, D.~Sahoo, and S.~C.~H.~Hoi',
    r'H.~Le \textit{et al.}'
)
text = text.replace(
    r'M.~T.~Ribeiro, S.~Singh, and C.~Guestrin',
    r'M.~T.~Ribeiro \textit{et al.}'
)
text = text.replace(
    r'in \emph{Proc. 20th Int. Conf. World Wide Web (WWW)}',
    r'in \emph{Proc. WWW}'
)
text = text.replace(
    r'in \emph{Proc. 17th USENIX Security Symp.}',
    r'in \emph{Proc. USENIX Security}'
)
text = text.replace(
    r'in \emph{Proc. 29th USENIX Security Symp.}',
    r'in \emph{Proc. USENIX Security}'
)
text = text.replace(
    r'in \emph{Proc. 30th USENIX Security Symp.}',
    r'in \emph{Proc. USENIX Security}'
)
text = text.replace(
    r'in \emph{Proc. 33rd USENIX Security Symp.}',
    r'in \emph{Proc. USENIX Security}'
)
text = text.replace(
    r'in \emph{Proc. IEEE Symp. Security and Privacy (S\&P)}',
    r'in \emph{Proc. IEEE S\&P}'
)

with open('SentinelNet_6Page.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Saved fine-tuned adjustments to SentinelNet_6Page.tex!")
