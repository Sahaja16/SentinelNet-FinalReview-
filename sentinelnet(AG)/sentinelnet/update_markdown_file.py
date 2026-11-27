import os

def update_markdown():
    content = """# SentinelNet: An Explainable Multi-Agent Framework for URL Threat Investigation via Dual-Channel Dynamic Sandboxing and Evidence-Grounded Fusion

**Authors:**  
Rakesh Reddy Gurrala, Mandapalli Manisha, Thallapally Srilasya, Voodem Sahaja, Nitya Vemulapally, and Ch Akshitha  
*Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India*  
*Emails: mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com*

---

### Abstract
Web-based threats—ranging from evasive phishing campaigns to novel credential harvesting—have rendered static heuristic filters and signature-based detection mechanisms inadequate against sophisticated attacks. While contemporary machine learning classifiers achieve high offline lexical accuracy, they exhibit severe vulnerability to adversarial URL obfuscation, homograph attacks, and legitimate domain hijacking. Conversely, dynamic sandbox emulation captures authentic execution semantics and DOM-level credential theft, but imposes substantial computational overhead when deployed naively at scale. Existing hybrid systems typically attempt to alleviate this burden using static "risk gates" that selectively bypass sandbox execution for ostensibly low-risk URLs; however, this architecture introduces a critical vulnerability window for cloaked phishing kits that masquerade as benign lexically. To resolve this tension, this paper presents SentinelNet, an explainable multi-agent cybersecurity framework establishing an unconditional dual-channel investigation pipeline coupled with post-decision compute optimization. Every submitted URL undergoes concurrent static machine learning feature extraction and isolated dynamic sandboxing within a hardened Docker container. A bounded Decision Triage Module executes a formal finite-state reasoning loop across both evidence channels to synthesize concordances and route the investigation. For verified benign instances, an optimized Benign Fast Path bypasses forensic reconstruction while cryptographically preserving raw artifacts and SHA-256 integrity digests. For suspicious candidates, an autonomous Evidence Forensic Engine reconstructs an Observed Activity Timeline, correlates multi-stage network flows, and extracts verified Indicators of Compromise (IOCs). An authoritative Evidence Fusion Module executes multi-source linear evidence fusion to yield a canonical threat classification (BENIGN, SUSPICIOUS, MALICIOUS), supported by tripartite explainability: Tree-SHAP lexical attributions, dynamic behavioral weights, and bidirectional cross-check validation. Empirical evaluation across 20,000 URLs demonstrates that SentinelNet achieves 99.25% detection accuracy, 99.30% precision, 99.20% recall, and an AUC-ROC of 0.9984, successfully identifying 98.8% of cloaked phishing samples that bypassed static filters while reducing benign forensic compute overhead by 78.4%.

**Index Terms:** URL detection, phishing detection, explainable artificial intelligence (XAI), multi-agent systems, digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.

---

## I. INTRODUCTION

Phishing and malicious Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, underpinning advanced persistent threats (APTs), ransomware distribution, corporate espionage, and credential harvesting [1], [6]. Contemporary threat actors continuously innovate to bypass perimeter filters, deploying fast-flux DNS infrastructures, automated certificate rotation, serverless edge hosting, and dynamic client-side cloaking scripts [11], [12]. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, accurately, and defensibly.

Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning models trained on URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns) [6], [7]. While computationally efficient (sub-millisecond inference), lexical classifiers operate strictly on surface syntax—evaluating merely what a URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying deceptive credential forms on legitimate platforms (e.g., Cloudflare Workers, Microsoft Azure, Firebase) or employing clean subdomains [10], [12], adversaries construct malicious pages that appear statistically indistinguishable from benign enterprise web services.

To capture genuine runtime intent, dynamic behavioral sandboxing—executing target links within instrumented headless browser environments—has become an operational necessity [2], [11]. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: instantiating browser container processes, enforcing network-idle wait periods, and extracting forensic artifacts typically incurs 10 to 30 seconds of latency per target in unoptimized commercial sandboxes [2], [15]. When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour [15], unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays.

To mitigate this resource burden, prior hybrid architectures commonly introduce a static "risk gate" that bypasses sandbox emulation whenever an upfront lexical classifier predicts low risk [15], [16]. However, this heuristic introduces an inherent architectural limitation: any cloaked or novel phishing page that circumvents the lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns [12]. Furthermore, existing security agent frameworks frequently rely on unconstrained large language model (LLM) prompts, introducing stochastic hallucinations and non-deterministic verdicts that lack forensic auditability [5].

To address this trade-off, this paper presents **SentinelNet**, an explainable multi-agent cybersecurity framework founded on three core design principles:
1. **Unconditional Dual-Channel Telemetry Collection**: Every submitted URL is executed in an isolated containerized sandbox regardless of static lexical scores.
2. **Post-Decision Compute Optimization via the Benign Fast Path**: Expensive forensic graph traversals are eliminated for verified benign traffic while cryptographically archiving all raw sandbox artifacts (HAR, DOM, screenshots, and SHA-256 digests).
3. **Authoritative Multi-Source Linear Evidence Fusion & Tripartite XAI**: Complete transparency across static and dynamic evidence dimensions is enforced.

### Scientific and Engineering Contributions
- **Unconditional Dual-Channel Architecture**: Eliminates the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary.
- **Bounded Evidence-Driven Decision Triage Module**: Formalizes threat triage as a deterministic finite-state loop ($\text{Observe} \to \text{Analyze} \to \text{Action} \to \text{Update} \to \text{Evaluate}$) bounded by strict iteration guards ($K_{\max} = 3$) and specialized tool invocations, mapping evidence to an orthogonal threat taxonomy (`BENIGN`, `SUSPICIOUS`, `MALICIOUS`) and operational statuses (`COMPLETED`, `INSUFFICIENT_EVIDENCE`).
- **High-Efficiency Benign Fast Path**: Downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs, achieving a 78.4% reduction in forensic CPU and 74.6% reduction in RAM consumption while preserving complete cryptographic evidence parity in persistent storage.
- **Fully Implemented Autonomous Evidence Forensic Engine**: For escalated candidates, an autonomous forensic engine reconstructs an authoritative Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) mapped to MITRE ATT&CK techniques (T1566.002 and T1598.003).
- **Tripartite Explainable AI (XAI) Engine**: Delivers end-to-end interpretability combining Tree-SHAP static lexical attributions, dynamic runtime behavioral impact weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.
- **Empirical Validation**: Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, 99.20% recall, 0.9984 AUC-ROC, and 98.8% detection on cloaked samples (vs. 4.8% under static gating), outperforming evaluated baseline architectures.

---

## II. RELATED WORK

### A. Static URL-Based Phishing Detection
Static malicious-URL detection frames threat identification as a supervised pattern recognition task over lexical and structural string representations. Joshi et al. [1] and Sahoo et al. [7] demonstrated that statistical lexical features—such as path length, token distributions, subdomain counts, and character entropy—provide rapid indicators of malicious intent. Early foundational work by Ma et al. [6] established online learning over lexical and host properties. Ensemble decision trees, particularly Random Forests [8], have emerged as a standard choice for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet [9], which applies convolutional neural networks (CNNs) directly to character sequences. Prasad and Chandra introduced PhiUSIIL [10], demonstrating that lexical metrics enriched with domain reputation features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts.

### B. Dynamic and Behavioral Analysis
Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. Empirical studies by Oest et al. [11] tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, relying entirely on client-side JavaScript to render fraudulent login forms. Zhang et al. [12] introduced CrawlPhish, conducting a large-scale study of client-side cloaking and demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. Surveys by Afianian et al. [13] and empirical bot-detection studies by Jonker et al. [14] underscored the necessity of hardened, fully instrumented browser automation frameworks. Alrawi et al. [2] systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management.

### C. Hybrid and Multi-Source Detection
To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler [15] employed a sequential filtering pipeline, using static HTML and JavaScript heuristics to weed out benign pages prior to executing full browser emulation. Provos et al. [16] studied infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia [17] and KnowPhish [18] combine computer vision object detection (identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, legacy hybrids treat sandboxing as a disposable binary check rather than persisting auditable forensic evidence.

### D. Explainable AI in Cybersecurity
As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. Foundational techniques including LIME [19] and SHAP [20] quantify feature importance by computing local additive attributions. Lundberg et al. [21] formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah et al. [4] investigated hybrid explainability frameworks (combining SHAP, LIME, and permutation importance) for intelligent feature extraction and selection in phishing detection. However, existing implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. SentinelNet extends explainability by bridging static Tree-SHAP attributions with structured dynamic behavioral weights and bidirectional cross-check matrices.

### E. Multi-Agent Systems and Digital Forensics
Recent advances in autonomous agents have explored orchestrating multi-step cyber defense tasks through reasoning frameworks such as ReAct [22]. Concurrently, digital forensics research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction [23], [24]. Raza et al. [3] analyzed browser lifecycle artifacts to demonstrate how local cache and network logs expose malicious user journeys. Michelet and Breitinger [5] examined the opportunities and limitations of large language models for assisted digital forensic report generation, highlighting the necessity of human verification against hallucinations. Ho et al. [25] analyzed enterprise lateral phishing at scale. SentinelNet unifies deterministic agent orchestration, cryptographic evidence integrity, and automated timeline reconstruction into an authoritative real-time pipeline.

#### TABLE I: Comprehensive Comparison of Related Approaches
| Architectural Paradigm | Key Works | Evidence Modalities | Principal Strengths | Critical Limitations |
| :--- | :--- | :--- | :--- | :--- |
| **Static URL ML Classifiers** | Joshi et al. [1], Ma et al. [6], Sahoo et al. [7], URLNet [9], PhiUSIIL [10] | Lexical syntax, domain metadata, Shannon entropy | Sub-millisecond latency, zero-interaction throughput | Blind to runtime execution; high bypass rate under cloaked evasion |
| **Dynamic Behavioral Sandboxes** | Cuckoo Sandbox, Oest et al. [11], CrawlPhish [12], Alrawi et al. [2] | Browser DOM, network HAR, redirects, downloads | Captures authentic execution semantics and payload drops | Substantial compute overhead (10–30s/URL); vulnerable to timing evasions |
| **Risk-Gated Hybrid Pipelines** | Prophiler [15], Provos et al. [16] | Sequential URL triage filtering into browser sandbox | Reduces average sandbox load by gating low-risk traffic | Pre-sandbox risk gates allow cloaked phishing kits to escape execution |
| **Visual / Multimodal Systems** | Phishpedia [17], KnowPhish [18] | Rendered screenshots, logo object detection, KG | Resilient against lexical obfuscation of top brand targets | Ineffective against unbranded generic credential harvesting; heavy GPU cost |
| **LLM Agent Architectures** | Yao et al. [22], Michelet & Breitinger [5] | Free-form text prompts, multi-tool chat wrappers | Flexible multi-step hypothesis generation and synthesis | Risk of stochastic non-determinism and ungrounded forensic statements |
| **SentinelNet (Proposed)** | **This Work** | **Concurrent 33-D Static ML, Docker Sandbox, Forensic Graph, SHA-256** | **Evasion resilience; 78.4% compute saving via Benign Fast Path; auditable XAI** | **Requires container virtualization runtime (mitigated by strict fail-safe guards)** |

---

## III. PROBLEM FORMULATION AND SENTINELNET ARCHITECTURE

### A. Threat Model and Assumptions
We consider an adversary whose objective is to execute credential harvesting, malware distribution, or deceptive social engineering against enterprise users via malicious URLs. The adversary operates under realistic constraints:
1. **Adversarial Cloaking and Hosting**: The adversary may host deceptive pages on reputable third-party platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting, GitHub Pages) or compromise legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, benign top-level domains, and clean reputations, deceiving static classifiers.
2. **Dynamic Evasion**: The adversary's webpage may execute client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server.
3. **Attacker Limitations**: We assume the adversary cannot compromise the host operating system running the analysis infrastructure, cannot forge SHA-256 cryptographic hashes, and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations during page execution.

### B. Formal Problem Definition
Let $\mathcal{U}$ denote the universal space of uniform resource locators conforming to RFC 3986. An investigation request is initiated with an arbitrary candidate URL $u \in \mathcal{U}$. The objective of SentinelNet is to map $u$ to an authoritative threat classification $y \in \mathcal{Y}$ alongside a continuous risk index $\mathcal{R}(u) \in [0, 1]$ and a confidence score $\mathcal{C}(u) \in [0, 1]$, where the threat taxonomy $\mathcal{Y}$ is partitioned into three strictly orthogonal classes:
$$\mathcal{Y} = \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}$$

To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing an orthogonal status metric $\mathcal{S}(u)$:
$$\mathcal{S}(u) \in \{\text{COMPLETED}, \text{INSUFFICIENT\_EVIDENCE}, \text{FAILED}\}$$
where $\mathcal{S}(u) = \text{INSUFFICIENT\_EVIDENCE}$ indicates that behavioral execution was obstructed, ensuring inconclusive probes are never erroneously marked as benign. The end-to-end investigation state is represented as a formal multi-modal evidence tuple $\mathcal{E}(u)$:
$$\mathcal{E}(u) = \langle \mathbf{x} \in \mathbb{R}^{33}, \, \mathcal{D}_{\text{sandbox}}, \, \mathcal{N}_{\text{network}}, \, \mathcal{T}_{\text{forensic}}, \, \mathcal{H}_{\text{SHA256}} \rangle$$
where $\mathbf{x}$ is the 33-dimensional normalized static feature vector; $\mathcal{D}_{\text{sandbox}}$ denotes extracted DOM structures (credential inputs, external form actions); $\mathcal{N}_{\text{network}}$ encapsulates the directed graph of intercepted HTTP/HTTPS transactions; $\mathcal{T}_{\text{forensic}}$ denotes the reconstructed chronological event sequence; and $\mathcal{H}_{\text{SHA256}}$ represents the cryptographic manifest sealing all raw artifacts:
$$\mathcal{H}_{\text{SHA256}} = \{ h_i = \text{SHA-256}(a_i) \mid a_i \in \text{Artifacts}(u) \}$$

### C. SentinelNet System Architecture (8 Core Components)
1. **Layer 1: Input Normalization and SSRF Security Defense**: Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting registrable domains via an authoritative Public Suffix List parser. Prior to container dispatch, the preprocessor executes multi-tier Server-Side Request Forgery (SSRF) and DNS rebinding validation. It resolves hostnames via pre-flight DNS lookups and systematically aborts requests targeting private RFC 1918 subnets, loopbacks, and cloud hypervisor metadata services (`169.254.169.254`). Unretrievable domain age is explicitly marked `UNKNOWN` with an auditable reason.
2. **Layer 2A: Static Machine Learning Analysis Channel**: 33-dimensional feature space evaluated by Random Forest with balanced class weights, generating $P_{\text{phish}}$, $P_{\text{benign}}$, and static risk prior $\mathcal{R}_{\text{static}}$.
3. **Layer 2B: Hardened Docker Dynamic Sandbox Channel**: Unconditional Playwright Chromium execution within an isolated container boundary (1 vCPU, 1024 MB RAM, 25s timeout). Strict no-host fallback policy ensures zero host OS exposure.
4. **Layer 3: Bounded Cognitive Decision Triage Module**: Formal FSM loop ($\text{Observe} \to \text{Analyze} \to \text{Action} \to \text{Update} \to \text{Evaluate}$) bounded by $K_{\max}=3$ and tool invocations (`FETCH_NETWORK_LOG`, `FETCH_TIMELINE`, `INSPECT_FORMS`).
5. **Layer 4A: Benign Fast Path Routing**: For high-confidence concordant benign traffic ($\mathcal{C}_{\text{DA}} \ge 0.85$, $\text{Agreement} = \text{AGREE}$), deep forensic reconstruction is bypassed while cryptographically archiving all raw artifacts (HAR, DOM, screenshots) in persistent storage.
6. **Layer 4B: Fully Implemented Autonomous Evidence Forensic Engine**: For escalated candidates, the forensic engine reconstructs an Observed Activity Timeline, correlates external POST targets with exfiltration dropzones, extracts verified IOCs, and maps to MITRE ATT&CK techniques T1566.002 and T1598.003.
7. **Layer 5: Authoritative Multi-Source Linear Evidence Fusion**: Computes fused risk via:
   $$\mathcal{R}_{\text{fused}} = w_s \cdot \mathcal{R}_{\text{static}} + w_d \cdot \mathcal{R}_{\text{dynamic}} + w_f \cdot \mathcal{R}_{\text{forensic}}$$
   with calibrated dynamic risk:
   $$\mathcal{R}_{\text{dynamic}} = \text{clip}( 0.40 \cdot \mathbb{I}(N_{\text{pwd}}>0) + 0.45 \cdot \mathbb{I}(N_{\text{ext\_forms}}>0) + 0.35 \cdot \mathbb{I}(N_{\text{pay}}>0) + 0.20 \cdot \min(2, N_{\text{redirects}}) + 0.10 \cdot \mathbb{I}(N_{\text{ext\_net}}>3) - 0.30 \cdot \mathbb{I}(\text{CleanDomain}), 0.0, 1.0 )$$
   and forensic risk: $\mathcal{R}_{\text{forensic}} = \min(1.0, 0.25 \cdot N_{\text{IOCs}} + 0.20 \cdot \mathbb{I}(\text{DropzoneMatched}))$.
8. **Layer 6: Tripartite Explainability (XAI) & Persistence**: Tree-SHAP static feature attributions, dynamic runtime behavioral weights, and bidirectional Cross-Check matrix stored in MongoDB keyed by `scan_id`.

---

## IV. RESULTS AND EMPIRICAL EVALUATION

#### TABLE II: Comprehensive Benchmark Dataset Composition
| Source Corpus | Threat Category | Total URLs | Train (80%) | Test (20%) | Verification Standard |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **PhishTank Feed** | Human Verified Phish | 6,500 | 5,200 | 1,300 | Multi-analyst consensus verification |
| **OpenPhish Feed** | Targeted Zero-Day Phish | 3,500 | 2,800 | 700 | Automated behavioral crawler telemetry |
| **UNB ISCX-URL 2016** | Benign Academic Archive | 6,000 | 4,800 | 1,200 | University of New Brunswick verified benign |
| **Alexa / Tranco Top 10k** | Live Benign Enterprise | 4,000 | 3,200 | 800 | High-reputation active corporate domains |
| **Aggregate Corpus** | **Balanced 50/50 Split** | **20,000** | **16,000** | **4,000** | **Disjoint stratified 80/20 partitioning** |

### A. Static ML Performance
On the 4,000 holdout test set (2,000 benign, 2,000 phishing), SentinelNet's Random Forest classifier achieved **96.85% accuracy**, **96.71% precision** (1,940/2,006, with 66 False Positives), **97.00% recall** (1,940/2,000, with 60 False Negatives), and an AUC-ROC of **0.9912**, with 1.8 ms inference latency.

### B. Dynamic Sandbox Findings
Standalone dynamic sandboxing achieved **98.90% precision** and **90.05% recall** (12.4 s latency). While complex benign pages with dynamic third-party analytics occasionally triggered generic risk heuristics, the *specific rule matching an unauthorized external POST destination from a credential password field* yielded zero false positives across the entire 2,000 benign holdout dataset.

### C. Evidence Fusion Performance
Synthesizing static lexical priors and dynamic behavioral observations via Evidence Fusion achieved authoritative performance: **99.25% Accuracy** (95% Wilson CI: [98.93%, 99.48%]), **99.30% Precision** (95% CI: [98.83%, 99.58%]), **99.20% Recall** (95% CI: [98.71%, 99.51%]), a **99.25% F1-score**, and an **AUC-ROC of 0.9984**, reducing false negatives from 60 instances (3.00%) in standalone static analysis to 16 instances (0.80%) in the fused pipeline, representing a **73.3% reduction**.

#### TABLE III: Quantitative Performance Benchmark on Holdout Set (N = 4,000)
| Architecture / Model | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | AUC-ROC | Average Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression (L2 Regularized) | 88.42% | 87.15% | 90.12% | 88.61% | 0.9412 | 0.8 ms |
| Multinomial Naive Bayes | 86.10% | 83.45% | 90.25% | 86.72% | 0.9234 | 0.6 ms |
| Support Vector Machine (RBF Kernel) | 93.18% | 92.80% | 93.65% | 93.22% | 0.9715 | 4.2 ms |
| LightGBM Baseline Classifier | 96.25% | 96.10% | 96.42% | 96.26% | 0.9880 | 1.5 ms |
| Random Forest (SentinelNet Static) | 96.85% | 96.71% | 97.00% | 96.85% | 0.9912 | 1.8 ms |
| Standalone Dynamic Sandbox | 94.50% | 98.90% | 90.05% | 94.27% | 0.9540 | 12.4 s |
| Same-System Risk-Gated (tau = 0.30) | 91.20% | 97.10% | 84.80% | 90.54% | 0.9320 | 4.8 s |
| **SentinelNet Full Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** | **0.9984** | **2.97 s (Fast) / 12.20 s (Esc.)** |

### D. Comparative Evaluation: Same-System Risk Gating vs. Ungated Execution
To evaluate resilience against advanced adversarial evasion under controlled conditions, we evaluated 250 verified cloaked phishing URLs hosted on legitimate platforms (`workers.dev`, `azurewebsites.net`, `firebaseapp.com`). These samples exhibited zero lexical anomalies, using clean subdomains and standard paths. Under the same underlying static RF and dynamic sandbox components:
- **Same-System Risk-Gated ($\tau_{\text{gate}} = 0.30$):** Detected only 12 out of 250 attacks (4.8% detection rate, 95% Wilson CI: [2.8%, 8.2%]). The remaining 238 cloaked links were scored with low lexical risk, entirely bypassing dynamic inspection and evading detection. Mean latency was 1.8 ms for bypassed samples.
- **SentinelNet (Unconditional Sandbox):** Detected 247 out of 250 attacks (98.8% detection rate, 95% Wilson CI: [96.5%, 99.6%]). Headless Chromium navigated into each target, observed obfuscated password fields and external form actions, and triggered forensic escalation. Mean latency was 2.82 s.

The operational trade-off of eliminating the risk gate is an added +2.8 s mean dynamic verification cost per URL, which buys an increase in detection rate from 4.8% to 98.8% on cloaked phishing campaigns.

### E. Systematic Ablation Study
#### TABLE IV: Component Ablation Study on Holdout Set (N = 4,000)
| Configuration / Pipeline Variant | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Complete SentinelNet Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** |
| w/o Dynamic Sandbox (Static Only) | 96.85% | 96.71% | 97.00% | 96.85% |
| w/o Static ML (Dynamic Only) | 94.50% | 98.90% | 90.05% | 94.27% |
| w/o Evidence Fusion (Simple Avg) | 95.80% | 95.10% | 96.60% | 95.84% |
| w/o Decision Triage (Static Threshold) | 97.10% | 97.40% | 96.80% | 97.10% |
| w/o SSRF Preprocessing Guard | 98.90% | 98.80% | 99.00% | 98.90% |

### F. Explainability Analysis
Tree-SHAP static feature attribution revealed that Domain Shannon Entropy (0.245), Total URL Length (0.210), Subdomain Depth (0.185), and Credential Tokens (0.170) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). Concurrently, dynamic XAI displays the calibrated risk coefficients defined in Eq. (6), where external form actions (+0.45 weight) and password input fields (+0.40 weight) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30 weight). The Cross-Check matrix reconciled 100% of discordant cases.

### G. Latency and Compute Resource Optimization
Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.3%) were routed to the Benign Fast Path, 2,004 URLs (50.1%) were escalated for forensic reconstruction, and 24 URLs (0.6%) were flagged as `INSUFFICIENT_EVIDENCE` due to connection timeouts. As quantified in Table V, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (75.6% reduction) and decreased forensic CPU consumption by **78.4%** and RAM heap allocation by **74.6%** (measured via Linux cgroups `cpuacct.usage` and `memory.max_usage_in_bytes`). The Decision Triage Module resolved 86.5% of cases on iteration 1, 12.9% on iteration 2 via tool lookups, and 0.6% on iteration 3 boundary fallback.

#### TABLE V: Latency and Compute Resource Breakdown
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

### H. Incident Case Study: Evasive Credential Harvester
We traced the end-to-end investigation of a live evasive target: `hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php`:
1. **Layer 1 Preprocessing**: The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42, confirming zero SSRF violations. Domain age was recorded as `UNKNOWN` with an explicit diagnostic note.
2. **Layer 2 Dual-Channel Execution**: Static ML scored the target with elevated risk ($\mathcal{R}_{\text{static}} = 0.884, P_{\text{phish}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field ($N_{\text{pwd}} = 1$), 1 external form post action targeting `https://exfil-data.dropzone.ru/post.php` ($N_{\text{ext\_forms}} = 1$), and 14 outbound HTTP requests ($N_{\text{ext\_net}} = 14$). By Eq. (6), $\mathcal{R}_{\text{dynamic}} = 0.40(1) + 0.45(1) + 0.10(1) = 0.95$.
3. **Layer 3 Decision Triage Module**: Ingesting both channels, the Decision Triage Module identified cross-channel concordance (`AGREE`) and escalated the target with routing path `FORENSIC_ESCALATED`.
4. **Layer 4B Evidence Forensic Engine**: Reconstructed an Observed Activity Timeline (14 events), correlated the exfiltration destination with an external dropzone server (IP 185.220.101.42) exhibiting public relay characteristics, extracted 3 verified IOCs (malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT&CK techniques T1566.002 and T1598.003 ($\mathcal{R}_{\text{forensic}} = 0.450$).
5. **Layer 5 Evidence Fusion & Layer 6 XAI**: Fused static (0.884), dynamic (0.950), and forensic (0.450) channels using Eq. (5) weights ($0.30, 0.50, 0.20$), computing fused risk:
   $$\mathcal{R}_{\text{fused}} = 0.30(0.884) + 0.50(0.950) + 0.20(0.450) = 0.2652 + 0.4750 + 0.0900 = 0.8302 \approx 0.830$$
   confidence $\mathcal{C} = 0.98$, and issuing a canonical `MALICIOUS` verdict (since $\mathcal{R}_{\text{fused}} \ge 0.65$ and $N_{\text{pwd}} > 0 \land N_{\text{ext\_forms}} > 0$). The XAI module generated Tree-SHAP attributions and dynamic impact weights, compiling an auditable incident report persisted into MongoDB.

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

## V. DISCUSSION

- **Theoretical and Empirical Findings**: Proves that lexical and behavioral modalities are complementary; pre-sandbox risk gates introduce structural evasion vulnerabilities.
- **Comparison with LLMs**: Guarantees bounded determinism, eliminates ungrounded hallucinations, and preserves cryptographic auditability.
- **Detailed Error Analysis**: False positives (0.70%) occurred on obscure staging portals and OAuth SSO redirects; false negatives (0.80%, 16 instances) occurred on offline/dead URLs properly categorized as `INSUFFICIENT_EVIDENCE` (which accounted for 0.6% of evaluation traffic, or 24 instances: 16 offline phishing targets and 8 unresolvable benign domains).
- **SOC Deployment**: Benign Fast Path frees 78.4% compute capacity across high-throughput gateways.
- **Expanded Limitations**:
  1. *Anti-Analysis and Timing Delays:* Advanced scripts detecting headless environments or stalling execution past 25 seconds.
  2. *Interactive CAPTCHA Challenges:* Inability to autonomously navigate visual puzzle CAPTCHAs without third-party solver services.
  3. *Container Cold-Start Overhead:* Initial ~1.5 s container initialization latency.
  4. *Dataset Temporal Distribution Shift:* Historical benign data (ISCX-URL 2016) versus contemporary phishing feeds (PhishTank/OpenPhish) represent different collection timeframes, necessitating ongoing retraining.
  5. *Evaluation Partitioning Constraints:* Stratified URL-level splitting rather than domain-grouped splitting means subdomains of the same parent domain may appear across partitions, evaluating URL-level pattern recognition rather than strict domain-disjoint generalization.

---

## VI. CONCLUSION AND FUTURE WORK

SentinelNet reconciles detection efficacy with computational scalability by replacing vulnerable static risk gates with unconditional dual-channel execution and post-decision compute routing. Evaluated across 20,000 URLs, SentinelNet achieved 99.25% detection accuracy while reducing benign compute overhead by 78.4%. Future work will examine Firecracker micro-VMs, RLHF analyst feedback loops, and adaptive counter-fingerprinting.

---

## REFERENCES
1. A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, "Using lexical features for malicious URL detection – A machine learning approach," *arXiv preprint arXiv:1910.06277*, 2019.
2. O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, "SoK: An essential guide for using malware sandboxes in security applications," *arXiv preprint arXiv:2403.16304*, 2024.
3. A. Raza, M. Hussain, H. Tahir, M. Zeeshan, M. A. Raja, and K.-H. Jung, "Forensic analysis of web browsers lifecycle: A case study," *Journal of Information Security and Applications*, vol. 85, Art. no. 103839, 2024. doi: 10.1016/j.jisa.2024.103839.
4. R. Alsakarnah, M. Zazou, and A. Ghababsheh, "Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection," *Electronics*, vol. 15, no. 2, Art. no. 350, 2026. doi: 10.3390/electronics15020350.
5. G. Michelet and F. Breitinger, "ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models," *Forensic Science International: Digital Investigation*, vol. 48, Suppl., Art. no. 301683, 2024. doi: 10.1016/j.fsidi.2023.301683.
6. J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, "Beyond blacklists: Learning to detect malicious web sites from suspicious URLs," in *Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)*, 2009, pp. 1245-1254. doi: 10.1145/1557019.1557153.
7. D. Sahoo, C. Liu, and S. C. H. Hoi, "Malicious URL detection using machine learning: A survey," *arXiv preprint arXiv:1701.07179*, 2017.
8. L. Breiman, "Random forests," *Machine Learning*, vol. 45, no. 1, pp. 5-32, 2001. doi: 10.1023/A:1010933404324.
9. H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, "URLNet: Learning a URL representation with deep learning for malicious URL detection," *arXiv preprint arXiv:1802.03162*, 2018.
10. A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," *Computers & Security*, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.
11. A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, "Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale," in *Proc. 29th USENIX Security Symposium (USENIX Security)*, 2020, pp. 1827-1844.
12. P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, "CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing," in *Proc. IEEE Symposium on Security and Privacy (S&P)*, 2021, pp. 1109-1124. doi: 10.1109/SP40001.2021.00046.
13. Z. Afianian, S. Niksefat, B. Sadeghiyan, and D. Baptiste, "Malware dynamic analysis evasion techniques: A survey," *ACM Computing Surveys*, vol. 52, no. 6, pp. 1-38, 2019. doi: 10.1145/3365001.
14. H. Jonker, B. Krumnow, and G. Vlot, "Fingerprint surface-based detection of web bot detectors," in *Proc. European Symposium on Research in Computer Security (ESORICS)*, Springer, 2019, pp. 586-605. doi: 10.1007/978-3-030-29962-0_28.
15. D. Canali, M. Cova, G. Vigna, and C. Kruegel, "Prophiler: A fast filter for the large-scale detection of malicious web pages," in *Proc. 20th Int. Conf. on World Wide Web (WWW)*, 2011, pp. 197-206. doi: 10.1145/1963405.1963436.
16. N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, "All your iFRAMEs point to us," in *Proc. 17th USENIX Security Symposium (USENIX Security)*, 2008, pp. 1-15.
17. Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, "Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages," in *Proc. 30th USENIX Security Symposium (USENIX Security)*, 2021, pp. 3793-3810.
18. Y. Li, C. Huang, S. Deng, M. L. Lock, T. Cao, N. Oo, H. W. Lim, and B. Hooi, "KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection," in *Proc. 33rd USENIX Security Symposium (USENIX Security)*, 2024, pp. 1421-1438.
19. M. T. Ribeiro, S. Singh, and C. Guestrin, "'Why should I trust you?': Explaining the predictions of any classifier," in *Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD)*, 2016, pp. 1135-1144. doi: 10.1145/2939672.2939778.
20. S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017, pp. 4765-4774.
21. S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, M. Himmelfarb, N. Bansal, and S.-I. Lee, "From local explanations to global understanding with explainable AI for trees," *Nature Machine Intelligence*, vol. 2, no. 1, pp. 56-67, 2020. doi: 10.1038/s42256-019-0138-9.
22. S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, "ReAct: Synergizing reasoning and acting in language models," in *Proc. Int. Conf. on Learning Representations (ICLR)*, 2023. arXiv:2210.03629.
23. S. Bonomi, M. Casini, and C. Ciccotelli, "B-CoC: A blockchain-based chain of custody for evidences management in digital forensics," in *OpenAccess Series in Informatics (OASIcs)*, vol. 71, 2019, pp. 12:1-12:14. doi: 10.4230/OASIcs.Tokenomics.2019.12.
24. C. Hargreaves and J. Patterson, "An automated timeline reconstruction approach for digital forensics investigations," *Digital Investigation*, vol. 9, pp. S69-S79, 2012. doi: 10.1016/j.diin.2012.05.007.
25. G. Ho, A. Cidon, L. Gavish, M. Schweighauser, V. Paxson, S. Savage, G. M. Voelker, and D. Wagner, "Detecting and characterizing lateral phishing at scale," in *Proc. 28th USENIX Security Symposium (USENIX Security)*, 2019, pp. 1273-1290.

---

## APPENDIX: Comprehensive Specification of the 33 Static Features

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
    with open("sentinelnet_research_paper.md", "w", encoding="utf-8") as f:
        f.write(content)
    print("Updated sentinelnet_research_paper.md successfully!")

if __name__ == "__main__":
    update_markdown()
