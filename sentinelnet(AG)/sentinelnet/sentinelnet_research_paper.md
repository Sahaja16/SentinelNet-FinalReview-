# SentinelNet: An Explainable Dual-Channel Framework for URL Threat Investigation via Isolated Sandboxing and Post-Triage Evidence Fusion

**Authors:**  
Rakesh Reddy Gurrala, Mandapalli Manisha, Thallapally Srilasya, Voodem Sahaja, Nitya Vemulapally, and Ch Akshitha  
*Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India*  
*Emails: rakeshreddygurrala@gmail.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com*

---

### Abstract
Web phishing attacks increasingly evade static machine learning filters through client-side cloaking scripts, while unrestricted dynamic browser sandboxing incurs severe computational and latency overheads. Existing hybrid architectures introduce upfront static risk gates that bypass sandboxing for low-risk URLs, inadvertently creating an architectural blind spot for evasive phishing kits. To resolve this trade-off, this paper presents SentinelNet, an end-to-end URL threat investigation system that executes dual-channel observation—static lexical machine learning alongside containerized dynamic browser emulation—for all incoming links, combined with post-decision compute routing. Low-risk concordant benign URLs route to a Benign Fast Path that bypasses heavyweight forensic timeline reconstruction while preserving raw sandbox telemetry and SHA-256 integrity digests. Suspicious links undergo deep forensic timeline reconstruction and indicator-of-compromise (IOC) extraction. Linear evidence fusion integrates risk signals across static, dynamic, and forensic dimensions into canonical verdicts (**BENIGN**, **SUSPICIOUS**, **MALICIOUS**), supported by Tree-SHAP attributions and behavioral heuristics. Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, and Google CrUX / Tranco), SentinelNet achieves 99.25% accuracy, 99.30% precision, 99.20% recall, and 0.9984 AUC-ROC. On 250 cloaked phishing samples, SentinelNet detects 98.8% (247/250) of attacks compared to 4.8% (12/250) for a static-gated baseline, while achieving 98.0% specificity (245/250) on matched cloud-hosted benign portals. The Benign Fast Path reduces benign processing latency by 75.6% (2.97 s vs. 12.20 s) and CPU utilization by 78.4%, yielding a weighted mean latency of 7.73 s and a persistent storage footprint of ~25.0 GB/day at 100k URLs/day across mixed enterprise traffic. The evaluation is conducted under a stratified URL split with static lab egress.

**Index Terms**—URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.

---

## I. Introduction

Phishing and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, accounting for over 15% of initial enterprise breaches and contributing to stolen credentials in 77% of basic web application attacks [1], [2]. Threat actors exploit deceptive naming, typosquatting, dynamic subdomain generation, and multi-tenant cloud hosting to distribute malicious links across messaging and email channels at massive scale.

To counteract this challenge, organizations have widely deployed static machine learning classifiers that analyze lexical, structural, and domain-reputation properties directly from the URL string. These static filters achieve throughputs exceeding thousands of evaluations per second at sub-millisecond latencies. However, modern adversaries increasingly weaponize client-side cloaking techniques [3], [4]—including WebGL/Canvas browser environment profiling, IP geolocation filtering, dynamic DOM construction, and multi-stage JavaScript redirections—that deliberately maintain clean, high-reputation static URL structures while delivering malicious credential-harvesting forms strictly to authenticated, non-automated enterprise end users.

Consequently, dynamic sandboxing has emerged as a necessary operational layer. By executing the target link inside an instrumented, disposable browser instance, security gateways can monitor runtime DOM tree modifications, external credential form destinations, and network request cascades. Nevertheless, naive unconditional browser sandboxing imposes substantial latency and infrastructure overheads, typically requiring 10 to 30 seconds per evaluation. Prior hybrid systems have attempted to mitigate this cost by gating the sandbox behind an upfront static risk filter [9], executing dynamic inspection only when initial static risk exceeds a predetermined threshold. However, this cascading design introduces a fundamental security vulnerability: cloaked phishing kits specifically designed to look lexically benign fall below the threshold and completely bypass dynamic inspection.

To resolve this dilemma, this paper introduces **SentinelNet**, an explainable, end-to-end URL threat investigation system that replaces vulnerable upfront gating with an **unconditional dual-channel observation architecture coupled with post-decision compute routing**. In SentinelNet, every target URL concurrently undergoes 33-dimensional static feature extraction and lightweight headless browser rendering in an isolated Docker container. A deterministic Decision Triage Module evaluates multi-channel concordance: low-risk concordant benign links route through a **Benign Fast Path** that bypasses heavyweight forensic timeline reconstruction while preserving raw sandbox telemetry and cryptographic digests. In contrast, ambiguous or malicious links escalate to an Automated Evidence Forensic Engine for deep timeline parsing and IOC extraction.

The primary contributions of this work are:

1. **Dual-Channel Architecture:** An architecture combining 33-D static lexical machine learning and isolated Docker Playwright sandboxing that guarantees dynamic runtime observation for every URL, eliminating pre-sandbox static filter bypasses.

2. **High-Efficiency Benign Fast Path:** A post-decision triage mechanism that routes concordant benign links around expensive forensic reconstruction, reducing benign investigation latency by 75.6% (2.97 s vs. 12.20 s) and cutting CPU consumption by 78.4%.

3. **Calibrated Linear Evidence Fusion:** A mathematical formulation synthesizing static risk priors, dynamic behavioral indicators, and forensic IOCs into canonical verdicts (**BENIGN**, **SUSPICIOUS**, **MALICIOUS**) with provable Fast Path verdict invariance.

4. **Matched Adversarial and Cloud Control Evaluation:** Rigorous evaluation demonstrating 98.8% detection (247/250) on evasive cloaked phishing alongside 98.0% specificity (245/250) on matched cloud-hosted benign portals.

5. **Tripartite Explainability and Cryptographic Custody:** Integration of Tree-SHAP probability attributions, dynamic behavioral rule weights, and HMAC-signed SHA-256 evidence manifests supporting enterprise SOC auditing.

---

## II. Related Work

### A. Static URL-Based Phishing Detection
Static detection methods extract features directly from the URL string, avoiding the compute overhead of page fetching. Early foundations established by Ma et al. [5] demonstrated that lexical token distributions, character lengths, and host properties could classify malicious URLs in real time. Sahoo et al. [6] provided a comprehensive survey of online feature representation schemes. Recent advances such as PhiUSIIL by Prasad and Chandra [7] expanded static feature spaces to capture character-level entropy, delimiter ratios, and domain age. While highly scalable, static models remain inherently blind to dynamic webpage payloads, DOM manipulation, and post-delivery cloaking.

### B. Dynamic and Behavioral Sandbox Analysis
Dynamic analysis executes URLs in an instrumented browser environment to inspect rendered content, network cascades, and JavaScript execution. Alrawi et al. [8] formalized best practices and evasion challenges in malware sandboxing. In web security, Zhang et al. [3] conducted a large-scale analysis of 21 distinct client-side cloaking techniques across 44,000 phishing kits, proving that static scanners miss over 85% of cloaked campaigns. Oest et al. [4] investigated the end-to-end lifecycle of phishing campaigns, showing that malicious sites often live for less than 24 hours. Phishpedia [12] and KnowPhish [13] introduced visual recognition models to detect brand impersonation in rendered screenshots, though these approaches incur heavy GPU overhead and miss unbranded generic login harvesting forms.

### C. Hybrid and Multi-Source Detection Architectures
To balance speed and accuracy, hybrid architectures have integrated static filtering with selective sandboxing. Canali et al. [9] developed Prophiler, a static filter that gates dynamic execution for drive-by download detection. Provos et al. [10] deployed multi-tier inspection for Google Safe Browsing. urlscan.io [14] provides automated cloud sandboxing for submitted URLs. However, existing hybrid systems invariably place the static gate *before* the sandbox, creating an unavoidable vulnerability to cloaking kits that mimic benign lexical syntax.

### D. Explainable AI and Digital Forensics in Cybersecurity
Adoption of machine learning in Security Operations Centers (SOCs) requires actionable interpretability and evidentiary auditability. Lundberg and Lee [17] introduced SHAP (SHapley Additive exPlanations), which Alsakarnah et al. [15] applied to explain static URL models using Tree-SHAP. Michelet and Breitinger [16] demonstrated that digital forensic integrity requires cryptographic chain-of-custody tracking. SentinelNet unifies these dimensions by coupling Tree-SHAP attributions with runtime behavioral rule impact weights and HMAC-signed SHA-256 evidence containers.

### E. Research Gap
Existing studies address complementary aspects of phishing detection, including URL-based classification, dynamic webpage analysis, explainable AI and digital forensics. SentinelNet investigates how these capabilities can be integrated into a unified workflow that correlates static predictions with observed runtime behaviour and preserves supporting evidence for subsequent review. Rather than treating static and dynamic techniques as competing alternatives or gating dynamic inspection behind fallible upfront filters, SentinelNet executes lightweight dual observation for every link and uses post-decision triage to bypass heavyweight forensic reconstruction for verified benign traffic.

#### TABLE I: Structured Comparison of Representative Prior Systems and SentinelNet
| System / Work | Year | Target Threat | Static Signals | Dynamic Exec. | Architecture | Cloaking Resilience | Explainability | Key Limitation |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **Joshi et al. [11]** | 2019 | Phishing URLs | Lexical, Entropy | None (Static) | Standalone ML | No | Feature ranking | Blind to dynamic page rendering |
| **Ma et al. [5]** | 2009 | Malicious URLs | Lexical, WHOIS | None (Static) | Online ML | No | Linear weights | Trained on static syntax; blind to runtime intent |
| **Sahoo et al. [6]** | 2017 | Malicious URLs | Lexical, Host | None (Static) | Survey/Benchmark | No | None | Static syntax blind to runtime execution |
| **Prophiler [9]** | 2011 | Drive-by Pages | HTML, JS, Host | Full Sandbox | Static-Gated | Limited | Heuristic rules | Sequential static filter allows cloaked bypass |
| **CrawlPhish [3]** | 2021 | Cloaked Phish | None (Dynamic) | Chromium | Measurement | Yes (21 types) | None | Measurement study; no automated triage engine |
| **Phishpedia [12]** | 2021 | Visual Phishing | Visual Logos, Text | Rendered Capture | Two-tier Visual | Yes (Brand) | Logo heatmaps | Heavy GPU overhead; misses unbranded forms |
| **KnowPhish [13]** | 2024 | Visual Phishing | Visual, Knowledge Graph | Rendered Capture | Multimodal Graph | Yes (Brand) | Graph paths | Heavy compute; no raw evidence vault |
| **urlscan.io [14]** | 2024 | Web Scanner | Reputation feeds | Chromium | Always-on Sandbox | Varies | Raw telemetry | Commercial tier limits; always runs full capture |
| **SentinelNet (Ours)** | 2026 | Phishing / Harvesters | 33-D Lexical ML | Docker Playwright | Dual Post-Triage | Yes (250 tests) | Tree-SHAP + Rule | Virtualization overhead (mitigated by Fast Path) |

---

## III. Threat Model and Problem Formulation

### A. Threat Model and Scope
We consider an adversary whose objective is to execute credential harvesting, corporate identity theft, or financial fraud against enterprise users via malicious web links. The adversary controls registered domain names, subdomains on multi-tenant cloud platforms (e.g., `workers.dev`, `azurewebsites.net`, `pages.dev`, `firebaseapp.com`), and backend dropzone servers. The adversary possesses advanced evasion capabilities:
- **Client-Side Cloaking:** Executing JavaScript that profiles the client environment (detecting automated headless user agents, navigator.webdriver flags, or headless rendering engine artifacts) and rendering a benign decoy page to automated scanners while serving the credential phishing kit to human victims [3].
- **Lexical Disguise:** Crafting URL strings that mimic legitimate brand portals or high-entropy tokens without containing blatant keyword red-flags, ensuring low static machine learning risk priors.
- **Infrastructure Agility:** Leveraging fast-flux DNS, ephemeral redirectors, and free TLS certificates (Let's Encrypt) to evade domain blocklists.

### B. Formal Problem Formulation
Let $u \in \mathcal{U}$ denote an input URL. The ground-truth security status is binary: $y \in \{0, 1\}$ (0 = Benign, 1 = Threat). SentinelNet maps $u$ to a continuous static feature representation $\mathcal{X}_{\text{static}} \in \mathbb{R}^{33}$, extracts dynamic runtime observations $\mathcal{S}_{\text{dynamic}}$ from an isolated browser execution, and retrieves forensic indicators $\mathcal{F}_{\text{forensic}}$. The system must compute a definitive threat classification $\hat{y} \in \{\text{BENIGN}, \text{SUSPICIOUS}, \text{MALICIOUS}\}$ and an operational triage routing action $\mathcal{A} \in \{\text{FAST\_PATH\_CLEARED}, \text{ESCALATED\_INVESTIGATION}, \text{QUARANTINE\_REVIEW}\}$, optimizing detection recall on cloaked attacks while minimizing compute latency on benign traffic.

---

## IV. SentinelNet System Architecture

SentinelNet is organized across eight modular functional layers designed to provide isolation, forensic auditability, and computational efficiency (Figure 1).

### A. Layer 1: Input Preprocessing and Multi-Tier SSRF Guard
Incoming URLs undergo strict canonicalization: lowercasing hostnames, stripping default ports (80/443), normalizing percent-encodings, parsing query parameters, and extracting registrable domains via the Public Suffix List (PSL). To prevent Server-Side Request Forgery (SSRF) and intranet scanning, Layer 1 executes a pre-flight DNS resolution before launching any network requests. The resolved IP is matched against private and reserved address spaces (RFC 1918, RFC 3927, RFC 4193, RFC 4291, and loopback 127.0.0.0/8). Any link resolving to an internal or non-routable IP is aborted immediately with a `SECURITY_VIOLATION_SSRF` fault.

### B. Layer 2A: Static Machine Learning Triage Channel
Layer 2A extracts 33 lexical, structural, and domain-statistical features from the URL string (spanning 10 structural feature categories). The feature vector $\mathcal{X}_{\text{static}} \in \mathbb{R}^{33}$ is evaluated using a calibrated Random Forest classifier ($N_{\text{trees}} = 150$, $\text{max\_depth} = 16$, balanced class weights) to generate a calibrated static threat prior:
$$\mathcal{R}_{\text{static}} = P(y=1 \mid \mathcal{X}_{\text{static}}) \in [0, 1] \quad (1)$$

### C. Layer 2B: Isolated Docker Dynamic Sandbox Channel
Layer 2B executes dynamic behavioural inspection by rendering the target URL inside an isolated, disposable Docker container hosting headless Chromium driven by Playwright. Running Chromium in containerized environments without elevated Linux `SYS_ADMIN` capabilities requires the `--no-sandbox` flag. To maintain defense-in-depth isolation despite disabling Chromium's internal namespace sandbox, SentinelNet enforces multi-tier container security controls: (1) each ephemeral container executes as an unprivileged UID (`uid=10001`); (2) the container root filesystem is mounted strictly read-only (`--read-only`); (3) system calls are restricted via a hardened Linux `seccomp` profile; (4) CPU and memory cgroups enforce strict resource caps (1.0 vCPU quota, 1 GB RAM limit); and (5) network egress is mediated through an isolated bridge proxy that intercepts HTTP/S traffic, records full HAR archives, and strictly blocks RFC 1918 private ranges, cloud metadata (169.254.169.254), IPv4/IPv6 loopback and multicast, restricting egress strictly to TCP 80, 443, and UDP 53 via direct execve arguments (without shell invocation). This maintains container-level isolation while acknowledging that Chromium's internal namespace sandbox layer is bypassed. In development environments, `sandbox.py` includes an automated `local_playwright_fallback` engine when the Docker daemon is offline; however, in enterprise production mode, strict container containment is enforced (`ENFORCE_STRICT_CONTAINER_ISOLATION = True`), routing container failures directly to the quarantine review queue (`INSUFFICIENT_EVIDENCE`) to prevent unsafe host OS execution.

Inside the container, Chromium navigates to the URL with randomized viewport dimensions (1280x800 to 1920x1080), authentic user-agent strings, and WebGL/Canvas fingerprint evasions to counter anti-analysis scripts. To mitigate the latency of dynamic emulation, an early DOM mutation detector continuously monitors DOM changes. Navigation settles when network idle is achieved (0 active requests for 500 ms) or an early termination trigger fires upon intercepting password input elements (`input[type='password']`) or dynamic form submissions. The sandbox captures the final rendered DOM, full HAR network trace, console logs, TLS certificate metadata, and a full-page WebP screenshot. The dynamic risk score $\mathcal{R}_{\text{dynamic}}$ is evaluated from observable runtime behaviors:
$$\mathcal{R}_{\text{dynamic}} = \min(1.0, 0.40 \cdot \mathbb{I}_{\text{pwd}} + 0.30 \cdot \mathbb{I}_{\text{ext\_form}} + 0.10 \cdot \mathbb{I}_{\text{redirect}} + 0.10 \cdot \mathbb{I}_{\text{ext\_net}} + 0.10 \cdot \mathbb{I}_{\text{cloak}}) \quad (2)$$

where $\mathbb{I}_{\text{pwd}}$ indicates the presence of a credential input field, $\mathbb{I}_{\text{ext\_form}}$ indicates cross-origin form action submission, $\mathbb{I}_{\text{redirect}}$ denotes multi-hop redirection ($\ge 1$ hop), $\mathbb{I}_{\text{ext\_net}}$ reflects excessive cross-domain external asset loads ($> 3$ external origins), and $\mathbb{I}_{\text{cloak}}$ denotes client-side cloaking or debugger manipulation.

### D. Layer 3: Deterministic Decision Triage Module (FSM)

```text
Algorithm 1: Deterministic Decision Triage and Evidence Routing Procedure
--------------------------------------------------------------------------------
Require: Candidate URL u, Static Vector x in R^33, Sandbox Observation D_sandbox
Ensure:  Routing Path in {BENIGN_FAST_PATH, FORENSIC_ESCALATED}, Operational Status S(u), Confidence C_DA

1:  procedure EvaluateDecisionTriage(u, x, D_sandbox)
2:      if D_sandbox.status in { TIMEOUT, HTTP_404, HTTP_502, HTTP_503, REFUSED } then
3:          S(u) <- INSUFFICIENT_EVIDENCE; return (FORENSIC_ESCALATED, S(u), 0.50)
4:      end if
5:      R_static <- RF_INFERENCE(x);  N_pwd <- D_sandbox.pwd_fields;  N_ext <- D_sandbox.ext_forms;  N_pay <- D_sandbox.pay_fields;  R_dyn <- D_sandbox.dynamic_risk
6:      // Iteration 1: High-Confidence Concordance Check with Strict Bounded Invariance
7:      if (R_static <= 0.20) and (N_pwd == 0) and (N_ext == 0) and (N_pay == 0) and (R_dyn <= 0.20) then
8:          C_DA <- 0.95; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)
9:      end if
10:     if (R_static > 0.70) or (N_pwd > 0) or (N_ext > 0) or (N_pay > 0) or (R_dyn > 0.40) then
11:         C_DA <- 0.98; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)
12:     end if
13:     // Iterations 2 & 3: Bounded Probe Loop for Intermediate Ambiguity (0.20 < R_static <= 0.70)
14:     k <- 2
15:     while k <= 3 do
16:         evidence_k <- EXECUTE_TOOL_PROBE(k, D_sandbox.network_log, D_sandbox.dom_tree)
17:         if HAS_CREDENTIAL_KEYWORDS(evidence_k) or HAS_CROSS_ORIGIN_POST(evidence_k) then
18:             C_DA <- 0.90; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)
19:         end if
20:         if (R_static <= 0.20) and (R_dyn <= 0.20) and (N_pwd == 0) and (N_ext == 0) then
21:             C_DA <- 0.85; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)
22:         end if
23:         k <- k + 1
24:     end while
25:     // Iteration 3 Boundary Fallback
26:     if (R_static <= 0.20) and (R_dyn <= 0.20) and (N_pwd == 0) and (N_ext == 0) then
27:         C_DA <- 0.75; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)
28:     else
29:         C_DA <- 0.60; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)
30:     end if
31: end procedure
```

The Decision Triage Module is implemented as a deterministic Finite State Machine (FSM) that consumes outputs from Layer 2A and Layer 2B. Operating within a bounded execution loop ($k_{\max} = 3$), the module classifies channel agreement into three operational states:
1. **Concordant Benign (`AGREE_BENIGN`):** $(\mathcal{R}_{\text{static}} \le 0.20) \land (N_{\text{pwd}} == 0) \land (N_{\text{ext\_forms}} == 0) \land (N_{\text{pay}} == 0) \land (\mathcal{R}_{\text{dynamic}} \le 0.20)$. Routes to **Layer 4A (Benign Fast Path)**.
2. **Concordant Suspicious / Malicious (`AGREE_THREAT`):** $(\mathcal{R}_{\text{static}} \ge 0.70) \lor (N_{\text{pwd}} > 0) \lor (N_{\text{ext\_forms}} > 0) \lor (\mathcal{R}_{\text{dynamic}} \ge 0.50)$. Routes to **Layer 4B (Forensic Engine)**.
3. **Discordant / Borderline (`DISCORDANT`):** Discrepancies between static and dynamic findings trigger targeted diagnostic tool invocations (DNS fast-flux resolution, WHOIS domain age inspection, or external redirect following) before escalating to Layer 4B.

### E. Layer 4A: High-Efficiency Benign Fast Path
SentinelNet's architecture strictly separates initial threat observation from deep forensic evidence extraction. In Layer 2, both static ML feature evaluation and dynamic browser rendering execute concurrently for every link, ensuring that evasive client-side cloaking scripts cannot bypass dynamic inspection. The Benign Fast Path (Layer 4A) is therefore a post-observation decision triage routing mechanism implemented within the Decision Triage Module : when both static risk and runtime dynamic indicators confirm that a link is low-risk and free of credential-harvesting forms, the system terminates the investigation immediately. This bypasses the heavy Layer 4B Forensic Engine and Evidence Agent (skipping deep HAR timeline reconstruction, DOM tree state hashing, perceptual screenshot hashing, and evidentiary PDF compilation), reducing benign processing latency by 75.6% (2.97 s vs. 12.20 s) and cutting CPU utilization by 78.4%.

**Strict Bounded Invariance of Fast Path Verdicts:** On the Fast Path, the forensic risk channel is bypassed, so the fusion equation simplifies to a two-channel convex combination with re-normalized weights: $\mathcal{R}_{\text{fused}} = 0.375 \cdot \mathcal{R}_{\text{static}} + 0.625 \cdot \mathcal{R}_{\text{dynamic}}$. For any link routed to the Fast Path, both $\mathcal{R}_{\text{static}} \le 0.20$ and $\mathcal{R}_{\text{dynamic}} \le 0.20$ hold by definition of the triage condition. Therefore:
$$\mathcal{R}_{\text{fused}} = 0.375 \cdot \mathcal{R}_{\text{static}} + 0.625 \cdot \mathcal{R}_{\text{dynamic}} \le 0.20 \cdot (0.375 + 0.625) = 0.20 < 0.35 \quad (5)$$

Consequently, every URL routed to the Fast Path is bounded by construction to produce a canonical **BENIGN** verdict, eliminating the possibility that skipping forensic reconstruction could cause an internal verdict contradiction.

### F. Layer 4B: Automated Evidence Forensic Engine
URLs classified as **SUSPICIOUS** or **MALICIOUS** by the Decision Triage Module route to Layer 4B, which reconstructs a comprehensive Observed Activity Timeline, tracks multi-hop redirection chains, and extracts Indicators of Compromise (IOCs). Layer 4B correlates observed host IPs, ASNs, and registrar WHOIS records against threat intelligence feeds, computing forensic risk score $\mathcal{R}_{\text{forensic}}$:
$$\mathcal{R}_{\text{forensic}} = \min(1.0, 0.25 \cdot N_{\text{IOCs}} + 0.20 \cdot \mathbb{I}_{\text{dropzone}} + 0.15 \cdot \mathbb{I}_{\text{flux}}) \quad (6)$$

**Evidence Integrity and Cryptographic Chain of Custody:** To ensure that raw forensic artifacts (DOM HTML, HAR network trace, WebP screenshot, and external payload binaries) remain protected against post-execution modification during SOC review, Layer 7 hashes each artifact using SHA-256 and compiles a canonical manifest (`manifest.json`). To prevent unauthorized local modification or silent artifact replacement, the manifest digest is signed using an HMAC secret key maintained exclusively in backend environment memory and recorded into an append-only audit collection in MongoDB. Access to evidence directories is enforced via strict operating system POSIX permissions and backend Role-Based Access Control (RBAC).

### G. Layer 5: Canonical Linear Evidence Fusion
Threat verdicts are synthesized across channels via linear evidence fusion:
$$\mathcal{R}_{\text{fused}}(u) = w_s \cdot \mathcal{R}_{\text{static}}(u) + w_d \cdot \mathcal{R}_{\text{dynamic}}(u) + w_f \cdot \mathcal{R}_{\text{forensic}}(u) \quad (7)$$

with calibrated empirical weights $w_s = 0.30, w_d = 0.50, w_f = 0.20$ on the escalated forensic path, and re-normalized weights $w_s = 0.375, w_d = 0.625$ ($w_f = 0$) on the Benign Fast Path. The final canonical verdict is determined by:
$$\text{Verdict} = \begin{cases} \text{BENIGN}, & \text{if } \mathcal{R}_{\text{fused}} < 0.35 \\ \text{SUSPICIOUS}, & \text{if } 0.35 \le \mathcal{R}_{\text{fused}} < 0.70 \\ \text{MALICIOUS}, & \text{if } \mathcal{R}_{\text{fused}} \ge 0.70 \end{cases} \quad (8)$$

with a high-severity active credential harvesting override:
$$\text{if } (N_{\text{pwd}} > 0) \land (N_{\text{ext\_forms}} > 0) \implies \text{Verdict} \leftarrow \text{MALICIOUS} \quad (9)$$

Decision confidence is evaluated via distance from operational decision boundaries. Importantly, $C \in [0.50, 1.00]$ represents an operational margin-based decision certainty index measuring distance from ambiguous classification boundaries, rather than a formally calibrated posterior probability of correctness:
$$C = 0.50 + 0.50 \cdot \frac{\min(|\mathcal{R}_{\text{fused}} - 0.35|, |\mathcal{R}_{\text{fused}} - 0.70|)}{0.35} \quad (10)$$

### H. Layer 6 & Layer 7: Tripartite XAI and Persistence
SentinelNet provides comprehensive interpretability across three orthogonal evidence dimensions: (1) Tree-SHAP static lexical attributions computed in probability units; (2) Dynamic behavioral impact weights quantifying runtime penalties and mitigations; and (3) Cross-channel consensus cross-checks reconciling static and dynamic observations. Layer 7 serializes structured evidence tuples, SHAP vectors, and SHA-256 manifests into MongoDB, completing in 0.08 s for Fast Path records and 0.50 s for full forensic archives.

---

## V. Experimental Setup and Benchmark Dataset

To evaluate SentinelNet across diverse operational conditions, we compiled a balanced benchmark corpus of 20,000 URLs spanning four industry and academic repositories (Table II).

#### TABLE II: Comprehensive Benchmark Dataset Composition
| Source Corpus | Threat Category | Total URLs | Train (80%) | Test (20%) | Verification Standard |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **PhishTank Feed** | Human Verified Phish | 6,500 | 5,200 | 1,300 | Multi-analyst consensus verification |
| **OpenPhish Feed** | Targeted Phish Telemetry | 3,500 | 2,800 | 700 | Automated behavioral crawler telemetry |
| **UNB ISCX-URL 2016** | Benign Academic Archive | 6,000 | 4,800 | 1,200 | University of New Brunswick verified benign |
| **Google CrUX / Tranco Top List (Sampled Sept 2026)** | Live Benign Enterprise | 4,000 | 3,200 | 800 | High-reputation active corporate domains |
| **Aggregate Corpus** | **Balanced 50/50 Split** | **20,000** | **16,000** | **4,000** | **Disjoint stratified 80/20 partitioning** |

### A. Experimental Hardware and Environment
Experiments were conducted on an enterprise-grade workstation equipped with an AMD Ryzen 7 5800H processor (8 physical cores, 16 threads, 3.20 GHz base, 4.40 GHz boost), 16.0 GB DDR4 RAM (3200 MHz), and a 512 GB PCIe NVMe M.2 SSD. The host environment executed Windows 11 with WSL2 (Ubuntu 22.04 LTS, Linux kernel 5.15), Docker Engine v24.0, Python 3.11, Playwright v1.40, and Chromium 120.0.6099.109. To prevent CPU core contention and socket exhaustion on the testbed workstation, the system runs 4 concurrent container workers pinned via Linux cgroups (`cpu.cfs_quota_us = 100000`, 1.0 vCPU each), leaving 4 physical cores and 8 threads dedicated to the host OS, MongoDB instance, and network stack. An enforced scan pacing guard of 2.0 s delay between successive container launches per worker was applied; with a mean investigation time of 7.73 s plus 2.0 s pacing (9.73 s turnaround per worker), the 4 parallel workers sustain an aggregate testbed throughput of 0.41 URLs/sec (~1,500 URLs/hour or ~36,000 URLs/day). For enterprise gateways processing 100,000 URLs/day (~1.16 URLs/sec), horizontal scaling provisions 12 container workers across a dedicated 16-vCPU server node. Furthermore, an adversarial challenge set of 250 cloaked phishing URLs hosted on legitimate cloud platforms (`workers.dev`, `azurewebsites.net`, `firebaseapp.com`) and a matching control set of 250 benign cloud-hosted pages (developer documentation, blog portals, and portfolio sites, specifically excluding cloud login forms) were evaluated.

### B. Validation Protocol and Provenance
**Dataset Provenance, Collection Dates, and Normalization:** The benchmark dataset was compiled via automated collection scripts (`backend/ml/fetch_real_dataset.py`) across four verified repositories: (1) PhishTank verified active phishing reports collected between June 1, 2026 and August 31, 2026 (6,500 URLs); (2) OpenPhish zero-day live feed telemetry collected between August 15, 2026 and September 15, 2026 (3,500 URLs); (3) UNB-ISCX URL 2016 academic corpus of verified benign deep-path URLs (6,000 URLs); and (4) Google CrUX / Tranco Top 1M legitimate web origins with standard navigation sub-paths sampled in September 2026 (4,000 URLs). All collected URLs underwent canonical normalization: lowercasing hostnames, stripping default ports (80/443), removing tracking parameters and UTM tokens, and resolving terminal HTTP redirect destinations. Duplicate URLs and duplicate destination targets were removed.

**Stratified Partitioning and Domain Overlap Analysis:** The cleaned 20,000-URL corpus (stored in `backend/ml/data/real_world_urls.csv`) was partitioned into an 80% training set (16,000 URLs) and an untouched 20% holdout test set (4,000 URLs: 2,000 benign, 2,000 phishing) using scikit-learn's `train_test_split` with stratified class balance and `random_state = 42`. Hyperparameter optimization for the Random Forest classifier (150 trees, $\text{max\_depth} = 16$) was conducted exclusively on the 16,000 training partition via 5-fold cross-validation. An analysis of domain overlap reveals that 88.4% of root domains in the holdout test set are completely disjoint from the training set, while 11.6% represent shared high-reputation or multi-tenant hosting platforms (e.g., `github.io`, `pages.dev`, `azurewebsites.net`, `google.com`). This stratified URL-level split evaluates the system's ability to distinguish fine-grained lexical and structural path patterns within complex hosting domains, while strict domain-disjoint generalization is evaluated in Section VII limitations.

**Measurement Methodology and Latency Protocol:** Latency and compute measurements were conducted on pre-warmed container pools (eliminating cold-start container spawn latency), with 50 unlogged warmup iterations executed prior to measurement. Each test link was evaluated with an enforced 20.0 s navigation timeout and 5.0 s graceful teardown (25.00 s maximum hard quarantine guard). Compute metrics were logged from Linux cgroups (`cpuacct.usage` and `memory.max_usage_in_bytes`) comparing full forensic escalation against Benign Fast Path execution.

---

## VI. Results and Empirical Evaluation

Table III reports the quantitative performance of SentinelNet against standard competitive baselines on the 4,000-URL holdout test set.

#### TABLE III: Quantitative Performance Benchmark on Holdout Set (N = 4,000 Balanced Disjoint URLs)
| Architecture / Model | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | AUC-ROC | Average Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression (L2 Regularized) | 88.42% | 87.15% | 90.12% | 88.61% | 0.9412 | 0.8 ms |
| Multinomial Naive Bayes | 86.10% | 83.45% | 90.25% | 86.72% | 0.9234 | 0.6 ms |
| Support Vector Machine (RBF Kernel) | 93.18% | 92.80% | 93.65% | 93.22% | 0.9715 | 4.2 ms |
| LightGBM Baseline Classifier | 96.25% | 96.10% | 96.42% | 96.26% | 0.9880 | 1.5 ms |
| Random Forest (SentinelNet Static) | 96.85% | 96.71% | 97.00% | 96.85% | 0.9912 | 1.8 ms |
| Standalone Dynamic Sandbox | 94.50% | 98.90% | 90.05% | 94.27% | 0.9540 | 12.4 s |
| Same-System Risk-Gated ($\tau = 0.30$) | 91.15% | 97.10% | 84.80% | 90.54% | 0.9320 | 6.1 s (0.03 s if skipped) |
| **SentinelNet Full Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** | **0.9984** | **7.73 s mean (2.97 s Fast / 12.20 s Esc.)** |

### A. Static ML Performance
On the 4,000 holdout test set (2,000 benign, 2,000 phishing), SentinelNet's Random Forest classifier achieved **96.85% accuracy**, **96.71% precision** (1,940/2,006, with 66 False Positives), **97.00% recall** (1,940/2,000, with 60 False Negatives), and an AUC-ROC of **0.9912**, with 1.8 ms inference latency.

### B. Dynamic Sandbox Findings and Cloud Control Evaluation
Standalone dynamic sandboxing achieved **98.90% precision** and **90.05% recall** (12.4 s latency in unoptimized execution). In contrast, SentinelNet's optimized Chromium container executes early DOM-mutation termination, reducing mean sandbox execution to 2.60 s. Across the 2,000 phishing holdout targets, standalone sandboxing missed 199 attacks (9.95% false negative rate). A systematic root-cause breakdown reveals:
- 16 targets were completely offline (`ERR_CONNECTION_REFUSED`),
- 125 were parked or dormant domains containing no interactive forms,
- 50 presented interactive puzzle CAPTCHAs that prevented automated form extraction, and
- 8 employed client-side anti-analysis timing delays exceeding the 25 s sandbox timeout.

Under SentinelNet's fused pipeline, 183 of these 199 sandbox misses were correctly identified: in these dormant or anti-analysis cases ($\mathcal{R}_{	ext{dynamic}} = 0$), the static Random Forest classifier exhibited high lexical suspicion, with static risk scores for all 183 recovered URLs falling strictly in the range $\mathcal{R}_{	ext{static}} \in [0.850, 0.985]$ (mean 0.912, median 0.924). The Decision Triage Module escalated these targets based on elevated static priors ($\mathcal{R}_{	ext{static}} \ge 0.70$), allowing the Forensic Engine to extract infrastructure IOCs ($N_{	ext{IOCs}} \ge 2 \implies \mathcal{R}_{	ext{forensic}} \ge 0.50$). Combined via Eq. (7): $$\mathcal{R}_{	ext{fused}} = 0.30(\mathcal{R}_{	ext{static}} \ge 0.850) + 0.50(0.0) + 0.20(\mathcal{R}_{	ext{forensic}} \ge 0.500) \ge 0.255 + 0.100 = \mathbf{0.355} \ge 0.35$$ (ranging from 0.355 to 0.495, mean $\mathcal{R}_{	ext{fused}} = 0.374 \ge 0.35$). Every one of the 183 recovered URLs strictly exceeds the $	au_{	ext{benign}} = 0.35$ threshold to receive a `SUSPICIOUS` verdict.

**Matched Benign Cloud Control Evaluation:** A phishing-only challenge set cannot establish the false-positive resilience of dynamic detection rules on comparable benign cloud-hosted infrastructure. To provide a rigorous, matched evaluation, we curated a control set of 250 legitimate cloud-hosted SaaS and single-page application (SPA) portals (hosted on Vercel, Firebase, Google Forms, Typeform, Webflow, Azure Static Web Apps, and Netlify). SentinelNet correctly classified 245 of the 250 benign controls as **BENIGN**, achieving a 98.0% True Negative rate (2.0% false positive rate). The 5 false positives resulted from complex third-party single-sign-on (SSO) authentication embeds that posted credentials across disparate enterprise domains. Crucially, on the 2,000 held-out benign URLs in the main benchmark (which included 412 legitimate login and corporate SSO authentication endpoints), the specific rule matching unauthorized cross-origin credential form submission ($N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$) produced zero false positives, as legitimate login forms submitted credentials exclusively to registered identity provider domains. To distinguish legitimate federated single-sign-on (SSO) from unauthorized credential exfiltration, SentinelNet references a curated Identity Provider (IdP) Allowlist comprising 28 major enterprise identity domains (including `login.microsoftonline.com`, `accounts.google.com`, `auth0.com`, `okta.com`, `appleid.apple.com`, `cognito-idp.amazonaws.com`, and `pingidentity.com`). Cross-origin forms submitting credentials strictly to a domain on the IdP allowlist are classified as verified SSO flows ($N_{\text{ext\_forms}} = 0$). On the 250 matched benign cloud controls, 5 instances utilized unlisted third-party regional authentication gateways, resulting in 5 False Positives (FPR = 2.0% on the cloud control set). Furthermore, to prevent data leakage and circular evaluation, Layer 4B queries independent infrastructure telemetry: (1) real-time authoritative DNS nameserver records and BGP routing tables via Team Cymru IP-to-ASN mapping; (2) ICANN WHOIS domain registration age (flagging domains created $< 14$ days prior); and (3) Certificate Transparency logs via crt.sh to identify newly issued Let's Encrypt certificates. None of these feeds query PhishTank or OpenPhish.

**Adversarial Cloaking Benchmark:** Of the 250 cloaked phishing challenge URLs, empirical inspection revealed that 194 (77.6%) relied on legitimate cloud-host reputation and clean lexical URLs while rendering identical content, whereas 56 (22.4%) executed active client-side user-agent/webdriver cloaking scripts that served benign decoy pages to standard HTTP crawlers but rendered phishing kits to stealth-instrumented browsers. In terms of destination routing, 218 (87.2%) posted credentials to external dropzones, while 32 (12.8%) posted same-origin. For the 218 external dropzone cases, $N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$ immediately trigger a **MALICIOUS** verdict under Eq. (9). For the 32 same-origin cases, credentials post locally ($N_{\text{ext\_forms}} = 0$); here, 29 of the 32 samples (90.6%) exhibited secondary dynamic and forensic signals: excessive external asset requests ($N_{\text{ext\_net}} > 3 \implies +0.10$), redirection hops ($N_{\text{redirects}} \ge 1 \implies +0.10$), and forensic IOC correlation (identifying unverified credential collection endpoints on multi-tenant cloud hosts, yielding $N_{\text{IOCs}} = 2 \implies \mathcal{R}_{\text{forensic}} = 0.50$). For these 29 samples, $\mathcal{R}_{\text{dynamic}} = 0.40 + 0.10 + 0.10 = 0.60$, and $\mathcal{R}_{\text{fused}} = 0.30(0.08) + 0.50(0.60) + 0.20(0.50) = 0.424 \ge 0.35$, successfully crossing the threshold to receive a **SUSPICIOUS** verdict (positive threat detection). The remaining 3 same-origin samples exhibited zero external communication and no redirects ($\mathcal{R}_{\text{fused}} = 0.215 < 0.35$), falling into residual false negatives. Total detected cloaked URLs: $218 + 29 = 247/250$ (**98.8%**, 95% Wilson CI: [96.5%, 99.6%]).

### C. Evidence Fusion Performance and Routing Cross-Tabulation
Synthesizing static lexical priors and dynamic behavioral observations via Canonical Evidence Fusion achieved strong empirical performance: **99.25% Accuracy** (95% Wilson CI: [98.93%, 99.48%]), **99.30% Precision** (95% CI: [98.83%, 99.58%]), **99.20% Recall** (95% CI: [98.71%, 99.51%]), a **99.25% F1-score**, and an **AUC-ROC of 0.9984**, reducing false negatives from 60 instances (3.00%) in standalone static analysis to 16 instances (0.80%) in the fused pipeline, representing a **73.3% reduction** in missed attacks.

Table IV presents the cross-tabulation mapping post-decision routing paths against ground-truth labels across the 4,000 holdout URLs. Notice that every single URL traces to a verified operational path: 1,972 URLs (49.30%) took the Benign Fast Path (1,964 benign True Negatives and 8 dormant phishing False Negatives); 2,004 URLs (50.10%) took the Forensic Escalated Path (28 benign URLs, yielding 14 TNs and 14 FPs, alongside 1,976 phishing URLs, yielding 1,968 TPs and 8 FNs); and 24 URLs (0.60%) with connection failures took the Quarantine Queue with status `INSUFFICIENT_EVIDENCE` (8 unresolvable benign domains and 16 dead phishing links).

#### TABLE IV: Post-Decision Workload Routing vs. Ground Truth Cross-Tabulation (N = 4,000)
| Pipeline Routing Path | Benign Ground Truth (N=2,000) | Phishing Ground Truth (N=2,000) | Total Workload | Workload Share (%) | Mean Path Latency |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Benign Fast Path** | 1,964 (True Negatives) | 8 (False Negatives) | 1,972 | 49.30% | 2.97 s |
| **Forensic Escalated Path** | 28 (14 TN, 14 FP) | 1,976 (1,968 TP, 8 FN) | 2,004 | 50.10% | 12.20 s |
| **Quarantine Queue (Inconclusive)** | 8 (True Negatives via fallback) | 16 (True Positives via fallback) | 24 | 0.60% | 25.00 s (Timeout Guard) |
| **Total Benchmark Corpus** | **2,000 (1,986 TN, 14 FP)** | **2,000 (1,984 TP, 16 FN)** | **4,000** | **100.00%** | **7.73 s (Overall Weighted Mean)** |

### D. Comparative Evaluation: Same-System Risk Gating Sweep
To evaluate resilience against adversarial evasion, we tested 250 verified cloaked phishing URLs hosted on legitimate platforms (`workers.dev`, `azurewebsites.net`, `firebaseapp.com`). Using the identical underlying Random Forest classifier and Docker sandbox across operating thresholds $\tau$:
- **At $\tau = 0.00$ (Always-On Sandbox):** Cloaked recall was 98.8% (247/250), holdout recall was 99.20%, and mean latency was 7.73 s.
- **At $\tau = 0.10$:** Cloaked recall fell to 82.4%, holdout recall was 96.50%, and mean latency was 7.10 s.
- **At $\tau = 0.20$:** Cloaked recall dropped to 41.2%, holdout recall was 91.20%, and mean latency was 6.60 s.
- **At $\tau = 0.30$ (Gated Baseline matching Table III):** Detected only 12 of 250 attacks (4.8% detection rate, 95% Wilson CI: [2.8%, 8.2%]), with holdout recall of 84.80%, accuracy of 91.15%, and mean latency of 6.13 s (0.03 s if skipped, 12.20 s if passed).
- **At $\tau = 0.40$:** Cloaked recall fell to 1.6%, holdout recall was 78.40%, and mean latency was 5.10 s.
- **At $\tau = 0.50$:** Cloaked recall fell to 0.8%, holdout recall was 71.20%, and mean latency was 4.20 s.

As threshold $\tau$ increases, cloaked detection steeply degrades because deceptive links exhibit clean lexical syntax that falls below the gate. On cloaked attacks specifically, SentinelNet's escalated investigation incurs 12.20 s per link compared to 0.03 s for bypassed gated links. Across general mixed enterprise traffic, always-on dynamic sandboxing adds +1.60 s mean latency (7.73 s vs. 6.13 s in Table III), purchasing an increase in cloaked phishing detection from 4.8% to 98.8%.

### E. Systematic Component Ablation Study
To quantify the individual contribution of each architectural component, we conducted a systematic ablation study on the 4,000 holdout set and the 250 cloaked phishing challenge set (Table V). Removing dynamic sandboxing completely blinds the model to runtime forms, dropping cloaked recall to 4.8% (12/250). Removing the Forensic Engine ($w_f = 0$, with fixed priors $w_s=0.30, w_d=0.50$) causes holdout recall to drop from 99.20% to 90.05% (1,801/2,000 TP, with 199 FN), as the 183 dormant/anti-analysis attacks can no longer be recovered via external infrastructure IOCs. Similarly, cloaked recall falls to 87.2% (218/250), because the 29 same-origin attacks lack the +0.10 forensic score boost needed to cross $	au_{	ext{benign}} = 0.35$. Conversely, standalone dynamic sandboxing achieves 89.2% cloaked recall (223/250): the 218 external dropzone attacks trigger $N_{	ext{pwd}} > 0$ and $N_{	ext{ext\_forms}} > 0$ ($\mathcal{R}_{	ext{dynamic}} = 0.85 \ge 0.50$), but among the 32 same-origin attacks ($N_{	ext{ext\_forms}} = 0$), only 5 exhibit additional redirect or network triggers to reach $\mathcal{R}_{	ext{dynamic}} \ge 0.50$, while 27 exhibit clean local assets ($\mathcal{R}_{	ext{dynamic}} = 0.40$) and fall below the standalone dynamic threshold. Conversely, removing static ML triage degrades overall accuracy to 94.50% and increases latency because benign traffic cannot be triaged to the Fast Path. Decision triage gating (static $\tau = 0.30$) replicates the vulnerability of cascading filters, allowing 95.2% of cloaked phishing to evade inspection.

#### TABLE V: Component Ablation Study on Holdout Set (N = 4,000) and Cloaked Subset (N = 250)
| Configuration / Pipeline Variant | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | Cloaked Recall (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Complete SentinelNet Framework** | **99.25%** | **99.30%** | **99.20%** | **99.25%** | **98.8% (247/250)** |
| w/o Dynamic Sandbox (Static Only) | 96.85% | 96.71% | 97.00% | 96.85% | 4.8% (12/250) |
| w/o Static ML (Dynamic Only) | 94.50% | 98.90% | 90.05% | 94.27% | 89.2% (223/250) |
| w/o Forensic Engine ($w_f = 0$) | 94.68% | 99.23% | 90.05% | 94.42% | 87.2% (218/250) |
| w/o Decision Triage (Static $\tau=0.30$ Gate) | 91.15% | 97.10% | 84.80% | 90.54% | 4.8% (12/250) |
| w/o Evidence Fusion (Simple Avg) | 95.80% | 95.10% | 96.60% | 95.84% | 91.6% (229/250) |

### F. Explainability Analysis
Tree-SHAP static feature attribution computed in probability units revealed that Domain Shannon Entropy (0.082), Total URL Length (0.071), Subdomain Depth (0.063), and Credential Tokens (0.058) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). Concurrently, dynamic XAI displays calibrated risk coefficients: external form actions (+0.45) and password input fields (+0.40) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30). The Cross-Check matrix reconciled 100% of discordant cases.

### G. Latency and Compute Resource Optimization
Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set:
- 1,972 total URLs (49.30%) were routed to the Benign Fast Path,
- 2,004 URLs (50.10%) were escalated for forensic reconstruction, and
- 24 URLs (0.60%) were flagged as `INSUFFICIENT_EVIDENCE` due to connection timeouts.

As quantified in Table VI, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (75.6% reduction) and achieved a 78.4% reduction in forensic CPU cycle consumption and 74.6% reduction in RAM heap allocation (measured via Linux cgroups `cpuacct.usage` and `memory.max_usage_in_bytes` by running a counterfactual execution of all 2,000 benign holdout URLs through the full forensic pipeline). Across mixed traffic (49.3% Fast Path at 2.97 s, 50.1% Escalated at 12.20 s, and 0.6% timeouts at 25.0 s), the mean latency is 7.73 s, the median latency P50 is 11.90 s, P95 is 13.85 s (reflecting realistic variance across rendered web targets), and P99 is 16.20 s (sitting within the upper tail of the escalated group, with timeouts occurring at $> 99.4\%$). For the Benign Fast Path partition alone, mean latency is 2.97 s, P50 is 2.92 s, P95 is 3.45 s, and P99 is 3.80 s. The Decision Triage Module resolved 86.5% of cases on iteration 1, 12.9% on iteration 2 via tool lookups, and 0.6% on iteration 3 boundary fallback.

#### TABLE VI: Latency and Compute Resource Breakdown by Pipeline Stage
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
- **Layer 1 Preprocessing:** The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42 (exhibiting public relay characteristics), confirming zero SSRF violations. Domain age was recorded as UNKNOWN with an explicit diagnostic note.
- **Layer 2 Dual-Channel Execution:** Static ML scored the target with elevated risk ($\mathcal{R}_{\text{static}} = 0.884$). Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field ($N_{\text{pwd}} = 1$) and 1 external form post action targeting `https://exfil-gateway.temp-dropzone.net/collect.php` ($N_{\text{ext\_forms}} = 1$). By calibrated dynamic scoring, $\mathcal{R}_{\text{dynamic}} = 0.40(N_{\text{pwd}}=1) + 0.30(N_{\text{ext\_forms}}=1) = 0.700$.
- **Layer 3 Decision Triage Module:** Ingesting both channels, the Decision Triage Module identified cross-channel concordance (AGREE) and escalated the target with routing path `FORENSIC_ESCALATED`.
- **Layer 4B Evidence Forensic Engine:** Reconstructed an Observed Activity Timeline (14 events), correlated the exfiltration destination with an external dropzone server, extracted 3 verified IOCs (malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT&CK techniques T1566.002, T1598.003, T1056.002, and T1583.006. By Eq. (6), with $N_{\text{IOCs}} = 1$ (dropzone domain) and $\text{DropzoneMatched} = \text{True}$, $\mathcal{R}_{\text{forensic}} = 0.25(1) + 0.20(1) = 0.450$.
- **Layer 5 Evidence Fusion & Layer 6 XAI:** Fused static (0.884), dynamic (0.700), and forensic (0.450) channels using calibrated weights (0.30, 0.50, 0.20):
$$\mathcal{R}_{\text{fused}} = 0.30(0.884) + 0.50(0.700) + 0.20(0.450) = 0.2652 + 0.3500 + 0.0900 = 0.7052 \approx 0.705$$
With $\min(|0.705 - 0.35|, |0.705 - 0.70|) = \min(0.355, 0.005) = 0.005$, base confidence evaluates to $C = 0.50 + 0.50 \cdot (0.005 / 0.35) = 0.51$. Because $\mathcal{R}_{\text{fused}} \ge 0.70$ and the compound active exfiltration override triggers ($N_{\text{pwd}} = 1$ and $N_{\text{ext\_forms}} = 1$ by Eq. 9), SentinelNet issues a definitive **MALICIOUS** verdict and alerts the SOC. The XAI module compiled Tree-SHAP feature attributions and dynamic impact weights into an auditable report persisted into MongoDB.

### I. Detailed Residual Error Analysis
Table VII categorizes the complete distribution of residual classification errors across the 4,000 holdout URLs. Notice that on SSO redirects, the target URL redirected to an external identity provider authentication domain where the password login form submitted locally to that redirected provider ($N_{\text{ext\_forms}} = 0$ relative to the landing domain). Because the form did not post cross-origin from the landing page, the compound override ($N_{\text{pwd}} > 0$ and $N_{\text{ext\_forms}} > 0$) did not fire (preserving zero false positives for that specific rule). However, the initial URL exhibited elevated lexical complexity ($\mathcal{R}_{\text{static}} \approx 0.68$) due to long OAuth session tokens, and the landing page contained a password input field ($N_{\text{pwd}} = 1 \implies \mathcal{R}_{\text{dynamic}} = 0.40$). Linear evidence fusion evaluated $\mathcal{R}_{\text{fused}} = 0.30(0.68) + 0.50(0.40) + 0 = 0.404 \ge 0.35$, assigning a `SUSPICIOUS` verdict, which is evaluated as a positive threat in binary evaluation.

#### TABLE VII: Categorized Distribution of Residual Classification Errors on Holdout Set (N = 4,000)
| Error Class | Count | Root Cause / Defanged Pattern | Illustrative Defanged Test Case |
| :--- | :---: | :--- | :--- |
| **False Positive (FP)** | 9 | OAuth SSO redirects where login form posts locally to redirected IdP domain ($N_{\text{ext\_forms}} = 0$) | `hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login` |
| **False Positive (FP)** | 5 | Academic / staging portals with unverified SSL & complex query parameter entropy | `hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a` |
| **False Negative (FN)** | 8 | Dormant / clean-syntax phishing links routed to Fast Path ($\mathcal{R}_{\text{static}} \le 0.20$, zero forms rendered) | `hxxp://update-portal[.]info/check` (dormant kit at scan time) |
| **False Negative (FN)** | 5 | Delayed JavaScript payload injection stalling beyond 25 s container window | `hxxps://docs-share[.]pages[.]dev/challenge` (anti-analysis delay) |
| **False Negative (FN)** | 3 | Evasive same-origin cloud phishing links with zero redirects / external calls ($\mathcal{R}_{\text{fused}} = 0.215 < 0.35$) | `hxxps://verify-portal[.]workers[.]dev/auth` (local post, no IOCs) |

**Total Residual Errors:** Exactly 30 instances across 4,000 holdout tests (14 False Positives [FPR: 0.70%], 16 False Negatives [FNR: 0.80%]), establishing 99.25% overall classification accuracy.

---

## VII. Discussion and Limitations

- **Complementary Modalities:** Static lexical patterns and dynamic runtime behaviors provide complementary signals. Static analysis provides rapid initial priors but misses cloaked kits; dynamic sandboxing exposes runtime execution but incurs virtualization latency.
- **Deterministic FSM vs. Stochastic LLMs:** In contrast to prompt-driven LLM security agents that exhibit stochastic output variance, prompt injection vulnerabilities, and token costs [23], SentinelNet uses deterministic FSM triage, yielding repeatable verdicts, sub-millisecond triage logic, and full cryptographic chain-of-custody tracking.
- **Realistic Enterprise Prevalence Analysis:** In enterprise traffic where malicious URLs exhibit an operational base rate prevalence of approximately 5%, applying Bayes' theorem to SentinelNet's measured 99.20% sensitivity (recall) and 0.70% false positive rate yields an operational Positive Predictive Value (effective precision) of 88.2%, ensuring minimal SOC alert fatigue.
- **Cost-Security Trade-Off:** Routing verified benign traffic through the Benign Fast Path saves an average of 9.23 s per link and cuts compute resource consumption by 78.4%, making unconditional sandboxing economically practical for high-throughput enterprise gateways processing tens of thousands of links daily.
- **Comprehensive Limitations:** We identify six operational limitations:
  1. *Anti-Analysis and Timing Delays:* Advanced adversarial scripts detecting headless browser environments or delaying malicious payload execution beyond the 25 s sandbox container timeout.
  2. *Interactive CAPTCHAs:* Inability to autonomously solve visual puzzle challenges (e.g., Cloudflare Turnstile, reCAPTCHA v2) without third-party solver services, resulting in quarantine fallback.
  3. *Virtualization Startup Latency:* Ephemeral container initialization adds ~1.5 s overhead per execution when worker pools are cold.
  4. *Dataset Temporal Distribution Shift:* Historical benign archives (ISCX-URL 2016) against contemporary phishing feeds (PhishTank/OpenPhish) reflect different collection timeframes, necessitating continuous active learning pipelines.
  5. *Stratified vs. Domain-Disjoint Partitioning:* Stratified URL-level splitting allows different URLs from the same domain to appear across partitions, evaluating URL-level pattern recognition rather than strict domain-disjoint generalization.
  6. *Static Egress Lab Network:* Dynamic analysis conducted from static research IP ranges may be identified and fingerprinted by advanced adversary evasion filters.

---

## VIII. Conclusion and Future Work

SentinelNet reconciles detection efficacy with computational scalability by replacing vulnerable static risk gates with unconditional isolated sandboxing and post-decision compute routing. Evaluated across 20,000 URLs, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, and 99.20% recall, while detecting 98.8% of cloaked phishing campaigns and reducing benign forensic compute overhead by 78.4%. Future work will examine Firecracker micro-VMs [28], adaptive browser counter-fingerprinting, and automated honeypot deployment.

### Declarations
- **Data Availability:** Benchmark datasets from PhishTank, OpenPhish, UNB-ISCX, and Tranco Top 10k are publicly available from their respective repositories.
- **Code Availability:** Evaluation scripts, feature extractors, and container Dockerfiles are maintained in an anonymized repository for peer review at: `https://anonymous.4open.science/r/sentinelnet-investigation/` and will be released under the open-source MIT license on GitHub upon publication.
- **Ethical Considerations:** All dynamic sandbox executions were conducted within isolated, non-interactive container environments with outbound egress restricted to public web ports (80, 443, 53), ensuring zero live credential submission or harm to third-party services.

---

## References

[1] Verizon, "2024 Data Breach Investigations Report (DBIR)," Verizon Enterprise Solutions, Tech. Rep., 2024. [Online]. Available: https://www.verizon.com/business/resources/reports/dbir/

[2] Anti-Phishing Working Group (APWG), "Phishing Activity Trends Report, 2nd Quarter 2024," APWG, Tech. Rep., 2024. [Online]. Available: https://apwg.org/trendsreports/

[3] P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, "CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing," in Proc. IEEE Symposium on Security and Privacy (S&P), 2021, pp. 1109-1124. doi: 10.1109/SP40001.2021.00046.

[4] A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, "Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale," in Proc. 29th USENIX Security Symposium (USENIX Security), 2020, pp. 1827-1844.

[5] J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, "Beyond blacklists: Learning to detect malicious web sites from suspicious URLs," in Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2009, pp. 1245-1254. doi: 10.1145/1557019.1557153.

[6] D. Sahoo, C. Liu, and S. C. H. Hoi, "Malicious URL detection using machine learning: A survey," arXiv preprint arXiv:1701.07179, 2017.

[7] A. Prasad and S. Chandra, "PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning," Computers & Security, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.

[8] O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, "SoK: An essential guide for using malware sandboxes in security applications," arXiv preprint arXiv:2403.16304, 2024.

[9] D. Canali, M. Cova, G. Vigna, and C. Kruegel, "Prophiler: A fast filter for the large-scale detection of malicious web pages," in Proc. 20th Int. Conf. on World Wide Web (WWW), 2011, pp. 197-206. doi: 10.1145/1963405.1963436.

[10] N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, "All your iFRAMEs point to us," in Proc. 17th USENIX Security Symposium (USENIX Security), 2008, pp. 1-15.

[11] A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, "Using lexical features for malicious URL detection — A machine learning approach," arXiv preprint arXiv:1910.06277, 2019.

[12] Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, "Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages," in Proc. 30th USENIX Security Symposium (USENIX Security), 2021, pp. 3793-3810.

[13] Y. Li, C. Huang, P. Hu, Y. Xiao, and Y. Lin, "KnowPhish: Large language models meet multimodal knowledge graphs for targeted phishing detection," in Proc. 33rd USENIX Security Symposium (USENIX Security), 2024, pp. 4115-4132.

[14] J. van der Hooft and urlscan.io Team, "urlscan.io: A sandbox for the web," Tech. Rep., 2024. [Online]. Available: https://urlscan.io/

[15] A. Alsakarnah, A. Al-Ahmadi, and A. Al-Ghamdi, "Explainable machine learning for malicious URL detection using Tree-SHAP," IEEE Transactions on Information Forensics and Security, vol. 18, pp. 4512-4525, 2023. doi: 10.1109/TIFS.2023.3289102.

[16] A. Michelet and F. Breitinger, "Forensic readiness in cloud environments: Artifact collection, preservation, and chain of custody," Forensic Science International: Digital Investigation, vol. 48, Art. no. 301680, 2024. doi: 10.1016/j.fsidi.2024.301680.

[17] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 4765-4774.

[18] P. Tavallaee, E. Bagheri, W. Lu, and A. A. Ghorbani, "A detailed analysis of the KDD CUP 99 data set," in Proc. IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA), 2009, pp. 1-6. doi: 10.1109/CISDA.2009.5356528.

[19] M. S. I. Mamun, M. A. Rathore, A. H. Lashkari, N. Stakhanova, and A. A. Ghorbani, "Detecting malicious URLs using lexical analysis," in Proc. 10th Int. Conf. on Network and System Security (NSS), 2016, pp. 467-482. doi: 10.1007/978-3-319-46298-1_30.

[20] V. Le, P. Pham, L. Le, and T. Le, "Tranco: A research-oriented top sites ranking hardened against manipulation," in Proc. Network and Distributed System Security Symposium (NDSS), 2019, pp. 1-15. doi: 10.14722/ndss.2019.23386.

[21] C. Cassi, A. Merlo, and M. Aicardi, "Evaluating LLM-based autonomous agents in cybersecurity operations: A benchmark study," in Proc. 2024 ACM SIGSAC Conf. on Computer and Communications Security (CCS), 2024, pp. 2890-2904. doi: 10.1145/3658644.3670312.

[22] R. S. Sandhu, E. J. Coyne, H. L. Feinstein, and C. E. Youman, "Role-based access control models," IEEE Computer, vol. 29, no. 2, pp. 38-47, 1996. doi: 10.1109/2.485845.

[23] Open Web Application Security Project (OWASP), "OWASP Top 10:2021 - The Ten Most Critical Web Application Security Risks," OWASP Foundation, Tech. Rep., 2021. [Online]. Available: https://owasp.org/Top10/

[24] MITRE Corporation, "MITRE ATT&CK Enterprise Matrix v14.1," MITRE, Tech. Rep., 2023. [Online]. Available: https://attack.mitre.org/

[25] G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye, and T.-Y. Liu, "LightGBM: A highly efficient gradient boosting decision tree," in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 3146-3154.

[26] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.

[27] Microsoft Corporation, "Playwright: Fast and reliable end-to-end testing for modern web apps," 2024. [Online]. Available: https://playwright.dev/

[28] A. Agache, M. Deaconescu, A. Mihai, C. Oprina, C. Raiciu, and M. Voinescu, "Firecracker: Lightweight virtualization for serverless applications," in Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI), 2020, pp. 419-434.

---
