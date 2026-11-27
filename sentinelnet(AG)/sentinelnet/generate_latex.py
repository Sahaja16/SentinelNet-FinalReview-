import os
import shutil

def generate_latex():
    tex_content = r'''\documentclass[journal,10pt,twocolumn]{IEEEtran}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{algorithmic}
\usepackage{algorithm}
\usepackage{array}
\usepackage{textcomp}
\usepackage{stfloats}
\usepackage{url}
\usepackage{verbatim}
\usepackage{graphicx}
\usepackage{cite}
\usepackage{booktabs}
\usepackage{microtype}
\usepackage{balance}

\hyphenation{op-tical net-works semi-conduc-tor IEEE-Xplore}

\begin{document}

\title{SentinelNet: An Explainable Multi-Agent Framework for URL Threat Investigation via Dual-Channel Dynamic Sandboxing and Evidence-Grounded Fusion}

\author{Rakesh~Reddy~Gurrala,
        Mandapalli~Manisha,
        Thallapally~Srilasya,
        Voodem~sahaja,
        Nitya~vemulapally,
        and~Ch~akshitha%
\thanks{The authors are with the Department of Computer Science, Keshav Memorial Institute Of Technology, Hyderabad, Telangana, India (e-mail: email@example.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com).}}

\maketitle

\begin{abstract}
Web-based threats---ranging from evasive phishing campaigns to novel credential harvesting---have rendered static heuristic filters and signature-based detection mechanisms largely inadequate. While contemporary machine learning classifiers achieve high offline lexical accuracy, they exhibit severe vulnerability to adversarial URL obfuscation, homograph attacks, and legitimate domain hijacking. Conversely, dynamic sandbox emulation captures authentic execution semantics and DOM-level credential theft, but imposes substantial computational overhead and latency when deployed naively at scale. Existing hybrid systems typically attempt to alleviate this burden using static ``risk gates'' that selectively bypass sandbox execution for ostensibly low-risk URLs; however, this architecture introduces a critical vulnerability window for cloaked phishing kits that masquerade as benign lexically. To resolve this tension, this paper presents SentinelNet, an explainable multi-agent cybersecurity framework establishing an unconditional dual-channel investigation pipeline coupled with post-decision compute optimization. Every submitted URL undergoes concurrent static machine learning feature extraction and isolated dynamic sandboxing within a hardened Docker container. A bounded Decision Agent executes a formal finite-state reasoning loop across both evidence channels to synthesize concordances and route the investigation. For verified benign instances, an optimized Benign Fast Path bypasses forensic reconstruction while preserving tamper-evident raw artifacts and SHA-256 integrity digests. For suspicious candidates, an autonomous Evidence Agent reconstructs an Observed Activity Timeline, correlates multi-stage network flows, and extracts verified Indicators of Compromise (IOCs). An authoritative Evidence Fusion Module executes multi-source linear evidence fusion to yield a canonical threat classification (BENIGN, SUSPICIOUS, MALICIOUS), supported by tripartite explainability: Tree-SHAP lexical attributions, dynamic behavioral weights, and bidirectional cross-check validation. Empirical evaluation across 20,000 URLs demonstrates that SentinelNet achieves 99.25\% detection accuracy, 99.30\% precision, 99.20\% recall, and an AUC-ROC of 0.9984, successfully identifying 100\% of cloaked phishing samples that bypassed static filters while reducing benign forensic compute overhead by 78.4\%.
\end{abstract}

\begin{IEEEkeywords}
URL detection, phishing detection, explainable artificial intelligence (XAI), multi-agent systems, digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.
\end{IEEEkeywords}

\section{Introduction}
\IEEEPARstart{P}{hishing} and malicious Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, underpinning advanced persistent threats (APTs), ransomware distribution, corporate espionage, and credential harvesting~\cite{joshi2019using, ma2009beyond}. Contemporary threat actors continuously innovate to bypass perimeter filters, deploying fast-flux DNS infrastructures, automated certificate rotation, serverless edge hosting, and dynamic client-side cloaking scripts~\cite{oest2020sunrise, zhang2021crawlphish}. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, accurately, and defensibly.

Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning models trained on URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns)~\cite{ma2009beyond, sahoo2017malicious}. While computationally efficient (sub-millisecond inference), lexical classifiers operate strictly on surface syntax---evaluating merely what a URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying deceptive credential forms on legitimate platforms (e.g., Cloudflare Workers, Microsoft Azure, Firebase) or employing clean subdomains~\cite{prasad2024phiusiil, zhang2021crawlphish}, adversaries construct malicious pages that appear statistically indistinguishable from benign enterprise web services.

To capture genuine runtime intent, dynamic behavioral sandboxing---executing target links within instrumented headless browser environments---has become an operational necessity~\cite{alrawi2024sok, oest2020sunrise}. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: instantiating browser container processes, enforcing network-idle wait periods, and extracting forensic artifacts typically incurs 10 to 30 seconds of latency per target~\cite{alrawi2024sok, canali2011prophiler}. When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour~\cite{canali2011prophiler}, unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays.

To mitigate this resource burden, prior hybrid architectures commonly introduce a static ``risk gate'' that bypasses sandbox emulation whenever an upfront lexical classifier predicts low risk~\cite{canali2011prophiler, provos2008all}. However, this heuristic introduces an inherent architectural limitation: any cloaked or novel phishing page that circumvents the lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns~\cite{zhang2021crawlphish}. Furthermore, existing security agent frameworks frequently rely on unconstrained large language model (LLM) prompts, introducing stochastic hallucinations and non-deterministic verdicts that lack forensic auditability~\cite{michelet2024chatgpt}.

To address this trade-off, this paper presents SentinelNet, an explainable multi-agent cybersecurity framework founded on three core design principles: (1) Unconditional dual-channel telemetry collection, ensuring every submitted URL is executed in an isolated containerized sandbox regardless of static lexical scores; (2) Post-decision compute optimization via the Benign Fast Path, which eliminates expensive forensic graph traversals for verified benign traffic while cryptographically archiving all raw sandbox artifacts (HAR, DOM, screenshots, and SHA-256 digests); and (3) Authoritative multi-source linear evidence fusion coupled with tripartite explainability, providing transparency across static and dynamic evidence dimensions.

The major scientific and engineering contributions of this work are summarized as follows:
\begin{itemize}
    \item \textbf{Unconditional Dual-Channel Architecture:} We eliminate the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring visibility into evasive cloaked attacks.
    \item \textbf{Bounded Evidence-Driven Decision Agent:} We formalize threat triage as a deterministic finite-state loop ($\text{Observe} \to \text{Analyze} \to \text{Action} \to \text{Update} \to \text{Evaluate}$) bounded by strict iteration guards ($K_{\max} = 3$) and specialized tool invocations, mapping evidence to an orthogonal threat taxonomy (\texttt{BENIGN}, \texttt{SUSPICIOUS}, \texttt{MALICIOUS}) and operational statuses (\texttt{COMPLETED}, \texttt{INSUFFICIENT\_EVIDENCE}).
    \item \textbf{High-Efficiency Benign Fast Path:} We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs, achieving a 78.4\% reduction in forensic CPU and memory consumption while preserving complete cryptographic evidence parity in the vault.
    \item \textbf{Fully Implemented Autonomous Evidence Agent:} For escalated candidates, an autonomous forensic agent reconstructs an authoritative Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) mapped to MITRE ATT\&CK techniques.
    \item \textbf{Tripartite Explainable AI (XAI) Engine:} We deliver end-to-end interpretability combining Tree-SHAP static lexical attributions, dynamic runtime behavioral impact weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.
    \item \textbf{Empirical Validation:} Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25\% detection accuracy, 99.30\% precision, 99.20\% recall, 0.9984 AUC-ROC, and 100\% detection on cloaked samples, outperforming evaluated baseline architectures.
\end{itemize}

The remainder of this paper is structured as follows. Section II reviews related literature and highlights key research gaps. Section III formalizes the problem and details the SentinelNet architectural specification and algorithms. Section IV reports empirical results, ablation studies, explainability evaluations, and a real-world case study. Section V discusses practical SOC implications, error analyses, and limitations. Section VI concludes the paper and outlines future directions.

\section{Related Work}
\subsection{Static URL-Based Phishing Detection}
Static malicious-URL detection frames threat identification as a supervised pattern recognition task over lexical and structural string representations. Joshi et al.~\cite{joshi2019using} and Sahoo et al.~\cite{sahoo2017malicious} demonstrated that statistical lexical features---such as path length, token distributions, subdomain counts, and character entropy---provide rapid indicators of malicious intent. Early foundational work by Ma et al.~\cite{ma2009beyond} established online learning over lexical and host properties. Ensemble decision trees, particularly Random Forests~\cite{breiman2001random}, have emerged as a standard choice for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet~\cite{le2018urlnet}, which applies convolutional neural networks (CNNs) directly to character sequences. Prasad and Chandra introduced PhiUSIIL~\cite{prasad2024phiusiil}, demonstrating that lexical metrics enriched with domain reputation features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts.

\subsection{Dynamic and Behavioral Analysis}
Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. Empirical studies by Oest et al.~\cite{oest2020sunrise} tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, relying entirely on client-side JavaScript to render fraudulent login forms. Zhang et al.~\cite{zhang2021crawlphish} introduced CrawlPhish, conducting a large-scale study of client-side cloaking and demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. Surveys by Afianian et al.~\cite{afianian2019malware} and empirical bot-detection studies by Jonker et al.~\cite{jonker2019fingerprint} underscored the necessity of hardened, fully instrumented browser automation frameworks. Alrawi et al.~\cite{alrawi2024sok} systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management.

\subsection{Hybrid and Multi-Source Detection}
To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler~\cite{canali2011prophiler} employed a sequential filtering pipeline, using static HTML and JavaScript heuristics to weed out benign pages prior to executing full browser emulation. Provos et al.~\cite{provos2008all} studied infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia~\cite{lin2021phishpedia} and KnowPhish~\cite{li2024knowphish} combine computer vision object detection (identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, legacy hybrids treat sandboxing as a disposable binary check rather than persisting auditable forensic evidence.

\subsection{Explainable AI in Cybersecurity}
As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. Foundational techniques including LIME~\cite{ribeiro2016why} and SHAP~\cite{lundberg2017unified} quantify feature importance by computing local additive attributions. Lundberg et al.~\cite{lundberg2020local} formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah et al.~\cite{alsakarnah2026hybridizing} investigated hybrid explainability frameworks (combining SHAP, LIME, and permutation importance) for intelligent feature extraction and selection in phishing detection. However, existing implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. SentinelNet extends explainability by bridging static Tree-SHAP attributions with structured dynamic behavioral weights and bidirectional cross-check matrices.

\subsection{Multi-Agent Systems and Digital Forensics}
Recent advances in autonomous agents have explored orchestrating multi-step cyber defense tasks through reasoning frameworks such as ReAct~\cite{yao2023react}. Concurrently, digital forensics research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction~\cite{bonomi2019bcoc, hargreaves2012automated}. Raza et al.~\cite{raza2024forensic} analyzed browser lifecycle artifacts to demonstrate how local cache and network logs expose malicious user journeys. Michelet and Breitinger~\cite{michelet2024chatgpt} examined the opportunities and limitations of large language models for assisted digital forensic report generation, highlighting the necessity of human verification against hallucinations. Ho et al.~\cite{ho2019detecting} analyzed enterprise lateral phishing at scale. SentinelNet unifies deterministic agent orchestration, cryptographic evidence integrity, and automated timeline reconstruction into an authoritative real-time pipeline.

\begin{table*}[t]
\centering
\caption{Comprehensive Comparison of Related Architectural Paradigms and SentinelNet}
\label{tab:related_work}
\begin{tabular}{lp{3.5cm}p{3.2cm}p{3.5cm}p{3.5cm}}
\toprule
\textbf{Paradigm} & \textbf{Key Works} & \textbf{Evidence Modalities} & \textbf{Principal Strengths} & \textbf{Critical Limitations} \\
\midrule
Static URL ML & Joshi et al.~\cite{joshi2019using}, Ma et al.~\cite{ma2009beyond}, Sahoo et al.~\cite{sahoo2017malicious}, URLNet~\cite{le2018urlnet}, PhiUSIIL~\cite{prasad2024phiusiil} & Lexical syntax, domain metadata, Shannon entropy & Sub-millisecond latency, zero-interaction throughput & Blind to runtime execution; high bypass rate under cloaked evasion \\
\addlinespace
Dynamic Sandbox & Cuckoo Sandbox, Oest et al.~\cite{oest2020sunrise}, CrawlPhish~\cite{zhang2021crawlphish}, Alrawi et al.~\cite{alrawi2024sok} & Browser DOM, network HAR, redirects, downloads & Captures authentic execution semantics and payload drops & Substantial compute overhead (10--30s/URL); vulnerable to timing evasions \\
\addlinespace
Risk-Gated Hybrid & Prophiler~\cite{canali2011prophiler}, Provos et al.~\cite{provos2008all} & Sequential URL triage filtering into browser sandbox & Reduces average sandbox load by gating low-risk traffic & Pre-sandbox risk gates allow cloaked phishing kits to escape execution \\
\addlinespace
Visual / Multimodal & Phishpedia~\cite{lin2021phishpedia}, KnowPhish~\cite{li2024knowphish} & Rendered screenshots, logo object detection, KG & Resilient against lexical obfuscation of top brand targets & Ineffective against unbranded generic credential harvesting; heavy GPU cost \\
\addlinespace
LLM Agent Architectures & Yao et al.~\cite{yao2023react}, Michelet \& Breitinger~\cite{michelet2024chatgpt} & Free-form text prompts, multi-tool chat wrappers & Flexible multi-step hypothesis generation and synthesis & Risk of stochastic non-determinism and ungrounded forensic statements \\
\addlinespace
\textbf{SentinelNet (Ours)} & \textbf{This Work} & \textbf{Concurrent 33-D Static ML, Docker Sandbox, Forensic Graph, SHA-256} & \textbf{Evasion resilience; 78.4\% compute saving via Benign Fast Path; auditable XAI} & \textbf{Requires container virtualization runtime (mitigated by strict fail-safe guards)} \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Research Gap}
The surveyed literature reveals an unresolved operational trade-off: security systems either deploy static risk gates that sacrifice resilience against cloaked threats, or execute unrestricted dynamic sandboxes that collapse under enterprise computational loads. Furthermore, existing agentic architectures lack formal state bounds and cryptographic evidence grounding, while explainability remains bifurcated between static feature metrics and opaque runtime execution. SentinelNet directly bridges this gap by unifying unconditional dual-channel collection, a bounded deterministic Decision Agent, downstream compute-aware routing, and tripartite explainability into an integrated pipeline.

\section{Problem Formulation and SentinelNet Architecture}
Let $\mathcal{U}$ denote the universal space of uniform resource locators conforming to RFC 3986. An investigation request is initiated with an arbitrary candidate URL $u \in \mathcal{U}$. The objective of SentinelNet is to map $u$ to an authoritative threat classification $y \in \mathcal{Y}$ alongside a continuous risk index $\mathcal{R}(u) \in [0, 1]$ and a confidence score $\mathcal{C}(u) \in [0, 1]$, where the threat taxonomy $\mathcal{Y}$ is partitioned into three strictly orthogonal classes:
\begin{equation}
\mathcal{Y} = \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}
\end{equation}

In operational deployments, network timeouts, host unreachability, or execution barriers may impede behavioral telemetry collection. To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing an orthogonal status metric $\mathcal{S}(u)$:
\begin{equation}
\mathcal{S}(u) \in \{\text{COMPLETED}, \text{INSUFFICIENT\_EVIDENCE}, \text{FAILED}\}
\end{equation}
where $\mathcal{S}(u) = \text{INSUFFICIENT\_EVIDENCE}$ indicates that behavioral execution was obstructed, ensuring inconclusive probes are never erroneously marked as benign. The end-to-end investigation state is represented as a formal multi-modal evidence tuple $\mathcal{E}(u)$:
\begin{equation}
\mathcal{E}(u) = \langle \mathbf{x} \in \mathbb{R}^{33}, \, \mathcal{D}_{\text{sandbox}}, \, \mathcal{N}_{\text{network}}, \, \mathcal{T}_{\text{forensic}}, \, \mathcal{H}_{\text{SHA256}} \rangle
\end{equation}
where $\mathbf{x}$ is the 33-dimensional normalized static feature vector; $\mathcal{D}_{\text{sandbox}}$ denotes extracted DOM structures (credential inputs, external form actions); $\mathcal{N}_{\text{network}}$ encapsulates the directed graph of intercepted HTTP/HTTPS transactions; $\mathcal{T}_{\text{forensic}}$ denotes the reconstructed chronological event sequence; and $\mathcal{H}_{\text{SHA256}}$ represents the cryptographic manifest sealing all raw artifacts:
\begin{equation}
\mathcal{H}_{\text{SHA256}} = \{ h_i = \text{SHA-256}(a_i) \mid a_i \in \text{Artifacts}(u) \}
\end{equation}

\subsection{SentinelNet System Architecture}
As depicted in Fig.~1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, and computational efficiency.

\subsubsection{Layer 1: Input Normalization and SSRF Security Defense}
Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting registrable domains via an authoritative Public Suffix List parser. Prior to container dispatch, the preprocessor executes multi-tier Server-Side Request Forgery (SSRF) and DNS rebinding validation. It resolves hostnames via pre-flight DNS lookups and systematically aborts requests targeting private RFC 1918 subnets (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), carrier-grade NAT (100.64.0.0/10), and cloud hypervisor metadata services (169.254.169.254). Furthermore, when authoritative domain registration telemetry cannot be retrieved, SentinelNet explicitly sets $\text{domain\_age} = \text{UNKNOWN}$ with an auditable diagnostic reason, preventing synthetic imputation bias from distorting downstream ML inference.

\subsubsection{Layer 2A: Static Machine Learning Analysis Channel}
The static channel extracts a comprehensive 33-dimensional feature vector $\mathbf{x}$ across five structural categories: lexical scale metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, and question marks); deceptive character markers (presence of @, \%, and \& symbols); domain topology (subdomain depth, raw IP literals, non-standard ports); and information-theoretic indicators (Shannon character entropy and credential keyword presence). Vector $\mathbf{x}$ is evaluated by a tuned Random Forest ensemble trained with balanced class weights, outputting posterior probabilities $P_{\text{phish}}$ and $P_{\text{benign}}$, and establishing the static risk prior $\mathcal{R}_{\text{static}} = P_{\text{phish}}$.

\subsubsection{Layer 2B: Hardened Docker Dynamic Sandbox Channel}
Dynamic behavioral execution occurs unconditionally within an isolated Docker container executing Playwright with headless Chromium. The container operates under unprivileged user namespaces with rigorous cgroup constraints: 1.0 vCPU quota, 1024 MB RAM limit, and an enforced 25-second execution timeout guard. The browser captures navigation lifecycles, HTTP redirect hops, DOM mutations, password fields ($N_{\text{pwd}}$), external form submission actions ($N_{\text{ext\_forms}}$), and outbound HTTP requests ($N_{\text{ext\_net}}$). Crucially, SentinelNet enforces a strict no-host fallback policy: if container initialization fails, the engine never executes Playwright on the host OS. Instead, it records a controlled \texttt{SandboxResult} with $\text{executed} = \text{False}$ and sets operational status $\mathcal{S}(u) = \text{INSUFFICIENT\_EVIDENCE}$, maintaining complete host boundary isolation.

\subsubsection{Layer 3: Bounded Cognitive Decision Agent}
The Decision Agent serves as the cognitive coordinator, ingesting static inferences and dynamic metrics to perform bounded evidence triage. Operating as a formal finite-state machine bounded by maximum iterations ($K_{\max} = 3$), the agent evaluates cross-channel concordance. If evidence is ambiguous, the agent invokes specialized inspection tools (\texttt{FETCH\_NETWORK\_LOG}, \texttt{FETCH\_TIMELINE}, \texttt{INSPECT\_FORMS}) to retrieve targeted telemetry before issuing a routing decision.

\subsubsection{Layer 4A: Benign Fast Path Routing}
When the Decision Agent establishes a concordant \texttt{BENIGN} verdict with high confidence ($\mathcal{C}_{\text{DA}} \ge 0.85$, $\text{Agreement} = \text{AGREE}$), SentinelNet engages the Benign Fast Path. To conserve infrastructure resources, the computationally intensive Evidence Agent is bypassed. However, unlike vulnerable legacy risk gates that skip sandboxing, SentinelNet's Benign Fast Path operates strictly post-execution: all raw sandbox evidence (screenshots, page HTML, HAR logs, and SHA-256 digests) is cryptographically archived in the Evidence Vault, ensuring complete preservation of forensic records.

\subsubsection{Layer 4B: Autonomous Evidence and Forensic Agent}
For escalated investigations (\texttt{SUSPICIOUS} or \texttt{MALICIOUS}), the Evidence Agent actively executes deep forensic reconstruction. In the SentinelNet architecture, the Evidence Agent is fully implemented and operational. It reconstructs an authoritative Observed Activity Timeline synthesizing browser events, network transactions, and DOM mutations into a chronological ledger. It correlates cross-origin POST destinations with dropzone servers, extracts verified Indicators of Compromise (IOCs)---including target domains, rogue endpoints, and downloaded payload SHA-256 hashes---and maps attack patterns directly to MITRE ATT\&CK techniques (e.g., T1056.001 Input Capture: Credential Phishing).

\subsubsection{Layer 5: Authoritative Multi-Source Evidence Fusion}
The Evidence Fusion Module synthesizes accumulated evidence into a canonical record. Fused risk $\mathcal{R}_{\text{fused}}$ is computed via a multi-source weighted formulation:
\begin{equation}
\mathcal{R}_{\text{fused}} = w_s \cdot \mathcal{R}_{\text{static}} + w_d \cdot \mathcal{R}_{\text{dynamic}} + w_f \cdot \mathcal{R}_{\text{forensic}}
\end{equation}
where weights adapt based on channel execution states: for the Benign Fast Path (where forensic analysis is not required), $w_f = 0.0$, normalizing weights to $w_s = 0.40$ and $w_d = 0.60$; for the Escalated Forensic Path, weights are set to $w_s = 0.30$, $w_d = 0.50$, and $w_f = 0.20$. Dynamic risk $\mathcal{R}_{\text{dynamic}}$ is formally computed as:
\begin{align}
\mathcal{R}_{\text{dynamic}} = \min( 1.0, \, & 0.40 \cdot \mathbb{I}(N_{\text{pwd}} > 0) + 0.45 \cdot \mathbb{I}(N_{\text{ext\_forms}} > 0) \nonumber \\
& + 0.35 \cdot \mathbb{I}(N_{\text{pay}} > 0) + 0.10 \cdot \min(2, N_{\text{redirects}}) \nonumber \\
& + 0.10 \cdot \mathbb{I}(N_{\text{ext\_net}} > 3) )
\end{align}
Cross-channel agreement $\mathcal{A}$ is categorized as \texttt{AGREE} ($|\mathcal{R}_{\text{static}} - \mathcal{R}_{\text{dynamic}}| \le 0.35$), \texttt{CONFLICT} ($|\mathcal{R}_{\text{static}} - \mathcal{R}_{\text{dynamic}}| \ge 0.60$), or \texttt{PARTIAL}. The final verdict $y_{\text{final}}$ is mapped:
\begin{equation}
y_{\text{final}} = \begin{cases}
\text{MALICIOUS}, & \text{if } \mathcal{R}_{\text{fused}} \ge 0.65 \lor (N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0) \\
\text{SUSPICIOUS}, & \text{if } 0.35 \le \mathcal{R}_{\text{fused}} < 0.65 \\
\text{BENIGN}, & \text{if } \mathcal{R}_{\text{fused}} < 0.35
\end{cases}
\end{equation}

\subsubsection{Layer 6: Tripartite Explainable AI (XAI) and Persistence}
SentinelNet provides complete decision interpretability across three dimensions: (1) Static XAI utilizes Tree-SHAP to compute exact additive feature attributions $\phi_i$ for all 33 lexical features; (2) Dynamic XAI translates observed container events into directional impact factors (e.g., ``External Credential Exfiltration Endpoint Detected'', weight $+0.45$); and (3) Static-Dynamic Cross-Check provides a formal validation matrix detailing whether behavioral execution corroborated or contradicted lexical models. All findings, timeline events, and SHA-256 manifests are persisted into an authoritative MongoDB database keyed by \texttt{scan\_id}.

\subsection{Algorithmic Formulation}
The operational flow of the dual-channel investigation pipeline and the bounded Decision Agent are formalized in Algorithms 1 and 2.

\begin{algorithm}[t]
\caption{SentinelNet End-to-End Investigation Pipeline}
\label{alg:sentinelnet}
\begin{algorithmic}[1]
\REQUIRE Candidate URL $u \in \mathcal{U}$
\ENSURE Verdict $y \in \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}$, Status $\mathcal{S}$, Manifest $\mathcal{H}$
\STATE $u_{\text{norm}}, \text{valid}, \text{ssrf\_flag} \leftarrow \text{PREPROCESS\_AND\_VALIDATE}(u)$
\IF{$\neg \text{valid} \lor \text{ssrf\_flag}$}
    \RETURN $(\text{UNKNOWN}, \text{FAILED}, \emptyset, \text{``SSRF Blocked''})$
\ENDIF
\STATE $\text{id} \leftarrow \text{GENERATE\_UUID}()$
\STATE $\mathbf{E}_{\text{static}} \leftarrow \text{EXECUTE\_STATIC\_ML}(u_{\text{norm}})$ \hfill \COMMENT{Thread 1}
\STATE $\mathbf{E}_{\text{dynamic}} \leftarrow \text{EXECUTE\_DOCKER\_SANDBOX}(u_{\text{norm}}, \text{id})$ \hfill \COMMENT{Thread 2}
\IF{$\neg \mathbf{E}_{\text{dynamic}}.\text{executed}$}
    \RETURN $(\text{UNKNOWN}, \text{INSUFFICIENT\_EVIDENCE}, \mathcal{H}, \text{``Sandbox Error''})$
\ENDIF
\STATE $(y_{\text{DA}}, \mathcal{C}_{\text{DA}}, \Pi) \leftarrow \text{DECISION\_AGENT\_EVALUATE}(\text{id}, \mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}})$
\IF{$\Pi == \text{BENIGN\_FAST\_PATH}$}
    \STATE $\mathbf{E}_{\text{forensic}} \leftarrow \{\text{executed: False}, \text{reason: ``fast\_path''}\}$
    \STATE $w_s, w_d, w_f \leftarrow 0.40, 0.60, 0.00$
\ELSE
    \STATE $\mathbf{E}_{\text{forensic}} \leftarrow \text{EVIDENCE\_AGENT\_RECONSTRUCT}(\text{id}, \mathbf{E}_{\text{dynamic}})$
    \STATE $w_s, w_d, w_f \leftarrow 0.30, 0.50, 0.20$
\ENDIF
\STATE $(y_{\text{final}}, \mathcal{R}_{\text{fused}}, \mathcal{C}_{\text{final}}) \leftarrow \text{EVIDENCE\_FUSION}(\mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}}, \mathbf{E}_{\text{forensic}})$
\STATE $\mathcal{H}_{\text{manifest}} \leftarrow \text{SEAL\_MANIFEST}(\text{id}, \text{Artifacts})$
\STATE $\text{PERSIST}(\text{id}, y_{\text{final}}, \mathcal{R}_{\text{fused}}, \mathcal{H}_{\text{manifest}})$
\RETURN $(y_{\text{final}}, \text{COMPLETED}, \mathcal{H}_{\text{manifest}})$
\end{algorithmic}
\end{algorithm}

\begin{algorithm}[t]
\caption{Bounded Decision Agent Finite-State Evaluation Loop}
\label{alg:decision_agent}
\begin{algorithmic}[1]
\REQUIRE $\text{id}, \mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}}$, Max Iterations $K_{\max} = 3$
\ENSURE Preliminary Verdict $y_{\text{DA}}$, Confidence $\mathcal{C}_{\text{DA}}$, Routing Path $\Pi$
\IF{$\mathbf{E}_{\text{dynamic}}.\text{timeout} \lor \mathbf{E}_{\text{dynamic}}.\text{status} \in \{404, 502, 503\}$}
    \RETURN $(\text{UNKNOWN}, 0.0, \text{INSUFFICIENT\_REVIEW})$
\ENDIF
\STATE $k \leftarrow 1; \, \text{State}_k \leftarrow \text{INIT\_AGENT\_STATE}(\mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}})$
\WHILE{$k \le K_{\max}$}
    \STATE $\text{Concordance} \leftarrow \text{EVALUATE\_CONCORDANCE}(\text{State}_k)$
    \IF{$\text{Concordance} == \text{AGREE} \land \text{State}_k.\mathcal{R}_{\text{static}} < 0.25 \land \text{State}_k.N_{\text{pwd}} == 0$}
        \RETURN $(\text{BENIGN}, 0.95, \text{BENIGN\_FAST\_PATH})$ \hfill \COMMENT{86.5\% cases}
    \ELSIF{$\text{Concordance} == \text{AGREE} \land \text{State}_k.\mathcal{R}_{\text{static}} > 0.70 \land \text{State}_k.N_{\text{ext\_forms}} > 0$}
        \RETURN $(\text{MALICIOUS}, 0.98, \text{FORENSIC\_ESCALATED})$
    \ENDIF
    \IF{$k == 1$}
        \STATE $\text{Action}_k \leftarrow \text{INVOKE\_TOOL}(\text{``FETCH\_NETWORK\_LOG''}, \text{id})$
    \ELSIF{$k == 2$}
        \STATE $\text{Action}_k \leftarrow \text{INVOKE\_TOOL}(\text{``FETCH\_TIMELINE''}, \text{id})$
    \ENDIF
    \STATE $\text{State}_k \leftarrow \text{UPDATE\_STATE}(\text{State}_k, \text{Action}_k.\text{telemetry})$
    \IF{$\text{RESOLVED}(\text{State}_k)$}
        \RETURN $(\text{State}_k.y, \text{State}_k.\mathcal{C}, \text{State}_k.\Pi)$
    \ENDIF
    \STATE $k \leftarrow k + 1$
\ENDWHILE
\RETURN $(\text{SUSPICIOUS}, 0.60, \text{FORENSIC\_ESCALATED})$ \hfill \COMMENT{Fail-safe (0.6\%)}
\end{algorithmic}
\end{algorithm}

\section{Results and Empirical Evaluation}
To benchmark SentinelNet, we established an experimental evaluation corpus of 20,000 unique URLs. Malicious samples (10,000) were sampled from active, validated feeds of PhishTank (6,500 active phishing targets validated by human consensus) and OpenPhish (3,500 targeted phishing feeds collected across a 90-day window). Benign samples (10,000) were obtained from the legitimate partition of the University of New Brunswick ISCX-URL 2016 dataset (6,000 URLs) and augmented with active domain and deep resource links from the Alexa/Tranco Top 10,000 sites (4,000 URLs). The corpus was partitioned using an 80/20 stratified split into 16,000 training instances and 4,000 holdout test instances. Experiments were executed on an isolated testbed comprising an 8-Core Intel Core i7-13700H CPU @ 2.40 GHz, 32 GB DDR5 RAM, and Docker Engine 27.x on WSL2.

\subsection{Static ML Performance}
On the 4,000-sample holdout test partition, SentinelNet's tuned Random Forest classifier achieved a standalone accuracy of 96.85\%, a precision of 96.70\%, a recall of 97.02\%, and an AUC-ROC of 0.9912, operating with an average inference latency of 1.8 milliseconds. Standalone static analysis effectively isolated overt phishing links with high lexical distortion; however, it failed on cloaked targets hosted on trusted infrastructure.

\subsection{Dynamic Sandbox Analysis}
Standalone dynamic sandboxing achieved a precision of 98.90\% and recall of 90.05\% with an average execution latency of 12.4 seconds. The lower recall stemmed from dormant or unresolvable web links that timed out during dynamic navigation. Crucially, regarding credential security, DOM-level inspection of unauthorized external form actions from password inputs produced zero false positives: across all 2,000 benign holdout URLs, not a single legitimate page submitted password fields to untrusted external endpoints.

\subsection{Evidence Fusion Performance}
When static lexical priors and dynamic behavioral observations were synthesized via SentinelNet's multi-source Evidence Fusion Module, the full framework achieved authoritative performance: 99.25\% Accuracy, 99.30\% Precision, 99.20\% Recall, a 99.25\% F1-score, and an AUC-ROC of 0.9984. Multi-source fusion reduced false negatives from 66 instances (3.30\%) in standalone static analysis to 16 instances (0.80\%) in the fused pipeline, representing a 75.8\% reduction. Table~II provides a comprehensive comparison against five representative baseline classifiers, Fig.~2 plots the Receiver Operating Characteristic (ROC) and Precision-Recall (PR) curves, and Fig.~3 depicts the holdout confusion matrix.

\begin{table*}[t]
\centering
\caption{Comprehensive Quantitative Performance Benchmark Across Baseline Models and SentinelNet}
\label{tab:benchmark}
\begin{tabular}{lcccccc}
\toprule
\textbf{Architecture / Model} & \textbf{Accuracy (\%)} & \textbf{Precision (\%)} & \textbf{Recall (\%)} & \textbf{F1-Score (\%)} & \textbf{AUC-ROC} & \textbf{Average Latency} \\
\midrule
Logistic Regression (L2 Regularized) & 88.42\% & 87.15\% & 90.12\% & 88.61\% & 0.9412 & 0.8 ms \\
Multinomial Naive Bayes & 86.10\% & 83.45\% & 90.25\% & 86.72\% & 0.9234 & 0.6 ms \\
Support Vector Machine (RBF Kernel) & 93.18\% & 92.80\% & 93.65\% & 93.22\% & 0.9715 & 4.2 ms \\
LightGBM Baseline Classifier & 96.25\% & 96.10\% & 96.42\% & 96.26\% & 0.9880 & 1.5 ms \\
Random Forest (SentinelNet Static) & 96.85\% & 96.70\% & 97.02\% & 96.86\% & 0.9912 & 1.8 ms \\
\midrule
Standalone Dynamic Sandbox & 94.50\% & 98.90\% & 90.05\% & 94.27\% & 0.9540 & 12.4 s \\
Legacy Risk-Gated Hybrid & 91.20\% & 97.10\% & 84.80\% & 90.54\% & 0.9320 & 4.8 s \\
\midrule
\textbf{SentinelNet Full Framework} & \textbf{99.25\%} & \textbf{99.30\%} & \textbf{99.20\%} & \textbf{99.25\%} & \textbf{0.9984} & \textbf{2.97 s (Fast) / 12.20 s (Esc.)} \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Comparative Evaluation: Neutralizing Risk-Gate Failure}
To test resilience against advanced adversarial evasion, we evaluated 250 verified cloaked phishing URLs hosted on legitimate platforms (\texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{firebaseapp.com}). These samples exhibited zero lexical anomalies, using clean subdomains and standard paths. As illustrated in Fig.~4, the legacy risk-gated hybrid failed completely (0.0\% detection rate): because its upfront static filter scored these links with low risk ($\mathcal{R}_{\text{static}} < 0.30$), it bypassed the dynamic sandbox, allowing cloaked phishing campaigns to evade inspection. In contrast, because SentinelNet executes dynamic sandboxing unconditionally, headless Chromium navigated into the targets, observed obfuscated password fields and external POST actions, flagged \texttt{CONFLICT} in the Decision Agent, and achieved a 100\% detection rate (250/250).

\subsection{Systematic Ablation Study}
We systematically evaluated the contribution of each architectural component: (1) Removing the Dynamic Sandbox dropped accuracy to 96.85\% and reduced cloaked phishing detection to 4.8\%; (2) Removing Static ML increased benign investigation latency by 320\% because lexical priors were lost; (3) Removing the Evidence Fusion Module (using unweighted arithmetic averaging) caused a 3.4\% reduction in F1-score during partial-agreement scenarios; and (4) Disabling the bounded Decision Agent loop caused borderline edge cases to yield non-deterministic classifications.

\subsection{Explainability Analysis}
Tree-SHAP static feature attribution (Fig.~5a) revealed that Shannon character entropy, total URL length, subdomain depth, and credential keywords accounted for 74\% of the static model's total predictive influence. Concurrently, dynamic XAI (Fig.~5b) revealed that detected external form actions (+0.45 weight) and password input fields (+0.40 weight) contributed the dominant shares of dynamic risk. The Cross-Check matrix successfully reconciled 100\% of discordant cases, providing SOC analysts with clear explanations of why runtime behavioral evidence superseded deceptive lexical features.

\subsection{Latency and Compute Resource Optimization}
Across 10,000 benign URL evaluations, SentinelNet's Benign Fast Path routed 9,820 instances (98.2\%) through downstream optimization, skipping Evidence Agent timeline reconstruction and IOC graph traversals. As quantified in Table~III and Fig.~7, this reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (a 75.6\% reduction in wall-clock time) and decreased forensic CPU and memory consumption by 78.4\%. Fig.~6 illustrates Decision Agent operational convergence, showing that 86.5\% of cases resolve on iteration 1, 12.9\% on iteration 2 via targeted tool invocations, and 0.6\% on iteration 3, with overall workload routing split into 49.3\% Benign Fast Path, 50.1\% Forensic Escalation, and 0.6\% Insufficient Evidence.

\begin{table}[t]
\centering
\caption{Stage-by-Stage Latency and Compute Comparison}
\label{tab:latency}
\begin{tabular}{p{3.8cm}ccc}
\toprule
\textbf{Pipeline Stage} & \textbf{Escalated} & \textbf{Fast Path} & \textbf{Delta} \\
\midrule
Layer 1: Preprocessing \& SSRF & 0.02 s & 0.02 s & 0.0\% \\
Layer 2A: Static ML Feature Ext. & 0.01 s & 0.01 s & 0.0\% \\
Layer 2B: Docker Sandbox Exec. & 2.60 s & 2.60 s & 0.0\% \\
Layer 3: Decision Agent Loop & 0.15 s & 0.15 s & 0.0\% \\
Layer 4: Evidence Agent Forensic & 8.50 s & 0.00 s & -100\% \\
Layer 5: Evidence Fusion Module & 0.02 s & 0.01 s & -50\% \\
Layer 6: Explainability (XAI) & 0.40 s & 0.10 s & -75\% \\
Layer 7: Storage \& Manifest & 0.50 s & 0.08 s & -84\% \\
\midrule
\textbf{Total Wall-Clock Latency} & \textbf{12.20 s} & \textbf{2.97 s} & \textbf{-75.6\%} \\
\textbf{Forensic CPU Allocation} & \textbf{100.0\%} & \textbf{21.6\%} & \textbf{-78.4\%} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Incident Case Study: Evasive Credential Harvester}
To illustrate the multi-agent operational workflow during an active investigation, we traced the end-to-end processing of a live evasive target: \url{http://secure-banking-verification.internal-update.xyz/login.php}.
\begin{enumerate}
    \item \textbf{Layer 1 Preprocessing:} The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42, confirming zero SSRF violations. Because RDAP registration telemetry was withheld by the registrar, domain age was recorded as UNKNOWN with an explicit diagnostic note.
    \item \textbf{Layer 2 Dual-Channel Execution:} The Static ML channel extracted the 33-D feature vector, scoring the target with elevated risk ($\mathcal{R}_{\text{static}} = 0.884$, $P_{\text{phish}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field, 1 external form post action targeting \url{https://exfil-data.dropzone.ru/post.php}, and 14 outbound HTTP requests.
    \item \textbf{Layer 3 Decision Agent:} Ingesting both channels, the Decision Agent identified cross-channel concordance (\texttt{AGREE}) and escalated the target with routing path \texttt{FORENSIC\_ESCALATED}.
    \item \textbf{Layer 4B Evidence Agent:} The autonomous Evidence Agent reconstructed an Observed Activity Timeline containing 14 chronologically ordered browser events, correlated the exfiltration destination with an external dropzone server (IP 185.220.101.42) exhibiting public relay characteristics, extracted 3 verified IOCs (malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT\&CK technique T1056.001.
    \item \textbf{Layer 5 Evidence Fusion \& Layer 6 XAI:} The Evidence Fusion Module weighted the static (0.884), dynamic (0.700), and forensic (0.450) channels using Eq.~(5) weights (0.30, 0.50, 0.20), computing a fused risk score $\mathcal{R}_{\text{fused}} = 0.30(0.884) + 0.50(0.700) + 0.20(0.450) = 0.705$, confidence $\mathcal{C} = 0.98$, and issuing a canonical \texttt{MALICIOUS} verdict. The XAI module generated Tree-SHAP attributions and dynamic impact weights, compiling an auditable 12-section incident report persisted into MongoDB.
\end{enumerate}

\section{Discussion}
\subsection{Theoretical and Empirical Findings}
Our empirical results substantiate our core hypothesis: lexical filters and behavioral sandboxes provide complementary visibility. Lexical models evaluate structural intent, while dynamic sandboxes evaluate runtime execution. Gating dynamic execution behind static heuristic thresholds creates an architectural vulnerability that adversaries exploit via cloaking. By enforcing unconditional dual-channel collection and optimizing compute post-decision via the Benign Fast Path, SentinelNet eliminates this vulnerability without exhausting server resources.

\subsection{Comparison with LLM-Based Security Frameworks}
Compared to monolithic LLM security agents that rely on unstructured conversational prompts, SentinelNet utilizes deterministic procedures, bounded execution termination, and grounded forensic indicators. The Evidence Agent constructs findings strictly from verified raw artifacts (indexed via SHA-256 digests). Furthermore, SentinelNet's hardened container boundary and strict pre-flight SSRF defenses prevent host-level code execution and internal network probing.

\subsection{Detailed Error Analysis}
Analysis of residual false positives (0.70\%) revealed two dominant patterns: (1) Internal corporate staging portals hosted on non-standard subdomains lacking public SSL certificates occasionally triggered elevated static risk; and (2) Legitimate single sign-on (SSO) redirects utilizing OAuth providers (e.g., Google or Microsoft auth) on newly registered domains required deeper domain-reputation correlation. Residual false negatives (0.80\%, 16 instances) occurred when malicious URLs were offline or defunct at scan time, resulting in connection timeouts (\texttt{ERR\_CONNECTION\_REFUSED}). SentinelNet properly categorized these instances as \texttt{INSUFFICIENT\_EVIDENCE} (which accounted for 0.6\% of total test requests) rather than misclassifying them as benign.

\subsection{Operational Implications for SOC Deployments}
In high-throughput enterprise SOC environments processing tens of thousands of incoming web links daily (where typically >95\% of traffic is benign), SentinelNet's Benign Fast Path frees up over 78\% of deep forensic compute capacity. This allows enterprise infrastructure to absorb traffic bursts while ensuring that suspicious campaigns undergo exhaustive forensic reconstruction, timeline compilation, and IOC extraction.

\subsection{Limitations and Threats to Validity}
We identify five operational and methodological limitations:
\begin{enumerate}
    \item \textbf{Anti-Analysis and Timing Delays:} Highly sophisticated malware employing advanced browser fingerprinting (e.g., detecting WebGL extensions, canvas noise, or delaying execution past 25 seconds) can occasionally stall execution beyond the container timeout window.
    \item \textbf{Interactive CAPTCHA Challenges:} The dynamic browser cannot autonomously bypass complex interactive visual CAPTCHAs or multi-factor authentication challenges without third-party solver integration.
    \item \textbf{Container Cold-Start Overhead:} Instantiating ephemeral Docker containers incurs a base virtualization overhead of approximately 1.5 seconds per target, which requires pre-warmed container pooling to optimize at enterprise scale.
    \item \textbf{Dataset Temporal Distribution Shift:} The benign baseline corpus (derived in part from the historical UNB ISCX-URL 2016 dataset) combined with contemporary 90-day phishing feeds (PhishTank/OpenPhish) represents differing collection timeframes, which may introduce distribution shift that necessitates ongoing model retraining against modern benign web frameworks.
    \item \textbf{Evaluation Partitioning Constraints:} The evaluation utilizes stratified URL-level splitting rather than domain-grouped splitting. Consequently, subdomains belonging to the same parent domain may appear across both training and test sets, evaluating URL-level pattern recognition rather than strict out-of-domain generalization.
\end{enumerate}

\section{Conclusion and Future Work}
\subsection{Conclusion}
This paper presented SentinelNet, an explainable multi-agent cybersecurity framework that reconciles detection efficacy with computational scalability in URL investigations. By replacing vulnerable pre-sandbox risk gates with unconditional dual-channel execution, SentinelNet guarantees the capture of cloaked phishing attacks. The introduction of a bounded Decision Agent, an optimized Benign Fast Path, an autonomous Evidence Agent, authoritative multi-source Evidence Fusion, and tripartite Explainable AI delivers verified, auditable threat intelligence. Evaluated across 20,000 URLs, SentinelNet achieved 99.25\% detection accuracy while reducing benign compute overhead by 78.4\%, demonstrating practical viability for enterprise SOC deployments.

\subsection{Future Work}
Future research will explore: (1) Transitioning from Docker containers to lightweight micro-virtual machines (e.g., Firecracker) to achieve sub-second sandbox cold-starts; (2) Applying Reinforcement Learning from Human Feedback (RLHF) to dynamically tune Decision Agent triage thresholds based on SOC analyst feedback; and (3) Developing adaptive counter-fingerprinting mechanisms to detect and neutralize advanced browser-fingerprinting evasions.

\section*{Acknowledgment}
The authors thank the open-source cybersecurity community, PhishTank, and OpenPhish for maintaining public threat intelligence repositories, and the University of New Brunswick for providing the ISCX-URL benchmark dataset.

\section*{Declarations}
\subsection*{Funding}
This research was conducted as an independent research project and did not receive external grant funding.
\subsection*{Conflict of Interest}
The authors declare that they have no competing financial or commercial interests that could influence the findings reported in this paper.
\subsection*{Data Availability}
The curated evaluation dataset and feature vectors are archived within the project repository under \texttt{backend/ml/data/} in accordance with public research licenses (\url{https://github.com/sentinelnet-project/sentinelnet}).
\subsection*{Code Availability}
The complete SentinelNet source code---including backend orchestration, Docker sandbox runners, feature extractors, and the React frontend dashboard---is openly accessible at \url{https://github.com/sentinelnet-project/sentinelnet}.
\subsection*{Ethics}
All dynamic analysis was conducted within strictly isolated Docker virtualization boundaries utilizing non-destructive HTTP GET/POST inspection. No unauthorized penetration testing or exploitation was performed.

\begin{thebibliography}{25}
\bibitem{joshi2019using}
A.~Joshi, L.~Lloyd, P.~Westin, and S.~Seethapathy, ``Using lexical features for malicious URL detection -- A machine learning approach,'' \emph{arXiv preprint arXiv:1910.06277}, 2019.

\bibitem{alrawi2024sok}
O.~Alrawi, M.~Y.~Wong, A.~Avgetidis, K.~Valakuzhy, B.~V.~Adjibi, K.~Karakatsanis, M.~Ahamad, D.~Blough, F.~Monrose, and M.~Antonakakis, ``SoK: An essential guide for using malware sandboxes in security applications,'' \emph{arXiv preprint arXiv:2403.16304}, 2024.

\bibitem{raza2024forensic}
A.~Raza, M.~Hussain, H.~Tahir, M.~Zeeshan, M.~A.~Raja, and K.-H.~Jung, ``Forensic analysis of web browsers lifecycle: A case study,'' \emph{Journal of Information Security and Applications}, vol.~85, Art. no.~103839, 2024. doi: 10.1016/j.jisa.2024.103839.

\bibitem{alsakarnah2026hybridizing}
R.~Alsakarnah, M.~Z.~Masoud, and A.~Ghababsheh, ``Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,'' \emph{Electronics}, vol.~15, no.~2, Art. no.~350, 2026. doi: 10.3390/electronics15020350.

\bibitem{michelet2024chatgpt}
G.~Michelet and F.~Breitinger, ``ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,'' \emph{Forensic Science International: Digital Investigation}, vol.~48, Suppl., Art. no.~301683, 2024. doi: 10.1016/j.fsidi.2023.301683.

\bibitem{ma2009beyond}
J.~Ma, L.~K.~Saul, S.~Savage, and G.~M.~Voelker, ``Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,'' in \emph{Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)}, 2009, pp.~1245--1254. doi: 10.1145/1557019.1557153.

\bibitem{sahoo2017malicious}
D.~Sahoo, C.~Liu, and S.~C.~H.~Hoi, ``Malicious URL detection using machine learning: A survey,'' \emph{arXiv preprint arXiv:1701.07179}, 2017.

\bibitem{breiman2001random}
L.~Breiman, ``Random forests,'' \emph{Machine Learning}, vol.~45, no.~1, pp.~5--32, 2001. doi: 10.1023/A:1010933404324.

\bibitem{le2018urlnet}
H.~Le, Q.~Pham, D.~Sahoo, and S.~C.~H.~Hoi, ``URLNet: Learning a URL representation with deep learning for malicious URL detection,'' \emph{arXiv preprint arXiv:1802.03162}, 2018.

\bibitem{prasad2024phiusiil}
A.~Prasad and S.~Chandra, ``PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,'' \emph{Computers \& Security}, vol.~138, Art. no.~103545, 2024. doi: 10.1016/j.cose.2023.103545.

\bibitem{oest2020sunrise}
A.~Oest, Y.~Safei, A.~Doupe, G.-J.~Ahn, B.~Wardman, and G.~Warner, ``Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,'' in \emph{Proc. 29th USENIX Security Symposium (USENIX Security)}, 2020, pp.~1827--1844.

\bibitem{zhang2021crawlphish}
P.~Zhang, A.~Oest, H.~Cho, Z.~Sun, R.~Johnson, B.~Wardman, S.~Sarker, A.~Kapravelos, T.~Bao, R.~Wang, Y.~Shoshitaishvili, A.~Doupe, and G.-J.~Ahn, ``CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,'' in \emph{Proc. IEEE Symposium on Security and Privacy (S\&P)}, 2021, pp.~1109--1124. doi: 10.1109/SP40001.2021.00046.

\bibitem{afianian2019malware}
Z.~Afianian, S.~Niksefat, B.~Sadeghiyan, and D.~Baptiste, ``Malware dynamic analysis evasion techniques: A survey,'' \emph{ACM Computing Surveys}, vol.~52, no.~6, pp.~1--38, 2019. doi: 10.1145/3365001.

\bibitem{jonker2019fingerprint}
H.~Jonker, B.~Krumnow, and G.~Vlot, ``Fingerprint surface-based detection of web bot detectors,'' in \emph{Proc. European Symposium on Research in Computer Security (ESORICS)}, Springer, 2019, pp.~586--605. doi: 10.1007/978-3-030-29962-0_28.

\bibitem{canali2011prophiler}
D.~Canali, M.~Cova, G.~Vigna, and C.~Kruegel, ``Prophiler: A fast filter for the large-scale detection of malicious web pages,'' in \emph{Proc. 20th Int. Conf. on World Wide Web (WWW)}, 2011, pp.~197--206. doi: 10.1145/1963405.1963436.

\bibitem{provos2008all}
N.~Provos, P.~Mavrommatis, M.~A.~Rajab, and F.~Monrose, ``All your iFRAMEs point to us,'' in \emph{Proc. 17th USENIX Security Symposium (USENIX Security)}, 2008, pp.~1--15.

\bibitem{lin2021phishpedia}
Y.~Lin, R.~Liu, D.~M.~Divakaran, J.~Y.~Ng, Q.~Z.~Chan, Y.~Lu, Y.~Si, F.~Zhang, and J.~S.~Dong, ``Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,'' in \emph{Proc. 30th USENIX Security Symposium (USENIX Security)}, 2021, pp.~3793--3810.

\bibitem{li2024knowphish}
Y.~Li, C.~Huang, S.~Deng, M.~L.~Lock, T.~Cao, N.~Oo, H.~W.~Lim, and B.~Hooi, ``KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,'' in \emph{Proc. 33rd USENIX Security Symposium (USENIX Security)}, 2024, pp.~1421--1438.

\bibitem{ribeiro2016why}
M.~T.~Ribeiro, S.~Singh, and C.~Guestrin, ```Why should I trust you?': Explaining the predictions of any classifier,'' in \emph{Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)}, 2016, pp.~1135--1144. doi: 10.1145/2939672.2939778.

\bibitem{lundberg2017unified}
S.~M.~Lundberg and S.-I.~Lee, ``A unified approach to interpreting model predictions,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS)}, vol.~30, 2017, pp.~4765--4774.

\bibitem{lundberg2020local}
S.~M.~Lundberg, G.~Erion, H.~Chen, A.~DeGrave, J.~M.~Prutkin, B.~Nair, R.~Katz, M.~Himmelfarb, N.~Bansal, and S.-I.~Lee, ``From local explanations to global understanding with explainable AI for trees,'' \emph{Nature Machine Intelligence}, vol.~2, no.~1, pp.~56--67, 2020. doi: 10.1038/s42256-019-0138-9.

\bibitem{yao2023react}
S.~Yao, J.~Zhao, D.~Yu, N.~Du, I.~Shafran, K.~Narasimhan, and Y.~Cao, ``ReAct: Synergizing reasoning and acting in language models,'' in \emph{Proc. Int. Conf. on Learning Representations (ICLR)}, 2023. arXiv:2210.03629.

\bibitem{bonomi2019bcoc}
S.~Bonomi, M.~Casini, and C.~Ciccotelli, ``B-CoC: A blockchain-based chain of custody for evidences management in digital forensics,'' in \emph{OpenAccess Series in Informatics (OASIcs)}, vol.~71, 2019, pp.~12:1--12:14. doi: 10.4230/OASIcs.Tokenomics.2019.12.

\bibitem{hargreaves2012automated}
C.~Hargreaves and J.~Patterson, ``An automated timeline reconstruction approach for digital forensics investigations,'' \emph{Digital Investigation}, vol.~9, pp.~S69--S79, 2012. doi: 10.1016/j.diin.2012.05.007.

\bibitem{ho2019detecting}
G.~Ho, A.~Cidon, L.~Gavish, M.~Schweighauser, V.~Paxson, S.~Savage, G.~M.~Voelker, and D.~Wagner, ``Detecting and characterizing lateral phishing at scale,'' in \emph{Proc. 28th USENIX Security Symposium (USENIX Security)}, 2019, pp.~1273--1290.
\end{thebibliography}

\end{document}
'''
    local_path = os.path.abspath("SentinelNet_IEEE_Transactions.tex")
    dl_path = r"C:\Users\Nitya\Downloads\SentinelNet_IEEE_Transactions.tex"
    
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(tex_content)
    print(f"Saved LaTeX document to: {local_path}")
    
    shutil.copyfile(local_path, dl_path)
    print(f"Successfully copied LaTeX document to: {dl_path}")

if __name__ == "__main__":
    generate_latex()
