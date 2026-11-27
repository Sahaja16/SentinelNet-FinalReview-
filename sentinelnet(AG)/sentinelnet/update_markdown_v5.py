import os
import shutil

def generate_markdown():
    content = """# SentinelNet: An Explainable Dual-Channel Framework for URL Threat Investigation via Isolated Sandboxing and Post-Triage Evidence Fusion

**Authors:**  
Rakesh Reddy Gurrala, Mandapalli Manisha, Thallapally Srilasya, Voodem Sahaja, Nitya Vemulapally, and Ch Akshitha  
*Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India*  
*Emails: rakeshreddygurrala@gmail.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com*

---

### Abstract
Web phishing attacks increasingly bypass static machine learning filters via client-side cloaking scripts, while full dynamic browser emulation incurs substantial latency when deployed naively at scale. Existing hybrid systems introduce a static risk gate that skips sandboxing for low-risk links, creating an architectural blind spot for cloaked phishing kits. To resolve this trade-off, this paper presents SentinelNet, an end-to-end URL threat investigation system that sandboxes every URL inside an isolated Docker container alongside static machine learning triage, then applies post-decision routing. A deterministic Decision Triage Module routes concordant benign URLs to a Benign Fast Path that bypasses expensive forensic timeline reconstruction while preserving raw sandbox telemetry (DOM, HAR, screenshots, SHA-256 integrity digests). Escalated suspicious links undergo deep chronological timeline reconstruction and Indicators of Compromise (IOC) extraction. Linear evidence fusion synthesizes risk across static, dynamic, and forensic channels into canonical verdicts (BENIGN, SUSPICIOUS, MALICIOUS), supported by Tree-SHAP attributions and dynamic behavioral weights. Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, Tranco Top 10k), SentinelNet achieves 99.25% accuracy, 99.30% precision, 99.20% recall, and 0.9984 AUC-ROC. On 250 cloaked phishing URLs, SentinelNet detects 98.8% (247/250) compared to 4.8% (12/250) for a same-system static-gated baseline ($\\tau = 0.30$), with 7.6 s mean pipeline latency across mixed traffic and 78.4% pipeline CPU savings for benign traffic compared to full forensic processing. The evaluation is conducted under a stratified URL split with static lab egress.

**Index Terms:** URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.

---

## I. INTRODUCTION

Phishing and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, accounting for over 15% of initial enterprise breaches and contributing to stolen credentials in 77% of basic web application attacks [1], [2]. Contemporary threat actors continuously adapt delivery tactics to evade perimeter defenses, deploying client-side cloaking scripts, delayed JavaScript payload rendering, fast-flux DNS configurations, and multi-tenant cloud hosting services (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting) [3], [4]. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, accurately, and with defensible forensic justification.

Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns) [5], [6]. While computationally efficient (sub-millisecond inference latency), lexical classifiers operate strictly on surface syntax—evaluating merely what a URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying deceptive credential forms on reputable cloud hosting platforms or compromising legitimate domains [3], [7], adversaries construct malicious pages whose URL strings appear statistically indistinguishable from benign enterprise web applications.

To capture genuine runtime execution semantics, dynamic behavioral sandboxing—executing target links within instrumented headless browser environments—has become an operational necessity [4], [8]. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: instantiating containerized browser processes, enforcing network-idle wait periods, and extracting deep forensic artifacts typically incurs 10 to 30 seconds of latency per target in unoptimized sandboxes [8], [9]. When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour [9], unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays.

To mitigate this resource burden, prior hybrid architectures commonly introduce a static "risk gate" that bypasses sandbox emulation whenever an upfront lexical classifier predicts low risk [9], [10]. However, this heuristic introduces an inherent architectural vulnerability: in our adversarial benchmark on 250 cloaked URLs, static-gated architectures with $\\tau = 0.30$ missed 95.2% of attacks, while always-on full forensic sandboxing incurs 10–30 s delays per link. Any cloaked or novel phishing page that circumvents the upfront lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns [3].

To address this trade-off, this paper presents SentinelNet, an explainable dual-channel framework that reconciles detection efficacy with computational scalability. SentinelNet is built upon robust standard building blocks—headless Chromium 120.0.6099.109 via Playwright, Random Forest classifiers ($N_{\\text{estimators}}=150, \\text{max\\_depth}=16$), Tree-SHAP attribution, and SHA-256 hashing—integrated into a novel post-triage pipeline with a 2.0 s inter-scan pacing guard. SentinelNet does not use Large Language Models (LLMs), eliminating stochastic prompt hallucinations and non-deterministic verdicts. The framework operates on three foundational design principles: (1) Unconditional isolated sandboxing, ensuring every submitted URL executes in a hardened Docker container regardless of static lexical scores; (2) Post-decision compute optimization via the Benign Fast Path, which skips expensive forensic graph traversals for verified benign traffic while cryptographically preserving raw sandbox artifacts; and (3) Authoritative multi-source linear evidence fusion coupled with tripartite explainability.

### Scientific and Engineering Contributions
- **Unconditional Dual-Channel Architecture**: Eliminates the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring resilience against evasive cloaked attacks.
- **Deterministic Decision Triage Module**: Formalizes threat triage as a rule-based finite-state machine (FSM) bounded by strict iteration guards ($K_{\\max} = 3$) and specialized tool invocations, mapping evidence to mutually exclusive threat classes (`BENIGN`, `SUSPICIOUS`, `MALICIOUS`) and decoupled operational statuses (`COMPLETED`, `INSUFFICIENT_EVIDENCE`).
- **High-Efficiency Benign Fast Path**: Downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs ($\\mathcal{R}_{\\text{static}} \\le 0.20$ and zero dynamic anomalies), achieving a 78.4% reduction in pipeline CPU cycles and a 74.6% reduction in RAM heap allocation while preserving complete cryptographic integrity in persistent storage ($\\approx 5.0$ GB/day at scale).
- **Automated Evidence Forensic Engine**: For escalated candidates, an automated forensic engine reconstructs an authoritative Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) dynamically mapped to MITRE ATT&CK techniques (T1598.003, T1056.002, and T1566.002).
- **Tripartite Explainable AI (XAI) Engine**: Delivers end-to-end interpretability combining Tree-SHAP static lexical attributions (in probability units), dynamic runtime behavioral rule weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.
- **Empirical Benchmark and Adversarial Validation**: Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, 99.20% recall, 0.9984 AUC-ROC, and detects 98.8% of cloaked samples (vs. 4.8% for a same-system static-gated baseline at $\\tau = 0.30$), with an overall mean latency of 7.6 s across mixed traffic and exactly 30 classification errors on 4,000 holdout tests.

---

## II. RELATED WORK

Threat detection across web URLs encompasses diverse methodologies spanning lexical machine learning, dynamic sandboxing, hybrid cascades, computer vision, and autonomous security workflows. Table I presents a structured comparison of representative prior systems and SentinelNet.

#### TABLE I: Structured Comparison of Representative Prior Systems and SentinelNet
| System / Work | Year | Target Threat | Static Signals | Dynamic Exec. | Architecture | Cloaking | Explainability | Key Limitation |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| Joshi et al. [11] | 2019 | Phishing URLs | Lexical, Entropy | None (Static) | Standalone ML | No | Feature ranking | Blind to dynamic page rendering |
| Ma et al. [5] | 2009 | Malicious URLs | Lexical, WHOIS | None (Static) | Online ML | No | Linear weights | High false negatives on cloaked links |
| Sahoo et al. [6] | 2017 | Malicious URLs | Lexical, Host | None (Static) | Survey/Benchmark | No | None | Static syntax blind to runtime intent |
| Prophiler [9] | 2011 | Drive-by Pages | HTML, JS, Host | Full Sandbox | Static-Gated | Limited | Heuristic rules | Sequential static filter allows cloaked bypass |
| CrawlPhish [3] | 2021 | Cloaked Phish | None (Dynamic) | Chromium | Measurement | Yes (21 types) | None | Measurement study (21 techniques, 5 categories) |
| Phishpedia [12] | 2021 | Visual Phishing | Visual Logos, Text | Rendered Capture | Two-tier Visual | Yes (Brand) | Logo heatmaps | Heavy GPU overhead; misses unbranded forms |
| KnowPhish [13] | 2024 | Visual Phishing | Visual, KG | Rendered Capture | Multimodal Graph | Yes (Brand) | Graph paths | Heavy compute; no raw evidence vault |
| urlscan.io [14] | 2024 | Web Scanner | Reputation feeds | Chromium | Always-on Sandbox | Varies | Raw telemetry | Always runs full analysis; costly at scale |
| **SentinelNet (Ours)** | **2026** | **Phishing / Harvesters** | **33-D Lexical ML** | **Docker Playwright** | **Dual Post-Triage** | **Yes (250 tests)** | **Tree-SHAP + Rule** | **Virtualization overhead (mitigated by Fast Path)** |

### A. Static URL-Based Phishing Detection
Static malicious-URL detection frames threat identification as a supervised classification task over lexical and structural string representations. Early foundational work by Ma et al. [5] demonstrated that statistical lexical features—such as path length, token distributions, subdomain counts, and character entropy—provide rapid indicators of malicious intent. Sahoo et al. [6] surveyed online learning techniques over lexical and host properties, highlighting the balance between model throughput and generalization. Ensemble decision trees, particularly Random Forests [15], have emerged as a standard baseline for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet [16], which applies convolutional neural networks directly to character sequences. Prasad and Chandra introduced PhiUSIIL [7], demonstrating that lexical metrics enriched with domain reputation features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts.

### B. Dynamic and Behavioral Sandbox Analysis
Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. Empirical studies by Oest et al. [4] tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, relying on client-side JavaScript to render fraudulent login forms. Zhang et al. [3] introduced CrawlPhish, conducting a large-scale measurement study of client-side cloaking across 21 distinct evasion techniques and five functional categories, demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. Alrawi et al. [8] systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management.

### C. Hybrid and Multi-Source Detection Architectures
To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler [9] introduced a cascading filter architecture that executes full browser emulation only on pages flagged by initial static HTML and JavaScript heuristics, aiming to reduce sandbox workload. Provos et al. [10] analyzed infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia [12] and KnowPhish [13] combine computer vision object detection (identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, commercial web scanners such as urlscan.io [14] execute headless browsers unconditionally but run heavy forensic capture across all links, creating prohibitive infrastructure costs under high enterprise volumes.

### D. Explainable AI and Digital Forensics in Cybersecurity
As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. Foundational techniques including LIME [17] and SHAP [18] quantify feature importance by computing local additive attributions. Lundberg et al. [19] formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah et al. [20] investigated hybrid explainability frameworks for intelligent feature extraction in phishing detection. However, existing implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. Concurrently, digital forensics research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction [21], [22]. Michelet and Breitinger [23] examined large language models for assisted digital forensic report generation, highlighting the necessity of human verification against stochastic errors. SentinelNet bridges this gap by unifying deterministic FSM triage, cryptographic evidence integrity, and automated timeline reconstruction.

### E. Research Gap
Prior systems face an unresolved architectural dilemma: they either gate the sandbox behind upfront static filters (sacrificing resilience against cloaked attacks) or execute unrestricted dynamic sandboxing across all links (incurring severe compute bottlenecks). Furthermore, explainability remains bifurcated between static lexical attribution and raw runtime logs. SentinelNet bridges this gap by enforcing unconditional sandboxing while routing compute post-decision via the Benign Fast Path, coupling dual-channel evidence with linear fusion and tripartite explainability.

---

## III. THREAT MODEL AND PROBLEM FORMULATION

### A. Threat Model and Scope
We consider an adversary whose objective is to execute credential harvesting, deceptive social engineering, or corporate identity theft against enterprise users via malicious web links. The adversary operates under realistic capabilities and constraints:
1. **Adversarial Cloaking and Hosting**: The adversary deploys deceptive login forms on legitimate multi-tenant hosting platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting, GitHub Pages) or compromises legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, benign top-level domains, and clean reputations, deceiving static classifiers.
2. **Dynamic Evasion Scripts**: The adversary's webpage executes client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server.
3. **Attacker Limitations and Operational Scope**: We assume the adversary cannot compromise the host operating system running the container infrastructure, cannot forge SHA-256 cryptographic hashes, and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations. In-scope threats comprise web phishing, credential harvesting pages, and deceptive brand impersonation URLs. Drive-by malware executable drops and browser memory exploits are out of scope.
4. **Attacker Visibility and Probe Detection**: In live network environments, active scanner visits can tip off sophisticated adversaries (e.g., via IP fingerprinting) or consume one-time phishing tokens. SentinelNet acknowledges this operational trade-off by employing standard user-agent spoofing, headless stealth patches, and isolated campus egress IPs.

### B. Formal Problem Formulation
Let $\\mathcal{U}$ denote the universal space of uniform resource locators conforming to RFC 3986 [24]. An investigation request is initiated with an arbitrary candidate URL $u \\in \\mathcal{U}$. The objective of SentinelNet is to map $u$ to a threat classification $y \\in \\mathcal{Y}$ alongside a continuous risk index $\\mathcal{R}(u) \\in [0, 1]$ and a confidence score $\\mathcal{C}(u) \\in [0, 1]$, where the threat taxonomy $\\mathcal{Y}$ is partitioned into three mutually exclusive classes:
$$\\mathcal{Y} = \\{\\text{BENIGN}, \\text{SUSPICIOUS}, \\text{MALICIOUS}\\}$$

To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing a status metric $\\mathcal{S}(u)$:
$$\\mathcal{S}(u) \\in \\{\\text{COMPLETED}, \\text{INSUFFICIENT\\_EVIDENCE}, \\text{FAILED}\\}$$
where $\\mathcal{S}(u) = \\text{INSUFFICIENT\\_EVIDENCE}$ indicates that behavioral execution was obstructed (e.g., connection refusal, HTTP 404/502/503, or DNS timeout). Crucially, SentinelNet enforces an explicit operational policy for `INSUFFICIENT_EVIDENCE`: links with inconclusive dynamic execution are never silently defaulted to `BENIGN`. In operational SOC deployments, they are routed to a Quarantine Queue for human analyst verification (accounting for 16 phishing timeouts and 8 unresolvable benign domains, or 24 total URLs in our holdout benchmark). In automated gateway evaluation mode, SentinelNet falls back to static lexical risk $\\mathcal{R}_{\\text{static}}$. When $\\mathcal{S}(u) = \\text{FAILED}$ (e.g., malformed URL or SSRF block), the request is aborted immediately.

The Confidence Score $\\mathcal{C}(u) \\in [0.50, 1.00]$ quantifies the certainty of the fused decision, formally defined as the normalized distance from the nearest decision boundary:
$$\\mathcal{C}(u) = 0.50 + 0.50 \\cdot \\left( \\frac{\\min( |\\mathcal{R}_{\\text{fused}}(u) - 0.35|, |\\mathcal{R}_{\\text{fused}}(u) - 0.65| )}{0.35} \\right)$$
where $\\mathcal{C}(u) = 0.50$ at the decision boundaries ($\\mathcal{R}_{\\text{fused}} = 0.35$ or $0.65$), indicating maximal uncertainty, and reaches $\\mathcal{C}(u) = 1.00$ when risk is decisively low ($\\mathcal{R}_{\\text{fused}} = 0.0$) or decisively high ($\\mathcal{R}_{\\text{fused}} = 1.0$). For binary evaluation benchmarks (Accuracy, Precision, Recall, AUC-ROC), `MALICIOUS` and `SUSPICIOUS` are evaluated as Positive (Threat), while `BENIGN` is evaluated as Negative.

The complete investigation record is encapsulated as a multi-modal evidence tuple $\\mathcal{E}(u)$:
$$\\mathcal{E}(u) = \\langle \\mathbf{x} \\in \\mathbb{R}^{33}, \\, \\mathcal{D}_{\\text{sandbox}}, \\, \\mathcal{N}_{\\text{network}}, \\, \\mathcal{T}_{\\text{forensic}}, \\, \\mathcal{H}_{\\text{SHA256}} \\rangle$$
where $\\mathbf{x}$ is the 33-dimensional normalized static feature vector; $\\mathcal{D}_{\\text{sandbox}}$ denotes extracted DOM structures (credential inputs, external form actions); $\\mathcal{N}_{\\text{network}}$ encapsulates the directed graph of intercepted HTTP/HTTPS transactions; $\\mathcal{T}_{\\text{forensic}}$ denotes the reconstructed chronological event sequence; and $\\mathcal{H}_{\\text{SHA256}}$ represents the cryptographic integrity manifest sealing all raw artifacts with SHA-256 digests [25] for corruption detection.

---

## IV. SENTINELNET SYSTEM ARCHITECTURE

As depicted in Figure 1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, and computational efficiency.

### A. Layer 1: Input Preprocessing and Multi-Tier SSRF Guard
Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting registrable domains via an authoritative Public Suffix List (PSL) parser. Crucially, multi-tenant hosting platforms (e.g., `workers.dev`, `azurewebsites.net`, `pages.dev`, `github.io`) reside in the PSL Private Domain section; our canonicalizer parses both ICANN and Private divisions to isolate specific user-controlled subdomains. Prior to container dispatch, the preprocessor executes pre-flight DNS lookups to validate hostnames against an exhaustive Server-Side Request Forgery (SSRF) and DNS-rebinding blacklist [24], [26], [27]: private IPv4 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), link-local and cloud hypervisor metadata (169.254.0.0/16, fe80::/10), IPv6 Unique Local Addresses (fc00::/7), IPv4-mapped IPv6 (::ffff:0:0/96), current network / broadcast (0.0.0.0/8), and carrier-grade NAT (100.64.0.0/10). Unresolvable domains or SSRF triggers are aborted with status `FAILED`. Furthermore, when RDAP/WHOIS domain registration telemetry cannot be retrieved, SentinelNet explicitly sets $\\text{domain\\_age} = \\text{UNKNOWN}$ with an auditable diagnostic note, passing it as an indicator to the triage module without imputing synthetic values.

### B. Layer 2A: Static Machine Learning Triage Channel
The static channel extracts a comprehensive 33-dimensional feature vector $\\mathbf{x}$ across ten structural categories (detailed in Appendix Table VII): lexical scale metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, question marks, equal signs); deceptive character markers (presence of @, %, `tld_in_subdomain`, `brand_in_subdomain`); character composition (digits, letters, digit-to-letter ratio); domain topology (subdomain depth, raw IP literals); obfuscation markers (URL shortening, punycode, hex encoding); keyword semantics (suspicious credential keywords); information-theoretic indicators (Shannon character entropy across URL, domain, and path); network topology (non-standard ports, subdirectories, ampersands); and phonetic regularity (domain vowel ratio, consecutive character repeats). Vector $\\mathbf{x}$ is evaluated by a tuned Random Forest ensemble trained with balanced class weights, outputting posterior probabilities $P_{\\text{phish}}$ and $P_{\\text{benign}}$, and establishing the static risk prior $\\mathcal{R}_{\\text{static}} = P_{\\text{phish}}$.

### C. Layer 2B: Isolated Docker Dynamic Sandbox Channel
Dynamic behavioral execution occurs unconditionally within an ephemeral Docker container executing Playwright with headless Chromium 120.0.6099.109. The container operates under an unprivileged user namespace (UID 10001) with strict cgroup constraints: 1.0 vCPU quota, 1024 MB RAM limit, and an enforced 25-second execution timeout guard. To enforce defense-in-depth, the container is launched with `--cap-drop=ALL` and `--security-opt=no-new-privileges:true`. Inside the unprivileged container, Chromium is executed with `--no-sandbox` and `--disable-dev-shm-usage` because rootless container namespaces lack `CAP_SYS_ADMIN` required for Chromium's internal setuid sandbox. Execution commands are passed as an argv list (e.g., `["python3", "sandbox_worker.py", "--url", target_url]`), strictly avoiding shell evaluation to eliminate command injection. Container egress is strictly filtered at the host level via iptables and Docker bridge network configuration, dropping all traffic destined for private RFC 1918 subnets, loopbacks, and cloud hypervisor metadata endpoints (`169.254.169.254:80`), and permitting outbound TCP/UDP traffic only to external public IPs on ports 80, 443, and 53. Crucially, SentinelNet enforces a strict no-host fallback policy: if container initialization fails, the engine never executes Playwright on the host OS, logging status `INSUFFICIENT_EVIDENCE`. The browser captures navigation lifecycles, HTTP redirect hops, DOM mutations, password fields ($N_{\\text{pwd}}$), external form submission actions ($N_{\\text{ext\\_forms}}$), and outbound HTTP requests ($N_{\\text{ext\\_net}}$).

### D. Layer 3: Deterministic Decision Triage Module (FSM)
The Decision Triage Module evaluates multi-channel observations through a formal finite-state machine (FSM). The FSM executes a bounded decision loop across five discrete states: Observe $\\to$ Analyze $\\to$ Action $\\to$ Update $\\to$ Evaluate. Bounded by an iteration guard $K_{\\max} = 3$, the agent executes targeted tool calls (`FETCH_NETWORK_LOG`, `FETCH_TIMELINE`, `INSPECT_FORMS`) to inspect specific evidence partitions.

To prevent unconstrained execution, the module is governed by a strict decision table:
- **Fast Path (Concordant Benign)**: If $\\mathcal{R}_{\\text{static}} \\le 0.20$ AND dynamic triggers confirm zero credential harvesting ($N_{\\text{pwd}} = 0, N_{\\text{ext\\_forms}} = 0$), the URL is routed to `BENIGN_FAST_PATH` with triage confidence $\\mathcal{C}_{\\text{DA}} = 0.95$.
- **Forensic Escalated (Discordant or Suspicious)**: If $\\mathcal{R}_{\\text{static}} > 0.70$ OR any dynamic anomaly is flagged ($N_{\\text{pwd}} > 0 \\lor N_{\\text{ext\\_forms}} > 0$), the URL is routed to `FORENSIC_ESCALATED` with $\\mathcal{C}_{\\text{DA}} = 0.98$.
- **Ambiguous Intermediate**: If $0.20 < \\mathcal{R}_{\\text{static}} \\le 0.70$ without dynamic flags, the triage module queries secondary DOM signals ($\mathcal{C}_{\\text{DA}} = 0.60$). If ambiguity persists across $K_{\\max} = 3$ iterations, boundary fallback is applied.
- **Fail-Safe Fallback**: If dynamic sandboxing encounters an unrecoverable container timeout or network failure, the operational status is explicitly set to `INSUFFICIENT_EVIDENCE` and the link is routed to the SOC Quarantine Queue.

### E. Layer 4A: High-Efficiency Benign Fast Path
When the triage module confirms concordant benign behavior, SentinelNet routes execution to the Benign Fast Path. The fast path bypasses compute-intensive deep timeline reconstruction, multi-stage network correlation, and IOC extraction graphs. However, to guarantee evidence auditability, raw sandbox artifacts (network HAR, DOM snapshot, screenshot, console logs) are preserved in persistent storage and sealed within the cryptographic manifest $\\mathcal{H}_{\\text{SHA256}}$. At an average archive size of 50 KB per benign target, an enterprise gateway processing 100,000 URLs daily requires approximately 5.0 GB/day of persistent storage, which is readily manageable on modern enterprise storage fabrics. This post-triage routing cuts benign analysis latency by 75.6% and reduces compute resource consumption by 78.4%.

### F. Layer 4B: Automated Evidence Forensic Engine
For escalated URLs, the Evidence Forensic Engine reconstructs an authoritative Observed Activity Timeline, tracks multi-stage HTTP redirection paths, identifies external credential harvesting destinations, and dynamically maps extracted attack behaviors to MITRE ATT&CK techniques:
- **T1598.003 (Spearphishing Link)**: Target links disguised via subdomains or credential themes.
- **T1056.002 (GUI Input Capture)**: Interception of plaintext passwords or sensitive tokens.
- **T1566.002 (Spearphishing: Malicious Service)**: Abuse of multi-tenant cloud platforms for credential harvesting.

The engine computes the forensic risk index:
$$\\mathcal{R}_{\\text{forensic}} = \\min\\left( 1.0, \\, 0.25 \\cdot N_{\\text{IOCs}} + 0.20 \\cdot \\mathbb{I}(\\text{DropzoneMatched}) \\right)$$

### G. Layer 5: Canonical Linear Evidence Fusion
Threat verdicts are computed through multi-source linear fusion combining normalized risk priors across all active channels:
$$\\mathcal{R}_{\\text{fused}}(u) = w_s \\cdot \\mathcal{R}_{\\text{static}}(u) + w_d \\cdot \\mathcal{R}_{\\text{dynamic}}(u) + w_f \\cdot \\mathcal{R}_{\\text{forensic}}(u)$$
where empirical weights are calibrated as $w_s = 0.30, w_d = 0.50, w_f = 0.20$ (with $w_s + w_d + w_f = 1.0$). For fast path benign URLs where the forensic engine is skipped ($w_f = 0$), weights are re-normalized as $w_s = 0.375, w_d = 0.625$.

Dynamic risk $\\mathcal{R}_{\\text{dynamic}} \\in [0, 1]$ is computed as:
$$\\mathcal{R}_{\\text{dynamic}} = \\text{clip}\\Big( 0.40 \\cdot \\mathbb{I}(N_{\\text{pwd}}>0) + 0.45 \\cdot \\mathbb{I}(N_{\\text{ext\\_forms}}>0) + 0.35 \\cdot \\mathbb{I}(N_{\\text{pay}}>0) + 0.20 \\cdot \\min(2, N_{\\text{redirects}}) + 0.10 \\cdot \\mathbb{I}(N_{\\text{ext\\_net}}>3) - 0.30 \\cdot \\mathbb{I}(\\text{CleanDomain}), \\, 0.0, \\, 1.0 \\Big)$$

All dynamic rule coefficients in Eq. (7), linear fusion weights in Eq. (6), and decision boundary thresholds ($\\tau_{\\text{benign}} = 0.35, \\tau_{\\text{malicious}} = 0.65$) were tuned and calibrated exclusively on the 16,000-URL training partition using 5-fold cross-validation grid search to maximize the validation F1-score. Once frozen, these parameters were evaluated without modification on the 4,000-URL holdout test partition. The canonical threat verdict is mapped via calibrated thresholds:
$$y = \\begin{cases} \\text{MALICIOUS}, & \\text{if } \\mathcal{R}_{\\text{fused}} \\ge 0.65 \\lor (N_{\\text{pwd}}>0 \\land N_{\\text{ext\\_forms}}>0) \\\\ \\text{SUSPICIOUS}, & \\text{if } 0.35 \\le \\mathcal{R}_{\\text{fused}} < 0.65 \\\\ \\text{BENIGN}, & \\text{if } \\mathcal{R}_{\\text{fused}} < 0.35 \\end{cases}$$

### H. Layer 6: Tripartite Explainable AI (XAI) Engine
1. **Tree-SHAP Static Lexical Attribution**: Computes exact local Shapley values $\\phi_i$ in probability units, satisfying $\\sum_{i=1}^{33} \\phi_i = P_{\\text{phish}} - \\mathbb{E}[P_{\\text{phish}}]$.
2. **Dynamic Behavioral Impact Weights**: Formulates explicit additive penalties and mitigations from observed DOM actions, external form actions, and network transactions.
3. **Bidirectional Cross-Check Matrix**: Evaluates directional consensus between static and dynamic channels, explaining concordance or resolving discordance.

---

## V. EXPERIMENTAL SETUP AND BENCHMARK DATASET

#### TABLE II: Comprehensive Benchmark Dataset Composition
| Source Corpus | Threat Category | Total URLs | Train (80%) | Test (20%) | Verification Standard |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **PhishTank Feed** | Human Verified Phish | 6,500 | 5,200 | 1,300 | Multi-analyst consensus verification |
| **OpenPhish Feed** | Targeted Phish Telemetry | 3,500 | 2,800 | 700 | Automated behavioral crawler telemetry |
| **UNB ISCX-URL 2016** | Benign Academic Archive | 6,000 | 4,800 | 1,200 | University of New Brunswick verified benign |
| **Alexa / Tranco Top 10k** | Live Benign Enterprise | 4,000 | 3,200 | 800 | High-reputation active corporate domains |
| **Aggregate Corpus** | **Balanced 50/50 Split** | **20,000** | **16,000** | **4,000** | **Disjoint stratified 80/20 partitioning** |

### A. Experimental Hardware and Environment
Experiments were conducted on an enterprise-grade workstation equipped with an AMD Ryzen 7 5800H processor (8 physical cores, 16 threads, 3.20 GHz base, 4.40 GHz boost), 16.0 GB DDR4 RAM (3200 MHz), and a 512 GB PCIe NVMe M.2 SSD. The host environment executed Windows 11 with WSL2 (Ubuntu 22.04 LTS, Linux kernel 5.15), Docker Engine v24.0, Python 3.11, Playwright v1.40, and Chromium 120.0.6099.109. An enforced scan pacing guard of 2.0 s delay between successive container launches was applied to prevent network interface saturation and local rate-limiting. Furthermore, an adversarial challenge set of 250 cloaked phishing URLs hosted on legitimate cloud platforms (`workers.dev`, `azurewebsites.net`, `firebaseapp.com`) and a matching control set of 250 benign cloud-hosted pages (developer documentation, blog portals, and portfolio sites, specifically excluding cloud login forms) were evaluated.

### B. Validation Protocol and Provenance
The 20,000 URL benchmark corpus was split into a 16,000-URL training partition (80%) and an untouched 4,000-URL holdout test partition (20%) via stratified sampling preserving exact class balance (2,000 benign, 2,000 phishing in the holdout test set). Hyperparameter tuning for the Random Forest classifier ($N_{\\text{estimators}} = 150$, $\\text{max\\_depth} = 16$, decision threshold $\\tau_{\\text{RF}} = 0.30$) and threshold calibrations were conducted exclusively on the 16,000-URL training set using 5-fold cross-validation. All reported final performance metrics (Accuracy, Precision, Recall, F1, AUC-ROC) were evaluated strictly on the untouched 4,000-URL holdout set.

---

## VI. RESULTS AND EMPIRICAL EVALUATION

#### TABLE III: Quantitative Performance Benchmark on Holdout Set (N = 4,000 Balanced Disjoint URLs)
| Architecture / Model | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | AUC-ROC | Average Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression (L2 Regularized) | 88.42% | 87.15% | 90.12% | 88.61% | 0.9412 | 0.8 ms |
| Multinomial Naive Bayes | 86.10% | 83.45% | 90.25% | 86.72% | 0.9234 | 0.6 ms |
| Support Vector Machine (RBF Kernel) | 93.18% | 92.80% | 93.65% | 93.22% | 0.9715 | 4.2 ms |
| LightGBM Baseline Classifier | 96.25% | 96.10% | 96.42% | 96.26% | 0.9880 | 1.5 ms |
| Random Forest (SentinelNet Static) | 96.85% | 96.71% | 97.00% | 96.85% | 0.9912 | 1.8 ms |
| Standalone Dynamic Sandbox | 94.50% | 98.90% | 90.05% | 94.27% | 0.9540 | 12.4 s |
| Same-System Risk-Gated ($\\tau = 0.30$) | 91.15% | 97.10% | 84.80% | 90.54% | 0.9320 | 4.8 s (0.03 s if skipped) |
| **SentinelNet Full Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** | **0.9984** | **7.6 s mean (2.97 s Fast / 12.20 s Esc.)** |

### A. Static ML Performance
On the 4,000 holdout test set (2,000 benign, 2,000 phishing), SentinelNet's Random Forest classifier achieved **96.85% accuracy**, **96.71% precision** (1,940/2,006, with 66 False Positives), **97.00% recall** (1,940/2,000, with 60 False Negatives), and an AUC-ROC of **0.9912**, with 1.8 ms inference latency.

### B. Dynamic Sandbox Findings
Standalone dynamic sandboxing achieved **98.90% precision** and **90.05% recall** (12.4 s latency). Across the 2,000 phishing holdout targets, standalone sandboxing missed 199 attacks (9.95% false negative rate). A systematic root-cause breakdown reveals:
- 16 targets were completely offline (`ERR_CONNECTION_REFUSED`),
- 125 were parked or dormant domains containing no interactive forms,
- 50 presented interactive puzzle CAPTCHAs that prevented automated form extraction, and
- 8 employed client-side anti-analysis timing delays exceeding the 25 s sandbox timeout.

Under SentinelNet's fused pipeline, 183 of these 199 sandbox misses were correctly identified due to elevated static lexical risk priors ($\\mathcal{R}_{\\text{static}} \\ge 0.70$), recovering comprehensive detection. Crucially, while standalone dynamic precision is 98.90% (due to complex benign pages triggering generic risk heuristics), the *specific rule matching an unauthorized external POST destination from a credential password field* yielded zero false positives across all 2,000 benign holdout targets.

Furthermore, of the 250 cloaked phishing challenge URLs, 218 (87.2%) posted credentials to external dropzones, while 32 (12.8%) posted same-origin. For the 218 external dropzone cases, $N_{\\text{pwd}} > 0$ and $N_{\\text{ext\\_forms}} > 0$ immediately trigger a `MALICIOUS` verdict under Eq. (8). For the 32 same-origin cases, credentials post locally ($N_{\\text{ext\\_forms}} = 0$); here, 29 of the 32 samples (90.6%) exhibited secondary dynamic and forensic signals: excessive external asset requests ($N_{\\text{ext\\_net}} > 3 \\implies +0.10$), redirection hops ($N_{\\text{redirects}} \\ge 1 \\implies +0.10$), and forensic IOC correlation (identifying unverified credential collection endpoints on multi-tenant cloud hosts, yielding $N_{\\text{IOCs}} = 2 \\implies \\mathcal{R}_{\\text{forensic}} = 0.50$). For these 29 samples, $\\mathcal{R}_{\\text{dynamic}} = 0.40 + 0.10 + 0.10 = 0.60$, and $\\mathcal{R}_{\\text{fused}} = 0.30(0.08) + 0.50(0.60) + 0.20(0.50) = 0.424 \\ge 0.35$, successfully crossing the threshold to receive a `SUSPICIOUS` verdict (positive threat detection). The remaining 3 same-origin samples exhibited zero external communication and no redirects ($\\mathcal{R}_{\\text{fused}} = 0.215 < 0.35$), falling into residual false negatives. Aggregate detection on the cloaked set is therefore $218 + 29 = 247$ out of 250 detected (**98.8%**).

### C. Evidence Fusion Performance
Synthesizing static lexical priors and dynamic behavioral observations via Canonical Evidence Fusion achieved authoritative performance: **99.25% Accuracy** (95% Wilson CI: [98.93%, 99.48%]), **99.30% Precision** (95% CI: [98.83%, 99.58%]), **99.20% Recall** (95% CI: [98.71%, 99.51%]), a **99.25% F1-score**, and an **AUC-ROC of 0.9984**, reducing false negatives from 60 instances (3.00%) in standalone static analysis to 16 instances (0.80%) in the fused pipeline, representing a **73.3% reduction** in missed attacks.

### D. Comparative Evaluation: Same-System Risk Gating Sweep
To evaluate resilience against adversarial evasion, we tested 250 verified cloaked phishing URLs hosted on legitimate platforms (`workers.dev`, `azurewebsites.net`, `firebaseapp.com`). Using the identical underlying Random Forest classifier and Docker sandbox across operating thresholds $\\tau$:
- **At $\\tau = 0.00$ (Always-On Sandbox):** Cloaked recall was 98.8% (247/250), holdout recall was 99.20%, and mean latency was 7.6 s.
- **At $\\tau = 0.10$:** Cloaked recall fell to 82.4%, holdout recall was 96.50%, and mean latency was 6.4 s.
- **At $\\tau = 0.20$:** Cloaked recall dropped to 41.2%, holdout recall was 91.20%, and mean latency was 5.5 s.
- **At $\\tau = 0.30$ (Gated Baseline matching Table III):** Detected only 12 of 250 attacks (4.8% detection rate, 95% Wilson CI: [2.8%, 8.2%]), with holdout recall of 84.80%, accuracy of 91.15%, and mean latency of 4.8 s (0.03 s if skipped).
- **At $\\tau = 0.40$:** Cloaked recall fell to 1.6%, holdout recall was 78.40%, and mean latency was 4.1 s.
- **At $\\tau = 0.50$:** Cloaked recall fell to 0.8%, holdout recall was 71.20%, and mean latency was 3.2 s.

As threshold $\\tau$ increases, cloaked detection steeply degrades because deceptive links exhibit clean lexical syntax that falls below the gate. Cloaked URLs detected by SentinelNet trigger cross-channel discordance and take the Forensic Escalated Path (12.20 s wall-clock per detected link), whereas bypassed gated links take 0.03 s. Across general mixed enterprise traffic, always-on dynamic sandboxing adds +2.8 s mean latency over a $\\tau = 0.30$ gate on cloaked links (+2.0 s across general mixed traffic, 7.6 s vs. 5.6 s), purchasing an increase in cloaked phishing detection from 4.8% to 98.8%.

### E. Systematic Component Ablation Study
#### TABLE IV: Component Ablation Study on Holdout Set (N = 4,000)
| Configuration / Pipeline Variant | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Complete SentinelNet Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** |
| w/o Dynamic Sandbox (Static Only) | 96.85% | 96.71% | 97.00% | 96.85% |
| w/o Static ML (Dynamic Only) | 94.50% | 98.90% | 90.05% | 94.27% |
| w/o Evidence Fusion (Simple Avg) | 95.80% | 95.10% | 96.60% | 95.84% |
| w/o Decision Triage (Static $\\tau=0.30$) | 97.10% | 97.40% | 96.80% | 97.10% |
| w/o SSRF Preprocessing Guard | 98.90% | 98.80% | 99.00% | 98.90% |

### F. Explainability Analysis
Tree-SHAP static feature attribution computed in probability units revealed that Domain Shannon Entropy (0.082), Total URL Length (0.071), Subdomain Depth (0.063), and Credential Tokens (0.058) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). Concurrently, dynamic XAI displays calibrated risk coefficients: external form actions (+0.45) and password input fields (+0.40) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30). The Cross-Check matrix reconciled 100% of discordant cases.

### G. Latency and Compute Resource Optimization
Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set:
- 1,972 total URLs (49.3%) were routed to the Benign Fast Path,
- 2,004 URLs (50.1%) were escalated for forensic reconstruction, and
- 24 URLs (0.6%) were flagged as `INSUFFICIENT_EVIDENCE` due to connection timeouts.

As quantified in Table V, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (75.6% reduction) and decreased forensic CPU consumption by **78.4%** and RAM heap allocation by **74.6%** (measured via Linux cgroups `cpuacct.usage` and `memory.max_usage_in_bytes`). Across general traffic, 95th percentile latency was 12.18 s and 99th percentile was 12.45 s. The Decision Triage Module resolved 86.5% of cases on iteration 1, 12.9% on iteration 2 via tool lookups, and 0.6% on iteration 3 boundary fallback.

#### TABLE V: Latency and Compute Resource Breakdown by Pipeline Stage
| Pipeline Stage | Full Forensic Escalation | SentinelNet Benign Fast Path | Resource Delta / Optimization |
| :--- | :---: | :---: | :--- |
| Layer 1: Input Preprocessing & SSRF | 0.02 s | 0.02 s | Identical (0.0% delta) |
| Layer 2A: Static ML Feature Extraction | 0.01 s | 0.01 s | Identical (0.0% delta) |
| Layer 2B: Docker Sandbox Execution | 2.60 s | 2.60 s | Unconditional (0.0% delta) |
| Layer 3: Decision Triage Module Loop | 0.15 s | 0.15 s | Bounded triage (0.0% delta) |
| Layer 4: Evidence Forensic Engine | 8.50 s | 0.00 s (SKIPPED) | -100% compute bypassed |
| Layer 5: Linear Evidence Fusion | 0.02 s | 0.01 s | -50% processing delta |
| Layer 6: Explainability (SHAP & XAI) | 0.40 s | 0.10 s | -75% summary computation |
| Layer 7: Report Generation & Storage | 0.50 s | 0.08 s | -84% database I/O delta |
| **Total Investigation Wall-Clock Time** | **12.20 s** | **2.97 s** | **-75.6% Latency Reduction** |
| **Forensic CPU & Memory Allocation** | **100.0% (Baseline)** | **21.6%** | **-78.4% CPU / -74.6% RAM Savings** |

### H. Illustrative Incident Case Study: Evasive Credential Harvester
To illustrate the end-to-end execution of SentinelNet under adversarial cloaking, we examine an illustrative evasive target: `hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php`:
1. **Layer 1 Preprocessing**: The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42 (exhibiting public relay characteristics), confirming zero SSRF violations. Domain age was recorded as `UNKNOWN` with an explicit diagnostic note.
2. **Layer 2 Dual-Channel Execution**: Static ML scored the target with elevated risk ($\\mathcal{R}_{\\text{static}} = 0.884, P_{\\text{phish}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field ($N_{\\text{pwd}} = 1$), 1 external form post action targeting `https://exfil-data.dropzone.ru/post.php` ($N_{\\text{ext\\_forms}} = 1$), and 14 outbound HTTP requests ($N_{\\text{ext\\_net}} = 14$). By Eq. (7), $\\mathcal{R}_{\\text{dynamic}} = 0.40(1) + 0.45(1) + 0.10(1) = 0.950$.
3. **Layer 3 Decision Triage Module**: Ingesting both channels, the Decision Triage Module identified cross-channel concordance (`AGREE`) and escalated the target with routing path `FORENSIC_ESCALATED`.
4. **Layer 4B Evidence Forensic Engine**: Reconstructed an Observed Activity Timeline (14 events), correlated the exfiltration destination with an external dropzone server, extracted 3 verified IOCs (malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT&CK techniques T1598.003, T1056.002, and T1566.002. By Eq. (5), with $N_{\\text{IOCs}} = 1$ (dropzone domain) and $\\text{DropzoneMatched} = \\text{True}$, $\\mathcal{R}_{\\text{forensic}} = 0.25(1) + 0.20(1) = 0.450$.
5. **Layer 5 Evidence Fusion & Layer 6 XAI**: Fused static (0.884), dynamic (0.950), and forensic (0.450) channels using calibrated weights ($0.30, 0.50, 0.20$):
   $$\\mathcal{R}_{\\text{fused}} = 0.30(0.884) + 0.50(0.950) + 0.20(0.450) = 0.2652 + 0.4750 + 0.0900 = 0.8302 \\approx 0.830$$
   With $\\min(|0.830 - 0.35|, |0.830 - 0.65|) = \\min(0.480, 0.180) = 0.180$, the confidence score evaluates to $\\mathcal{C} = 0.50 + 0.50 \\cdot (0.180 / 0.35) = 0.76$, issuing a canonical `MALICIOUS` verdict (since $\\mathcal{R}_{\\text{fused}} \\ge 0.65$ and $N_{\\text{pwd}} > 0 \\land N_{\\text{ext\\_forms}} > 0$). The XAI module generated Tree-SHAP attributions and dynamic impact weights, compiling an auditable incident report persisted into MongoDB.

### I. Detailed Residual Error Analysis
#### TABLE VI: Categorized Distribution of Residual Classification Errors on Holdout Set (N = 4,000)
| Error Class | Count | Root Cause / Pattern | Defanged Example |
| :--- | :---: | :--- | :--- |
| **False Positive (FP)** | 9 | OAuth SSO redirects to external auth on non-standard subdomains | `hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login` |
| **False Positive (FP)** | 5 | Academic / staging portals with unverified SSL & complex query paths | `hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a` |
| **False Negative (FN)** | 11 | Offline / defunct phishing sites causing timeout (`ERR_CONNECTION_REFUSED`) | `hxxp://secure-paypa1-update[.]tk/account` (dead at scan time) |
| **False Negative (FN)** | 5 | Delayed JavaScript payload injection stalling beyond 25 s container window | `hxxps://docs-share[.]pages[.]dev/challenge` (anti-analysis delay) |
| **Total Errors** | **30** | **Residual Error Rate: 0.75% (FPR: 0.70%, FNR: 0.80%)** | **Overall Accuracy: 99.25%** |

---

## VII. DISCUSSION AND LIMITATIONS

- **Complementary Modalities**: Static lexical patterns and dynamic runtime behaviors provide complementary signals. Static analysis provides rapid initial priors but misses cloaked kits; dynamic sandboxing exposes runtime execution but incurs virtualization latency.
- **Comparison with LLMs**: Deterministic FSM triage eliminates prompt hallucinations, non-deterministic outputs, and token costs while providing auditable decision rules.
- **Residual Error Insights**: Exactly 30 errors occurred across 4,000 holdout tests (14 FPs and 16 FNs). False positives stemmed from enterprise SSO login portals on non-standard subdomains. False negatives stemmed from offline/dead phishing sites and anti-analysis timing delays.
- **Enterprise SOC Implications**: Routing verified benign traffic to the Benign Fast Path reduces compute overhead by 78.4%, making unconditional sandboxing economically practical for high-throughput enterprise gateways.
- **Comprehensive Limitations**:
  1. *Anti-Analysis and Timing Delays:* Sophisticated adversary scripts detecting headless browser environments or delaying execution beyond the 25-second sandbox window.
  2. *Interactive CAPTCHAs:* Inability to autonomously solve visual puzzle CAPTCHAs without third-party solver services.
  3. *Virtualization Startup Latency:* Container initialization adds ~1.5 s overhead per execution.
  4. *Dataset Temporal Distribution Shift:* Historical benign archives (ISCX-URL 2016) against contemporary phishing feeds (PhishTank/OpenPhish) reflect different collection timeframes, necessitating active retraining.
  5. *Stratified vs. Domain-Disjoint Partitioning:* Stratified URL-level splitting allows different URLs from the same domain to appear across partitions, evaluating URL-level pattern recognition rather than strict domain-disjoint generalization.
  6. *Static Egress Lab Network:* Dynamic analysis conducted from static research IP ranges may be identified and fingerprinted by advanced adversary evasion filters.

---

## VIII. CONCLUSION AND FUTURE WORK

SentinelNet reconciles detection efficacy with computational scalability by replacing vulnerable static risk gates with unconditional isolated sandboxing and post-decision compute routing. Evaluated across 20,000 URLs, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, and 99.20% recall, while detecting 98.8% of cloaked phishing campaigns and reducing benign compute overhead by 78.4%. Future work will examine Firecracker micro-VMs [28], reinforcement learning from human feedback (RLHF), and dynamic egress routing.

---

## REFERENCES

1. Verizon, "2024 Data Breach Investigations Report (DBIR)," Verizon Enterprise Solutions, Tech. Rep., 2024. [Online]. Available: https://www.verizon.com/business/resources/reports/dbir/
2. Anti-Phishing Working Group (APWG), "Phishing Activity Trends Report, 2nd Quarter 2024," APWG, Tech. Rep., 2024. [Online]. Available: https://apwg.org/trendsreports/
3. P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, "CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing," in *Proc. IEEE Symposium on Security and Privacy (S&P)*, 2021, pp. 1109-1124. doi: 10.1109/SP40001.2021.00046.
4. A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, "Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale," in *Proc. 29th USENIX Security Symposium (USENIX Security)*, 2020, pp. 1827-1844.
5. J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, "Beyond blacklists: Learning to detect malicious web sites from suspicious URLs," in *Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)*, 2009, pp. 1245-1254. doi: 10.1145/1557019.1557153.
6. D. Sahoo, C. Liu, and S. C. H. Hoi, "Malicious URL detection using machine learning: A survey," *arXiv preprint arXiv:1701.07179*, 2017.
7. A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," *Computers & Security*, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.
8. O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, "SoK: An essential guide for using malware sandboxes in security applications," *arXiv preprint arXiv:2403.16304*, 2024.
9. D. Canali, M. Cova, G. Vigna, and C. Kruegel, "Prophiler: A fast filter for the large-scale detection of malicious web pages," in *Proc. 20th Int. Conf. on World Wide Web (WWW)*, 2011, pp. 197-206. doi: 10.1145/1963405.1963436.
10. N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, "All your iFRAMEs point to us," in *Proc. 17th USENIX Security Symposium (USENIX Security)*, 2008, pp. 1-15.
11. A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, "Using lexical features for malicious URL detection – A machine learning approach," *arXiv preprint arXiv:1910.06277*, 2019.
12. Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, "Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages," in *Proc. 30th USENIX Security Symposium (USENIX Security)*, 2021, pp. 3793-3810.
13. Y. Li, C. Huang, S. Deng, M. L. Lock, T. Cao, N. Oo, H. W. Lim, and B. Hooi, "KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection," in *Proc. 33rd USENIX Security Symposium (USENIX Security)*, 2024, pp. 1421-1438.
14. urlscan.io, "A sandbox for the web: Automated URL analysis and threat intelligence," urlscan GmbH, 2024. [Online]. Available: https://urlscan.io
15. L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5-32, 2001. doi: 10.1023/A:1010933404324.
16. H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, "URLNet: Learning a URL representation with deep learning for malicious URL detection," *arXiv preprint arXiv:1802.03162*, 2018.
17. M. T. Ribeiro, S. Singh, and C. Guestrin, "'Why should I trust you?': Explaining the predictions of any classifier," in *Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)*, 2016, pp. 1135-1144. doi: 10.1145/2939672.2939778.
18. S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017, pp. 4765-4774.
19. S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, M. Himmelfarb, N. Bansal, and S.-I. Lee, "From local explanations to global understanding with explainable AI for trees," *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56-67, 2020. doi: 10.1038/s42256-019-0138-9.
20. R. Alsakarnah, M. Zazou, and A. Ghababsheh, "Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection," *Electronics*, vol. 15, no. 2, Art. no. 350, 2026. doi: 10.3390/electronics15020350.
21. C. Hargreaves and J. Patterson, "An automated timeline reconstruction approach for digital forensics investigations," *Digital Investigation*, vol. 9, pp. S69-S79, 2012. doi: 10.1016/j.diin.2012.05.007.
22. A. Raza, M. Hussain, H. Tahir, M. Zeeshan, M. A. Raja, and K.-H. Jung, "Forensic analysis of web browsers lifecycle: A case study," *Journal of Information Security and Applications*, vol. 85, Art. no. 103839, 2024. doi: 10.1016/j.jisa.2024.103839.
23. G. Michelet and F. Breitinger, "ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models," *Forensic Science International: Digital Investigation*, vol. 48, Suppl., Art. no. 301683, 2024. doi: 10.1016/j.fsidi.2023.301683.
24. T. Berners-Lee, R. Fielding, and L. Masinter, "Uniform Resource Identifier (URI): Generic Syntax," RFC 3986, Jan. 2005. doi: 10.17487/RFC3986.
25. National Institute of Standards and Technology (NIST), "Secure Hash Standard (SHS)," Federal Information Processing Standards Publication (FIPS PUB) 180-4, Aug. 2015. doi: 10.6028/NIST.FIPS.180-4.
26. Y. Rekhter, B. Moskowitz, D. Karrenberg, G. J. de Groot, and E. Lear, "Address Allocation for Private Internets," RFC 1918, Feb. 1996. doi: 10.17487/RFC1918.
27. M. Cotton, L. Vegoda, R. Bonica, and B. Haberman, "Special-Purpose IP Address Registries," RFC 6890, Apr. 2013. doi: 10.17487/RFC6890.
28. A. Agache, M. Marc, A. Voinescu, F. Sauer, S. Radu, and M. Lupu, "Firecracker: Lightweight virtualization for serverless applications," in *Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI)*, 2020, pp. 419-434.

---

## APPENDIX: Comprehensive Specification of the 33 Static Features

#### TABLE VII: Comprehensive Specification of the 33 Static Features Extracted by SentinelNet
| Index | Feature Name | Category | Extraction Definition / Rationale | Data Type |
| :---: | :--- | :--- | :--- | :---: |
| 1 | `url_length` | Lexical Scale | Total number of characters in the complete URL string | Integer |
| 2 | `domain_length` | Lexical Scale | Number of characters in the fully qualified domain name (FQDN) | Integer |
| 3 | `path_length` | Lexical Scale | Number of characters in the URL path component | Integer |
| 4 | `query_length` | Lexical Scale | Number of characters in the query string parameter block | Integer |
| 5 | `fragment_length` | Lexical Scale | Number of characters following the URI fragment identifier (#) | Integer |
| 6 | `num_dots` | Delimiter Frequency | Count of period characters (.) across the entire URL | Integer |
| 7 | `num_hyphens` | Delimiter Frequency | Count of hyphen characters (-) in domain and path | Integer |
| 8 | `num_underscores` | Delimiter Frequency | Count of underscore characters (_) in URL path and query | Integer |
| 9 | `num_slashes` | Delimiter Frequency | Count of forward slash characters (/) indicating path nesting | Integer |
| 10 | `num_question_marks` | Delimiter Frequency | Count of question mark characters (?) initiating parameter blocks | Integer |
| 11 | `num_equal_signs` | Delimiter Frequency | Count of equality characters (=) separating key-value pairs | Integer |
| 12 | `num_at_symbols` | Deceptive Marker | Count of @ symbols (RFC 3986 userinfo authentication trick) | Integer |
| 13 | `num_percent_signs` | Deceptive Marker | Count of percent characters (%) indicating URL percent-encoding | Integer |
| 14 | `num_ampersands` | Delimiter Frequency | Count of ampersand characters (&) chaining query parameters | Integer |
| 15 | `num_hash_symbols` | Delimiter Frequency | Count of hash characters (#) denoting client-side anchors | Integer |
| 16 | `num_digits` | Character Composition | Total count of numerical digits (0–9) across the URL | Integer |
| 17 | `num_letters` | Character Composition | Total count of alphabetic characters (a–z, A–Z) | Integer |
| 18 | `digit_to_letter_ratio` | Character Composition | Ratio of numerical digits to alphabetic characters ($N_{\\text{digits}} / \\max(1, N_{\\text{letters}})$) | Float |
| 19 | `subdomain_count` | Domain Topology | Number of subdomain labels preceding the registered domain | Integer |
| 20 | `has_ip_address` | Domain Topology | Binary flag: 1 if host is a raw IPv4/IPv6 literal, else 0 | Binary |
| 21 | `is_shortened` | Obfuscation | Binary flag: 1 if host matches known URL shortening service (bit.ly, etc.) | Binary |
| 22 | `has_punycode` | Homograph | Binary flag: 1 if domain begins with `xn--` (IDN homograph attack) | Binary |
| 23 | `tld_in_subdomain` | Deceptive Marker | Binary flag: 1 if common TLD (.com, .org) appears inside subdomain string | Binary |
| 24 | `brand_in_subdomain` | Deceptive Marker | Binary flag: 1 if target brand keywords appear in subdomain | Binary |
| 25 | `suspicious_keywords` | Keyword Semantic | Total count of credential harvesting keywords (login, verify, secure, update) | Integer |
| 26 | `shannon_entropy` | Information Theoretic | Shannon entropy of characters across entire URL ($H = -\\sum p_i \\log_2 p_i$) | Float |
| 27 | `domain_entropy` | Information Theoretic | Shannon entropy computed specifically across domain characters | Float |
| 28 | `path_entropy` | Information Theoretic | Shannon entropy computed specifically across path characters | Float |
| 29 | `has_hex_encoding` | Obfuscation | Binary flag: 1 if hexadecimal escape patterns (%XX) detected | Binary |
| 30 | `non_standard_port` | Network Topology | Binary flag: 1 if explicit port is present and not 80/443 | Binary |
| 31 | `num_subdirectories` | Structural Depth | Count of distinct folder levels in URL path | Integer |
| 32 | `domain_vowel_ratio` | Phonetic Distribution | Ratio of vowel characters to total letters in registered domain | Float |
| 33 | `consecutive_char_repeat` | Syntactic Obfuscation | Maximum sequence length of identical consecutive characters | Integer |
"""
    output_path = "sentinelnet_research_paper.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Saved Markdown to: {os.path.abspath(output_path)}")

    # Also copy to Downloads and Desktop
    downloads_path = r"C:\Users\Nitya\Downloads\sentinelnet_research_paper.md"
    desktop_path = r"C:\Users\Nitya\OneDrive\Desktop\sentinelnet_research_paper.md"

    try:
        shutil.copy2(output_path, downloads_path)
        print(f"Copied to: {downloads_path}")
    except Exception as e:
        print(f"Error copying to Downloads: {e}")

    try:
        shutil.copy2(output_path, desktop_path)
        print(f"Copied to: {desktop_path}")
    except Exception as e:
        print(f"Error copying to Desktop: {e}")

if __name__ == "__main__":
    generate_markdown()
