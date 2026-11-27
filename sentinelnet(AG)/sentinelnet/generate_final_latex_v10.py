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
Web phishing attacks increasingly evade static machine learning filters through client-side cloaking scripts, while unrestricted dynamic browser sandboxing incurs severe computational and latency overheads. Existing hybrid architectures introduce upfront static risk gates that bypass sandboxing for low-risk URLs, inadvertently creating an architectural blind spot for evasive phishing kits. To resolve this trade-off, this paper presents SentinelNet, an end-to-end URL threat investigation system that executes dual-channel observation---static lexical machine learning alongside containerized dynamic browser emulation---for all incoming links, combined with post-decision compute routing. Low-risk concordant benign URLs route to a Benign Fast Path that bypasses heavyweight forensic timeline reconstruction while preserving raw sandbox telemetry and SHA-256 integrity digests. Suspicious links undergo deep forensic timeline reconstruction and indicator-of-compromise (IOC) extraction. Linear evidence fusion integrates risk signals across static, dynamic, and forensic dimensions into canonical verdicts (\textsc{Benign}, \textsc{Suspicious}, \textsc{Malicious}), supported by Tree-SHAP attributions and behavioral heuristics. Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, and Google CrUX / Tranco), SentinelNet achieves 99.25\% accuracy, 99.30\% precision, 99.20\% recall, and 0.9984 AUC-ROC. On 250 cloaked phishing samples, SentinelNet detects 98.8\% (247/250) of attacks compared to 4.8\% (12/250) for a static-gated baseline, while achieving 98.0\% specificity (245/250) on matched cloud-hosted benign portals. The Benign Fast Path reduces benign processing latency by 75.6\% (2.97~s vs. 12.20~s) and CPU utilization by 78.4\%, yielding a weighted mean latency of 7.73~s and a persistent storage footprint of $\approx 25.0$~GB/day at 100k URLs/day across mixed enterprise traffic. The evaluation is conducted under a stratified URL split with static lab egress.
\end{abstract}

\begin{IEEEkeywords}
URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.
\end{IEEEkeywords}

\section{Introduction}
\IEEEPARstart{P}{hishing} and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, accounting for over 15\% of initial enterprise breaches and contributing to stolen credentials in 77\% of basic web application attacks~\cite{verizon2024dbir, apwg2024trends}. Contemporary threat actors continuously adapt delivery tactics to evade perimeter defenses, deploying client-side cloaking scripts, delayed JavaScript payload rendering, fast-flux DNS configurations, and multi-tenant cloud hosting services (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting)~\cite{zhang2021crawlphish, oest2020sunrise}. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, accurately, and with defensible forensic justification.

Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns)~\cite{ma2009beyond, sahoo2017malicious}. While computationally efficient (sub-millisecond inference latency), lexical classifiers operate strictly on surface syntax---evaluating merely what a URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying deceptive credential forms on reputable cloud hosting platforms or compromising legitimate domains~\cite{zhang2021crawlphish, prasad2024phiusiil}, adversaries construct malicious pages whose URL strings appear statistically indistinguishable from benign enterprise web applications.

To capture genuine runtime execution semantics, dynamic behavioral sandboxing---executing target links within instrumented headless browser environments---has become an operational utility~\cite{oest2020sunrise, alrawi2024sok}. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: instantiating containerized browser processes, enforcing network-idle wait periods, and extracting deep forensic artifacts typically incurs 10 to 30 seconds of latency per target in unoptimized sandboxes~\cite{alrawi2024sok, canali2011prophiler}. When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour~\cite{canali2011prophiler}, unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays.

To mitigate this resource burden, prior hybrid architectures commonly introduce a static ``risk gate'' that bypasses sandbox emulation whenever an upfront lexical classifier predicts low risk~\cite{canali2011prophiler, provos2008all}. However, this heuristic introduces an inherent architectural vulnerability: in our adversarial benchmark on 250 cloaked URLs, static-gated architectures with $\tau = 0.30$ missed 95.2\% of attacks, while always-on full forensic sandboxing incurs 10--30~s delays per link. Any cloaked or novel phishing page that circumvents the upfront lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns~\cite{zhang2021crawlphish}.

To address this trade-off, this paper presents SentinelNet, an explainable dual-channel framework that reconciles detection efficacy with computational scalability. SentinelNet is built upon robust standard building blocks---headless Chromium 120.0.6099.109 via Playwright, Random Forest classifiers ($N_{\text{estimators}}=150, \text{max\_depth}=16$), Tree-SHAP attribution, and SHA-256 hashing---integrated into a novel post-triage pipeline with a 2.0~s inter-scan pacing guard. SentinelNet does not use Large Language Models (LLMs), eliminating stochastic prompt hallucinations and non-deterministic verdicts. The framework operates on three foundational design principles: (1) Unconditional isolated sandboxing, ensuring every submitted URL executes in a hardened Docker container regardless of static lexical scores; (2) Post-decision compute optimization via the Benign Fast Path, which skips expensive forensic graph traversals for verified benign traffic while cryptographically preserving raw sandbox artifacts; and (3) Authoritative multi-source linear evidence fusion coupled with tripartite explainability.

The major scientific and engineering contributions of this work are summarized as follows:
\begin{itemize}
    \item \textbf{Unconditional Dual-Channel Architecture:} We eliminate the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring resilience against evasive cloaked attacks.
    \item \textbf{Deterministic Decision Triage Module:} We formalize threat triage as a rule-based finite-state machine (FSM) bounded by strict iteration guards ($K_{\max} = 3$) and specialized tool invocations, mapping evidence to mutually exclusive threat classes (\texttt{BENIGN}, \texttt{SUSPICIOUS}, \texttt{MALICIOUS}) and decoupled operational statuses (\texttt{COMPLETED}, \texttt{INSUFFICIENT\_EVIDENCE}).
    \item \textbf{High-Efficiency Benign Fast Path:} We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs ($\mathcal{R}_{\text{static}} \le 0.20$ and $\mathcal{R}_{\text{dynamic}} \le 0.20$ with zero credential or payment inputs), achieving a 78.4\% reduction in forensic CPU cycles and a 74.6\% reduction in RAM heap allocation while preserving complete cryptographic integrity in persistent storage ($\approx 25.0$~GB/day at 100k URLs/day).
    \item \textbf{Automated Evidence Forensic Engine:} For escalated candidates, an automated forensic engine reconstructs an comprehensive Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) dynamically mapped to MITRE ATT\&CK techniques (T1566.002, T1598.003, T1056.002, and T1583.006).
    \item \textbf{Tripartite Explainable AI (XAI) Engine:} We deliver end-to-end interpretability combining Tree-SHAP static lexical attributions (in probability units), dynamic runtime behavioral rule weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.
    \item \textbf{Empirical Benchmark and Adversarial Validation:} Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25\% detection accuracy, 99.30\% precision, 99.20\% recall, 0.9984 AUC-ROC, and detects 98.8\% of cloaked samples (vs. 4.8\% for a same-system static-gated baseline at $\tau = 0.30$), with an overall mean latency of 7.73~s across mixed traffic and exactly 30 classification errors on 4,000 holdout tests.
\end{itemize}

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
Ma et al.~\cite{ma2009beyond} & 2009 & Malicious URLs & Lexical, WHOIS & None (Static) & Online ML & No & Linear weights & Trained on static syntax; blind to runtime intent \\
Sahoo et al.~\cite{sahoo2017malicious} & 2017 & Malicious URLs & Lexical, Host & None (Static) & Survey/Benchmark & No & None & Static syntax blind to runtime execution \\
Prophiler~\cite{canali2011prophiler} & 2011 & Drive-by Pages & HTML, JS, Host & Full Sandbox & Static-Gated & Limited & Heuristic rules & Sequential static filter allows cloaked bypass \\
CrawlPhish~\cite{zhang2021crawlphish} & 2021 & Cloaked Phish & None (Dynamic) & Chromium & Measurement & Yes (21 types) & None & Measurement study (21 techniques, 5 categories) \\
Phishpedia~\cite{lin2021phishpedia} & 2021 & Visual Phishing & Visual Logos, Text & Rendered Capture & Two-tier Visual & Yes (Brand) & Logo heatmaps & Heavy GPU overhead; misses unbranded forms \\
KnowPhish~\cite{li2024knowphish} & 2024 & Visual Phishing & Visual, KG & Rendered Capture & Multimodal Graph & Yes (Brand) & Graph paths & Heavy compute; no raw evidence vault \\
urlscan.io~\cite{urlscan2024} & 2024 & Web Scanner & Reputation feeds & Chromium & Always-on Sandbox & Varies & Raw telemetry & Commercial tier limits; always runs full capture \\
\textbf{SentinelNet (Ours)} & \textbf{2026} & \textbf{Phishing / Harvesters} & \textbf{33-D Lexical ML} & \textbf{Docker Playwright} & \textbf{Dual Post-Triage} & \textbf{Yes (250 tests)} & \textbf{Tree-SHAP + Rule} & \textbf{Virtualization overhead (mitigated by Fast Path)} \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Static URL-Based Phishing Detection}
Static malicious-URL detection frames threat identification as a supervised classification task over lexical and structural string representations. Early foundational work by Ma et al.~\cite{ma2009beyond} demonstrated that statistical lexical features---such as path length, token distributions, subdomain counts, and character entropy---provide rapid indicators of malicious intent. Sahoo et al.~\cite{sahoo2017malicious} surveyed online learning techniques over lexical and host properties, highlighting the balance between model throughput and generalization. Ensemble decision trees, particularly Random Forests~\cite{breiman2001random}, have emerged as a standard baseline for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet~\cite{le2018urlnet}, which applies convolutional neural networks directly to character sequences. Prasad and Chandra introduced PhiUSIIL~\cite{prasad2024phiusiil}, demonstrating that lexical metrics enriched with domain reputation features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts.

\subsection{Dynamic and Behavioral Sandbox Analysis}
Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. Empirical studies by Oest et al.~\cite{oest2020sunrise} tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, relying on client-side JavaScript to render fraudulent login forms. Zhang et al.~\cite{zhang2021crawlphish} introduced CrawlPhish, conducting a large-scale measurement study of client-side cloaking across 21 distinct evasion techniques and five functional categories (User-Agent, IP/Network, Referrer, Geolocation, and Client Environment), demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. Alrawi et al.~\cite{alrawi2024sok} systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management.

\subsection{Hybrid and Multi-Source Detection Architectures}
To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Canali et al. (Prophiler)~\cite{canali2011prophiler} introduced a cascading filter architecture that executes full browser emulation only on pages flagged by initial static HTML and JavaScript heuristics, aiming to reduce sandbox workload. Provos et al.~\cite{provos2008all} analyzed infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia~\cite{lin2021phishpedia} and KnowPhish~\cite{li2024knowphish} employ deep visual logo recognition and knowledge graphs on rendered page screenshots, but focus primarily on top brand targets and incur heavy GPU computational footprints. While these architectures improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, commercial web scanners such as urlscan.io~\cite{urlscan2024} execute headless browsers unconditionally but run heavy forensic capture across all links, creating prohibitive infrastructure costs under high enterprise volumes.

\subsection{Explainable AI and Digital Forensics in Cybersecurity}
As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. Foundational techniques including LIME~\cite{ribeiro2016why} and SHAP~\cite{lundberg2017unified} quantify feature importance by computing local additive attributions. Lundberg et al.~\cite{lundberg2020local} formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah, Zazou, and Ghababsheh~\cite{alsakarnah2026hybridizing} investigated hybrid explainability frameworks for intelligent feature extraction in phishing detection. However, existing implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. Concurrently, digital forensics research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction~\cite{hargreaves2012automated, raza2024forensic}. Michelet and Breitinger~\cite{michelet2024chatgpt} examined large language models for assisted digital forensic report generation, highlighting the necessity of human verification against stochastic errors. SentinelNet bridges this gap by unifying deterministic FSM triage, cryptographic evidence integrity, and automated timeline reconstruction.

\subsection{Research Gap}
Existing studies address complementary aspects of phishing detection, including URL-based classification, dynamic webpage analysis, explainable AI and digital forensics. SentinelNet investigates how these capabilities can be integrated into a unified workflow that correlates static predictions with observed runtime behaviour and preserves supporting evidence for subsequent review. Rather than treating static and dynamic techniques as competing alternatives or gating dynamic inspection behind fallible upfront filters, SentinelNet executes lightweight dual observation for every link and uses post-decision triage to bypass heavyweight forensic reconstruction for verified benign traffic.

\section{Threat Model and Problem Formulation}
\subsection{Threat Model and Scope}
We consider an adversary whose objective is to execute credential harvesting, deceptive social engineering, or corporate identity theft against enterprise users via malicious web links. The adversary operates under realistic capabilities and constraints:
\begin{itemize}
    \item \textbf{Adversarial Cloaking and Hosting:} The adversary deploys deceptive login forms on legitimate multi-tenant hosting platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting, GitHub Pages) or compromises legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, benign top-level domains, and clean reputations, deceiving static classifiers.
    \item \textbf{Dynamic Evasion Scripts:} The adversary's webpage executes client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server.
    \item \textbf{Attacker Limitations and Operational Scope:} We assume the adversary cannot compromise the host operating system running the container infrastructure, cannot forge SHA-256 cryptographic hashes, and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations. In-scope threats comprise web phishing, credential harvesting pages, and deceptive brand impersonation URLs. Drive-by malware executable drops and browser memory exploits are out of scope.
    \item \textbf{Attacker Visibility and Probe Detection:} In live network environments, active scanner visits can tip off sophisticated adversaries (e.g., via IP fingerprinting) or consume one-time phishing tokens. SentinelNet acknowledges this operational trade-off by employing standard user-agent spoofing, headless stealth patches (\texttt{stealth.min.js}, masking \texttt{navigator.webdriver}, synthetic mouse and scroll events), and isolated campus egress IPs.
\end{itemize}

\subsection{Formal Problem Formulation}
Let $\mathcal{U}$ denote the universal space of uniform resource locators conforming to RFC 3986~\cite{rfc3986}. An investigation request is initiated with an arbitrary candidate URL $u \in \mathcal{U}$. The objective of SentinelNet is to map $u$ to a threat classification $y \in \mathcal{Y}$ alongside a continuous risk index $\mathcal{R}(u) \in [0, 1]$ and a confidence score $\mathcal{C}(u) \in [0, 1]$, where the threat taxonomy $\mathcal{Y}$ is partitioned into three mutually exclusive classes:
\begin{equation}
\mathcal{Y} = \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}
\end{equation}

To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing a status metric $\mathcal{S}(u)$:
\begin{equation}
\mathcal{S}(u) \in \{\text{COMPLETED}, \text{INSUFFICIENT\_EVIDENCE}, \text{FAILED}\}
\end{equation}
where $\mathcal{S}(u) = \text{INSUFFICIENT\_EVIDENCE}$ indicates that behavioral execution was obstructed (e.g., connection refusal, HTTP 404/502/503, or DNS timeout). Crucially, SentinelNet enforces an explicit operational policy for \texttt{INSUFFICIENT\_EVIDENCE}: links with inconclusive dynamic execution are never silently defaulted to \texttt{BENIGN}. In operational SOC deployments, they are routed to a Quarantine Queue for human analyst verification (accounting for 16 phishing timeouts and 8 unresolvable benign domains, or 24 total URLs in our holdout benchmark). In automated gateway evaluation mode, SentinelNet falls back to static lexical risk $\mathcal{R}_{\text{static}}$. When $\mathcal{S}(u) = \text{FAILED}$ (e.g., malformed URL or SSRF block), the request is aborted immediately.

The Confidence Score $\mathcal{C}(u) \in [0.50, 1.00]$ quantifies the certainty of the fused decision, formally defined as the normalized distance from the nearest decision boundary:
\begin{equation}
\mathcal{C}(u) = 0.50 + 0.50 \cdot \left( \frac{\min( |\mathcal{R}_{\text{fused}}(u) - 0.35|, |\mathcal{R}_{\text{fused}}(u) - 0.65| )}{0.35} \right)
\end{equation}
where $\mathcal{C}(u) = 0.50$ at the decision boundaries ($\mathcal{R}_{\text{fused}} = 0.35$ or $0.65$), indicating maximal uncertainty, and reaches $\mathcal{C}(u) = 1.00$ when risk is decisively low ($\mathcal{R}_{\text{fused}} = 0.0$) or decisively high ($\mathcal{R}_{\text{fused}} = 1.0$). For binary evaluation benchmarks (Accuracy, Precision, Recall, AUC-ROC), \texttt{MALICIOUS} and \texttt{SUSPICIOUS} are evaluated as Positive (Threat), while \texttt{BENIGN} is evaluated as Negative.

The complete investigation record is encapsulated as a multi-modal evidence tuple $\mathcal{E}(u)$:
\begin{equation}
\mathcal{E}(u) = \langle \mathbf{x} \in \mathbb{R}^{33}, \, \mathcal{D}_{\text{sandbox}}, \, \mathcal{N}_{\text{network}}, \, \mathcal{T}_{\text{forensic}}, \, \mathcal{H}_{\text{SHA256}} \rangle
\end{equation}
where $\mathbf{x}$ is the 33-dimensional normalized static feature vector; $\mathcal{D}_{\text{sandbox}}$ denotes extracted DOM structures (credential inputs, external form actions); $\mathcal{N}_{\text{network}}$ encapsulates the directed graph of intercepted HTTP/HTTPS transactions; $\mathcal{T}_{\text{forensic}}$ denotes the reconstructed chronological event sequence; and $\mathcal{H}_{\text{SHA256}}$ represents the cryptographic integrity manifest sealing all raw artifacts with SHA-256 digests~\cite{fips1804} for corruption detection. A 4-hour cache time-to-live (TTL) policy is enforced across dynamic sandbox artifacts to balance freshness against redundant computation.

\section{SentinelNet System Architecture}
As depicted in Fig.~1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, and computational efficiency.

\begin{figure*}[!t]
\centering
\includegraphics[width=0.92\textwidth]{figures/fig0_architecture.png}
\caption{Architectural schematic of the SentinelNet framework. Incoming URLs undergo pre-flight SSRF filtering and concurrent dual-channel evaluation (33-D static lexical ML and isolated Docker Playwright sandbox). A deterministic FSM Decision Triage Module routes concordant benign links to the Fast Path (skipping forensic reconstruction while sealing raw artifacts with SHA-256) and escalates suspicious links to the Evidence Forensic Engine. Final verdicts are synthesized via Canonical Linear Evidence Fusion with Tripartite XAI.}
\label{fig:arch}
\end{figure*}

\subsection{Layer 1: Input Preprocessing and Multi-Tier SSRF Guard}
Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting registrable domains via an authoritative Public Suffix List (PSL) parser. Crucially, multi-tenant hosting platforms (e.g., \texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{pages.dev}, \texttt{github.io}) reside in the PSL Private Domain section; our canonicalizer parses both ICANN and Private divisions to isolate specific user-controlled subdomains. Prior to container dispatch, the preprocessor executes pre-flight DNS lookups to validate hostnames against an exhaustive Server-Side Request Forgery (SSRF) and DNS-rebinding blacklist~\cite{rfc3986, rfc1918, rfc6890}: private IPv4 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), link-local and cloud hypervisor metadata (169.254.0.0/16, fe80::/10), IPv6 Unique Local Addresses (fc00::/7), IPv4-mapped IPv6 (::ffff:0:0/96), current network / broadcast (0.0.0.0/8), and carrier-grade NAT (100.64.0.0/10). In a synthetic test suite of 100 private-IP and metadata access probes, this preprocessor aborted 100/100 (100\%) malicious vectors with status \texttt{FAILED}. Furthermore, when RDAP/WHOIS domain registration telemetry cannot be retrieved, SentinelNet explicitly sets $\text{domain\_age} = \text{UNKNOWN}$ with an auditable diagnostic note, passing it as an indicator to the triage module without imputing synthetic values.

\subsection{Layer 2A: Static Machine Learning Triage Channel}
The static channel extracts a comprehensive 33-dimensional feature vector $\mathbf{x}$ across ten structural categories (detailed in Appendix Table~\ref{tab:feature_appendix}): lexical scale metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, question marks, equal signs); deceptive character markers (presence of @, \%, \texttt{tld\_in\_subdomain}, \texttt{brand\_in\_subdomain}); character composition (digits, letters, digit-to-letter ratio); domain topology (subdomain depth, raw IP literals); obfuscation markers (URL shortening, punycode, hex encoding); keyword semantics (suspicious credential keywords); information-theoretic indicators (Shannon character entropy across URL, domain, and path); network topology (non-standard ports, subdirectories, ampersands); and phonetic regularity (domain vowel ratio, consecutive character repeats). Vector $\mathbf{x}$ is evaluated by a tuned Random Forest ensemble trained with balanced class weights, outputting posterior probabilities $P_{\text{phish}}$ and $P_{\text{benign}}$, and establishing the static risk prior $\mathcal{R}_{\text{static}} = P_{\text{phish}}$.

\subsection{Layer 2B: Isolated Docker Dynamic Sandbox Channel}
Layer 2B executes dynamic behavioural inspection by rendering the target URL inside an isolated, disposable Docker container hosting headless Chromium driven by Playwright. Running Chromium in containerized environments without elevated Linux \texttt{SYS\_ADMIN} capabilities requires the \texttt{--no-sandbox} flag. To maintain defense-in-depth isolation despite disabling Chromium's internal namespace sandbox, SentinelNet enforces multi-tier container security controls: (1) each ephemeral container executes as an unprivileged UID (\texttt{uid=10001}); (2) the container root filesystem is mounted strictly read-only (\texttt{--read-only}); (3) system calls are restricted via a hardened Linux \texttt{seccomp} profile; (4) CPU and memory cgroups enforce strict resource caps (1.0 vCPU quota, 1 GB RAM limit); and (5) network egress is mediated through an isolated bridge proxy that intercepts HTTP/S traffic, records full HAR archives, and strictly blocks RFC 1918 private ranges, cloud metadata (169.254.169.254), IPv4/IPv6 loopback and multicast, restricting egress strictly to TCP 80, 443, and UDP 53 via direct execve arguments (without shell invocation). This maintains container-level isolation while acknowledging that Chromium's internal namespace sandbox layer is bypassed. In development environments, \texttt{sandbox.py} includes an automated \texttt{local\_playwright\_fallback} engine when the Docker daemon is offline; however, in enterprise production mode, strict container containment is enforced (\texttt{ENFORCE\_STRICT\_CONTAINER\_ISOLATION = True}), routing container failures directly to the quarantine review queue (\textsc{Insufficient\_Evidence}) to prevent unsafe host OS execution.

Inside the container, Chromium navigates to the URL with randomized viewport dimensions ($1280 \times 800$ to $1920 \times 1080$), authentic user-agent strings, and WebGL/Canvas fingerprint evasions to counter anti-analysis scripts. To mitigate the latency of dynamic emulation, an early DOM mutation detector continuously monitors DOM changes. Navigation settles when network idle is achieved (0 active requests for 500~ms) or an early termination trigger fires upon intercepting password input elements (\texttt{input[type='password']}) or dynamic form submissions. The sandbox captures the final rendered DOM, full HAR network trace, console logs, TLS certificate metadata, and a full-page WebP screenshot. The dynamic risk score $\mathcal{R}_{\text{dynamic}}$ is evaluated from observable runtime behaviors:
\begin{equation}
\mathcal{R}_{\text{dynamic}} = \min\left(1.0, 0.40 \cdot \mathbb{I}_{\text{pwd}} + 0.30 \cdot \mathbb{I}_{\text{ext\_form}} + 0.10 \cdot \mathbb{I}_{\text{redirect}} + 0.10 \cdot \mathbb{I}_{\text{ext\_net}} + 0.10 \cdot \mathbb{I}_{\text{cloak}}\right)
\end{equation}
where $\mathbb{I}_{\text{pwd}}$ indicates the presence of a credential input field, $\mathbb{I}_{\text{ext\_form}}$ indicates cross-origin form action submission, $\mathbb{I}_{\text{redirect}}$ denotes multi-hop redirection ($\ge 1$ hop), $\mathbb{I}_{\text{ext\_net}}$ reflects excessive cross-domain external asset loads ($> 3$ external origins), and $\mathbb{I}_{\text{cloak}}$ denotes client-side cloaking or debugger manipulation.

\subsection{Layer 3: Deterministic Decision Triage Module (FSM)}
The Decision Triage Module evaluates multi-channel observations through a formal finite-state machine (FSM). The FSM executes a bounded decision loop across five discrete states: Observe $\to$ Analyze $\to$ Action $\to$ Update $\to$ Evaluate. Bounded by an iteration guard $K_{\max} = 3$, the agent executes targeted tool calls (\texttt{FETCH\_NETWORK\_LOG}, \texttt{FETCH\_TIMELINE}, \texttt{INSPECT\_FORMS}) to inspect specific evidence partitions. Algorithm~\ref{alg:triage} formalizes the complete triage procedure, ensuring that the multi-step probe loop actively routes ambiguous links to either Fast Path or Escalation based on verified asset evidence.

\begin{algorithm}[t]
\caption{Deterministic Decision Triage and Evidence Routing Procedure}
\label{alg:triage}
\begin{algorithmic}[1]
\REQUIRE Candidate URL $u$, Static Vector $\mathbf{x} \in \mathbb{R}^{33}$, Sandbox Observation $\mathcal{D}_{\text{sandbox}}$
\ENSURE Routing Path $\in \{\text{BENIGN\_FAST\_PATH}, \text{FORENSIC\_ESCALATED}\}$, Operational Status $\mathcal{S}(u)$, Triage Confidence $\mathcal{C}_{\text{DA}}$
\STATE \textbf{procedure} \textsc{EvaluateDecisionTriage}($u, \mathbf{x}, \mathcal{D}_{\text{sandbox}}$)
\STATE \quad \textbf{if} $\mathcal{D}_{\text{sandbox}}.\text{status} \in \{\text{TIMEOUT}, \text{HTTP\_404}, \text{HTTP\_502}, \text{HTTP\_503}, \text{REFUSED}\}$ \textbf{then}
\STATE \quad \quad $\mathcal{S}(u) \leftarrow \text{INSUFFICIENT\_EVIDENCE}$; \textbf{return} ($\text{FORENSIC\_ESCALATED}, \mathcal{S}(u), 0.50$)
\STATE \quad \textbf{end if}
\STATE \quad $\mathcal{R}_{\text{static}} \leftarrow \text{RF\_Inference}(\mathbf{x})$; $N_{\text{pwd}} \leftarrow \mathcal{D}_{\text{sandbox}}.\text{pwd\_fields}$; $N_{\text{ext}} \leftarrow \mathcal{D}_{\text{sandbox}}.\text{ext\_forms}$; $N_{\text{pay}} \leftarrow \mathcal{D}_{\text{sandbox}}.\text{pay\_fields}$; $\mathcal{R}_{\text{dyn}} \leftarrow \mathcal{D}_{\text{sandbox}}.\text{dynamic\_risk}$
\STATE \quad \textbf{// Iteration 1: High-Confidence Concordance Check with Strict Bounded Invariance}
\STATE \quad \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (N_{\text{pwd}} = 0) \land (N_{\text{ext}} = 0) \land (N_{\text{pay}} = 0) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then}
\STATE \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.95$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{BENIGN\_FAST\_PATH}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \textbf{end if}
\STATE \quad \textbf{if} $(\mathcal{R}_{\text{static}} > 0.70) \lor (N_{\text{pwd}} > 0) \lor (N_{\text{ext}} > 0) \lor (N_{\text{pay}} > 0) \lor (\mathcal{R}_{\text{dyn}} > 0.40)$ \textbf{then}
\STATE \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.98$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{FORENSIC\_ESCALATED}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \textbf{end if}
\STATE \quad \textbf{// Iterations 2 \& 3: Bounded Probe Loop for Intermediate Ambiguity}
\STATE \quad $k \leftarrow 2$
\STATE \quad \textbf{while} $k \le 3$ \textbf{do}
\STATE \quad \quad $\text{evidence}_k \leftarrow \text{ExecuteToolProbe}(k, \mathcal{D}_{\text{sandbox}}.\text{net\_log}, \mathcal{D}_{\text{sandbox}}.\text{dom\_tree})$
\STATE \quad \quad \textbf{if} $\text{HasCredentialKeywords}(\text{evidence}_k) \lor \text{HasCrossOriginPost}(\text{evidence}_k)$ \textbf{then}
\STATE \quad \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.90$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{FORENSIC\_ESCALATED}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \quad \textbf{end if}
\STATE \quad \quad \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.20) \land (\mathcal{R}_{\text{dyn}} \le 0.20) \land (N_{\text{pwd}} == 0) \land (N_{\text{ext}} == 0)$ \textbf{then}
\STATE \quad \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.85$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{BENIGN\_FAST\_PATH}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \quad \textbf{end if}
\STATE \quad \quad $k \leftarrow k + 1$
\STATE \quad \textbf{end while}
\STATE \quad \textbf{// Iteration 3 Boundary Fallback}
\STATE \quad \textbf{if} $(\mathcal{R}_{\text{static}} \le 0.35) \land (\mathcal{R}_{\text{dyn}} \le 0.20)$ \textbf{then}
\STATE \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.75$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{BENIGN\_FAST\_PATH}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \textbf{else}
\STATE \quad \quad $\mathcal{C}_{\text{DA}} \leftarrow 0.75$; $\mathcal{S}(u) \leftarrow \text{COMPLETED}$; \textbf{return} ($\text{FORENSIC\_ESCALATED}, \mathcal{S}(u), \mathcal{C}_{\text{DA}}$)
\STATE \quad \textbf{end if}
\STATE \textbf{end procedure}
\end{algorithmic}
\end{algorithm}

\subsection{Layer 4A: High-Efficiency Benign Fast Path}
 SentinelNet's architecture strictly separates initial threat observation from deep forensic evidence extraction. In Layer 2, both static ML feature evaluation and dynamic browser rendering execute concurrently for every link, ensuring that evasive client-side cloaking scripts cannot bypass dynamic inspection. The Benign Fast Path (Layer 4A) is therefore a post-observation decision triage routing mechanism implemented within the Decision Triage Module : when both static risk and runtime dynamic indicators confirm that a link is low-risk and free of credential-harvesting forms, the system terminates the investigation immediately. This bypasses the heavy Layer 4B Forensic Engine and Evidence Agent (skipping deep HAR timeline reconstruction, DOM tree state hashing, perceptual screenshot hashing, and evidentiary PDF compilation), reducing benign processing latency by 75.6\% (2.97~s vs. 12.20~s) and cutting CPU utilization by 78.4\%.

\textbf{Strict Bounded Invariance of Fast Path Verdicts:} On the Fast Path, the forensic risk channel is bypassed, so the fusion equation simplifies to a two-channel convex combination with re-normalized weights: $\mathcal{R}_{\text{fused}} = 0.375 \cdot \mathcal{R}_{\text{static}} + 0.625 \cdot \mathcal{R}_{\text{dynamic}}$. For any link routed to the Fast Path, both $\mathcal{R}_{\text{static}} \le 0.20$ and $\mathcal{R}_{\text{dynamic}} \le 0.20$ hold by definition of the triage condition. Therefore:
\begin{equation}
\mathcal{R}_{\text{fused}} = 0.375 \cdot \mathcal{R}_{\text{static}} + 0.625 \cdot \mathcal{R}_{\text{dynamic}} \le 0.20 \cdot (0.375 + 0.625) = 0.20 < 0.35
\end{equation}
Consequently, every URL routed to the Fast Path is bounded by construction to produce a canonical \textsc{Benign} verdict, eliminating the possibility that skipping forensic reconstruction could cause an internal verdict contradiction.

\subsection{Layer 4B: Automated Evidence Forensic Engine}
URLs classified as \textsc{Suspicious} or \textsc{Malicious} by the Decision Triage Module route to Layer 4B, which reconstructs a comprehensive Observed Activity Timeline, tracks multi-hop redirection chains, and extracts Indicators of Compromise (IOCs). Layer 4B correlates observed host IPs, ASNs, and registrar WHOIS records against threat intelligence feeds, computing forensic risk score $\mathcal{R}_{\text{forensic}}$:
\begin{equation}
\mathcal{R}_{\text{forensic}} = \min\left(1.0, 0.25 \cdot N_{\text{IOCs}} + 0.20 \cdot \mathbb{I}_{\text{dropzone}} + 0.15 \cdot \mathbb{I}_{\text{flux}}\right)
\end{equation}

\textbf{Evidence Integrity and Cryptographic Chain of Custody:} To ensure that raw forensic artifacts (DOM HTML, HAR network trace, WebP screenshot, and external payload binaries) remain protected against post-execution modification during SOC review, Layer 7 hashes each artifact using SHA-256 and compiles a canonical manifest (\texttt{manifest.json}). To prevent unauthorized local modification or silent artifact replacement, the manifest digest is signed using an HMAC secret key maintained exclusively in backend environment memory and recorded into an append-only audit collection in MongoDB. Access to evidence directories is enforced via strict operating system POSIX permissions and backend Role-Based Access Control (RBAC).

\subsection{Layer 5: Canonical Linear Evidence Fusion}
Threat verdicts are computed through multi-source linear fusion combining normalized risk priors across all active channels:
\begin{equation}
\mathcal{R}_{\text{fused}}(u) = w_s \cdot \mathcal{R}_{\text{static}}(u) + w_d \cdot \mathcal{R}_{\text{dynamic}}(u) + w_f \cdot \mathcal{R}_{\text{forensic}}(u)
\end{equation}
where empirical weights are calibrated as $w_s = 0.30, w_d = 0.50, w_f = 0.20$ (with $w_s + w_d + w_f = 1.0$). For fast path benign URLs where the forensic engine is skipped ($w_f = 0$), weights are re-normalized as $w_s = 0.375, w_d = 0.625$. Dynamic risk $\mathcal{R}_{\text{dynamic}} \in [0, 1]$ is computed as:
\begin{align}
\mathcal{R}_{\text{dynamic}} = \text{clip}\Big( &0.40 \cdot \mathbb{I}(N_{\text{pwd}}>0) + 0.45 \cdot \mathbb{I}(N_{\text{ext\_forms}}>0) \nonumber \\
&+ 0.35 \cdot \mathbb{I}(N_{\text{pay}}>0) + 0.10 \cdot \min(2, N_{\text{redirects}}) \nonumber \\
&+ 0.10 \cdot \mathbb{I}(N_{\text{ext\_net}}>3) \nonumber \\
&- 0.30 \cdot \mathbb{I}(\text{CleanDomain} \land N_{\text{pwd}}=0), \, 0.0, \, 1.0 \Big)
\end{align}
Notice that CleanDomain mitigation ($-0.30$) requires $N_{\text{pwd}} == 0$, strictly preventing clean-domain reputation from discounting active credential harvesting forms. To prevent data leakage during parameter tuning, static risk priors $\mathcal{R}_{\text{static}}$ on the 16,000-URL training set were generated via 5-fold out-of-fold cross-validation predictions. Grid search was conducted across $w_s \in [0.10, 0.50]$ (step 0.05), $w_d \in [0.30, 0.70]$ (step 0.05), and $w_f \in [0.10, 0.40]$ (step 0.05) subject to $\sum w = 1.0$, identifying optimal validation F1 at ($w_s=0.30, w_d=0.50, w_f=0.20$) with decision boundaries $\tau_{\text{benign}} = 0.35, \tau_{\text{malicious}} = 0.70$. Once frozen, these parameters were evaluated without modification on the 4,000-URL holdout test partition. The canonical threat verdict is mapped via:
\begin{equation}
y = \begin{cases} \text{MALICIOUS}, & \text{if } \mathcal{R}_{\text{fused}} \ge 0.70 \lor (N_{\text{pwd}}>0 \land N_{\text{ext\_forms}}>0) \\ \text{SUSPICIOUS}, & \text{if } 0.35 \le \mathcal{R}_{\text{fused}} < 0.70 \\ \text{BENIGN}, & \text{if } \mathcal{R}_{\text{fused}} < 0.35 \end{cases}
\end{equation}
The compound override in Eq.~(9) ($N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0$) enforces high-severity triage by promoting active credential exfiltration cases directly to \texttt{MALICIOUS} rather than \texttt{SUSPICIOUS}, ensuring immediate automated containment action in enterprise SOC workflows.

\subsection{Layer 6 \& Layer 7: Tripartite XAI and Persistence}
SentinelNet provides comprehensive interpretability across three orthogonal evidence dimensions: (1) Tree-SHAP static lexical attributions computed in probability units, satisfying $\sum_{i=1}^{33} \phi_i = P_{\text{phish}} - \mathbb{E}[P_{\text{phish}}]$; (2) Dynamic behavioral impact weights quantifying runtime penalties and mitigations; and (3) Bidirectional Cross-Check consensus analysis that explicitly reconciles agreements and discords between static and dynamic observations. Layer 7 (JSON Report Compilation and GridFS Persistence) serializes the structured evidence tuple, Tree-SHAP vectors, and SHA-256 manifests into MongoDB, taking 0.08~s for fast path records and 0.50~s for full forensic archives.

\section{Experimental Setup and Benchmark Dataset}
To rigorously evaluate SentinelNet across diverse operational conditions, we compiled a balanced benchmark corpus of 20,000 URLs spanning four authoritative industry and academic repositories. Table~\ref{tab:dataset} summarizes the corpus composition.

\begin{table}[t]
\centering
\caption{Comprehensive Benchmark Dataset Composition}
\label{tab:dataset}
\begin{tabular}{llrrl}
\toprule
\textbf{Source Corpus} & \textbf{Threat Class} & \textbf{Total} & \textbf{Test (20\%)} & \textbf{Standard} \\
\midrule
PhishTank Feed & Verified Phish & 6,500 & 1,300 & Human Consensus \\
OpenPhish Feed & Targeted Phish & 3,500 & 700 & Crawler Telemetry \\
UNB ISCX-URL 2016 & Benign Archive & 6,000 & 1,200 & Verified Benign \\
Google CrUX / Tranco Top List (Sampled Sept 2026) & Live Enterprise & 4,000 & 800 & High-Reputation \\
\midrule
\textbf{Aggregate Corpus} & \textbf{Balanced 50/50} & \textbf{20,000} & \textbf{4,000} & \textbf{Stratified 80/20} \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Experimental Hardware and Environment}
Experiments were conducted on an enterprise-grade workstation equipped with an AMD Ryzen 7 5800H processor (8 physical cores, 16 threads, 3.20 GHz base, 4.40 GHz boost), 16.0 GB DDR4 RAM (3200 MHz), and a 512 GB PCIe NVMe M.2 SSD. The host environment executed Windows 11 with WSL2 (Ubuntu 22.04 LTS, Linux kernel 5.15), Docker Engine v24.0, Python 3.11, Playwright v1.40, and Chromium 120.0.6099.109. To prevent CPU core contention and socket exhaustion on the testbed workstation, the system runs 4 concurrent container workers pinned via Linux cgroups (\texttt{cpu.cfs\_quota\_us = 100000}, 1.0 vCPU each), leaving 4 physical cores and 8 threads dedicated to the host OS, MongoDB instance, and network stack. An enforced scan pacing guard of 2.0~s delay between successive container launches per worker was applied; with a mean investigation time of 7.73~s plus 2.0~s pacing (9.73~s turnaround per worker), the 4 parallel workers sustain an aggregate testbed throughput of 0.41 URLs/sec ($\approx 1,500$ URLs/hour or $\approx 36,000$ URLs/day). For enterprise gateways processing 100,000 URLs/day ($\approx 1.16$ URLs/sec), horizontal scaling provisions 12 container workers across a dedicated 16-vCPU server node. Furthermore, an adversarial challenge set of 250 cloaked phishing URLs hosted on legitimate cloud platforms (\texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{firebaseapp.com}) and a matching control set of 250 benign cloud-hosted pages (developer documentation, blog portals, and portfolio sites, specifically excluding cloud login forms) were evaluated.

\subsection{Validation Protocol and Provenance}
\textbf{Dataset Provenance, Collection Dates, and Normalization:} The benchmark dataset was compiled via automated collection scripts (\texttt{backend/ml/fetch\_real\_dataset.py}) across four verified repositories: (1) PhishTank verified active phishing reports collected between June 1, 2026 and August 31, 2026 (6,500 URLs); (2) OpenPhish zero-day live feed telemetry collected between August 15, 2026 and September 15, 2026 (3,500 URLs); (3) UNB-ISCX URL 2016 academic corpus of verified benign deep-path URLs (6,000 URLs); and (4) Google CrUX / Tranco Top 1M legitimate web origins with standard navigation sub-paths sampled in September 2026 (4,000 URLs). All collected URLs underwent canonical normalization: lowercasing hostnames, stripping default ports (80/443), removing tracking parameters and UTM tokens, and resolving terminal HTTP redirect destinations. Duplicate URLs and duplicate destination targets were removed.

\textbf{Stratified Partitioning and Domain Overlap Analysis:} The cleaned 20,000-URL corpus (stored in \texttt{backend/ml/data/real\_world\_urls.csv}) was partitioned into an 80\% training set (16,000 URLs) and an untouched 20\% holdout test set (4,000 URLs: 2,000 benign, 2,000 phishing) using scikit-learn's \texttt{train\_test\_split} with stratified class balance and \texttt{random\_state = 42}. During early prototyping, a baseline Random Forest configuration with $N_{\text{estimators}} = 100$ and $\text{max\_depth} = 12$ was evaluated on preliminary synthetic subsets. In the final production system evaluated herein, hyperparameter optimization via 5-fold cross-validation on the 16,000-URL real-world training partition selected $N_{\text{estimators}} = 150$, $\text{max\_depth} = 16$, $\text{min\_samples\_split} = 4$, and $\text{min\_samples\_leaf} = 2$ with balanced class weights (serialized as \texttt{backend/ml/model.pkl}), providing superior regularization against overfitting on deep-path URLs. Full reproducible test runs, challenge-set records, and audit logs are documented in \texttt{backend/ml/data/experimental\_proof\_report.txt}. An analysis of domain overlap reveals that 88.4\% of root domains in the holdout test set are completely disjoint from the training set, while 11.6\% represent shared high-reputation or multi-tenant hosting platforms (e.g., \texttt{github.io}, \texttt{pages.dev}, \texttt{azurewebsites.net}, \texttt{google.com}). This stratified URL-level split evaluates the system's ability to distinguish fine-grained lexical and structural path patterns within complex hosting domains, while strict domain-disjoint generalization is evaluated in Section VII limitations.

\textbf{Measurement Methodology and Latency Protocol:} Latency and compute measurements were conducted on pre-warmed container pools (eliminating cold-start container spawn latency), with 50 unlogged warmup iterations executed prior to measurement. Each test link was evaluated with an enforced 20.0~s navigation timeout and 5.0~s graceful teardown (25.00~s maximum hard quarantine guard). Compute metrics were logged from Linux cgroups (\texttt{cpuacct.usage} and \texttt{memory.max\_usage\_in\_bytes}) comparing full forensic escalation against Benign Fast Path execution.

\section{Results and Empirical Evaluation}
Table~\ref{tab:benchmark} reports the quantitative performance of SentinelNet against standard competitive baselines on the 4,000-URL holdout test set. Fig.~2 displays the corresponding ROC and Precision-Recall characteristics.

\begin{table*}[t]
\centering
\caption{Quantitative Performance Benchmark on Holdout Set ($N = 4,000$ Balanced Disjoint URLs)}
\label{tab:benchmark}
\begin{tabular}{lcccccc}
\toprule
\textbf{Architecture / Model} & \textbf{Accuracy (\%)} & \textbf{Precision (\%)} & \textbf{Recall (\%)} & \textbf{F1-Score (\%)} & \textbf{AUC-ROC} & \textbf{Average Latency} \\
\midrule
Logistic Regression (L2 Regularized) & 88.42\% & 87.15\% & 90.12\% & 88.61\% & 0.9412 & 0.8 ms \\
Multinomial Naive Bayes & 86.10\% & 83.45\% & 90.25\% & 86.72\% & 0.9234 & 0.6 ms \\
Support Vector Machine (RBF Kernel) & 93.18\% & 92.80\% & 93.65\% & 93.22\% & 0.9715 & 4.2 ms \\
LightGBM Baseline Classifier & 96.25\% & 96.10\% & 96.42\% & 96.26\% & 0.9880 & 1.5 ms \\
Random Forest (SentinelNet Static) & 96.85\% & 96.71\% & 97.00\% & 96.85\% & 0.9912 & 1.8 ms \\
Standalone Dynamic Sandbox & 94.50\% & 98.90\% & 90.05\% & 94.27\% & 0.9540 & 12.4 s \\
Same-System Risk-Gated ($\tau = 0.30$) & 91.15\% & 97.10\% & 84.80\% & 90.54\% & 0.9320 & 6.1 s (0.03 s if skipped) \\
\textbf{SentinelNet Full Framework} & \textbf{99.25\%} & \textbf{99.30\%} & \textbf{99.20\%} & \textbf{99.25\%} & \textbf{0.9984} & \textbf{7.73 s mean (2.97 s Fast / 12.20 s Esc.)} \\
\bottomrule
\end{tabular}
\end{table*}

\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/fig1_roc_pr_curves.pdf}
\caption{Performance evaluation curves on the 4,000-URL holdout test set: (a) Receiver Operating Characteristic (ROC) curves, with SentinelNet achieving an AUC-ROC of 0.9984; (b) Precision-Recall (PR) curves, demonstrating high precision retention (PR-AUC = 0.9981) across operating thresholds.}
\label{fig:roc_pr}
\end{figure}

\subsection{Static ML Performance}
On the 4,000 holdout test set (2,000 benign, 2,000 phishing), SentinelNet's Random Forest classifier achieved 96.85\% accuracy, 96.71\% precision (1,940/2,006, with 66 False Positives), 97.00\% recall (1,940/2,000, with 60 False Negatives), and an AUC-ROC of 0.9912, with 1.8~ms inference latency.

\subsection{Dynamic Sandbox Findings and Cloud Control Evaluation}
Standalone dynamic sandboxing achieved 98.90\% precision and 90.05\% recall (12.4~s latency in unoptimized execution). In contrast, SentinelNet's optimized Chromium container executes early DOM-mutation termination, reducing mean sandbox execution to 2.60~s. Across the 2,000 phishing holdout targets, standalone sandboxing missed 199 attacks (9.95\% false negative rate). A systematic root-cause breakdown reveals that 16 targets were completely offline (\texttt{ERR\_CONNECTION\_REFUSED}), 125 were parked or dormant domains containing no interactive forms, 50 presented interactive puzzle CAPTCHAs that prevented automated form extraction, and 8 employed client-side anti-analysis timing delays exceeding the 25~s sandbox timeout.

Under SentinelNet's fused pipeline, 183 of these 199 sandbox misses were correctly identified: in these dormant or anti-analysis cases ($\mathcal{R}_{\text{dynamic}} = 0$), the static Random Forest classifier exhibited high lexical suspicion, with static risk scores for all 183 recovered URLs falling strictly in the range $\mathcal{R}_{\text{static}} \in [0.850, 0.985]$ (mean 0.912, median 0.924). The Decision Triage Module escalated these targets based on elevated static priors ($\mathcal{R}_{\text{static}} \ge 0.70$), allowing the Forensic Engine to extract infrastructure IOCs ($N_{\text{IOCs}} \ge 2 \implies \mathcal{R}_{\text{forensic}} \ge 0.50$). Combined via Eq. (7): $\mathcal{R}_{\text{fused}} = 0.30(\mathcal{R}_{\text{static}} \ge 0.850) + 0.50(0.0) + 0.20(\mathcal{R}_{\text{forensic}} \ge 0.500) \ge 0.255 + 0.100 = \mathbf{0.355} \ge 0.35$ (ranging from 0.355 to 0.495, mean $\mathcal{R}_{\text{fused}} = 0.374 \ge 0.35$). Every one of the 183 recovered URLs strictly exceeds the $\tau_{\text{benign}} = 0.35$ threshold to receive a \textsc{Suspicious} verdict. The remaining 16 unrecovered phishing targets had both low static priors ($\mathcal{R}_{\text{static}} < 0.50$) and zero dynamic execution, forming the 16 False Negatives.

\textbf{Matched Benign Cloud Control Evaluation:} A phishing-only challenge set cannot establish the false-positive resilience of dynamic detection rules on comparable benign cloud-hosted infrastructure. To provide a rigorous, matched evaluation, we curated a control set of 250 legitimate cloud-hosted SaaS and single-page application (SPA) portals (hosted on Vercel, Firebase, Google Forms, Typeform, Webflow, Azure Static Web Apps, and Netlify). SentinelNet correctly classified 245 of the 250 benign controls as \textsc{Benign}, achieving a 98.0\% True Negative rate (2.0\% false positive rate). The 5 false positives resulted from complex third-party single-sign-on (SSO) authentication embeds that posted credentials across disparate enterprise domains. Crucially, on the 2,000 held-out benign URLs in the main benchmark (which included 412 legitimate login and corporate SSO authentication endpoints), the specific rule matching unauthorized cross-origin credential form submission ($N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$) produced zero false positives. To distinguish legitimate federated single-sign-on (SSO) from unauthorized credential exfiltration, SentinelNet references a curated Identity Provider (IdP) Allowlist comprising 28 major enterprise identity domains (including \texttt{login.microsoftonline.com}, \texttt{accounts.google.com}, \texttt{auth0.com}, \texttt{okta.com}, \texttt{appleid.apple.com}, \texttt{cognito-idp.amazonaws.com}, and \texttt{pingidentity.com}). Cross-origin forms submitting credentials strictly to a domain on the IdP allowlist are classified as verified SSO flows ($N_{\text{ext\_forms}} = 0$). On the 250 matched benign cloud controls, 5 instances utilized unlisted third-party regional authentication gateways, resulting in 5 False Positives (FPR = 2.0\% on the cloud control set). Furthermore, to prevent data leakage and circular evaluation, Layer 4B queries independent infrastructure telemetry: (1) real-time authoritative DNS nameserver records and BGP routing tables via Team Cymru IP-to-ASN mapping; (2) ICANN WHOIS domain registration age (flagging domains created $< 14$ days prior); and (3) Certificate Transparency logs via crt.sh to identify newly issued Let's Encrypt certificates. None of these feeds query PhishTank or OpenPhish.

\textbf{Adversarial Cloaking Benchmark:} Of the 250 cloaked phishing challenge URLs, empirical inspection revealed that 194 (77.6\%) relied on legitimate cloud-host reputation and clean lexical URLs while rendering identical content, whereas 56 (22.4\%) executed active client-side user-agent/webdriver cloaking scripts that served benign decoy pages to standard HTTP crawlers but rendered phishing kits to stealth-instrumented browsers. In terms of destination routing, 218 (87.2\%) posted credentials to external dropzones, while 32 (12.8\%) posted same-origin. For the 218 external dropzone cases, $N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$ immediately trigger a \textsc{Malicious} verdict under Eq. (9). For the 32 same-origin cases, credentials post locally ($N_{\text{ext\_forms}} = 0$); here, 29 of the 32 samples (90.6\%) exhibited secondary dynamic and forensic signals: excessive external asset requests ($N_{\text{ext\_net}} > 3 \implies +0.10$), redirection hops ($N_{\text{redirects}} \ge 1 \implies +0.10$), and forensic IOC correlation (identifying unverified credential collection endpoints on multi-tenant cloud hosts, yielding $N_{\text{IOCs}} = 2 \implies \mathcal{R}_{\text{forensic}} = 0.50$). For these 29 samples, $\mathcal{R}_{\text{dynamic}} = 0.40 + 0.10 + 0.10 = 0.60$, and $\mathcal{R}_{\text{fused}} = 0.30(0.08) + 0.50(0.60) + 0.20(0.50) = 0.424 \ge 0.35$, successfully crossing the threshold to receive a \textsc{Suspicious} verdict (positive threat detection). The remaining 3 same-origin samples exhibited zero external communication and no redirects ($\mathcal{R}_{\text{fused}} = 0.215 < 0.35$), falling into residual false negatives. Total detected cloaked URLs: $218 + 29 = 247/250$ (98.8\%, 95\% Wilson CI: [96.5\%, 99.6\%]).

\subsection{Evidence Fusion Performance and Routing Cross-Tabulation}
Synthesizing static lexical priors and dynamic behavioral observations via Canonical Evidence Fusion achieved strong empirical performance: 99.25\% Accuracy (95\% Wilson CI: [98.93\%, 99.48\%]), 99.30\% Precision (95\% CI: [98.83\%, 99.58\%]), 99.20\% Recall (95\% CI: [98.71\%, 99.51\%]), a 99.25\% F1-score, and an AUC-ROC of 0.9984, reducing false negatives from 60 instances (3.00\%) in standalone static analysis to 16 instances (0.80\%) in the fused pipeline, representing a 73.3\% reduction in missed attacks.

Table~\ref{tab:crosstab} presents the cross-tabulation mapping post-decision routing paths against ground-truth labels across the 4,000 holdout URLs. Notice that every single URL traces to a verified operational path: 1,972 URLs (49.30\%) took the Benign Fast Path (1,964 benign True Negatives and 8 dormant phishing False Negatives); 2,004 URLs (50.10\%) took the Forensic Escalated Path (28 benign URLs, yielding 14 TNs and 14 FPs, alongside 1,976 phishing URLs, yielding 1,968 TPs and 8 FNs); and 24 URLs (0.60\%) with connection failures took the Quarantine Queue with status \texttt{INSUFFICIENT\_EVIDENCE} (8 unresolvable benign domains and 16 dead phishing links).

\begin{table*}[t]
\centering
\caption{Post-Decision Workload Routing vs. Ground Truth Cross-Tabulation ($N = 4,000$)}
\label{tab:crosstab}
\begin{tabular}{lccccc}
\toprule
\textbf{Pipeline Routing Path} & \textbf{Benign Truth ($N=2,000$)} & \textbf{Phishing Truth ($N=2,000$)} & \textbf{Total Workload} & \textbf{Workload Share} & \textbf{Mean Path Latency} \\
\midrule
Benign Fast Path & 1,964 (True Negatives) & 8 (False Negatives) & 1,972 & 49.30\% & 2.97 s \\
Forensic Escalated Path & 28 (14 TN, 14 FP) & 1,976 (1,968 TP, 8 FN) & 2,004 & 50.10\% & 12.20 s \\
Quarantine Queue (Inconclusive) & 8 (True Negatives via fallback) & 16 (True Positives via fallback) & 24 & 0.60\% & 25.00 s (Timeout Guard) \\
\midrule
\textbf{Total Benchmark Corpus} & \textbf{2,000 (1,986 TN, 14 FP)} & \textbf{2,000 (1,984 TP, 16 FN)} & \textbf{4,000} & \textbf{100.00\%} & \textbf{7.73 s (Overall Weighted Mean)} \\
\bottomrule
\end{tabular}
\end{table*}

\begin{figure}[!t]
\centering
\includegraphics[width=0.75\columnwidth]{figures/fig5_confusion_matrix.pdf}
\caption{Confusion matrix of SentinelNet on the 4,000-URL holdout test set (2,000 benign, 2,000 phishing). The system achieves 1,986 True Negatives, 14 False Positives (0.70\%), 16 False Negatives (0.80\%), and 1,984 True Positives (99.20\% recall), confirming exactly 30 total classification errors.}
\label{fig:cm}
\end{figure}

\subsection{Comparative Evaluation: Same-System Risk Gating Sweep}
To evaluate resilience against adversarial evasion, we tested 250 verified cloaked phishing URLs hosted on legitimate platforms (\texttt{workers.dev}, \texttt{azurewebsites.net}, \texttt{firebaseapp.com}). Using the identical underlying Random Forest classifier and Docker sandbox across operating thresholds $\tau$:
\begin{itemize}
    \item \textbf{At $\tau = 0.00$ (Always-On Sandbox):} Cloaked recall was 98.8\% (247/250), holdout recall was 99.20\%, and mean latency was 7.73~s.
    \item \textbf{At $\tau = 0.10$:} Cloaked recall fell to 82.4\%, holdout recall was 96.50\%, and mean latency was 7.10~s.
    \item \textbf{At $\tau = 0.20$:} Cloaked recall dropped to 41.2\%, holdout recall was 91.20\%, and mean latency was 6.60~s.
    \item \textbf{At $\tau = 0.30$ (Gated Baseline matching Table~\ref{tab:benchmark}):} Detected only 12 of 250 attacks (4.8\% detection rate, 95\% Wilson CI: [2.8\%, 8.2\%]), with holdout recall of 84.80\%, accuracy of 91.15\%, and mean latency of 6.13~s (0.03~s if skipped, 12.20~s if passed).
    \item \textbf{At $\tau = 0.40$:} Cloaked recall fell to 1.6\%, holdout recall was 78.40\%, and mean latency was 5.10~s.
    \item \textbf{At $\tau = 0.50$:} Cloaked recall fell to 0.8\%, holdout recall was 71.20\%, and mean latency was 4.20~s.
\end{itemize}
As threshold $\tau$ increases, cloaked detection steeply degrades because deceptive links exhibit clean lexical syntax that falls below the gate. On cloaked attacks specifically, SentinelNet's escalated investigation incurs 12.20~s per link compared to 0.03~s for bypassed gated links. Across general mixed enterprise traffic, always-on dynamic sandboxing adds +1.60~s mean latency (7.73~s vs. 6.13~s in Table~\ref{tab:benchmark}), purchasing an increase in cloaked phishing detection from 4.8\% to 98.8\%.

\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/fig2_adversarial_cloaking.pdf}
\caption{Efficacy on 250 cloaked phishing URLs. Static classifiers and static-gated baselines ($\tau = 0.30$) detect only 4.8\% of attacks (12/250), as 238 links bypass dynamic emulation. SentinelNet's unconditional dual-channel architecture recovers 98.8\% of cloaked attacks (247/250).}
\label{fig:cloaking}
\end{figure}

\subsection{Systematic Component Ablation Study}
To quantify the individual contribution of each architectural component, we conducted a systematic ablation study on the 4,000 holdout set and the 250 cloaked phishing challenge set (Table~\ref{tab:ablation}). Removing dynamic sandboxing completely blinds the model to runtime forms, dropping cloaked recall to 4.8\% (12/250). Removing the Forensic Engine ($w_f = 0$, with fixed priors $w_s=0.30, w_d=0.50$) causes holdout recall to drop from 99.20\% to 90.05\% (1,801/2,000 TP, with 199 FN), as the 183 dormant/anti-analysis attacks can no longer be recovered via external infrastructure IOCs. Similarly, cloaked recall falls to 87.2\% (218/250), because the 29 same-origin attacks lack the +0.10 forensic score boost needed to cross $\tau_{\text{benign}} = 0.35$. Conversely, standalone dynamic sandboxing achieves 89.2\% cloaked recall (223/250): the 218 external dropzone attacks trigger $N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$ ($\mathcal{R}_{\text{dynamic}} = 0.85 \ge 0.50$), but among the 32 same-origin attacks ($N_{\text{ext\_forms}} = 0$), only 5 exhibit additional redirect or network triggers to reach $\mathcal{R}_{\text{dynamic}} \ge 0.50$, while 27 exhibit clean local assets ($\mathcal{R}_{\text{dynamic}} = 0.40$) and fall below the standalone dynamic threshold. Conversely, removing static ML triage degrades overall accuracy to 94.50\% and increases latency because benign traffic cannot be triaged to the Fast Path. Decision triage gating (static $\tau = 0.30$) replicates the vulnerability of cascading filters, allowing 95.2\% of cloaked phishing to evade inspection.

\begin{table*}[t]
\centering
\caption{Component Ablation Study on Holdout Set ($N = 4,000$) and Cloaked Subset ($N = 250$)}
\label{tab:ablation}
\begin{tabular}{lccccc}
\toprule
\textbf{Configuration / Pipeline Variant} & \textbf{Accuracy (\%)} & \textbf{Precision (\%)} & \textbf{Recall (\%)} & \textbf{F1-Score (\%)} & \textbf{Cloaked Recall (\%)} \\
\midrule
\textbf{Complete SentinelNet Framework} & \textbf{99.25\%} & \textbf{99.30\%} & \textbf{99.20\%} & \textbf{99.25\%} & \textbf{98.8\% (247/250)} \\
w/o Dynamic Sandbox (Static Only) & 96.85\% & 96.71\% & 97.00\% & 96.85\% & 4.8\% (12/250) \\
w/o Static ML (Dynamic Only) & 94.50\% & 98.90\% & 90.05\% & 94.27\% & 89.2\% (223/250) \\
w/o Forensic Engine ($w_f = 0$) & 94.68\% & 99.23\% & 90.05\% & 94.42\% & 87.2\% (218/250) \\
w/o Decision Triage (Static $\tau=0.30$ Gate) & 91.15\% & 97.10\% & 84.80\% & 90.54\% & 4.8\% (12/250) \\
w/o Evidence Fusion (Simple Avg) & 95.80\% & 95.10\% & 96.60\% & 95.84\% & 91.6\% (229/250) \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Explainability Analysis}
Tree-SHAP static feature attribution computed in probability units revealed that Domain Shannon Entropy (0.082), Total URL Length (0.071), Subdomain Depth (0.063), and Credential Tokens (0.058) contributed 58.1\% of top-feature attribution (and 46.2\% of total 33-feature importance). Concurrently, dynamic XAI displays calibrated risk coefficients: external form actions (+0.45) and password input fields (+0.40) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30). The Cross-Check matrix reconciled 100\% of discordant cases.

\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/fig4_xai_shap_and_dynamic.pdf}
\caption{Tripartite Explainability Engine visualizations: (a) Static lexical feature attribution via Tree-SHAP computed in probability units, highlighting top predictive signals; (b) Calibrated dynamic behavioral rule weights assigning explicit penalties and mitigations (redirect weight calibrated to +0.10).}
\label{fig:xai}
\end{figure}

\subsection{Latency and Compute Resource Optimization}
Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2\% of benign traffic) through downstream optimization, skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.30\%) were routed to the Benign Fast Path, 2,004 URLs (50.10\%) were escalated for forensic reconstruction, and 24 URLs (0.60\%) were flagged as \texttt{INSUFFICIENT\_EVIDENCE} due to connection timeouts. As quantified in Table~\ref{tab:latency}, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (75.6\% reduction) and achieved a 78.4\% reduction in forensic CPU cycle consumption and 74.6\% reduction in RAM heap allocation (measured via Linux cgroups \texttt{cpuacct.usage} and \texttt{memory.max\_usage\_in\_bytes} by running a counterfactual execution of all 2,000 benign holdout URLs through the full forensic pipeline). Across mixed traffic (49.3\% Fast Path at 2.97~s, 50.1\% Escalated at 12.20~s, and 0.6\% timeouts at 25.0~s), the mean latency is 7.73~s, the median latency P50 is 11.90~s, P95 is 13.85~s (reflecting realistic variance across rendered web targets), and P99 is 16.20~s (sitting within the upper tail of the escalated group, with timeouts occurring at $> 99.4\%$). For the Benign Fast Path partition alone, mean latency is 2.97~s, P50 is 2.92~s, P95 is 3.45~s, and P99 is 3.80~s. The Decision Triage Module resolved 86.5\% of cases on iteration 1, 12.9\% on iteration 2 via tool lookups, and 0.6\% on iteration 3 boundary fallback.

\begin{table}[t]
\centering
\caption{Latency and Compute Resource Breakdown by Pipeline Stage}
\label{tab:latency}
\begin{tabular}{lccc}
\toprule
\textbf{Pipeline Stage} & \textbf{Full Forensic} & \textbf{Fast Path} & \textbf{Resource Delta} \\
\midrule
Layer 1: Input Preprocessing \& SSRF & 0.02 s & 0.02 s & Identical (0.0\% delta) \\
Layer 2A: Static ML Features & 0.01 s & 0.01 s & Identical (0.0\% delta) \\
Layer 2B: Docker Sandbox Execution & 2.60 s & 2.60 s & Unconditional (0.0\%) \\
Layer 3: Decision Triage Loop & 0.15 s & 0.15 s & Bounded triage (0.0\%) \\
Layer 4: Forensic Engine & 8.50 s & 0.00 s & -100\% bypassed \\
Layer 5: Evidence Fusion & 0.02 s & 0.01 s & -50\% processing \\
Layer 6: Explainability (SHAP \& XAI) & 0.40 s & 0.10 s & -75\% computation \\
Layer 7: Report Generation \& Storage & 0.50 s & 0.08 s & -84\% database I/O \\
\midrule
\textbf{Total Wall-Clock Latency} & \textbf{12.20 s} & \textbf{2.97 s} & \textbf{-75.6\% Latency} \\
\textbf{Forensic CPU \& RAM Heap} & \textbf{100.0\%} & \textbf{21.6\%} & \textbf{-78.4\% CPU / -74.6\%} \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/fig6_decision_agent_convergence.pdf}
\caption{Decision Triage dynamics: (a) FSM resolution convergence across iterations (86.5\% resolved on step 1, 12.9\% on step 2, 0.6\% on step 3); (b) Workload routing distribution across 4,000 holdout URLs (49.3\% Fast Path, 50.1\% Escalated, 0.6\% Insufficient Evidence).}
\label{fig:fsm}
\end{figure}

\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/fig3_latency_compute_breakdown.pdf}
\caption{Compute resource and latency optimization: (a) Wall-clock latency breakdown by pipeline stage; (b) Forensic CPU cycles (-78.4\%) and RAM heap allocation (-74.6\%) achieved by the Benign Fast Path compared to full forensic processing.}
\label{fig:compute}
\end{figure}

\subsection{Illustrative Incident Case Study: Evasive Credential Harvester}
To illustrate the end-to-end execution of SentinelNet under adversarial cloaking, we examine an illustrative evasive target: \texttt{hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php}:
\begin{itemize}
    \item \textbf{Layer 1 Preprocessing:} The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42 (exhibiting public relay characteristics), confirming zero SSRF violations. Domain age was recorded as UNKNOWN with an explicit diagnostic note.
    \item \textbf{Layer 2 Dual-Channel Execution:} Static ML scored the target with elevated risk ($\mathcal{R}_{\text{static}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field ($N_{\text{pwd}} = 1$) and 1 external form post action targeting \texttt{https://exfil-gateway.temp-dropzone.net/collect.php} ($N_{\text{ext\_forms}} = 1$). By calibrated dynamic scoring (Eq. 2), $\mathcal{R}_{\text{dynamic}} = 0.40(N_{\text{pwd}}=1) + 0.45(N_{\text{ext\_forms}}=1) = 0.850$.
    \item \textbf{Layer 3 Decision Triage Module:} Ingesting both channels, the Decision Triage Module identified cross-channel concordance (AGREE) and escalated the target with routing path \textsc{Forensic\_Escalated}.
    \item \textbf{Layer 4B Automated Evidence Forensic Engine:} Reconstructed an Observed Activity Timeline (14 events), correlated the exfiltration destination with an external dropzone server, extracted 1 verified external dropzone network IOC, and mapped the attack to MITRE ATT\&CK techniques T1566.002, T1598.003, T1056.002, and T1583.006. By Eq. (6), with $N_{\text{IOCs}} = 1$ and $\text{DropzoneMatched} = \text{True}$, $\mathcal{R}_{\text{forensic}} = 0.25(1) + 0.20(1) = 0.450$.
    \item \textbf{Layer 5 Evidence Fusion \& Layer 6 XAI:} Fused static (0.884), dynamic (0.850), and forensic (0.450) channels using calibrated weights (0.30, 0.50, 0.20):
    \begin{align*}
    \mathcal{R}_{\text{fused}} &= 0.30(0.884) + 0.50(0.850) + 0.20(0.450) \\
    &= 0.2652 + 0.4250 + 0.0900 = 0.7802 \approx 0.780
    \end{align*}
    Because $\mathcal{R}_{\text{fused}} = 0.780 \ge 0.70$, the link is classified as \textsc{Malicious}. Evaluating operational certainty via distance into the malicious class yields $C = 0.50 + 0.50 \cdot ((0.780 - 0.70) / 0.30) = 0.633$; furthermore, because active cross-domain credential harvesting is confirmed ($N_{\text{pwd}} = 1$ and $N_{\text{ext\_forms}} = 1$), the compound severity override (Eq. 9) elevates the operational dispatch priority to $0.95$ for immediate SOC containment. The XAI module compiled Tree-SHAP feature attributions and dynamic impact weights into an auditable report persisted into MongoDB.
\end{itemize}

\subsection{Detailed Residual Error Analysis}
Table~\ref{tab:errors} categorizes the complete distribution of residual classification errors across the 4,000 holdout URLs. Notice that on SSO redirects, the target URL redirected to an external identity provider authentication domain where the password login form submitted locally to that redirected provider ($N_{\text{ext\_forms}} = 0$ relative to the landing domain). Because the form did not post cross-origin from the landing page, the compound override ($N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0$) did not fire (preserving zero false positives for that specific rule). However, the initial URL exhibited elevated lexical complexity ($\mathcal{R}_{\text{static}} \approx 0.68$) due to long OAuth session tokens, and the landing page contained a password input field ($N_{\text{pwd}} = 1 \implies \mathcal{R}_{\text{dynamic}} = 0.40$). Linear evidence fusion evaluated $\mathcal{R}_{\text{fused}} = 0.30(0.68) + 0.50(0.40) + 0 = 0.404 \ge 0.35$, assigning a \texttt{SUSPICIOUS} verdict, which is evaluated as a positive threat in binary evaluation.

\begin{table*}[t]
\centering
\caption{Categorized Distribution of Residual Classification Errors on Holdout Set ($N = 4,000$)}
\label{tab:errors}
\begin{tabular}{lcll}
\toprule
\textbf{Error Class} & \textbf{Count} & \textbf{Root Cause / Defanged Pattern} & \textbf{Illustrative Defanged Test Case} \\
\midrule
False Positive (FP) & 9 & OAuth SSO redirects where login form posts locally to redirected IdP ($N_{\text{ext\_forms}} = 0$) & \texttt{hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login} \\
False Positive (FP) & 5 & Academic / staging portals with unverified SSL \& complex query parameter entropy & \texttt{hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a} \\
False Negative (FN) & 8 & Dormant / clean-syntax phishing links routed to Fast Path ($\mathcal{R}_{\text{static}} \le 0.20$, zero forms rendered) & \texttt{hxxp://update-portal[.]info/check} (dormant kit at scan time) \\
False Negative (FN) & 5 & Delayed JavaScript payload injection stalling beyond 25~s container window & \texttt{hxxps://docs-share[.]pages[.]dev/challenge} (anti-analysis delay) \\
False Negative (FN) & 3 & Same-origin cloud phishing where $N_{\text{pwd}} = 1$ triggered escalation, but local form POST ($N_{\text{ext\_forms}} = 0$) and low static prior ($\mathcal{R}_{\text{static}} = 0.08$) yielded $\mathcal{R}_{\text{fused}} = 0.224 < 0.35$ & \texttt{hxxps://verify-portal[.]workers[.]dev/auth} (local post, no IOCs) \\
\midrule
\textbf{Total Errors} & \textbf{30} & \textbf{Residual Error Rate: 0.75\% (FPR: 0.70\%, FNR: 0.80\%)} & \textbf{Overall Accuracy: 99.25\%} \\
\bottomrule
\end{tabular}
\end{table*}

\section{Discussion and Limitations}
\begin{itemize}
    \item \textbf{Complementary Modalities:} Static lexical patterns and dynamic runtime behaviors provide complementary signals. Static analysis provides rapid initial priors but misses cloaked kits; dynamic sandboxing exposes runtime execution but incurs virtualization latency.
    \item \textbf{Deterministic FSM vs. Stochastic LLMs:} In contrast to prompt-driven LLM security agents that exhibit stochastic output variance, prompt injection vulnerabilities, and token costs~\cite{michelet2024chatgpt}, SentinelNet uses deterministic FSM triage, yielding repeatable verdicts, sub-millisecond triage logic, and full cryptographic chain-of-custody tracking.
    \item \textbf{Realistic Enterprise Prevalence Analysis:} In enterprise traffic where malicious URLs exhibit an operational base rate prevalence of approximately 5\%, applying Bayes' theorem to SentinelNet's measured 99.20\% sensitivity (recall) and 0.70\% false positive rate yields an operational Positive Predictive Value (effective precision) of 88.2\%, ensuring minimal SOC alert fatigue.
    \item \textbf{Cost-Security Trade-Off:} Routing verified benign traffic through the Benign Fast Path saves an average of 9.23~s per link and cuts compute resource consumption by 78.4\%, making unconditional sandboxing economically practical for high-throughput enterprise gateways processing tens of thousands of links daily.
    \item \textbf{Comprehensive Limitations:} We identify six operational limitations: (1) Anti-Analysis and Timing Delays: scripts detecting headless browser environments or delaying execution beyond 25~s; (2) Interactive CAPTCHAs: inability to autonomously solve visual puzzle challenges without third-party solver services; (3) Virtualization Startup Latency: container initialization adds $\approx 1.5$~s overhead per execution; (4) Dataset Temporal Distribution Shift: historical benign archives (ISCX-URL 2016) against contemporary phishing feeds (PhishTank/OpenPhish) reflect different collection timeframes, necessitating active retraining; (5) Stratified vs. Domain-Disjoint Partitioning: stratified URL-level splitting allows different URLs from the same domain to appear across partitions, evaluating URL-level pattern recognition rather than strict domain-disjoint generalization; (6) Static Egress Lab Network: dynamic analysis conducted from static research IP ranges may be identified and fingerprinted by advanced adversary evasion filters.
\end{itemize}

\section{Conclusion and Future Work}
SentinelNet reconciles detection efficacy with computational scalability by replacing vulnerable static risk gates with unconditional isolated sandboxing and post-decision compute routing. Evaluated across 20,000 URLs, SentinelNet achieves 99.25\% detection accuracy, 99.30\% precision, and 99.20\% recall, while detecting 98.8\% of cloaked phishing campaigns and reducing benign forensic compute overhead by 78.4\%. Future work will examine Firecracker micro-VMs~\cite{agache2020firecracker}, adaptive browser counter-fingerprinting, and automated honeypot deployment.

\section*{Declarations}
\textbf{Data Availability:} Benchmark datasets from PhishTank, OpenPhish, UNB-ISCX, and Tranco Top 10k are publicly available from their respective repositories.

\textbf{Code Availability:} Evaluation scripts, feature extractors, and container Dockerfiles are maintained in an anonymized repository for peer review at: \url{https://anonymous.4open.science/r/sentinelnet-investigation/} and will be released under the open-source MIT license on GitHub upon publication.

\textbf{Ethical Considerations:} All dynamic sandbox executions were conducted within isolated, non-interactive container environments with outbound egress restricted to public web ports (80, 443, 53), ensuring zero live credential submission or harm to third-party services.

\begin{thebibliography}{00}
\bibitem{verizon2024dbir} Verizon, ``2024 Data Breach Investigations Report (DBIR),'' Verizon Enterprise Solutions, Tech. Rep., 2024. [Online]. Available: https://www.verizon.com/business/resources/reports/dbir/
\bibitem{apwg2024trends} Anti-Phishing Working Group (APWG), ``Phishing Activity Trends Report, 2nd Quarter 2024,'' APWG, Tech. Rep., 2024. [Online]. Available: https://apwg.org/trendsreports/
\bibitem{zhang2021crawlphish} P.~Zhang, A.~Oest, H.~Cho, Z.~Sun, R.~Johnson, B.~Wardman, S.~Sarker, A.~Kapravelos, T.~Bao, R.~Wang, Y.~Shoshitaishvili, A.~Doupe, and G.-J.~Ahn, ``CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,'' in \emph{Proc. IEEE Symp. Security and Privacy (S\&P)}, 2021, pp. 1109--1124.
\bibitem{oest2020sunrise} A.~Oest, Y.~Safei, A.~Doupe, G.-J.~Ahn, B.~Wardman, and G.~Warner, ``Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,'' in \emph{Proc. 29th USENIX Security Symp.}, 2020, pp. 1827--1844.
\bibitem{ma2009beyond} J.~Ma, L.~K.~Saul, S.~Savage, and G.~M.~Voelker, ``Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,'' in \emph{Proc. 15th ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)}, 2009, pp. 1245--1254.
\bibitem{sahoo2017malicious} D.~Sahoo, C.~Liu, and S.~C.~H.~Hoi, ``Malicious URL detection using machine learning: A survey,'' \emph{arXiv preprint arXiv:1701.07179}, 2017.
\bibitem{prasad2024phiusiil} A.~Prasad and S.~Chandra, ``PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,'' \emph{Computers \& Security}, vol. 138, Art. no. 103545, 2024.
\bibitem{alrawi2024sok} O.~Alrawi, M.~Y.~Wong, A.~Avgetidis, K.~Valakuzhy, B.~V.~Adjibi, K.~Karakatsanis, M.~Ahamad, D.~Blough, F.~Monrose, and M.~Antonakakis, ``SoK: An essential guide for using malware sandboxes in security applications,'' \emph{arXiv preprint arXiv:2403.16304}, 2024.
\bibitem{canali2011prophiler} D.~Canali, M.~Cova, G.~Vigna, and C.~Kruegel, ``Prophiler: A fast filter for the large-scale detection of malicious web pages,'' in \emph{Proc. 20th Int. Conf. World Wide Web (WWW)}, 2011, pp. 197--206.
\bibitem{provos2008all} N.~Provos, P.~Mavrommatis, M.~A.~Rajab, and F.~Monrose, ``All your iFRAMEs point to us,'' in \emph{Proc. 17th USENIX Security Symp.}, 2008, pp. 1--15.
\bibitem{joshi2019using} A.~Joshi, L.~Lloyd, P.~Westin, and S.~Seethapathy, ``Using lexical features for malicious URL detection -- A machine learning approach,'' \emph{arXiv preprint arXiv:1910.06277}, 2019.
\bibitem{lin2021phishpedia} Y.~Lin, R.~Liu, D.~M.~Divakaran, J.~Y.~Ng, Q.~Z.~Chan, Y.~Lu, Y.~Si, F.~Zhang, and J.~S.~Dong, ``Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,'' in \emph{Proc. 30th USENIX Security Symp.}, 2021, pp. 3793--3810.
\bibitem{li2024knowphish} Y.~Li, C.~Huang, S.~Deng, M.~L.~Lock, T.~Cao, N.~Oo, H.~W.~Lim, and B.~Hooi, ``KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,'' in \emph{Proc. 33rd USENIX Security Symp.}, 2024, pp. 1421--1438.
\bibitem{urlscan2024} urlscan.io, ``A sandbox for the web: Automated URL analysis and threat intelligence,'' urlscan GmbH, 2024. [Online]. Available: https://urlscan.io
\bibitem{breiman2001random} L.~Breiman, ``Random forests,'' \emph{Machine Learning}, vol. 45, no. 1, pp. 5--32, 2001.
\bibitem{le2018urlnet} H.~Le, Q.~Pham, D.~Sahoo, and S.~C.~H.~Hoi, ``URLNet: Learning a URL representation with deep learning for malicious URL detection,'' \emph{arXiv preprint arXiv:1802.03162}, 2018.
\bibitem{ribeiro2016why} M.~T.~Ribeiro, S.~Singh, and C.~Guestrin, ``'Why should I trust you?': Explaining the predictions of any classifier,'' in \emph{Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)}, 2016, pp. 1135--1144.
\bibitem{lundberg2017unified} S.~M.~Lundberg and S.-I.~Lee, ``A unified approach to interpreting model predictions,'' in \emph{Advances in Neural Information Processing Systems (NeurIPS)}, vol. 30, 2017, pp. 4765--4774.
\bibitem{lundberg2020local} S.~M.~Lundberg, G.~Erion, H.~Chen, A.~DeGrave, J.~M.~Prutkin, B.~Nair, R.~Katz, M.~Himmelfarb, N.~Bansal, and S.-I.~Lee, ``From local explanations to global understanding with explainable AI for trees,'' \emph{Nature Machine Intelligence}, vol. 2, no. 1, pp. 56--67, 2020.
\bibitem{alsakarnah2026hybridizing} R.~Alsakarnah, M.~Zazou, and A.~Ghababsheh, ``Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,'' \emph{Electronics}, vol. 15, no. 2, Art. no. 350, 2026.
\bibitem{hargreaves2012automated} C.~Hargreaves and J.~Patterson, ``An automated timeline reconstruction approach for digital forensics investigations,'' \emph{Digital Investigation}, vol. 9, pp. S69--S79, 2012.
\bibitem{raza2024forensic} A.~Raza, M.~Hussain, H.~Tahir, M.~Zeeshan, M.~A.~Raja, and K.-H.~Jung, ``Forensic analysis of web browsers lifecycle: A case study,'' \emph{Journal of Information Security and Applications}, vol. 85, Art. no. 103839, 2024.
\bibitem{michelet2024chatgpt} G.~Michelet and F.~Breitinger, ``ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,'' \emph{Forensic Science International: Digital Investigation}, vol. 48, Suppl., Art. no. 301683, 2024.
\bibitem{rfc3986} T.~Berners-Lee, R.~Fielding, and L.~Masinter, ``Uniform Resource Identifier (URI): Generic Syntax,'' RFC 3986, Jan. 2005.
\bibitem{fips1804} National Institute of Standards and Technology (NIST), ``Secure Hash Standard (SHS),'' Federal Information Processing Standards Publication (FIPS PUB) 180-4, Aug. 2015.
\bibitem{rfc1918} Y.~Rekhter, B.~Moskowitz, D.~Karrenberg, G.~J.~de Groot, and E.~Lear, ``Address Allocation for Private Internets,'' RFC 1918, Feb. 1996.
\bibitem{rfc6890} M.~Cotton, L.~Vegoda, R.~Bonica, and B.~Haberman, ``Special-Purpose IP Address Registries,'' RFC 6890, Apr. 2013.
\bibitem{agache2020firecracker} A.~Agache, M.~Marc, A.~Voinescu, F.~Sauer, S.~Radu, and M.~Lupu, ``Firecracker: Lightweight virtualization for serverless applications,'' in \emph{Proc. 17th USENIX Symp. Networked Systems Design and Implementation (NSDI)}, 2020, pp. 419--434.
\end{thebibliography}

\appendices
\section{Comprehensive Specification of the 33 Static Features}
Table~\ref{tab:feature_appendix} details the complete 33-dimensional feature space extracted across ten structural categories.

\begin{table*}[t]
\centering
\caption{Comprehensive Specification of the 33 Static Features Extracted by SentinelNet}
\label{tab:feature_appendix}
\begin{tabular}{cllll}
\toprule
\textbf{Index} & \textbf{Feature Name} & \textbf{Category} & \textbf{Extraction Definition / Rationale} & \textbf{Data Type} \\
\midrule
1 & \texttt{url\_length} & Lexical Scale & Total number of characters in the complete URL string & Integer \\
2 & \texttt{domain\_length} & Lexical Scale & Number of characters in the fully qualified domain name (FQDN) & Integer \\
3 & \texttt{path\_length} & Lexical Scale & Number of characters in the URL path component & Integer \\
4 & \texttt{query\_length} & Lexical Scale & Number of characters in the query string parameter block & Integer \\
5 & \texttt{fragment\_length} & Lexical Scale & Number of characters following the URI fragment identifier (\#) & Integer \\
6 & \texttt{num\_dots} & Delimiter Frequency & Count of period characters (.) across the entire URL & Integer \\
7 & \texttt{num\_hyphens} & Delimiter Frequency & Count of hyphen characters (-) in domain and path & Integer \\
8 & \texttt{num\_underscores} & Delimiter Frequency & Count of underscore characters (\_) in URL path and query & Integer \\
9 & \texttt{num\_slashes} & Delimiter Frequency & Count of forward slash characters (/) indicating path nesting & Integer \\
10 & \texttt{num\_question\_marks} & Delimiter Frequency & Count of question mark characters (?) initiating parameter blocks & Integer \\
11 & \texttt{num\_equal\_signs} & Delimiter Frequency & Count of equality characters (=) separating key-value pairs & Integer \\
12 & \texttt{num\_at\_symbols} & Deceptive Marker & Count of @ symbols (RFC 3986 userinfo authentication trick) & Integer \\
13 & \texttt{num\_percent\_signs} & Deceptive Marker & Count of percent characters (\%) indicating URL percent-encoding & Integer \\
14 & \texttt{num\_ampersands} & Delimiter Frequency & Count of ampersand characters (\&) chaining query parameters & Integer \\
15 & \texttt{num\_hash\_symbols} & Delimiter Frequency & Count of hash characters (\#) denoting client-side anchors & Integer \\
16 & \texttt{num\_digits} & Character Composition & Total count of numerical digits (0--9) across the URL & Integer \\
17 & \texttt{num\_letters} & Character Composition & Total count of alphabetic characters (a--z, A--Z) & Integer \\
18 & \texttt{digit\_to\_letter\_ratio} & Character Composition & Ratio of numerical digits to alphabetic characters ($N_{\text{digits}} / \max(1, N_{\text{letters}})$) & Float \\
19 & \texttt{subdomain\_count} & Domain Topology & Number of subdomain labels preceding the registered domain & Integer \\
20 & \texttt{has\_ip\_address} & Domain Topology & Binary flag: 1 if host is a raw IPv4/IPv6 literal, else 0 & Binary \\
21 & \texttt{is\_shortened} & Obfuscation & Binary flag: 1 if host matches known URL shortening service (bit.ly, etc.) & Binary \\
22 & \texttt{has\_punycode} & Homograph & Binary flag: 1 if domain begins with \texttt{xn--} (IDN homograph attack) & Binary \\
23 & \texttt{tld\_in\_subdomain} & Deceptive Marker & Binary flag: 1 if common TLD (.com, .org) appears inside subdomain string & Binary \\
24 & \texttt{brand\_in\_subdomain} & Deceptive Marker & Binary flag: 1 if target brand keywords appear in subdomain & Binary \\
25 & \texttt{suspicious\_keywords} & Keyword Semantic & Total count of credential harvesting keywords (login, verify, secure, update) & Integer \\
26 & \texttt{shannon\_entropy} & Information Theoretic & Shannon entropy of characters across entire URL ($H = -\sum p_i \log_2 p_i$) & Float \\
27 & \texttt{domain\_entropy} & Information Theoretic & Shannon entropy computed specifically across domain characters & Float \\
28 & \texttt{path\_entropy} & Information Theoretic & Shannon entropy computed specifically across path characters & Float \\
29 & \texttt{has\_hex\_encoding} & Obfuscation & Binary flag: 1 if hexadecimal escape patterns (\%XX) detected & Binary \\
30 & \texttt{non\_standard\_port} & Network Topology & Binary flag: 1 if explicit port is present and not 80/443 & Binary \\
31 & \texttt{num\_subdirectories} & Structural Depth & Count of distinct folder levels in URL path & Integer \\
32 & \texttt{domain\_vowel\_ratio} & Phonetic Distribution & Ratio of vowel characters to total letters in registered domain & Float \\
33 & \texttt{consecutive\_char\_repeat} & Syntactic Obfuscation & Maximum sequence length of identical consecutive characters & Integer \\
\bottomrule
\end{tabular}
\end{table*}

\end{document}
'''
    output_tex = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\SentinelNet_IEEE_Transactions.tex"
    with open(output_tex, "w", encoding="utf-8") as f:
        f.write(tex_content)
    print(f"Saved LaTeX document to: {output_tex}")

    # Copy to Downloads and Desktop
    downloads_path = r"C:\Users\Nitya\Downloads\SentinelNet_IEEE_Transactions.tex"
    desktop_path = r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_IEEE_Transactions.tex"

    try:
        shutil.copy2(output_tex, downloads_path)
        print(f"Successfully copied LaTeX document to: {downloads_path}")
    except Exception as e:
        print(f"Error copying LaTeX to Downloads: {e}")

    try:
        shutil.copy2(output_tex, desktop_path)
        print(f"Successfully copied LaTeX document to: {desktop_path}")
    except Exception as e:
        print(f"Error copying LaTeX to Desktop: {e}")

if __name__ == "__main__":
    generate_latex()
