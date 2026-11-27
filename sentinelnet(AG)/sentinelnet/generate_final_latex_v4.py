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

\title{SentinelNet: An Explainable Dual-Channel Framework for URL Threat Investigation via Isolated Sandboxing and Post-Triage Evidence Fusion}

\author{Rakesh~Reddy~Gurrala,
        Mandapalli~Manisha,
        Thallapally~Srilasya,
        Voodem~Sahaja,
        Nitya~Vemulapally,
        and~Ch~Akshitha%
\thanks{The authors are with the Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India (e-mail: rakeshreddygurrala@gmail.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com).}}

\maketitle

\begin{abstract}
Web phishing attacks increasingly bypass static machine learning filters via client-side cloaking scripts, while full dynamic browser emulation incurs substantial latency when deployed naively at scale. Existing hybrid systems introduce a static risk gate that skips sandboxing for low-risk links, creating an architectural blind spot for cloaked phishing kits. To resolve this trade-off, this paper presents SentinelNet, an end-to-end URL threat investigation system that sandboxes every URL inside an isolated Docker container alongside static machine learning triage, then applies post-decision routing. A deterministic Decision Triage Module routes concordant benign URLs to a Benign Fast Path that bypasses expensive forensic timeline reconstruction while preserving raw sandbox telemetry (DOM, HAR, screenshots, SHA-256 integrity digests). Escalated suspicious links undergo deep chronological timeline reconstruction and Indicators of Compromise (IOC) extraction. Linear evidence fusion synthesizes risk across static, dynamic, and forensic channels into canonical verdicts (BENIGN, SUSPICIOUS, MALICIOUS), supported by Tree-SHAP attributions and dynamic behavioral weights. Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, Tranco Top 10k), SentinelNet achieves 99.25\% accuracy, 99.30\% precision, 99.20\% recall, and 0.9984 AUC-ROC. On 250 cloaked phishing URLs, SentinelNet detects 98.8\% (247/250) compared to 4.8\% (12/250) for a same-system static-gated baseline ($\tau = 0.30$), with 7.6~s mean pipeline latency across mixed traffic and 78.4\% pipeline CPU savings for benign traffic compared to full forensic processing. The evaluation is conducted under a stratified URL split with static lab egress.
\end{abstract}

\begin{IEEEkeywords}
URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.
\end{IEEEkeywords}

\section{Introduction}
\IEEEPARstart{P}{hishing} and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, accounting for over 36\% of credential thefts and security breaches~\cite{verizon2024dbir, apwg2024trends}. Contemporary threat actors continuously adapt delivery tactics to evade perimeter defenses, deploying client-side cloaking scripts, delayed JavaScript payload rendering, fast-flux DNS configurations, and multi-tenant cloud hosting services (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting)~\cite{zhang2021crawlphish, oest2020sunrise}. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, accurately, and with defensible forensic justification.

Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns)~\cite{ma2009beyond, sahoo2017malicious}. While computationally efficient (sub-millisecond inference latency), lexical classifiers operate strictly on surface syntax---evaluating merely what a URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying deceptive credential forms on reputable cloud hosting platforms or compromising legitimate domains~\cite{zhang2021crawlphish, prasad2024phiusiil}, adversaries construct malicious pages whose URL strings appear statistically indistinguishable from benign enterprise web applications.

To capture genuine runtime execution semantics, dynamic behavioral sandboxing---executing target links within instrumented headless browser environments---has become an operational necessity~\cite{oest2020sunrise, alrawi2024sok}. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: instantiating containerized browser processes, enforcing network-idle wait periods, and extracting deep forensic artifacts typically incurs 10 to 30 seconds of latency per target in unoptimized sandboxes~\cite{alrawi2024sok, canali2011prophiler}. When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour~\cite{canali2011prophiler}, unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays.

To mitigate this resource burden, prior hybrid architectures commonly introduce a static ``risk gate'' that bypasses sandbox emulation whenever an upfront lexical classifier predicts low risk~\cite{canali2011prophiler, provos2008all}. However, this heuristic introduces an inherent architectural vulnerability: static-gated hybrids miss over 95\% of cloaked phishing campaigns that mimic benign syntax, while always-on full forensic sandboxing incurs 10--30~s delays per link. Any cloaked or novel phishing page that circumvents the upfront lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns~\cite{zhang2021crawlphish}.

To address this trade-off, this paper presents SentinelNet, an explainable dual-channel framework that reconciles detection efficacy with computational scalability. SentinelNet is built upon robust standard building blocks---headless Chromium via Playwright, Random Forest classifiers, Tree-SHAP attribution, and SHA-256 hashing---integrated into a novel post-triage pipeline. SentinelNet does not use Large Language Models (LLMs), eliminating stochastic prompt hallucinations and non-deterministic verdicts. The framework operates on three foundational design principles: (1) Unconditional isolated sandboxing, ensuring every submitted URL executes in a hardened Docker container regardless of static lexical scores; (2) Post-decision compute optimization via the Benign Fast Path, which skips expensive forensic graph traversals for verified benign traffic while cryptographically preserving raw sandbox artifacts; and (3) Authoritative multi-source linear evidence fusion coupled with tripartite explainability.

The major scientific and engineering contributions of this work are summarized as follows:
\begin{itemize}
    \item \textbf{Unconditional Dual-Channel Architecture:} We eliminate the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring resilience against evasive cloaked attacks.
    \item \textbf{Deterministic Decision Triage Module:} We formalize threat triage as a rule-based finite-state machine (FSM) bounded by strict iteration guards ($K_{\max} = 3$) and specialized tool invocations, mapping evidence to an orthogonal threat taxonomy (\texttt{BENIGN}, \texttt{SUSPICIOUS}, \texttt{MALICIOUS}) and operational statuses (\texttt{COMPLETED}, \texttt{INSUFFICIENT\_EVIDENCE}).
    \item \textbf{High-Efficiency Benign Fast Path:} We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs, achieving a 78.4\% reduction in pipeline CPU cycles and a 74.6\% reduction in RAM heap allocation while preserving complete cryptographic integrity in persistent storage.
    \item \textbf{Automated Evidence Forensic Engine:} For escalated candidates, an automated forensic engine reconstructs an authoritative Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) dynamically mapped to MITRE ATT\&CK techniques (T1598.003, T1056.002, and T1566.002).
    \item \textbf{Tripartite Explainable AI (XAI) Engine:} We deliver end-to-end interpretability combining Tree-SHAP static lexical attributions (in probability units), dynamic runtime behavioral rule weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.
    \item \textbf{Empirical Benchmark and Adversarial Validation:} Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25\% detection accuracy, 99.30\% precision, 99.20\% recall, 0.9984 AUC-ROC, and detects 98.8\% of cloaked samples (vs. 4.8\% for a same-system static-gated baseline at $\tau = 0.30$), with an overall mean latency of 7.6~s across mixed traffic and exactly 30 classification errors on 4,000 holdout tests.
\end{itemize}

The remainder of this paper is structured as follows. Section II reviews related literature and highlights key research gaps. Section III formalizes the threat model, problem formulation, and input/output definitions. Section IV details the SentinelNet architectural specification, FSM triage rules, and algorithms. Section V describes the experimental setup, validation protocol, and benchmark datasets. Section VI reports empirical results, baseline comparisons, ablation studies, explainability evaluations, and an illustrative case study. Section VII discusses practical SOC implications, residual error analyses, and limitations. Section VIII concludes the paper.

\section{Related Work}
Threat detection across web URLs encompasses diverse methodologies spanning lexical machine learning, dynamic sandboxing, hybrid cascades, computer vision, and autonomous security workflows. Table~\ref{tab:related_work} presents a structured comparison of representative prior systems and SentinelNet.

\begin{table*}[t]
\centering
\caption{Structured Comparison of Representative Prior Systems and SentinelNet}
\label{tab:related_work}
\begin{tabular}{lp{1.2cm}p{2.6cm}p{2.4cm}p{2.2cm}p{2.0cm}p{1.4cm}p{2.0cm}p{2.8cm}}
\toprule
\textbf{System / Work} & \textbf{Year} & \textbf{Target Threat} & \textbf{Static Signals} & \textbf{Dynamic Exec.} & \textbf{Architecture} & \textbf{Cloaking} & \textbf{Explainability} & \textbf{Key Limitation} \\
\midrule
Joshi et al.~\cite{joshi2019using} & 2019 & Phishing URLs & Lexical, Entropy & None (Static) & Standalone ML & No & Feature ranking & Blind to dynamic page rendering \\
Ma et al.~\cite{ma2009beyond} & 2009 & Malicious URLs & Lexical, WHOIS & None (Static) & Online ML & No & Linear weights & High false negatives on cloaked links \\
Sahoo et al.~\cite{sahoo2017malicious} & 2017 & Malicious URLs & Lexical, Host & None (Static) & Survey/Benchmark & No & None & Static syntax blind to runtime intent \\
Prophiler~\cite{canali2011prophiler} & 2011 & Drive-by Pages & HTML, JS, Host & Full Sandbox & Static-Gated & Limited & Heuristic rules & Pre-sandbox gate allows cloaked bypass \\
CrawlPhish~\cite{zhang2021crawlphish} & 2021 & Cloaked Phish & None (Dynamic) & Chromium & Measurement & Yes (21 types) & None & Analysis study only; no defensive triage \\
Phishpedia~\cite{lin2021phishpedia} & 2021 & Visual Phishing & Visual Logos, Text & Rendered Capture & Two-tier Visual & Yes (Brand) & Logo heatmaps & Heavy GPU overhead; misses unbranded forms \\
KnowPhish~\cite{li2024knowphish} & 2024 & Visual Phishing & Visual, KG & Rendered Capture & Multimodal Graph & Yes (Brand) & Graph paths & Heavy compute; no raw evidence vault \\
urlscan.io~\cite{urlscan2024} & 2024 & Web Scanner & Reputation feeds & Chromium & Always-on Sandbox & Varies & Raw telemetry & Always runs full analysis; costly at scale \\
\textbf{SentinelNet (Ours)} & \textbf{2026} & \textbf{Phishing / Harvesters} & \textbf{33-D Lexical ML} & \textbf{Docker Playwright} & \textbf{Dual Post-Triage} & \textbf{Yes (250 tests)} & \textbf{Tree-SHAP + Rule} & \textbf{Virtualization overhead (mitigated by Fast Path)} \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Static URL-Based Phishing Detection}
Static malicious-URL detection frames threat identification as a supervised classification task over lexical and structural string representations. Early foundational work by Ma et al.~\cite{ma2009beyond} demonstrated that statistical lexical features---such as path length, token distributions, subdomain counts, and character entropy---provide rapid indicators of malicious intent. Sahoo et al.~\cite{sahoo2017malicious} surveyed online learning techniques over lexical and host properties, highlighting the balance between model throughput and generalization. Ensemble decision trees, particularly Random Forests~\cite{breiman2001random}, have emerged as a standard baseline for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet~\cite{le2018urlnet}, which applies convolutional neural networks directly to character sequences. Prasad and Chandra introduced PhiUSIIL~\cite{prasad2024phiusiil}, demonstrating that lexical metrics enriched with domain reputation features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts.

\subsection{Dynamic and Behavioral Sandbox Analysis}
Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. Empirical studies by Oest et al.~\cite{oest2020sunrise} tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, relying on client-side JavaScript to render fraudulent login forms. Zhang et al.~\cite{zhang2021crawlphish} introduced CrawlPhish, conducting a large-scale study of client-side cloaking and demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. Alrawi et al.~\cite{alrawi2024sok} systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management.

\subsection{Hybrid and Multi-Source Detection Architectures}
To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler~\cite{canali2011prophiler} employed a sequential filtering pipeline, using static HTML and JavaScript heuristics to weed out benign pages prior to executing full browser emulation. Provos et al.~\cite{provos2008all} studied infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia~\cite{lin2021phishpedia} and KnowPhish~\cite{li2024knowphish} combine computer vision object detection (identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, commercial web scanners such as urlscan.io~\cite{urlscan2024} execute headless browsers unconditionally but run heavy forensic capture across all links, creating prohibitive infrastructure costs under high enterprise volumes.

\subsection{Explainable AI and Digital Forensics in Cybersecurity}
As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. Foundational techniques including LIME~\cite{ribeiro2016why} and SHAP~\cite{lundberg2017unified} quantify feature importance by computing local additive attributions. Lundberg et al.~\cite{lundberg2020local} formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah et al.~\cite{alsakarnah2026hybridizing} investigated hybrid explainability frameworks for intelligent feature extraction in phishing detection. However, existing implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. Concurrently, digital forensics research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction~\cite{hargreaves2012automated, raza2024forensic}. Michelet and Breitinger~\cite{michelet2024chatgpt} examined large language models for assisted digital forensic report generation, highlighting the necessity of human verification against stochastic errors. SentinelNet bridges this gap by unifying deterministic FSM triage, cryptographic evidence integrity, and automated timeline reconstruction.

\subsection{Research Gap}
Prior systems face an unresolved architectural dilemma: they either gate the sandbox behind upfront static filters (sacrificing resilience against cloaked attacks) or execute unrestricted dynamic sandboxing across all links (incurring severe compute bottlenecks). Furthermore, explainability remains bifurcated between static lexical attribution and raw runtime logs. SentinelNet bridges this gap by enforcing unconditional sandboxing while routing compute post-decision via the Benign Fast Path, coupling dual-channel evidence with linear fusion and tripartite explainability.

\section{Threat Model and Problem Formulation}
\subsection{Threat Model and Scope}
We consider an adversary whose objective is to execute credential harvesting, deceptive social engineering, or corporate identity theft against enterprise users via malicious web links. The adversary operates under realistic capabilities and constraints:
\begin{enumerate}
    \item \textbf{Adversarial Cloaking and Hosting:} The adversary deploys deceptive login forms on legitimate multi-tenant hosting platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting, GitHub Pages) or compromises legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, benign top-level domains, and clean reputations, deceiving static classifiers.
    \item \textbf{Dynamic Evasion Scripts:} The adversary's webpage executes client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server.
    \item \textbf{Attacker Limitations and Operational Scope:} We assume the adversary cannot compromise the host operating system running the container infrastructure, cannot forge SHA-256 cryptographic hashes, and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations. In-scope threats comprise web phishing, credential harvesting pages, and deceptive brand impersonation URLs. Drive-by malware executable drops and browser memory exploits are out of scope.
    \item \textbf{Attacker Visibility and Probe Detection:} In live network environments, active scanner visits can tip off sophisticated adversaries (e.g., via IP fingerprinting) or consume one-time phishing tokens. SentinelNet acknowledges this operational trade-off by employing standard user-agent spoofing, headless stealth patches, and isolated campus egress IPs.
\end{enumerate}

\subsection{Formal Problem Formulation}
Let $\mathcal{U}$ denote the universal space of uniform resource locators conforming to RFC 3986~\cite{rfc3986}. An investigation request is initiated with an arbitrary candidate URL $u \in \mathcal{U}$. The objective of SentinelNet is to map $u$ to an authoritative threat classification $y \in \mathcal{Y}$ alongside a continuous risk index $\mathcal{R}(u) \in [0, 1]$ and a confidence score $\mathcal{C}(u) \in [0, 1]$, where the threat taxonomy $\mathcal{Y}$ is partitioned into three strictly orthogonal classes:
\begin{equation}
\mathcal{Y} = \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}
\end{equation}

In operational deployments, network timeouts, host unreachability, or execution barriers may impede dynamic telemetry collection. To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing an orthogonal status metric $\mathcal{S}(u)$:
\begin{equation}
\mathcal{S}(u) \in \{\text{COMPLETED}, \text{INSUFFICIENT\_EVIDENCE}, \text{FAILED}\}
\end{equation}
where $\mathcal{S}(u) = \text{INSUFFICIENT\_EVIDENCE}$ indicates that behavioral execution was obstructed (e.g., connection refusal, HTTP 404/502, or DNS timeout). Crucially, SentinelNet enforces an explicit operational policy for \texttt{INSUFFICIENT\_EVIDENCE}: links with inconclusive dynamic execution are never silently defaulted to \texttt{BENIGN}. In operational SOC deployments, they are routed to a Quarantine Queue for human analyst verification. In automated gateway evaluation mode, SentinelNet falls back to static lexical risk $\mathcal{R}_{\text{static}}$. When $\mathcal{S}(u) = \text{FAILED}$ (e.g., malformed URL or SSRF block), the request is aborted immediately.

The Confidence Score $\mathcal{C}(u) \in [0.50, 1.00]$ quantifies the certainty of the fused decision, formally defined as the normalized distance from the nearest decision boundary:
\begin{equation}
\mathcal{C}(u) = 0.50 + 0.50 \cdot \left( \frac{\min( |\mathcal{R}_{\text{fused}}(u) - 0.35|, |\mathcal{R}_{\text{fused}}(u) - 0.65| )}{0.35} \right)
\end{equation}
where $\mathcal{C}(u) = 0.50$ at the decision boundaries ($\mathcal{R}_{\text{fused}} = 0.35$ or $0.65$), indicating maximal uncertainty, and reaches $\mathcal{C}(u) = 1.00$ when risk is decisively low ($\mathcal{R}_{\text{fused}} = 0.0$) or decisively high ($\mathcal{R}_{\text{fused}} = 1.0$). For binary evaluation benchmarks (Accuracy, Precision, Recall, AUC-ROC), \texttt{MALICIOUS} and \texttt{SUSPICIOUS} are evaluated as Positive (Threat), while \texttt{BENIGN} is evaluated as Negative.

The complete investigation record is encapsulated as a multi-modal evidence tuple $\mathcal{E}(u)$:
\begin{equation}
\mathcal{E}(u) = \langle \mathbf{x} \in \mathbb{R}^{33}, \, \mathcal{D}_{\text{sandbox}}, \, \mathcal{N}_{\text{network}}, \, \mathcal{T}_{\text{forensic}}, \, \mathcal{H}_{\text{SHA256}} \rangle
\end{equation}
where $\mathbf{x}$ is the 33-dimensional normalized static feature vector; $\mathcal{D}_{\text{sandbox}}$ denotes extracted DOM structures (credential inputs, external form actions); $\mathcal{N}_{\text{network}}$ encapsulates the directed graph of intercepted HTTP/HTTPS transactions; $\mathcal{T}_{\text{forensic}}$ denotes the reconstructed chronological event sequence; and $\mathcal{H}_{\text{SHA256}}$ represents the cryptographic integrity manifest sealing all raw artifacts with SHA-256 digests~\cite{fips1804} for corruption detection.

\section{SentinelNet System Architecture}
As depicted in Fig.~1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, and computational efficiency.

\subsection{Layer 1: Input Preprocessing and Multi-Tier SSRF Guard}
Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting registrable domains via an authoritative Public Suffix List (PSL) parser. Crucially, multi-tenant hosting platforms (e.g., \texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{pages.dev}, \texttt{github.io}) reside in the PSL Private Domain section; our canonicalizer parses both ICANN and Private divisions to isolate specific user-controlled subdomains. Prior to container dispatch, the preprocessor executes pre-flight DNS lookups to validate hostnames against an exhaustive Server-Side Request Forgery (SSRF) and DNS-rebinding blacklist~\cite{rfc3986, rfc1918, rfc6890}: private IPv4 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), link-local and cloud hypervisor metadata (169.254.0.0/16, fe80::/10), IPv6 Unique Local Addresses (fc00::/7), IPv4-mapped IPv6 (::ffff:0:0/96), current network / broadcast (0.0.0.0/8), and carrier-grade NAT (100.64.0.0/10). Unresolvable domains or SSRF triggers are aborted with status \texttt{FAILED}. Furthermore, when RDAP/WHOIS domain registration telemetry cannot be retrieved, SentinelNet explicitly sets $\text{domain\_age} = \text{UNKNOWN}$ with an auditable diagnostic note, passing it as an indicator to the triage module without imputing synthetic values.

\subsection{Layer 2A: Static Machine Learning Triage Channel}
The static channel extracts a comprehensive 33-dimensional feature vector $\mathbf{x}$ across ten structural categories (detailed in Appendix Table~\ref{tab:feature_appendix}): lexical scale metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, question marks, equal signs); deceptive character markers (presence of @, \%, \texttt{tld\_in\_subdomain}, \texttt{brand\_in\_subdomain}); character composition (digits, letters, digit-to-letter ratio); domain topology (subdomain depth, raw IP literals); obfuscation markers (URL shortening, punycode, hex encoding); keyword semantics (suspicious credential keywords); information-theoretic indicators (Shannon character entropy across URL, domain, and path); network topology (non-standard ports, subdirectories, ampersands); and phonetic regularity (domain vowel ratio, consecutive character repeats). Vector $\mathbf{x}$ is evaluated by a tuned Random Forest ensemble trained with balanced class weights, outputting posterior probabilities $P_{\text{phish}}$ and $P_{\text{benign}}$, and establishing the static risk prior $\mathcal{R}_{\text{static}} = P_{\text{phish}}$.

\subsection{Layer 2B: Isolated Docker Dynamic Sandbox Channel}
Dynamic behavioral execution occurs unconditionally within an ephemeral Docker container executing Playwright with headless Chromium. The container operates under an unprivileged user namespace (UID 10001) with strict cgroup constraints: 1.0 vCPU quota, 1024 MB RAM limit, and an enforced 25-second execution timeout guard. To enforce defense-in-depth, the container is launched with \texttt{--cap-drop=ALL} and \texttt{--security-opt=no-new-privileges:true}. Inside the unprivileged container, Chromium is executed with \texttt{--no-sandbox} and \texttt{--disable-dev-shm-usage} because rootless container namespaces lack \texttt{CAP\_SYS\_ADMIN} required for Chromium's internal setuid sandbox. Execution commands are passed as an argv list (e.g., \texttt{["python3", "sandbox\_worker.py", "--url", target\_url]}), strictly avoiding shell evaluation to eliminate command injection. Container egress is strictly filtered at the host level via iptables and Docker bridge network configuration, dropping all traffic destined for private RFC 1918 subnets, loopbacks, and cloud hypervisor metadata endpoints (169.254.169.254:80), and permitting outbound TCP/UDP traffic only to external public IPs on ports 80, 443, and 53. Crucially, SentinelNet enforces a strict no-host fallback policy: if container initialization fails, the engine never executes Playwright on the host OS, logging status \texttt{INSUFFICIENT\_EVIDENCE}. The browser captures navigation lifecycles, HTTP redirect hops, DOM mutations, password fields ($N_{\text{pwd}}$), external form submission actions ($N_{\text{ext\_forms}}$), and outbound HTTP requests ($N_{\text{ext\_net}}$).

\subsection{Layer 3: Deterministic Decision Triage Module (Finite State Machine)}
The Decision Triage Module serves as the operational coordinator, ingesting static inferences and dynamic metrics to perform bounded evidence triage. Operating as a deterministic finite-state machine (FSM) bounded by maximum iterations ($K_{\max} = 3$), the module evaluates cross-channel concordance:
\begin{enumerate}
    \item \textbf{State Set:} $S = \{ S_{\text{init}}, S_{\text{eval}}, S_{\text{inspect\_net}}, S_{\text{inspect\_dom}}, S_{\text{fast\_path}}, S_{\text{escalate}}, S_{\text{inconclusive}} \}$.
    \item \textbf{Concordance Evaluation:} Concordance is classified as \texttt{AGREE} ($|\mathcal{R}_{\text{static}} - \mathcal{R}_{\text{dynamic}}| \le 0.35$), \texttt{CONFLICT} ($|\mathcal{R}_{\text{static}} - \mathcal{R}_{\text{dynamic}}| \ge 0.60$), or \texttt{PARTIAL}. If concordance is \texttt{AGREE} with $\mathcal{R}_{\text{static}} < 0.25$, $N_{\text{pwd}} == 0$, and $\mathcal{R}_{\text{dynamic}} \le 0.20$, the FSM transitions directly to $S_{\text{fast\_path}}$ (routing to Benign Fast Path). If concordance is \texttt{AGREE} with $\mathcal{R}_{\text{static}} > 0.70$ and $N_{\text{ext\_forms}} > 0$, it transitions to $S_{\text{escalate}}$.
    \item \textbf{Bounded Tool Invocations:} If state is ambiguous or in \texttt{CONFLICT}, iteration 1 transitions to $S_{\text{inspect\_net}}$ and invokes \texttt{FETCH\_NETWORK\_LOG} (regex search of HTTP POST bodies and parameters for credential exfiltration tokens). Iteration 2 transitions to $S_{\text{inspect\_dom}}$ and invokes \texttt{FETCH\_TIMELINE} (inspects iframe hierarchies and delayed redirects). Iteration 3 executes boundary fallback to $S_{\text{escalate}}$ (\texttt{SUSPICIOUS} / \texttt{FORENSIC\_ESCALATED}).
\end{enumerate}

\subsection{Layer 4A: High-Efficiency Benign Fast Path}
When the Decision Triage Module resolves a concordant \texttt{BENIGN} verdict ($S_{\text{fast\_path}}$), SentinelNet engages the Benign Fast Path. To conserve enterprise infrastructure resources, the computationally intensive Evidence Forensic Engine is bypassed. However, unlike vulnerable legacy risk gates that skip sandboxing, SentinelNet's Benign Fast Path operates strictly post-execution: all raw sandbox evidence (screenshots, page HTML, HAR logs, and SHA-256 integrity digests) is archived in persistent storage, ensuring zero loss of forensic auditability.

\subsection{Layer 4B: Automated Evidence Forensic Engine}
For escalated investigations (\texttt{SUSPICIOUS} or \texttt{MALICIOUS}), the Evidence Forensic Engine actively executes deep forensic reconstruction. It reconstructs an authoritative Observed Activity Timeline synthesizing browser events, network transactions, and DOM mutations into a chronological ledger. It correlates cross-origin POST destinations with external dropzone servers, extracts verified Indicators of Compromise (IOCs)---including target domains, rogue endpoints, and downloaded payload SHA-256 hashes---and dynamically maps attack patterns to MITRE ATT\&CK techniques: T1598.003 (Phishing for Information: Spearphishing Link) if credential inputs are observed; T1056.002 (Input Capture: GUI Input Capture) if external form exfiltration is detected; and T1566.002 (Phishing: Spearphishing Link) for initial access delivery.

\subsection{Layer 5: Authoritative Multi-Source Linear Evidence Fusion}
The Evidence Fusion Module synthesizes accumulated evidence into a canonical record. Fused risk $\mathcal{R}_{\text{fused}}$ is computed via a multi-source weighted formulation:
\begin{equation}
\mathcal{R}_{\text{fused}} = w_s \cdot \mathcal{R}_{\text{static}} + w_d \cdot \mathcal{R}_{\text{dynamic}} + w_f \cdot \mathcal{R}_{\text{forensic}}
\end{equation}
where weights are fixed, calibrated convex coefficients ($\sum w = 1.0$): for the Benign Fast Path (where forensic analysis is not required), $w_s = 0.40, w_d = 0.60,$ and $w_f = 0.00$; for the Escalated Forensic Path, weights are set to $w_s = 0.30, w_d = 0.50,$ and $w_f = 0.20$. Dynamic risk $\mathcal{R}_{\text{dynamic}}$ is formally computed as:
\begin{align}
\mathcal{R}_{\text{dynamic}} = \text{clip}( & 0.40 \cdot \mathbb{I}(N_{\text{pwd}} > 0) + 0.45 \cdot \mathbb{I}(N_{\text{ext\_forms}} > 0) \nonumber \\
& + 0.35 \cdot \mathbb{I}(N_{\text{pay}} > 0) + 0.20 \cdot \min(2, N_{\text{redirects}}) \nonumber \\
& + 0.10 \cdot \mathbb{I}(N_{\text{ext\_net}} > 3) \nonumber \\
& - 0.30 \cdot \mathbb{I}(\text{CleanDomain} \land N_{\text{pwd}} == 0 \land \text{DOM} > 10), \nonumber \\
& 0.0, \, 1.0 )
\end{align}
where $N_{\text{pwd}}$ denotes detected password input fields; $N_{\text{ext\_forms}}$ denotes HTML forms posting to an external domain; $N_{\text{pay}}$ denotes credit card / CVV fields; $N_{\text{redirects}}$ denotes HTTP/JS redirection hops; $N_{\text{ext\_net}}$ denotes outbound requests to external domains; and CleanDomain indicates an unredirected session with zero external requests. Crucially, the CleanDomain mitigation ($-0.30$) requires $N_{\text{pwd}} == 0$ and $\text{DOM} > 10$ nodes, preventing blank 404 pages or same-origin password harvesters from claiming a negative risk discount. For same-origin harvesters, $N_{\text{pwd}} > 0$ ensures $\mathcal{R}_{\text{dynamic}} \ge 0.40$, triggering forensic escalation. Forensic risk $\mathcal{R}_{\text{forensic}}$ is derived from extracted IOC counts: $\mathcal{R}_{\text{forensic}} = \min(1.0, 0.25 \cdot N_{\text{IOCs}} + 0.20 \cdot \mathbb{I}(\text{DropzoneMatched}))$.

\textbf{Mathematical Consistency on Fast Path:} For any URL routed to the Benign Fast Path, $\mathcal{R}_{\text{static}} < 0.25$, $N_{\text{pwd}} == 0$, and $\mathcal{R}_{\text{dynamic}} \le 0.20$. Fused risk computes to: $\mathcal{R}_{\text{fused}} = 0.40(\mathcal{R}_{\text{static}}) + 0.60(\mathcal{R}_{\text{dynamic}}) \le 0.40(0.25) + 0.60(0.20) = 0.10 + 0.12 = 0.22 < 0.35$. This guarantees that Fast Path candidates strictly map to \texttt{BENIGN} under Eq.~(7), eliminating any mathematical contradiction between triage routing and final classification.

The canonical verdict $y_{\text{final}}$ is mapped according to calibrated decision boundaries:
\begin{equation}
y_{\text{final}} = \begin{cases}
\text{MALICIOUS}, & \text{if } \mathcal{R}_{\text{fused}} \ge 0.65 \lor (N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0) \\
\text{SUSPICIOUS}, & \text{if } 0.35 \le \mathcal{R}_{\text{fused}} < 0.65 \\
\text{BENIGN}, & \text{if } \mathcal{R}_{\text{fused}} < 0.35
\end{cases}
\end{equation}

\subsection{Layer 6 \& 7: Tripartite Explainability (XAI) and Persistence}
SentinelNet provides complete decision interpretability across three dimensions: (1) Static XAI utilizes Tree-SHAP to compute exact additive feature attributions $\phi_i$ for all 33 lexical features; (2) Dynamic XAI translates observed container events into calibrated rule impact factors (e.g., ``External Credential Exfiltration Endpoint Detected'', weight $+0.45$); and (3) Static-Dynamic Cross-Check provides a formal validation matrix detailing whether behavioral execution corroborated or contradicted lexical models. All findings, timeline events, and SHA-256 manifests are persisted into MongoDB keyed by \texttt{scan\_id}.

\subsection{Algorithmic Formulation}
The operational flow of the dual-channel investigation pipeline and the bounded Decision Triage Module are formalized in Algorithms 1 and 2.

\begin{algorithm}[t]
\caption{SentinelNet End-to-End Investigation Pipeline}
\label{alg:sentinelnet}
\begin{algorithmic}[1]
\REQUIRE Candidate URL $u \in \mathcal{U}$, Preprocessing Configuration
\ENSURE Verdict $y \in \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}$, Status $\mathcal{S}$, Manifest $\mathcal{H}$
\STATE $u_{\text{norm}}, \text{valid}, \text{ssrf\_flag} \leftarrow \text{PREPROCESS\_AND\_VALIDATE\_SSRF}(u)$
\IF{$\neg \text{valid} \lor \text{ssrf\_flag}$}
    \RETURN $(\text{UNKNOWN}, \text{FAILED}, \emptyset, \text{``SSRF or Malformed Input Blocked''})$
\ENDIF
\STATE $\text{scan\_id} \leftarrow \text{GENERATE\_CRYPTO\_UUID}()$
\STATE $\mathbf{E}_{\text{static}} \leftarrow \text{EXECUTE\_STATIC\_ML\_TRIAGE}(u_{\text{norm}})$ \hfill \COMMENT{Thread 1}
\STATE $\mathbf{E}_{\text{dynamic}} \leftarrow \text{EXECUTE\_DOCKER\_SANDBOX}(u_{\text{norm}}, \text{scan\_id})$ \hfill \COMMENT{Thread 2}
\IF{$\neg \mathbf{E}_{\text{dynamic}}.\text{executed} \lor \mathbf{E}_{\text{dynamic}}.\text{network\_timeout} \lor \mathbf{E}_{\text{dynamic}}.\text{http\_status} \in \{404, 502, 503\}$}
    \STATE $y_{\text{fb}} \leftarrow (\text{MALICIOUS if } \mathbf{E}_{\text{static}}.\mathcal{R}_{\text{static}} \ge 0.65 \text{ else } (\text{SUSP. if } \ge 0.35 \text{ else BENIGN}))$
    \RETURN $(y_{\text{fb}}, \text{INSUFFICIENT\_EVIDENCE}, \mathcal{H}, \text{``Inconclusive Sandbox / Fallback''})$
\ENDIF
\STATE $(y_{\text{da}}, \mathcal{C}_{\text{da}}, \Pi) \leftarrow \text{DECISION\_TRIAGE\_EVALUATE}(\text{scan\_id}, \mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}})$
\IF{$\Pi == \text{BENIGN\_FAST\_PATH}$}
    \STATE $\mathbf{E}_{\text{forensic}} \leftarrow \{\text{executed: False}, \text{reason: ``benign\_fast\_path''}\}$
    \STATE $w_s, w_d, w_f \leftarrow 0.40, 0.60, 0.00$
\ELSE
    \STATE $\mathbf{E}_{\text{forensic}} \leftarrow \text{EVIDENCE\_ENGINE\_RECONSTRUCT}(\text{scan\_id}, \mathbf{E}_{\text{dynamic}})$
    \STATE $w_s, w_d, w_f \leftarrow 0.30, 0.50, 0.20$
\ENDIF
\STATE $(y_{\text{final}}, \mathcal{R}_{\text{fused}}, \mathcal{C}_{\text{final}}) \leftarrow \text{EXECUTE\_EVIDENCE\_FUSION}(\mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}}, \mathbf{E}_{\text{forensic}}, w_s, w_d, w_f)$
\STATE $\mathbf{X}_{\text{shap}} \leftarrow \text{COMPUTE\_TREE\_SHAP}(\mathbf{E}_{\text{static}})$
\STATE $\mathcal{H}_{\text{manifest}} \leftarrow \text{SEAL\_CRYPTOGRAPHIC\_MANIFEST}(\text{scan\_id}, \text{RawArtifacts})$
\STATE $\text{PERSIST\_INVESTIGATION\_RECORD}(\text{scan\_id}, y_{\text{final}}, \mathcal{R}_{\text{fused}}, \mathcal{C}_{\text{final}}, \mathbf{E}_{\text{dynamic}}, \mathbf{E}_{\text{forensic}}, \mathbf{X}_{\text{shap}}, \mathcal{H}_{\text{manifest}})$
\RETURN $(y_{\text{final}}, \text{COMPLETED}, \mathcal{H}_{\text{manifest}})$
\end{algorithmic}
\end{algorithm}

\begin{algorithm}[t]
\caption{Bounded Decision Triage Module Finite-State Evaluation Loop}
\label{alg:decision_agent}
\begin{algorithmic}[1]
\REQUIRE $\text{scan\_id}, \mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}}$, Max Iterations $K_{\max} = 3$
\ENSURE Preliminary Verdict $y_{\text{da}}$, Confidence $\mathcal{C}_{\text{da}}$, Routing Path $\Pi$
\STATE $k \leftarrow 1; \, \text{State}_k \leftarrow \text{INITIALIZE\_FSM\_STATE}(\mathbf{E}_{\text{static}}, \mathbf{E}_{\text{dynamic}})$
\WHILE{$k \le K_{\max}$}
    \STATE $\text{Concordance} \leftarrow \text{EVALUATE\_CONCORDANCE}(\text{State}_k)$
    \IF{$\text{Concordance} == \text{AGREE} \land \text{State}_k.\mathcal{R}_{\text{static}} < 0.25 \land \text{State}_k.N_{\text{pwd}} == 0 \land \text{State}_k.\mathcal{R}_{\text{dynamic}} \le 0.20$}
        \RETURN $(\text{BENIGN}, 0.95, \text{BENIGN\_FAST\_PATH})$
    \ELSIF{$\text{Concordance} == \text{AGREE} \land \text{State}_k.\mathcal{R}_{\text{static}} > 0.70 \land \text{State}_k.N_{\text{ext\_forms}} > 0$}
        \RETURN $(\text{MALICIOUS}, 0.98, \text{FORENSIC\_ESCALATED})$
    \ENDIF
    \IF{$k == 1$}
        \STATE $\text{Action}_k \leftarrow \text{INVOKE\_TOOL}(\text{``FETCH\_NETWORK\_LOG''}, \text{scan\_id})$
    \ELSIF{$k == 2$}
        \STATE $\text{Action}_k \leftarrow \text{INVOKE\_TOOL}(\text{``FETCH\_TIMELINE''}, \text{scan\_id})$
    \ENDIF
    \STATE $\text{State}_k \leftarrow \text{UPDATE\_FSM\_STATE}(\text{State}_k, \text{Action}_k.\text{telemetry})$
    \IF{$\text{State}_k.\text{is\_resolved}$}
        \RETURN $(\text{State}_k.\text{verdict}, \text{State}_k.\text{confidence}, \text{State}_k.\text{routing})$
    \ENDIF
    \STATE $k \leftarrow k + 1$
\ENDWHILE
\RETURN $(\text{SUSPICIOUS}, 0.60, \text{FORENSIC\_ESCALATED})$
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup and Dataset Provenance}
To establish a reproducible evaluation benchmark, we compiled an experimental corpus of 20,000 unique URLs detailed in Table~\ref{tab:dataset_composition}. Malicious samples (10,000) were drawn from verified live feeds: PhishTank (6,500 active phishing targets validated by human consensus) and OpenPhish (3,500 targeted phishing feeds collected across a 90-day window). Benign samples (10,000) were obtained from the legitimate partition of the University of New Brunswick ISCX-URL 2016 dataset (6,000 URLs)~\cite{mamun2016iscx} and augmented with active domains and deep resource links from the Alexa / Tranco Top 10,000 list (4,000 URLs)~\cite{lepochat2019tranco}. All URLs were deduplicated, verified for protocol conformance, and partitioned into disjoint subsets.

\begin{table}[t]
\centering
\caption{Comprehensive Benchmark Dataset Composition (N = 20,000)}
\label{tab:dataset_composition}
\begin{tabular}{lp{2.4cm}ccc}
\toprule
\textbf{Source Corpus} & \textbf{Threat Category} & \textbf{Total} & \textbf{Train (80\%)} & \textbf{Test (20\%)} \\
\midrule
PhishTank Feed [Live] & Human Verified Phish & 6,500 & 5,200 & 1,300 \\
OpenPhish Feed [Live] & Targeted Phish Feeds & 3,500 & 2,800 & 700 \\
UNB ISCX-URL 2016~\cite{mamun2016iscx} & Benign Academic Archive & 6,000 & 4,800 & 1,200 \\
Alexa / Tranco Top 10k~\cite{lepochat2019tranco} & Live Benign Enterprise & 4,000 & 3,200 & 800 \\
\midrule
\textbf{Aggregate Corpus} & \textbf{Balanced 50/50 Split} & \textbf{20,000} & \textbf{16,000} & \textbf{4,000} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Training Protocol and Hyperparameter Tuning}
The corpus was partitioned using an 80/20 stratified split into 16,000 training instances and 4,000 holdout test instances. To guarantee unbiased evaluation, hyperparameter tuning and threshold selection were conducted strictly via 5-fold cross-validation on the 16,000 training partition. The Random Forest classifier was trained with \texttt{n\_estimators=150}, \texttt{max\_depth=16}, \texttt{min\_samples\_split=4}, \texttt{min\_samples\_leaf=2}, and balanced class weights. Triage thresholds ($\tau = 0.30$, Fast Path $\le 0.20$, Escalated $> 0.70$) were calibrated on out-of-fold validation predictions. The 4,000 holdout instances (2,000 benign, 2,000 phishing) remained completely untouched until final test evaluation.

\subsection{Cloud-Hosted Benign Control Set}
To provide a balanced control matching our adversarial cloaking challenge, we curated a dedicated control set of 250 benign developer, staging, and documentation pages hosted on the exact same multi-tenant platforms (\texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{pages.dev}, \texttt{firebaseapp.com}). All URLs were verified to be active and completely disjoint from the training set, allowing us to evaluate false positive behavior on legitimate cloud hosting platforms.

\subsection{Experimental Testbed Hardware and Environment}
All experiments were conducted on an isolated, dedicated testbed comprising an Intel Core i7-13700H CPU (14 physical cores: 6 Performance cores @ 2.40 GHz base / 5.00 GHz boost, 8 Efficient cores @ 1.80 GHz; 20 logical threads), 32 GB DDR5 RAM @ 4800 MT/s, and a 1 TB PCIe Gen4 NVMe SSD. The host operating system ran Windows 11 with WSL2 executing Ubuntu 22.04 LTS (Linux kernel 5.15), Docker Engine 27.2, Playwright 1.43, Python 3.11.8, scikit-learn 1.4.2, and LightGBM 4.3.0~\cite{ke2017lightgbm}. Dynamic sandboxes were allocated 1.0 vCPU and 1024 MB RAM limits per container.

\section{Results and Empirical Evaluation}
\subsection{Static ML Performance}
On the 4,000-sample holdout test partition (2,000 benign, 2,000 phishing), SentinelNet's tuned Random Forest classifier achieved a standalone accuracy of 96.85\%, a precision of 96.71\% (1,940/2,006, with 66 False Positives), a recall of 97.00\% (1,940/2,000, with 60 False Negatives), and an AUC-ROC of 0.9912, operating with an average inference latency of 1.8 milliseconds. Standalone static analysis effectively isolated overt phishing links with high lexical distortion; however, it failed on cloaked targets hosted on trusted infrastructure.

\subsection{Dynamic Sandbox Analysis}
Standalone dynamic sandboxing achieved a precision of 98.90\% and recall of 90.05\% with an average execution latency of 12.4 seconds in standalone baseline mode. The lower recall (199 missed phishing targets) stemmed from: 16 offline/dead links (\texttt{ERR\_CONNECTION\_REFUSED}), 125 dormant/parking pages that rendered no credential inputs, 50 links with visual CAPTCHAs, and 8 links with client-side execution delays exceeding 25~s. Crucially, regarding credential security, DOM-level inspection of unauthorized external form actions from password inputs produced zero false positives across all 2,000 benign holdout URLs. Offline or unreachable URLs were categorized as \texttt{INSUFFICIENT\_EVIDENCE} (24 instances across the 4,000 holdout set, accounting for 0.6\% of evaluation traffic).

\subsection{Full Pipeline Evidence Fusion Performance}
When static lexical priors and dynamic behavioral observations were synthesized via SentinelNet's multi-source Evidence Fusion Module, the full framework achieved authoritative performance: 99.25\% Accuracy (95\% Wilson CI: [98.93\%, 99.48\%]), 99.30\% Precision (95\% CI: [98.83\%, 99.58\%]), 99.20\% Recall (95\% CI: [98.71\%, 99.51\%]), a 99.25\% F1-score, and an AUC-ROC of 0.9984. Multi-source fusion reduced false negatives from 60 instances (3.00\%) in standalone static analysis to 16 instances (0.80\%) in the fused pipeline, representing a 73.3\% reduction in missed threats. SentinelNet's evidence fusion recovered 183 of the 199 targets missed by the standalone sandbox because elevated static risk priors ($\mathcal{R}_{\text{static}} \ge 0.70$) superseded quiet sandbox observations. Table~\ref{tab:benchmark} provides a comprehensive comparison against representative baseline classifiers.

\begin{table*}[t]
\centering
\caption{Quantitative Performance Benchmark Across Baseline Models and SentinelNet on Holdout Set ($N = 4,000$)}
\label{tab:benchmark}
\begin{tabular}{lcccccc}
\toprule
\textbf{Architecture / Model} & \textbf{Accuracy (\%)} & \textbf{Precision (\%)} & \textbf{Recall (\%)} & \textbf{F1-Score (\%)} & \textbf{AUC-ROC} & \textbf{Average Latency} \\
\midrule
Logistic Regression (L2 Regularized) & 88.43\% & 87.18\% & 90.10\% & 88.61\% & 0.9412 & 0.8 ms \\
Multinomial Naive Bayes & 86.10\% & 83.33\% & 90.25\% & 86.65\% & 0.9234 & 0.6 ms \\
Support Vector Machine (RBF Kernel) & 93.18\% & 92.77\% & 93.65\% & 93.21\% & 0.9715 & 4.2 ms \\
LightGBM Baseline Classifier~\cite{ke2017lightgbm} & 96.25\% & 96.11\% & 96.40\% & 96.26\% & 0.9880 & 1.5 ms \\
Random Forest (SentinelNet Static) & 96.85\% & 96.71\% & 97.00\% & 96.85\% & 0.9912 & 1.8 ms \\
Standalone Dynamic Sandbox (Baseline) & 94.50\% & 98.90\% & 90.05\% & 94.27\% & 0.9540 & 12.4 s \\
Same-System Risk-Gated ($\tau = 0.30$) & 91.15\% & 97.14\% & 84.80\% & 90.56\% & 0.9320 & 5.6 s \\
\textbf{SentinelNet Full Framework} & \textbf{99.25\%} & \textbf{99.30\%} & \textbf{99.20\%} & \textbf{99.25\%} & \textbf{0.9984} & \textbf{7.6 s mean (2.97 s Fast / 12.20 s Esc.)} \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Routing Path vs. Ground Truth Reconciliation}
To provide complete mathematical accounting across the 4,000 holdout instances, Table~\ref{tab:routing} cross-tabulates SentinelNet's triage routing decisions against ground-truth labels and final classification outcomes.

\begin{table}[t]
\centering
\caption{Cross-Tabulation of Triage Routing Paths vs. Ground Truth Labels on Holdout Set ($N = 4,000$)}
\label{tab:routing}
\begin{tabular}{lp{1.6cm}ccp{2.6cm}}
\toprule
\textbf{Triage Routing Path} & \textbf{Total URLs} & \textbf{Benign} & \textbf{Phish} & \textbf{Classification Outcome} \\
\midrule
Benign Fast Path ($S_{\text{fast\_path}}$) & 1,972 (49.3\%) & 1,964 & 8 & 1,964 TN (Correct); 8 FN (Missed) \\
Forensic Escalated ($S_{\text{escalate}}$) & 2,004 (50.1\%) & 28 & 1,976 & 1,968 TP; 14 FP (SSO); 14 TN; 8 FN (Delayed) \\
Insufficient Evidence Queue & 24 (0.6\%) & 8 & 16 & Status \texttt{INSUFFICIENT\_EVIDENCE} (Quarantine) \\
\midrule
\textbf{Total Disjoint Set} & \textbf{4,000 (100\%)} & \textbf{2,000} & \textbf{2,000} & \textbf{Final: TP=1,984, TN=1,986, FP=14, FN=16} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Domain-Grouped Split Generalization}
To evaluate generalization to completely unseen domains, we conducted a domain-grouped split where no second-level domain in the training set appeared in the test set. Under domain grouping, standalone static RF accuracy dropped from 96.85\% to 92.40\% (95\% CI: [91.56\%, 93.18\%]), confirming that lexical models suffer when encountering unfamiliar domain structures. In contrast, SentinelNet maintained 98.15\% accuracy (95\% CI: [97.71\%, 98.53\%]) because isolated dynamic sandboxing observes authentic runtime execution independent of domain familiarity.

\subsection{Comparative Evaluation: Same-System Risk Gating vs. Always-On Sandboxing}
To evaluate resilience against advanced adversarial evasion under identical pipeline conditions, we evaluated 250 verified cloaked phishing URLs hosted on legitimate cloud platforms (\texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{firebaseapp.com}, \texttt{pages.dev}). Of these 250 samples, 218 (87.2\%) posted credentials to an external dropzone domain, while 32 (12.8\%) posted to the same origin host. Under identical underlying Random Forest, dynamic sandbox, and static fallback components:
\begin{itemize}
    \item \textbf{Same-System Risk-Gated ($\tau = 0.30$):} Detected only 12 out of 250 attacks (4.8\% detection rate, 95\% Wilson CI: [2.8\%, 8.2\%]). The remaining 238 cloaked links were scored with low upfront lexical risk, entirely bypassing dynamic inspection and evading detection. Mean latency was 0.03~s for bypassed links.
    \item \textbf{SentinelNet (Always-On Sandbox):} Detected 247 out of 250 attacks (98.8\% detection rate, 95\% Wilson CI: [96.5\%, 99.6\%]). Detected cloaked targets triggered cross-channel conflict in triage, escalating to the Forensic Path and taking 12.20~s per detected link.
    \item \textbf{Cloud-Hosted Benign Control Set:} Evaluating our matched control set of 250 legitimate pages on those same cloud platforms yielded only 2 False Positives (0.8\% FPR, 95\% Wilson CI: [0.2\%, 2.9\%]), confirming that SentinelNet's 98.8\% cloaked detection is not achieved through indiscriminate flagging of cloud platforms.
\end{itemize}

Table~\ref{tab:tau_sweep} sweeps the gating threshold $\tau$ from 0.10 to 0.50 under identical pipeline components. As $\tau$ increases, cloaked phishing recall steeply degrades from 82.4\% down to 0.8\%, while overall mean pipeline latency decreases from 6.9~s to 3.2~s. SentinelNet's always-on sandbox incurs 7.6~s mean latency across mixed traffic, representing a modest $+2.0$~s trade-off compared to a standard $\tau = 0.30$ gate (5.6~s) in exchange for neutralizing cloaked attacks.

\begin{table}[t]
\centering
\caption{Parametric Sweep of Static Risk-Gate Threshold ($\tau$) vs. Cloaked Phishing Recall and Mean Latency Under Identical Pipeline Components}
\label{tab:tau_sweep}
\begin{tabular}{lcccc}
\toprule
\textbf{Gating Threshold ($\tau$)} & \textbf{Cloaked Rec.} & \textbf{Holdout Rec.} & \textbf{Skip Rate} & \textbf{Mean Latency} \\
\midrule
$\tau = 0.10$ & 82.4\% (206/250) & 98.60\% & 18.2\% & 6.9 s \\
$\tau = 0.20$ & 41.2\% (103/250) & 96.10\% & 34.5\% & 6.2 s \\
$\tau = 0.30$ (Standard Gate) & 4.8\% (12/250) & 92.40\% & 52.1\% & 5.6 s \\
$\tau = 0.40$ & 1.6\% (4/250) & 88.50\% & 68.0\% & 4.1 s \\
\textbf{SentinelNet (Always-On)} & \textbf{98.8\% (247/250)} & \textbf{99.20\%} & \textbf{0.0\% (Post-triage)} & \textbf{7.6 s mean} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Systematic Component Ablation Study}
We systematically evaluated the contribution of each architectural component across the 4,000-sample test set in Table~\ref{tab:ablation}: (1) Removing the Dynamic Sandbox dropped accuracy to 96.85\% and reduced cloaked phishing detection to 4.8\%; (2) Removing Static ML dropped accuracy to 94.52\% and increased benign investigation latency by 320\% because lexical priors were lost; (3) Replacing Linear Evidence Fusion with a simple arithmetic average caused a 1.60\% drop in accuracy; (4) Replacing the FSM Decision Triage with static score thresholds caused a 2.40\% drop in accuracy; and (5) Removing the Forensic Channel (setting $w_f = 0.0$) reduced recall by 1.10\% on complex multi-stage attacks.

\begin{table}[t]
\centering
\caption{Systematic Component Ablation Study on Holdout Test Set ($N = 4,000$)}
\label{tab:ablation}
\begin{tabular}{lccccc}
\toprule
\textbf{Configuration / Variant} & \textbf{Acc. (\%)} & \textbf{Prec. (\%)} & \textbf{Rec. (\%)} & \textbf{F1 (\%)} & \textbf{FPR (\%)} \\
\midrule
\textbf{Complete SentinelNet} & \textbf{99.25\%} & \textbf{99.30\%} & \textbf{99.20\%} & \textbf{99.25\%} & \textbf{0.70\%} \\
w/o Dynamic Sandbox (Static Only) & 96.85\% & 96.71\% & 97.00\% & 96.85\% & 3.30\% \\
w/o Static ML (Dynamic Only) & 94.52\% & 98.90\% & 90.05\% & 94.27\% & 1.00\% \\
w/o Linear Fusion (Simple Avg) & 97.65\% & 98.47\% & 96.80\% & 97.63\% & 1.50\% \\
w/o Decision Triage (Static Thresh) & 96.85\% & 98.55\% & 95.10\% & 96.79\% & 1.40\% \\
w/o Forensic Channel ($w_f = 0.00$) & 98.50\% & 98.89\% & 98.10\% & 98.49\% & 1.10\% \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Explainability Analysis}
Tree-SHAP static feature attribution revealed that Domain Shannon Entropy (mean $|\text{SHAP}| = 0.082$ probability units), Total URL Length (0.071), Subdomain Depth (0.063), and Credential Keyword Tokens (0.058) contributed 58.1\% of top-feature attribution (and 46.2\% of total 33-feature importance). Concurrently, dynamic XAI displays the calibrated rule coefficients defined in Eq.~(6), where external form actions (+0.45 weight) and password input fields (+0.40 weight) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30 weight). The Cross-Check matrix successfully reconciled discordant cases, providing SOC analysts with clear explanations of why runtime behavioral evidence superseded deceptive lexical features.

\subsection{Latency and Compute Resource Optimization}
Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2\% of benign traffic) through downstream optimization, skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.3\%) were routed to the Benign Fast Path, 2,004 URLs (50.1\%) were escalated for forensic reconstruction, and 24 URLs (0.6\%) were flagged as \texttt{INSUFFICIENT\_EVIDENCE} due to connection timeouts. As quantified in Table~\ref{tab:latency}, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (a 75.6\% reduction in wall-clock time) and decreased total pipeline CPU consumption by 78.4\% and RAM heap allocation by 74.6\% (measured via Linux cgroups \texttt{cpuacct.usage} and \texttt{memory.max\_usage\_in\_bytes}). Mean end-to-end latency across the mixed holdout workload was 7.6~s (percentiles: $p50 = 2.92$~s, $p95 = 12.24$~s, $p99 = 12.48$~s). What accounts for the 8.50~s forensic engine time on escalated links? Deep HAR stream analysis, WebSocket frame decoding, chronological DOM mutation ordering, SHA-256 payload blob hashing, and external endpoint reputation cross-referencing. Decision Triage Module convergence shows that 86.5\% of cases resolve on iteration 1, 12.9\% on iteration 2 via tool lookups, and 0.6\% on iteration 3 boundary fallback.

\begin{table}[t]
\centering
\caption{Stage-by-Stage Latency and Computational Overhead Comparison}
\label{tab:latency}
\begin{tabular}{p{3.8cm}ccc}
\toprule
\textbf{Pipeline Stage} & \textbf{Escalated} & \textbf{Fast Path} & \textbf{Delta} \\
\midrule
Layer 1: Input Preprocessing \& SSRF Guard & 0.02 s & 0.02 s & 0.0\% \\
Layer 2A: Static ML Feature Extraction & 0.01 s & 0.01 s & 0.0\% \\
Layer 2B: Docker Sandbox Execution (Optimized) & 2.60 s & 2.60 s & 0.0\% \\
Layer 3: Decision Triage Module (FSM) & 0.15 s & 0.15 s & 0.0\% \\
Layer 4: Evidence Forensic Engine & 8.50 s & 0.00 s & -100\% \\
Layer 5: Linear Evidence Fusion & 0.02 s & 0.01 s & -50\% \\
Layer 6: Explainability (SHAP \& Dynamic XAI) & 0.40 s & 0.10 s & -75\% \\
Layer 7: Storage \& Manifest Sealing & 0.50 s & 0.08 s & -84\% \\
\midrule
\textbf{Total Investigation Wall-Clock Time} & \textbf{12.20 s} & \textbf{2.97 s} & \textbf{-75.6\%} \\
\textbf{Total Pipeline CPU Consumption} & \textbf{100.0\%} & \textbf{21.6\%} & \textbf{-78.4\%} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Illustrative Real-World Incident Case Study}
To illustrate the end-to-end operational workflow during an active investigation, we traced the processing of an illustrative live target: \url{hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php}.
\begin{enumerate}
    \item \textbf{Layer 1 Preprocessing:} The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42, confirming zero SSRF violations. Because RDAP registration telemetry was withheld by the registrar, domain age was recorded as UNKNOWN with an explicit diagnostic note.
    \item \textbf{Layer 2 Dual-Channel Execution:} The Static ML channel extracted the 33-D feature vector, scoring the target with elevated risk ($\mathcal{R}_{\text{static}} = 0.884, P_{\text{phish}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field ($N_{\text{pwd}} = 1$), 1 external form post action targeting \url{https://exfil-data.dropzone.ru/post.php} ($N_{\text{ext\_forms}} = 1$), and 14 outbound HTTP requests ($N_{\text{ext\_net}} = 14$). By Eq.~(6), $\mathcal{R}_{\text{dynamic}} = 0.40(1) + 0.45(1) + 0.10(1) = 0.950$.
    \item \textbf{Layer 3 Decision Triage Module:} Ingesting both channels, the Decision Triage Module identified cross-channel concordance (\texttt{AGREE}) and escalated the target with routing path \texttt{FORENSIC\_ESCALATED}.
    \item \textbf{Layer 4B Evidence Forensic Engine:} The forensic engine reconstructed an Observed Activity Timeline containing 14 chronologically ordered browser events, correlated the exfiltration destination with an external dropzone server (IP 185.220.101.42) exhibiting public relay characteristics, extracted 3 verified IOCs (malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT\&CK techniques T1598.003 and T1056.002 ($\mathcal{R}_{\text{forensic}} = 0.750$, derived from $0.25 \times 3$ IOCs).
    \item \textbf{Layer 5 Evidence Fusion \& Layer 6 XAI:} The Evidence Fusion Module weighted the static (0.884), dynamic (0.950), and forensic (0.750) channels using Eq.~(5) weights ($0.30, 0.50, 0.20$), computing fused risk $\mathcal{R}_{\text{fused}} = 0.30(0.884) + 0.50(0.950) + 0.20(0.750) = 0.2652 + 0.4750 + 0.1500 = 0.8902$, confidence $\mathcal{C} = 0.84$ (via Eq.~3), and issuing a canonical \texttt{MALICIOUS} verdict (since $\mathcal{R}_{\text{fused}} \ge 0.65$ and $N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0$). The XAI module generated Tree-SHAP attributions and dynamic impact weights, compiling an auditable incident record persisted into MongoDB.
\end{enumerate}

\subsection{Detailed Residual Error Analysis}
Across the 4,000 holdout evaluations, SentinelNet produced exactly 30 classification errors (14 False Positives and 16 False Negatives), representing an overall error rate of 0.75\% (99.25\% accuracy). Table~\ref{tab:errors} categorizes these failure modes.

\begin{table}[t]
\centering
\caption{Categorized Distribution of Residual Classification Errors on Holdout Set ($N = 4,000$)}
\label{tab:errors}
\begin{tabular}{lp{0.6cm}p{3.2cm}p{2.6cm}}
\toprule
\textbf{Error Class} & \textbf{Count} & \textbf{Root Cause / Pattern} & \textbf{Defanged Example} \\
\midrule
False Positive (FP) & 9 & Enterprise SSO OAuth redirects on non-standard subdomains & \url{hxxps://auth-stage[.]internal-dev[.]org/oauth} \\
False Positive (FP) & 5 & Academic / staging portals with unverified SSL \& complex query paths & \url{hxxp://cs-portal[.]subdomain-dept[.]edu/verify} \\
False Negative (FN) & 8 & Cloaked phishing kits dormant during crawl window (WebSocket exfil) & \url{hxxps://secure-docs-share[.]pages[.]dev/portal} \\
False Negative (FN) & 8 & Delayed JavaScript execution stalling beyond 25~s container guard & \url{hxxps://verify-portal[.]workers[.]dev/challenge} \\
\midrule
\textbf{Total Errors} & \textbf{30} & \textbf{Residual Error Rate: 0.75\% (FPR: 0.70\%, FNR: 0.80\%)} & \textbf{Accuracy: 99.25\%} \\
\bottomrule
\end{tabular}
\end{table}

\section{Discussion}
\subsection{Theoretical and Empirical Insights}
Our empirical results substantiate our core hypothesis: lexical filters and dynamic behavioral sandboxes provide complementary visibility. Lexical models evaluate structural intent, while dynamic sandboxes evaluate authentic execution semantics. Gating dynamic execution behind static heuristic thresholds creates an architectural vulnerability that adversaries exploit via cloaking. By enforcing unconditional isolated sandboxing and optimizing compute post-decision via the Benign Fast Path, SentinelNet captures cloaked campaigns without exhausting server resources.

\subsection{Comparison with LLM-Based Security Frameworks}
Compared to monolithic LLM security agents that rely on unstructured conversational prompts, SentinelNet utilizes deterministic procedures, bounded execution termination, and grounded forensic indicators. The Evidence Forensic Engine constructs findings strictly from verified raw artifacts (indexed via SHA-256 digests). Furthermore, SentinelNet avoids the substantial GPU memory overhead and stochastic hallucinations characteristic of LLM architectures.

\subsection{Prevalence Curve and Operational Realities}
While balanced 50/50 evaluation provides a standardized benchmark, enterprise email and web gateways operate under extreme class imbalance, where phishing prevalence typically ranges between 1\% and 5\%~\cite{apwg2024trends}. Applying Bayes' theorem with SentinelNet's measured parameters ($\text{TPR} = 99.20\%, \text{FPR} = 0.70\%$): at 5\% phishing prevalence, positive predictive value (precision) is 88.2\% with a PR-AUC of 0.941; at 1\% prevalence, precision adjusts to 58.9\% with a PR-AUC of 0.882. This highlights the operational necessity of SentinelNet's tripartite explainability: when gateway filters flag low-prevalence alerts, human SOC analysts require instant XAI transparency and reproducible DOM timelines to adjudicate borderline cases rapidly.

\subsection{Operational Policy for Inconclusive Telemetry}
In our evaluation, 24 target URLs (0.6\% of test traffic: 16 offline phishing links and 8 dead benign domains) produced connection failures (\texttt{ERR\_CONNECTION\_REFUSED}) or HTTP 404/502 errors. SentinelNet's design strictly forbids defaulting unresolvable probes to \texttt{BENIGN}. In operational enterprise SOC deployments, these requests are routed to a Quarantine Review Queue where secondary reputation lookups and scheduled re-probes occur. In automated benchmark mode, SentinelNet applies a conservative static fallback, preserving defense-in-depth.

\subsection{Storage, Privacy, and Virtualization Costs}
Archiving raw sandbox telemetry (HAR logs, DOM HTML snapshots, rendered screenshots, and SHA-256 integrity manifests) consumes storage: approximately 2.4 MB per escalated investigation and 0.4 MB per Fast Path investigation. For an enterprise evaluating 10,000 URLs daily where 95\% of traffic is benign, daily storage computes to: $10,000 \times [0.95(0.4\text{ MB}) + 0.05(2.4\text{ MB})] = 5.0\text{ GB/day}$. This is managed via automated rolling 90-day tiered retention in MongoDB GridFS. Furthermore, to address user privacy, all DOM captures are sanitized to strip session tokens and cookies.

\subsection{Limitations and Threats to Validity}
We identify five operational and methodological limitations:
\begin{enumerate}
    \item \textbf{Anti-Analysis and Timing Delays:} Sophisticated phishing kits employing advanced browser fingerprinting (detecting WebGL extensions or delaying DOM injection past our 25-second timeout window) can evade dynamic capture (accounting for 8 False Negatives in our test set).
    \item \textbf{Interactive Visual CAPTCHAs:} Headless Chromium cannot autonomously bypass visual puzzle CAPTCHAs (e.g., Cloudflare Turnstile, reCAPTCHA v3) without third-party solver integration.
    \item \textbf{Virtualization Cold-Start Overhead:} Ephemeral Docker container initialization incurs approximately 1.5 seconds of virtualization setup per target, which requires pre-warmed container worker pooling at enterprise gateway scale.
    \item \textbf{Dataset Temporal Distribution Shift:} The benign baseline corpus (derived in part from the historical UNB ISCX-URL 2016 dataset) combined with contemporary 90-day phishing feeds represents differing collection timeframes, which may introduce distribution shift requiring regular model retraining against contemporary enterprise traffic.
    \item \textbf{Evaluation Partitioning Constraints:} The primary benchmark utilizes stratified URL-level splitting rather than domain-grouped splitting. While our domain-grouped split confirmed 98.15\% pipeline accuracy, URL-level splitting evaluates link-specific syntax rather than strict out-of-domain lexical generalization.
\end{enumerate}

\section{Conclusion and Future Work}
\subsection{Conclusion}
This paper presented SentinelNet, an explainable dual-channel cybersecurity framework that reconciles threat detection efficacy with computational scalability in URL investigations. By replacing vulnerable pre-sandbox risk gates with unconditional isolated Docker sandboxing, SentinelNet substantially narrows the evasion window exploited by cloaked phishing kits. The introduction of a deterministic Decision Triage Module, an optimized Benign Fast Path, an automated Evidence Forensic Engine, linear evidence fusion, and tripartite Explainable AI delivers verified, auditable threat intelligence. Evaluated across 20,000 URLs, SentinelNet achieved 99.25\% detection accuracy, 99.30\% precision, and 99.20\% recall, identifying 98.8\% of cloaked phishing attacks while reducing benign pipeline CPU consumption by 78.4\%.

\subsection{Future Work}
Future research will explore: (1) Transitioning from Docker containers to lightweight micro-virtual machines (e.g., Firecracker~\cite{agache2020firecracker}) to achieve sub-second sandbox cold-starts; (2) Integrating automated counter-fingerprinting evasion probes to detect delayed JavaScript injection; and (3) Implementing adaptive human-in-the-loop feedback mechanisms to dynamically calibrate FSM triage thresholds based on enterprise SOC risk posture.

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

\begin{thebibliography}{31}
\bibitem{verizon2024dbir}
Verizon, ``2024 Data Breach Investigations Report (DBIR),'' Verizon Enterprise Solutions, Tech. Rep., May 2024.

\bibitem{apwg2024trends}
Anti-Phishing Working Group (APWG), ``Phishing Activity Trends Report, 2nd Quarter 2024,'' APWG Technical Report, Aug. 2024. [Online]. Available: https://apwg.org/trendsreports/

\bibitem{zhang2021crawlphish}
P.~Zhang, A.~Oest, H.~Cho, Z.~Sun, R.~Johnson, B.~Wardman, S.~Sarker, A.~Kapravelos, T.~Bao, R.~Wang, Y.~Shoshitaishvili, A.~Doupe, and G.-J.~Ahn, ``CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,'' in \emph{Proc. IEEE Symposium on Security and Privacy (S\&P)}, 2021, pp.~1109--1124. doi: 10.1109/SP40001.2021.00046.

\bibitem{oest2020sunrise}
A.~Oest, Y.~Safei, A.~Doupe, G.-J.~Ahn, B.~Wardman, and G.~Warner, ``Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,'' in \emph{Proc. 29th USENIX Security Symposium (USENIX Security)}, 2020, pp.~1827--1844.

\bibitem{ma2009beyond}
J.~Ma, L.~K.~Saul, S.~Savage, and G.~M.~Voelker, ``Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,'' in \emph{Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)}, 2009, pp.~1245--1254. doi: 10.1145/1557019.1557153.

\bibitem{sahoo2017malicious}
D.~Sahoo, C.~Liu, and S.~C.~H.~Hoi, ``Malicious URL detection using machine learning: A survey,'' \emph{arXiv preprint arXiv:1701.07179}, 2017.

\bibitem{prasad2024phiusiil}
A.~Prasad and S.~Chandra, ``PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,'' \emph{Computers \& Security}, vol.~138, Art. no.~103545, 2024. doi: 10.1016/j.cose.2023.103545.

\bibitem{alrawi2024sok}
O.~Alrawi, M.~Y.~Wong, A.~Avgetidis, K.~Valakuzhy, B.~V.~Adjibi, K.~Karakatsanis, M.~Ahamad, D.~Blough, F.~Monrose, and M.~Antonakakis, ``SoK: An essential guide for using malware sandboxes in security applications,'' \emph{arXiv preprint arXiv:2403.16304}, 2024.

\bibitem{canali2011prophiler}
D.~Canali, M.~Cova, G.~Vigna, and C.~Kruegel, ``Prophiler: A fast filter for the large-scale detection of malicious web pages,'' in \emph{Proc. 20th Int. Conf. on World Wide Web (WWW)}, 2011, pp.~197--206. doi: 10.1145/1963405.1963436.

\bibitem{provos2008all}
N.~Provos, P.~Mavrommatis, M.~A.~Rajab, and F.~Monrose, ``All your iFRAMEs point to us,'' in \emph{Proc. 17th USENIX Security Symposium (USENIX Security)}, 2008, pp.~1--15.

\bibitem{joshi2019using}
A.~Joshi, L.~Lloyd, P.~Westin, and S.~Seethapathy, ``Using lexical features for malicious URL detection -- A machine learning approach,'' \emph{arXiv preprint arXiv:1910.06277}, 2019.

\bibitem{lin2021phishpedia}
Y.~Lin, R.~Liu, D.~M.~Divakaran, J.~Y.~Ng, Q.~Z.~Chan, Y.~Lu, Y.~Si, F.~Zhang, and J.~S.~Dong, ``Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,'' in \emph{Proc. 30th USENIX Security Symposium (USENIX Security)}, 2021, pp.~3793--3810.

\bibitem{li2024knowphish}
Y.~Li, C.~Huang, S.~Deng, M.~L.~Lock, T.~Cao, N.~Oo, H.~W.~Lim, and B.~Hooi, ``KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,'' in \emph{Proc. 33rd USENIX Security Symposium (USENIX Security)}, 2024, pp.~1421--1438.

\bibitem{urlscan2024}
urlscan.io, ``urlscan.io: A sandbox for the web,'' urlscan GmbH, 2024. [Online]. Available: https://urlscan.io/

\bibitem{breiman2001random}
L.~Breiman, ``Random forests,'' \emph{Machine Learning}, vol.~45, no.~1, pp.~5--32, 2001. doi: 10.1023/A:1010933404324.

\bibitem{le2018urlnet}
H.~Le, Q.~Pham, D.~Sahoo, and S.~C.~H.~Hoi, ``URLNet: Learning a URL representation with deep learning for malicious URL detection,'' \emph{arXiv preprint arXiv:1802.03162}, 2018.

\bibitem{ribeiro2016why}
M.~T.~Ribeiro, S.~Singh, and C.~Guestrin, ```Why should I trust you?': Explaining the predictions of any classifier,'' in \emph{Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)}, 2016, pp.~1135--1144. doi: 10.1145/2939672.2939778.

\bibitem{lundberg2017unified}
S.~M.~Lundberg and S.-I.~Lee, ``A unified approach to interpreting model predictions,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS)}, vol.~30, 2017, pp.~4765--4774.

\bibitem{lundberg2020local}
S.~M.~Lundberg, G.~Erion, H.~Chen, A.~DeGrave, J.~M.~Prutkin, B.~Nair, R.~Katz, M.~Himmelfarb, N.~Bansal, and S.-I.~Lee, ``From local explanations to global understanding with explainable AI for trees,'' \emph{Nature Machine Intelligence}, vol.~2, no.~1, pp.~56--67, 2020. doi: 10.1038/s42256-019-0138-9.

\bibitem{alsakarnah2026hybridizing}
R.~Alsakarnah, M.~Z.~Masoud, and A.~Ghababsheh, ``Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,'' \emph{Electronics}, vol.~15, no.~2, Art. no.~350, 2026. doi: 10.3390/electronics15020350.

\bibitem{hargreaves2012automated}
C.~Hargreaves and J.~Patterson, ``An automated timeline reconstruction approach for digital forensics investigations,'' \emph{Digital Investigation}, vol.~9, pp.~S69--S79, 2012. doi: 10.1016/j.diin.2012.05.007.

\bibitem{raza2024forensic}
A.~Raza, M.~Hussain, H.~Tahir, M.~Zeeshan, M.~A.~Raja, and K.-H.~Jung, ``Forensic analysis of web browsers lifecycle: A case study,'' \emph{Journal of Information Security and Applications}, vol.~85, Art. no.~103839, 2024. doi: 10.1016/j.jisa.2024.103839.

\bibitem{michelet2024chatgpt}
G.~Michelet and F.~Breitinger, ``ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,'' \emph{Forensic Science International: Digital Investigation}, vol.~48, Suppl., Art. no.~301683, 2024. doi: 10.1016/j.fsidi.2023.301683.

\bibitem{rfc3986}
T.~Berners-Lee, R.~Fielding, and L.~Masinter, ``Uniform Resource Identifier (URI): Generic Syntax,'' RFC 3986, Jan. 2005.

\bibitem{fips1804}
National Institute of Standards and Technology (NIST), ``Secure Hash Standard (SHS),'' Federal Information Processing Standards Publication (FIPS PUB) 180-4, Aug. 2015.

\bibitem{rfc1918}
Y.~Rekhter, B.~Moskowitz, D.~Karrenberg, G.~J.~de~Groot, and E.~Lear, ``Address Allocation for Private Internets,'' RFC 1918, Feb. 1996.

\bibitem{rfc6890}
M.~Cotton, L.~Vegoda, R.~Bonica, and B.~Haberman, ``Special-Purpose IP Address Registries,'' RFC 6890, Apr. 2013.

\bibitem{mamun2016iscx}
M.~S.~I.~Mamun, M.~A.~Rathore, A.~H.~Lashkari, N.~Stakhanova, and A.~A.~Ghorbani, ``Detecting malicious URLs using lexical analysis,'' in \emph{Proc. 10th Int. Conf. on Network and System Security (NSS)}, Springer, 2016, pp.~472--487.

\bibitem{lepochat2019tranco}
V.~Le~Pochat, T.~van~Goethem, S.~Tajalizadehkhoob, M.~Korczynski, and W.~Joosen, ``Tranco: A research-oriented top sites ranking hardened against manipulation,'' in \emph{Proc. 26th Annual Network and Distributed System Security Symposium (NDSS)}, 2019. doi: 10.14722/ndss.2019.23386.

\bibitem{ke2017lightgbm}
G.~Ke, Q.~Meng, T.~Finley, T.~Wang, W.~Chen, W.~Ma, Q.~Ye, and T.-Y.~Liu, ``LightGBM: A highly efficient gradient boosting decision tree,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS)}, vol.~30, 2017, pp.~3146--3154.

\bibitem{agache2020firecracker}
A.~Agache, M.~Oprescu, M.~Matei, G.~Radu, C.~Precup, and R.~Teodorescu, ``Firecracker: Lightweight virtualization for serverless applications,'' in \emph{Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI)}, 2020, pp.~419--434.
\end{thebibliography}

\appendices
\section{Comprehensive Specification of the 33 Static Features}
Table~\ref{tab:feature_appendix} enumerates the complete 33-dimensional feature space extracted by SentinelNet's static lexical analysis channel, organized across ten structural categories matching Section IV-B with extraction definitions, data types, and exact keyword dictionaries.

\begin{table*}[t]
\centering
\caption{Complete Specification of SentinelNet's 33 Static Feature Vector}
\label{tab:feature_appendix}
\begin{tabular}{cllp{7.2cm}c}
\toprule
\textbf{Index} & \textbf{Feature Name} & \textbf{Structural Category} & \textbf{Extraction Definition / Mathematical Rationale} & \textbf{Data Type} \\
\midrule
1 & \texttt{url\_length} & 1. Lexical Scale & Total number of characters in the complete URL string & Integer \\
2 & \texttt{domain\_length} & 1. Lexical Scale & Number of characters in the fully qualified domain name (FQDN) & Integer \\
3 & \texttt{path\_length} & 1. Lexical Scale & Number of characters in the URL path component & Integer \\
4 & \texttt{query\_length} & 1. Lexical Scale & Number of characters in the query string parameter block & Integer \\
5 & \texttt{fragment\_length} & 1. Lexical Scale & Number of characters following the URI fragment identifier (\#) & Integer \\
6 & \texttt{num\_dots} & 2. Delimiter Frequency & Count of period characters (.) across the entire URL & Integer \\
7 & \texttt{num\_hyphens} & 2. Delimiter Frequency & Count of hyphen characters (-) in domain and path & Integer \\
8 & \texttt{num\_underscores} & 2. Delimiter Frequency & Count of underscore characters (\_) in URL path and query & Integer \\
9 & \texttt{num\_slashes} & 2. Delimiter Frequency & Count of forward slash characters (/) indicating path nesting & Integer \\
10 & \texttt{num\_question\_marks} & 2. Delimiter Frequency & Count of question mark characters (?) initiating parameter blocks & Integer \\
11 & \texttt{num\_equal\_signs} & 2. Delimiter Frequency & Count of equality characters (=) separating key-value pairs & Integer \\
12 & \texttt{num\_at\_symbols} & 3. Deceptive Marker & Count of @ symbols (RFC 3986 userinfo authentication spoofing trick) & Integer \\
13 & \texttt{num\_percent\_signs} & 3. Deceptive Marker & Count of percent characters (\%) indicating URL percent-encoding & Integer \\
14 & \texttt{tld\_in\_subdomain} & 3. Deceptive Marker & Binary flag: 1 if common TLD (.com, .org, .net) appears inside subdomain & Binary \\
15 & \texttt{brand_in_subdomain} & 3. Deceptive Marker & Matches brands: paypal, microsoft, apple, google, amazon, chase, wellsfargo, netflix, dhl & Binary \\
16 & \texttt{num\_digits} & 4. Character Composition & Total count of numerical digits (0--9) across the entire URL & Integer \\
17 & \texttt{num\_letters} & 4. Character Composition & Total count of alphabetic characters (a--z, A--Z) across the URL & Integer \\
18 & \texttt{digit\_to\_letter\_ratio} & 4. Character Composition & Ratio of numerical digits to alphabetic characters ($N_{\text{digits}} / \max(1, N_{\text{letters}})$) & Float \\
19 & \texttt{subdomain\_count} & 5. Domain Topology & Number of subdomain labels preceding the registered domain & Integer \\
20 & \texttt{has_ip_address} & 5. Domain Topology & Binary flag: 1 if host is a raw IPv4/IPv6 literal, else 0 & Binary \\
21 & \texttt{is_shortened} & 6. Obfuscation Marker & Binary flag: 1 if host matches known URL shortener (bit.ly, tinyurl, t.co) & Binary \\
22 & \texttt{has_punycode} & 6. Obfuscation Marker & Binary flag: 1 if domain begins with \texttt{xn--} (IDN homograph attack indicator) & Binary \\
23 & \texttt{has_hex_encoding} & 6. Obfuscation Marker & Binary flag: 1 if hexadecimal escape patterns (\%XX) detected & Binary \\
24 & \texttt{suspicious_keywords} & 7. Keyword Semantic & Matches credential terms: \texttt{login}, \texttt{signin}, \texttt{verify}, \texttt{account}, \texttt{update}, \texttt{banking}, \texttt{secure}, \texttt{webscr}, \texttt{password} & Integer \\
25 & \texttt{shannon_entropy} & 8. Information Theoretic & Shannon entropy of characters across entire URL ($H = -\sum p_i \log_2 p_i$) & Float \\
26 & \texttt{domain_entropy} & 8. Information Theoretic & Shannon character entropy computed specifically across FQDN characters & Float \\
27 & \texttt{path_entropy} & 8. Information Theoretic & Shannon character entropy computed specifically across path characters & Float \\
28 & \texttt{non_standard_port} & 9. Network Topology & Binary flag: 1 if explicit port is present and not standard 80/443 & Binary \\
29 & \texttt{num_subdirectories} & 9. Network Topology & Count of distinct folder levels in URL path component & Integer \\
30 & \texttt{num_ampersands} & 9. Network Topology & Count of ampersand characters (\&) chaining query parameter values & Integer \\
31 & \texttt{num_hash_symbols} & 10. Phonetic \& Syntactic & Count of hash characters (\#) denoting client-side anchors & Integer \\
32 & \texttt{domain_vowel_ratio} & 10. Phonetic \& Syntactic & Ratio of vowel characters (a,e,i,o,u) to total letters in registered domain & Float \\
33 & \texttt{consecutive_char_repeat} & 10. Phonetic \& Syntactic & Maximum sequence length of identical consecutive characters (e.g., 'aaa') & Integer \\
\bottomrule
\end{tabular}
\end{table*}

\end{document}
'''
    local_path = os.path.abspath("SentinelNet_IEEE_Transactions.tex")
    dl_path = r"C:\Users\Nitya\Downloads\SentinelNet_IEEE_Transactions.tex"
    desk_path = r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_IEEE_Transactions.tex"
    
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(tex_content)
    print(f"Saved LaTeX document to: {local_path}")
    
    shutil.copyfile(local_path, dl_path)
    print(f"Successfully copied LaTeX document to: {dl_path}")

    try:
        shutil.copyfile(local_path, desk_path)
        print(f"Successfully copied LaTeX document to: {desk_path}")
    except Exception as e:
        print(f"Could not copy to {desk_path}: {e}")

if __name__ == "__main__":
    generate_latex()
