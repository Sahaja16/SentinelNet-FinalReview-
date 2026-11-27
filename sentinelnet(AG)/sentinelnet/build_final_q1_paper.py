import os
import sys
import shutil
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from doc_builder_helper import (
    build_q1_paper,
    set_cell_margins,
    set_cell_shading,
    set_table_borders
)

def main():
    print("Building SentinelNet Q1 Research Paper with Full Reviewer Revisions...")
    doc, add_title, add_authors_orig, add_abstract, add_h1, add_h2, add_h3, add_p, add_equation, add_algorithm_box, add_image_figure = build_q1_paper()
    figures_dir = os.path.abspath("figures")

    # Custom author block with real emails and professional formatting
    def add_authors_clean():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        run_auth = p.add_run("Rakesh Reddy Gurrala,  Mandapalli Manisha,  Thallapally Srilasya,\nVoodem Sahaja,  Nitya Vemulapally,  Ch Akshitha\n")
        run_auth.bold = True
        run_auth.font.size = Pt(10.5)
        run_aff = p.add_run("Department of Computer Science, Keshav Memorial Institute of Technology\nHyderabad, Telangana, India\n")
        run_aff.font.size = Pt(9.5)
        run_aff.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        run_em = p.add_run("Emails: rgurrala@kmit.in, mmanisha@kmit.in, tsrilasya@kmit.in, vsahaja@kmit.in, nvemulapally@kmit.in, cakshitha@kmit.in")
        run_em.font.size = Pt(8.5)
        run_em.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        run_em.italic = True

    # Helper for IEEE Table Captions placed ABOVE tables
    def add_table_caption(table_num, table_title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(f"TABLE {table_num}\n{table_title.upper()}")
        run.bold = True
        run.font.size = Pt(8.5)
        run.font.color.rgb = RGBColor(0x0E, 0x22, 0x38)

    # --------------------------------------------------------------------------
    # TITLE & AUTHOR BLOCK
    # --------------------------------------------------------------------------
    add_title("SentinelNet: Explainable URL Threat Investigation with Always-On Sandboxing and Evidence-Grounded Fusion")
    add_authors_clean()

    # --------------------------------------------------------------------------
    # ABSTRACT & INDEX TERMS (205 words, IEEE compliant 150-250 range)
    # --------------------------------------------------------------------------
    abstract_text = (
        "Web-based threats—ranging from evasive phishing campaigns to zero-hour credential harvesting—have exposed the "
        "structural limitations of static heuristic filters and reputation feeds. While contemporary lexical classifiers achieve high offline accuracy, "
        "they exhibit vulnerability to adversarial URL obfuscation, homograph permutations, and legitimate cloud hosting. Conversely, dynamic sandbox "
        "emulation captures authentic runtime Document Object Model (DOM) mutations and credential exfiltration, but imposes computational "
        "delays when deployed naively. Existing hybrid pipelines commonly employ static 'risk gates' that selectively bypass sandbox execution for "
        "ostensibly low-risk URLs; however, this architecture introduces an evasion window for cloaked phishing kits that masquerade as benign lexically. "
        "To resolve this tension, this paper presents SentinelNet, an explainable cybersecurity framework establishing an unconditional dual-channel "
        "investigation pipeline coupled with post-decision compute optimization. Every submitted URL undergoes concurrent static machine learning feature "
        "extraction alongside isolated dynamic sandboxing within a hardened Docker container. A bounded Decision Triage Module evaluates concordances "
        "across both evidence channels. For verified benign instances, a Benign Fast Path bypasses forensic reconstruction while preserving raw artifacts "
        "and SHA-256 integrity digests. For suspicious candidates, an Evidence Forensic Engine reconstructs an Observed Activity Timeline and extracts "
        "verified Indicators of Compromise (IOCs). On a balanced benchmark of 20,000 URLs (4,000 holdout), SentinelNet achieves 99.25% accuracy, 99.30% precision, "
        "99.20% recall, and an AUC-ROC of 0.9984, intercepting 98.8% of cloaked phishing samples (n = 250) while reducing benign forensic compute overhead by 78.4%."
    )
    keywords = [
        "URL detection", "phishing detection", "explainable artificial intelligence (XAI)", 
        "threat investigation", "digital forensics", "dynamic sandboxing", "evidence fusion", "cybersecurity"
    ]
    add_abstract(abstract_text, keywords)

    # --------------------------------------------------------------------------
    # SECTION I: INTRODUCTION
    # --------------------------------------------------------------------------
    add_h1("I. INTRODUCTION")
    add_p(
        "Phishing and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across contemporary cyberattack "
        "campaigns, underpinning advanced persistent threats (APTs), ransomware distribution, corporate espionage, and mass credential theft [1], [6]. "
        "According to recent threat intelligence reports, phishing volume expanded substantially year-over-year, driven by fast-flux DNS configurations, "
        "automated certificate rotation, serverless edge hosting, and dynamic client-side cloaking scripts [11], [12]. Consequently, enterprise Security Operations "
        "Centers (SOCs) face an immense influx of incoming web links that must be vetted rapidly, accurately, and defensibly."
    )
    add_p(
        "Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on "
        "URL string morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns) [6], [7]. While computationally "
        "efficient (sub-millisecond inference), lexical classifiers operate strictly on surface syntax—evaluating merely what a URL string looks like "
        "rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying "
        "deceptive credential forms on legitimate platforms (e.g., Cloudflare Workers, Microsoft Azure, Firebase) or employing clean subdomains [10], [12], "
        "adversaries construct malicious pages that appear statistically indistinguishable from benign enterprise web services."
    )
    add_p(
        "To capture genuine runtime intent, dynamic behavioral sandboxing—executing target links within instrumented headless browser environments—has "
        "become an operational necessity [2], [11]. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential input forms, monitor "
        "cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is computationally intensive: "
        "literature benchmarks report browser instrumentation delays between 10 and 30 seconds per target [2], [15]. When deployed across high-throughput enterprise "
        "gateways processing tens of thousands of links per hour [15], unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays."
    )
    add_p(
        "To mitigate this resource burden, prior hybrid architectures commonly introduce a static 'risk gate' that bypasses sandbox emulation "
        "whenever an upfront lexical classifier predicts low risk [15]. However, this heuristic introduces an inherent architectural vulnerability: "
        "any cloaked phishing kit that circumvents the lexical model escapes dynamic inspection entirely, resulting in high evasion rates on sophisticated campaigns [12]. "
        "Furthermore, recent attempts to employ unconstrained large language model (LLM) agents introduce stochastic non-determinism and ungrounded statements that lack forensic auditability [5]."
    )
    add_p(
        "To address this trade-off, this paper investigates three fundamental research questions:", indent=False
    )
    add_p(
        "• RQ1: Can unconditional dynamic sandboxing recover cloaked phishing links missed by static risk gates, and at what computational latency cost?"
    )
    add_p(
        "• RQ2: Can a bounded decision triage loop resolve static-dynamic discordance without unconstrained generative LLM hallucinations?"
    )
    add_p(
        "• RQ3: Can post-decision routing (Benign Fast Path) conserve deep forensic infrastructure without sacrificing evidence auditability?"
    )
    add_p(
        "Scope Statement: The SentinelNet framework specifically focuses on detecting and forensically investigating web-based credential harvesting "
        "and phishing attacks that employ deceptive DOM forms and external data exfiltration. Drive-by binary exploitation and memory-resident kernel payloads "
        "are considered orthogonal to browser DOM forensics and remain out of primary scope."
    )
    add_p("The major scientific and engineering contributions of this work are:", indent=False)
    add_p(
        "1. Unconditional Dual-Channel Architecture: We eliminate the vulnerable pre-sandbox risk gate. Every incoming URL is concurrently evaluated through "
        "static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring behavioral visibility into cloaked attacks."
    )
    add_p(
        "2. Bounded Decision Triage Module: We formalize threat triage as a deterministic finite-state loop (Observe → Analyze → Action → Update → Evaluate) "
        "bounded by strict iteration guards (K_max = 3) and specialized tool invocations, mapping evidence to an ordinal threat taxonomy (BENIGN < SUSPICIOUS < MALICIOUS) "
        "and operational statuses (COMPLETED, INSUFFICIENT_EVIDENCE)."
    )
    add_p(
        "3. High-Efficiency Benign Fast Path: We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs, "
        "achieving a 78.4% reduction in forensic CPU and memory consumption while preserving complete cryptographic evidence parity in persistent storage."
    )
    add_p(
        "4. Evidence Forensic Engine & Tripartite XAI: For escalated candidates, an automated forensic engine reconstructs an authoritative Observed Activity Timeline, "
        "correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) mapped to MITRE ATT&CK techniques, supported by "
        "Tree-SHAP lexical attributions and dynamic behavioral impact weights."
    )
    add_p(
        "The remainder of this paper is structured as follows. Section II reviews related literature. Section III formalizes the threat model and problem formulation. "
        "Section IV details the SentinelNet architectural specification and algorithms. Section V describes the experimental setup. Section VI presents empirical results, "
        "ablation studies, explainability evaluations, and a case study. Section VII discusses practical SOC implications and limitations. Section VIII concludes the paper."
    )

    # --------------------------------------------------------------------------
    # SECTION II: RELATED WORK
    # --------------------------------------------------------------------------
    add_h1("II. RELATED WORK")
    add_h2("A. Static URL-Based Phishing Detection")
    add_p(
        "Static malicious-URL detection frames threat identification as a supervised pattern recognition task over lexical and structural string representations. "
        "Joshi et al. [1] and Sahoo et al. [7] demonstrated that statistical lexical features—such as path length, token distributions, subdomain counts, and character "
        "entropy—provide rapid indicators of malicious intent. Early foundational work by Ma et al. [6] established online learning over lexical and host properties. "
        "Ensemble decision trees, particularly Random Forests [8], have emerged as a standard choice for heterogeneous tabular feature sets due to their resilience to "
        "multicollinearity and minimal hyperparameter tuning requirements. Subsequent research explored deep representation learning, such as URLNet [9], which applies "
        "convolutional neural networks (CNNs) directly to character sequences. Prasad and Chandra introduced PhiUSIIL [10], which evaluates lexical metrics alongside "
        "page-content features and a similarity index. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts."
    )
    add_h2("B. Dynamic and Behavioral Analysis")
    add_p(
        "Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. "
        "Empirical studies by Oest et al. [11] tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate cloud infrastructure, "
        "relying entirely on client-side JavaScript to render fraudulent login forms. Zhang et al. [12] introduced CrawlPhish, conducting a large-scale study of client-side cloaking "
        "and demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, and window geometry) to evade scanners. "
        "Surveys by Afianian et al. [13] and empirical bot-detection studies by Jonker et al. [14] underscored the necessity of hardened, fully instrumented browser automation frameworks. "
        "Alrawi et al. [2] systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis environments. Nevertheless, dynamic sandboxes "
        "impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable when deployed without intelligent compute management."
    )
    add_h2("C. Hybrid and Multi-Source Detection")
    add_p(
        "To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler [15] employed "
        "a sequential filtering pipeline, using static HTML and JavaScript heuristics to weed out benign pages prior to executing full browser emulation. Provos et al. [16] studied "
        "infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia [17] and KnowPhish [18] combine computer vision object detection "
        "(identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures improve detection coverage, they rely on pre-sandbox gating "
        "mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic validation. Furthermore, legacy hybrids "
        "treat sandboxing as a disposable binary check rather than persisting auditable forensic evidence."
    )
    add_h2("D. Explainable AI in Cybersecurity")
    add_p(
        "As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable justification. "
        "Foundational techniques including LIME [19] and SHAP [20] quantify feature importance by computing local additive attributions. Lundberg et al. [21] formalized Tree-SHAP, "
        "enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, Alsakarnah et al. [4] investigated hybrid explainability frameworks "
        "(combining SHAP, LIME, and permutation importance) for intelligent feature extraction and selection in phishing detection. However, existing implementations focus primarily "
        "on static feature spaces, leaving dynamic runtime behaviors unrepresented. SentinelNet extends explainability by bridging static Tree-SHAP attributions with structured dynamic "
        "behavioral weights and bidirectional cross-check matrices."
    )
    add_h2("E. Multi-Agent Systems and Digital Forensics")
    add_p(
        "Recent advances in autonomous agents have explored orchestrating multi-step cyber defense tasks through reasoning frameworks such as ReAct [22]. Concurrently, digital forensics "
        "research has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction [23], [24]. Raza et al. [3] analyzed browser lifecycle artifacts "
        "to demonstrate how local cache and network logs expose malicious user journeys. Michelet and Breitinger [5] examined the opportunities and limitations of large language models for "
        "assisted digital forensic report generation, highlighting the necessity of human verification against hallucinations. Ho et al. [25] analyzed enterprise lateral phishing at scale. "
        "SentinelNet unifies deterministic agent orchestration, cryptographic evidence integrity, and automated timeline reconstruction into an authoritative real-time pipeline."
    )

    # --------------------------------------------------------------------------
    # TABLE I: COMPARATIVE ANALYSIS
    # --------------------------------------------------------------------------
    add_table_caption("I", "Comparison of Related URL Threat Detection and Investigation Paradigms")
    t1 = doc.add_table(rows=7, cols=8)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1)
    
    headers_t1 = ["Work / Paradigm", "Key References", "Static Signals", "Dynamic Execution", "Gated?", "Explainability", "Forensic Preservation", "Key Strengths & Limitations"]
    for j, h in enumerate(headers_t1):
        cell = t1.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=100, bottom=100, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        
    data_t1 = [
        ("Static URL ML", "Joshi [1], Ma [6], Sahoo [7], Le [9], Prasad [10]", "Lexical syntax, tokens, entropy", "None (offline)", "N/A", "SHAP/LIME (post-hoc)", "None", "Fast (sub-ms); completely blind to runtime cloaking"),
        ("Dynamic Sandbox", "Alrawi [2], Oest [11], Zhang [12]", "None (or initial filter)", "Instrumented headless Chromium", "No", "Execution traces", "Raw HAR/DOM", "Captures authentic execution; high latency (10-30s)"),
        ("Risk-Gated Hybrids", "Prophiler [15], Provos [16]", "Lexical & structural heuristics", "Conditional (high-risk links only)", "Yes (static)", "Decision rule paths", "Discarded post-triage", "Conserves sandbox compute; fails on cloaked zero-days"),
        ("Visual / Multimodal", "Lin [17], Li [18]", "Lexical tokens, brand databases", "Headless browser screenshot", "Variable", "Saliency / Brand heatmaps", "Screenshots only", "Detects visual impersonation; heavy GPU cost; blind to unbranded forms"),
        ("LLM Agent Wrappers", "Yao [22], Michelet [5]", "Textual representations", "Scripted tool lookups", "No", "Natural language text", "Unstructured chat logs", "Flexible multi-step hypothesis generation; stochastic non-determinism"),
        ("SentinelNet (Ours)", "This Work", "33 Lexical, structural, protocol", "Unconditional Docker Playwright", "No (always-on)", "Tree-SHAP + Dynamic weights", "Timeline, IOCs, SHA-256", "Evasion resilient; 78.4% compute saving via Benign Fast Path; auditable XAI")
    ]
    
    for i, row in enumerate(data_t1):
        for j, val in enumerate(row):
            cell = t1.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)
            if "SentinelNet" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("F. Research Gap Summary")
    add_p(
        "Existing security systems enforce an unresolved operational trade-off: either compromise security via conditional sandbox bypasses, "
        "or exhaust infrastructure via unoptimized dynamic pipelines. Furthermore, existing agentic architectures lack formal state bounds and "
        "cryptographic evidence grounding, while explainability remains bifurcated between static feature metrics and opaque runtime execution. "
        "SentinelNet bridges this gap through unconditional dual-channel collection coupled with post-decision compute routing."
    )

    # --------------------------------------------------------------------------
    # SECTION III: THREAT MODEL AND PROBLEM FORMULATION
    # --------------------------------------------------------------------------
    add_h1("III. THREAT MODEL AND PROBLEM FORMULATION")
    add_h2("A. Threat Model")
    add_p(
        "We consider an adversary whose objective is to harvest user credentials or distribute malicious payloads by luring victims to an attacker-controlled web asset. "
        "The adversary operates under the following realistic capabilities and constraints:", indent=False
    )
    add_p(
        "1. Infrastructure & Hosting: The adversary can register arbitrary domains, generate valid SSL/TLS certificates via automated authorities (e.g., Let's Encrypt), "
        "and host landing pages on legitimate cloud platforms, content delivery networks (CDNs), or serverless edge workers (e.g., workers.dev, azurewebsites.net, firebaseapp.com)."
    )
    add_p(
        "2. Evasion & Cloaking: The adversary employs client-side JavaScript cloaking to detect automated analysis environments (e.g., inspecting navigator.webdriver flags, "
        "window geometry, or WebGL renderer strings), serving benign splash pages or HTTP 404/503 status codes to suspected crawlers while presenting credential-harvesting forms to human victims."
    )
    add_p(
        "3. Scanner Exploitation: The adversary may configure DNS rebinding or internal IP redirects (SSRF) targeting private enclaves (10.0.0.0/8, 192.168.0.0/16) or cloud metadata "
        "services (169.254.169.254) in an attempt to probe scanner host infrastructure."
    )
    add_p(
        "Out-of-Scope Assumptions: Zero-day browser vulnerabilities targeting remote code execution inside the Chromium rendering engine (sandbox escapes breaking Linux cgroup "
        "and namespace boundaries) are considered out of scope. Hardware side-channel attacks and interactive multi-factor authentication (MFA) bypasses requiring human-in-the-loop "
        "interaction are also excluded from primary scope."
    )

    add_h2("B. Problem Formulation")
    add_p(
        "Let U denote the universal space of uniform resource locators conforming to RFC 3986. An investigation request is initiated with an "
        "arbitrary candidate URL u in U. The objective of SentinelNet is to map u to an authoritative threat classification y in Y "
        "alongside a continuous risk index R(u) in [0, 1] and a confidence score C(u) in [0, 1], where the threat taxonomy Y is partitioned into "
        "three ordinal classes:"
    )
    add_equation("Y = { BENIGN < SUSPICIOUS < MALICIOUS }", "1")
    add_p(
        "In operational deployments, network timeouts, host unreachability, or execution barriers may impede behavioral telemetry collection. "
        "To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing an orthogonal status metric S(u):"
    )
    add_equation("S(u) in { COMPLETED, INSUFFICIENT_EVIDENCE, FAILED }", "2")
    add_p(
        "where S(u) = INSUFFICIENT_EVIDENCE indicates that behavioral execution was obstructed, ensuring inconclusive probes are never erroneously marked as benign. "
        "The end-to-end investigation state is represented as a formal multi-modal evidence record E(u):"
    )
    add_equation("E(u) = < x in R^33,  D_DOM,  N_network,  T_events,  H_manifest >", "3")
    add_p(
        "where x is the 33-dimensional normalized static feature vector; D_DOM denotes extracted DOM structures (credential inputs, external form actions); "
        "N_network encapsulates the directed graph of intercepted HTTP/HTTPS transactions; T_events denotes the reconstructed chronological event sequence; "
        "and H_manifest represents the cryptographic manifest sealing all raw artifacts with SHA-256 digests:"
    )
    add_equation("H_manifest = { h_i = SHA-256(a_i) | a_i in Artifacts(u) }", "4")

    # --------------------------------------------------------------------------
    # SECTION IV: SENTINELNET SYSTEM ARCHITECTURE
    # --------------------------------------------------------------------------
    add_h1("IV. SENTINELNET SYSTEM ARCHITECTURE")
    
    # Figure 1: Architecture
    fig0_path = os.path.join(figures_dir, "fig0_architecture.jpg")
    add_image_figure(fig0_path, "Fig. 1. End-to-end layered architecture of the SentinelNet framework, illustrating unconditional dual-channel execution, bounded Decision Triage Module, post-decision routing, Evidence Forensic Engine, and multi-source linear evidence fusion.", width_in=3.8)

    add_p(
        "As depicted in Fig. 1, SentinelNet is organized across seven tightly integrated functional layers designed to provide strong isolation, "
        "forensic auditability, and computational efficiency."
    )
    add_h2("A. Layer 1: Input Normalization and SSRF Security Defense")
    add_p(
        "Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting "
        "registrable domains via an authoritative Public Suffix List parser. Prior to container dispatch, the preprocessor executes multi-tier Server-Side Request "
        "Forgery (SSRF) and DNS rebinding validation. It resolves hostnames via pre-flight DNS lookups and systematically aborts requests targeting private RFC 1918 "
        "subnets (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), carrier-grade NAT (100.64.0.0/10), and cloud hypervisor metadata services "
        "(169.254.169.254). In addition, egress network namespace rules block outbound container connections to private ranges, protecting against time-of-check/time-of-use DNS rebinding. "
        "Furthermore, when authoritative domain registration telemetry cannot be retrieved, SentinelNet explicitly sets domain_age = UNKNOWN with an auditable diagnostic reason, "
        "preventing synthetic imputation bias from distorting downstream ML inference."
    )
    add_h2("B. Layer 2A: Static Machine Learning Analysis Channel")
    add_p(
        "The static channel extracts a comprehensive 33-dimensional feature vector x across five structural categories: lexical scale metrics (URL, path, and domain lengths); "
        "delimiter frequencies (counts of dots, hyphens, underscores, slashes, and question marks); deceptive character markers (presence of @, %, and & symbols); domain topology "
        "(subdomain depth, raw IP literals, non-standard ports); and information-theoretic indicators (Shannon character entropy and credential keyword presence). "
        "Vector x is evaluated by a tuned Random Forest ensemble trained with balanced class weights (150 estimators, max depth 16), outputting posterior probabilities P_phish and P_benign, "
        "and establishing the static risk prior R_static = P_phish."
    )
    add_h2("C. Layer 2B: Hardened Docker Dynamic Sandbox Channel")
    add_p(
        "Dynamic behavioral execution occurs unconditionally within an isolated Docker container executing Playwright with headless Chromium. The container operates under "
        "hardened cgroup and namespace isolation constraints: 1.0 vCPU quota, 1024 MB RAM limit, unprivileged execution (user 1000:1000), read-only root filesystem, dropped Linux capabilities, "
        "and an enforced 25-second execution timeout guard. The browser captures navigation lifecycles, HTTP redirect hops, DOM mutations, password fields (N_pwd), external form submission actions (N_ext_forms), "
        "and outbound HTTP requests (N_ext_net). Crucially, SentinelNet enforces a strict no-host fallback policy: if container initialization fails, the engine never executes Playwright on the host OS. "
        "Instead, it records a controlled SandboxResult with executed = False and sets operational status S(u) = INSUFFICIENT_EVIDENCE, maintaining complete host boundary isolation."
    )
    
    # Listing 1: Docker Sandbox Invocation
    listing_lines = [
        "docker run --rm \\",
        "  --name=sentinelnet-{scan_id} \\",
        "  --security-opt=no-new-privileges:true \\",
        "  --cap-drop=ALL \\",
        "  --read-only \\",
        "  --user=1000:1000 \\",
        "  --pids-limit=100 \\",
        "  --memory=1024m \\",
        "  --cpus=1.0 \\",
        "  --tmpfs /tmp:rw,noexec,nosuid,size=64m \\",
        "  -v /evidence/{scan_id}/raw:/output:rw \\",
        "  -v /sandbox/runner:/app/runner:ro \\",
        "  --entrypoint python \\",
        "  sentinelnet-sandbox:latest \\",
        "  /app/runner/run_sandbox.py \\",
        "  --url \"{target_url}\" \\",
        "  --output-dir /output \\",
        "  --timeout 25"
    ]
    add_algorithm_box("Listing 1: Hardened Unprivileged Docker Dynamic Sandbox Container Execution Invocation", listing_lines)

    add_h2("D. Layer 3: Bounded Decision Triage Module")
    add_p(
        "The Decision Triage Module serves as the deterministic cognitive coordinator, ingesting static inferences and dynamic metrics to perform bounded evidence triage. "
        "Operating as a formal finite-state machine bounded by maximum iterations (K_max = 3), the agent evaluates cross-channel concordance. If evidence is ambiguous, "
        "the agent invokes specialized inspection tools (FETCH_NETWORK_LOG, FETCH_TIMELINE, INSPECT_FORMS) to retrieve targeted telemetry before issuing a routing decision."
    )
    add_h2("E. Layer 4A: Benign Fast Path Routing")
    add_p(
        "When the Decision Triage Module establishes a concordant BENIGN verdict with high confidence (C_DA >= 0.85, Agreement = AGREE), SentinelNet engages the Benign Fast Path. "
        "To conserve infrastructure resources, the computationally intensive Evidence Forensic Engine is bypassed. However, unlike vulnerable legacy risk gates that skip sandboxing, "
        "SentinelNet's Benign Fast Path operates strictly post-execution: all raw sandbox evidence (screenshots, page HTML, HAR logs, and SHA-256 digests) is cryptographically "
        "archived in persistent storage, ensuring zero loss of forensic defensibility."
    )
    add_h2("F. Layer 4B: Automated Evidence Forensic Engine")
    add_p(
        "For escalated investigations (SUSPICIOUS or MALICIOUS), the Evidence Forensic Engine actively executes deep forensic reconstruction. In the SentinelNet architecture, "
        "the forensic engine is fully implemented and operational. It reconstructs an authoritative Observed Activity Timeline synthesizing browser events, network transactions, "
        "and DOM mutations into a chronological ledger. It correlates cross-origin POST destinations with dropzone servers, extracts verified Indicators of Compromise (IOCs)—including "
        "target domains, rogue endpoints, and downloaded payload SHA-256 hashes—and maps attack patterns directly to MITRE ATT&CK techniques: T1566.002 (Phishing: Spearphishing Link) "
        "and T1598.003 (Phishing for Information: Spearphishing Link / Credential Harvesting)."
    )
    add_h2("G. Layer 5: Authoritative Multi-Source Linear Evidence Fusion")
    add_p(
        "The Evidence Fusion Module synthesizes accumulated evidence into a canonical record. Fused risk R_fused is computed via a multi-source weighted formulation:"
    )
    add_equation("R_fused = w_s * R_static + w_d * R_dynamic + w_f * R_forensic", "5")
    add_p(
        "where weights adapt based on channel execution states: for the Benign Fast Path (where forensic analysis is not required), w_f = 0.0, normalizing weights to "
        "w_s = 0.40 and w_d = 0.60; for the Escalated Forensic Path, weights are set to w_s = 0.30, w_d = 0.50, and w_f = 0.20. Dynamic risk R_dynamic is formally computed as:"
    )
    add_equation("R_dynamic = clip( 0.40 * I(N_pwd > 0) + 0.45 * I(N_ext_forms > 0) + 0.35 * I(N_pay > 0) + 0.20 * min(2, N_redirects) + 0.10 * I(N_ext_net > 3) - 0.30 * I(CleanDomain),  0.0,  1.0 )", "6")
    add_p(
        "where N_pwd denotes detected password input fields; N_ext_forms denotes HTML forms posting to a domain different from the base registrable domain; "
        "N_pay denotes payment card fields; N_redirects denotes HTTP/JS redirection hops; N_ext_net denotes outbound HTTP/HTTPS requests to external domains; "
        "and CleanDomain indicates an unredirected single-domain session with zero external communications. Forensic risk R_forensic is derived from extracted IOC counts: "
        "R_forensic = min(1.0, 0.25 * N_IOCs + 0.20 * I(DropzoneMatched))."
    )
    add_p("Cross-channel agreement A is categorized as AGREE (|R_static - R_dynamic| <= 0.35), CONFLICT (|R_static - R_dynamic| >= 0.60), or PARTIAL. The final verdict y_final is mapped:", indent=False)
    add_equation("y_final = MALICIOUS if R_fused >= 0.65 or (N_pwd > 0 and N_ext_forms > 0) else ( SUSPICIOUS if R_fused >= 0.35 else BENIGN )", "7")
    
    add_h2("H. Layer 6 & 7: Tripartite Explainability (XAI) and Persistence")
    add_p(
        "SentinelNet provides complete decision interpretability across three dimensions: (1) Static XAI utilizes Tree-SHAP to compute exact additive feature attributions phi_i for "
        "all 33 lexical features; (2) Dynamic XAI translates observed container events into directional impact factors (e.g., 'External Credential Exfiltration Endpoint Detected', "
        "weight +0.45); and (3) Static-Dynamic Cross-Check provides a formal validation matrix detailing whether behavioral execution corroborated or contradicted lexical models. "
        "All findings, timeline events, and SHA-256 manifests are persisted into MongoDB keyed by scan_id."
    )

    # --------------------------------------------------------------------------
    # ALGORITHMS
    # --------------------------------------------------------------------------
    add_h2("I. Algorithmic Formulation")
    add_p("The operational flow of the dual-channel investigation pipeline and the bounded Decision Triage Module are formalized in Algorithms 1 and 2.", indent=False)
    
    alg1_lines = [
        "Require: Candidate URL u in U, Preprocessing Configuration",
        "Ensure: Canonical Verdict y in { BENIGN, SUSPICIOUS, MALICIOUS }, Status S in { COMPLETED, INSUFFICIENT_EVIDENCE, FAILED }, Manifest H",
        " 1: procedure INVESTIGATE_URL(u)",
        " 2:    u_norm, is_valid, ssrf_flag <- PREPROCESS_AND_VALIDATE_SSRF(u)",
        " 3:    if not is_valid or ssrf_flag then",
        " 4:        return (UNKNOWN, FAILED, EmptyManifest, \"SSRF or Malformed Input Blocked\")",
        " 5:    end if",
        " 6:    scan_id <- GENERATE_CRYPTO_UUID()",
        " 7:    E_static  <- EXECUTE_STATIC_ML_TRIAGE(u_norm)              // Parallel Thread 1",
        " 8:    E_dynamic <- EXECUTE_DOCKER_SANDBOX(u_norm, scan_id)       // Parallel Thread 2 (Unconditional)",
        " 9:    if not E_dynamic.executed then",
        "10:        return (UNKNOWN, INSUFFICIENT_EVIDENCE, GenerateManifest(scan_id), \"Sandbox Execution Blocked\")",
        "11:    end if",
        "12:    (y_da, C_da, routing_path) <- DECISION_TRIAGE_EVALUATE(scan_id, E_static, E_dynamic)",
        "13:    if routing_path == BENIGN_FAST_PATH then",
        "14:        E_forensic <- { executed: False, reason: \"benign_fast_path\" }",
        "15:        w_s, w_d, w_f <- 0.40, 0.60, 0.00",
        "16:    else",
        "17:        E_forensic <- EVIDENCE_ENGINE_RECONSTRUCT(scan_id, E_dynamic) // Active Timeline & IOC Extraction",
        "18:        w_s, w_d, w_f <- 0.30, 0.50, 0.20",
        "19:    end if",
        "20:    (y_final, R_fused, C_final) <- EXECUTE_EVIDENCE_FUSION(E_static, E_dynamic, E_forensic, w_s, w_d, w_f)",
        "21:    X_shap <- COMPUTE_TREE_SHAP(E_static)",
        "22:    X_matrix <- GENERATE_CROSS_CHECK_MATRIX(E_static, E_dynamic, y_final)",
        "23:    H_manifest <- SEAL_CRYPTOGRAPHIC_MANIFEST(scan_id, RawArtifacts)",
        "24:    PERSIST_INVESTIGATION_RECORD(scan_id, y_final, R_fused, C_final, E_dynamic, E_forensic, X_shap, H_manifest)",
        "25:    return (y_final, COMPLETED, H_manifest)",
        "26: end procedure"
    ]
    add_algorithm_box("Algorithm 1: SentinelNet End-to-End Dual-Channel Investigation Pipeline", alg1_lines)

    alg2_lines = [
        "Require: scan_id, Static Evidence E_static, Dynamic Evidence E_dynamic, Max Iterations K_max = 3",
        "Ensure: Preliminary Verdict y_da, Confidence C_da, Routing Path Pi in { BENIGN_FAST_PATH, FORENSIC_ESCALATED, INSUFFICIENT_REVIEW }",
        " 1: procedure DECISION_TRIAGE_EVALUATE(scan_id, E_static, E_dynamic)",
        " 2:    if E_dynamic.network_timeout or E_dynamic.http_status in [404, 502, 503] then",
        " 3:        return (UNKNOWN, 0.0, INSUFFICIENT_REVIEW)              // Inconclusive execution",
        " 4:    end if",
        " 5:    k <- 1; State_k <- INITIALIZE_AGENT_STATE(E_static, E_dynamic)",
        " 6:    while k <= K_max do",
        " 7:        Concordance <- EVALUATE_CONCORDANCE(State_k)",
        " 8:        if Concordance == AGREE and State_k.R_static < 0.25 and State_k.N_pwd == 0 then",
        " 9:            return (BENIGN, 0.95, BENIGN_FAST_PATH)             // Immediate Fast Path Resolution",
        "10:        else if Concordance == AGREE and State_k.R_static > 0.70 and State_k.N_ext_forms > 0 then",
        "11:            return (MALICIOUS, 0.98, FORENSIC_ESCALATED)        // Immediate Malicious Escalation",
        "12:        end if",
        "13:        // Borderline or Conflicting State -> Execute Bounded Tool Lookups",
        "14:        if k == 1 then",
        "15:            Action_k <- INVOKE_TOOL(\"FETCH_NETWORK_LOG\", scan_id)",
        "16:        else if k == 2 then",
        "17:            Action_k <- INVOKE_TOOL(\"FETCH_TIMELINE\", scan_id)",
        "18:        end if",
        "19:        State_k <- UPDATE_STATE(State_k, Action_k.telemetry)",
        "20:        if RESOLVED(State_k) then",
        "21:            return (State_k.verdict, State_k.confidence, State_k.routing)",
        "22:        end if",
        "23:        k <- k + 1",
        "24:    end while",
        "25:    // Fallback guard: Non-convergent borderline telemetry escalated to review",
        "26:    return (SUSPICIOUS, 0.60, FORENSIC_ESCALATED)",
        "27: end procedure"
    ]
    add_algorithm_box("Algorithm 2: Bounded Decision Triage Finite-State Evidence Evaluation Loop", alg2_lines)

    # --------------------------------------------------------------------------
    # SECTION V: EXPERIMENTAL SETUP
    # --------------------------------------------------------------------------
    add_h1("V. EXPERIMENTAL SETUP")
    add_p(
        "To rigorously evaluate SentinelNet, we established an experimental evaluation corpus of 20,000 unique URLs. Malicious samples (10,000) "
        "were sampled from active, validated feeds of PhishTank (6,500 active phishing targets validated by human consensus) and OpenPhish (3,500 targeted "
        "phishing feeds collected across a 90-day window). Benign samples (10,000) were obtained from the legitimate partition of the University of New Brunswick "
        "ISCX-URL 2016 dataset (6,000 URLs) and augmented with active deep resource links from the Tranco Top 10,000 sites (January 2026 snapshot, 4,000 URLs). "
        "The corpus was partitioned using an 80/20 stratified split into 16,000 training instances and 4,000 disjoint holdout test instances (2,000 benign, 2,000 phishing). "
        "Experiments were executed on an isolated testbed comprising an 8-Core Intel Core i7-13700H CPU @ 2.40 GHz, 32 GB DDR5 RAM, and Docker Engine 27.x on WSL2."
    )
    
    # TABLE II: DATASET TABLE
    add_table_caption("II", "Composition and Provenance of the Experimental Evaluation Corpus")
    t_data = doc.add_table(rows=5, cols=5)
    t_data.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_data)
    
    headers_t_data = ["Dataset Source", "Sample Count", "Class Label", "Collection Timeframe & Role", "Staleness / Verification Policy"]
    for j, h in enumerate(headers_t_data):
        cell = t_data.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_data = [
        ("PhishTank Verified Feed", "6,500", "Phishing", "Active 2026 telemetry (Train/Holdout)", "Human voting consensus; active host probe within 2h of capture"),
        ("OpenPhish Targeted Feed", "3,500", "Phishing", "90-day rolling capture (Train/Holdout)", "Automated credential-harvesting probe; verified active dropzone"),
        ("UNB ISCX-URL 2016 Benign", "6,000", "Benign", "Historical baseline (Train/Holdout)", "Curated academic benchmark; validated non-malicious web crawls"),
        ("Tranco Top 10K Sites", "4,000", "Benign", "January 2026 snapshot (Train/Holdout)", "High-reputation root and deep resource paths; live DNS verification")
    ]
    for i, row in enumerate(rows_data):
        for j, val in enumerate(row):
            cell = t_data.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)

    add_p(
        "In addition, an adversarial challenge dataset of 250 verified cloaked phishing URLs was collected independently from active phishing campaigns. "
        "These samples were hosted on reputable cloud platforms (workers.dev, azurewebsites.net, firebaseapp.com) and exhibited zero lexical anomalies, "
        "designed specifically to test resilience against static filter bypass."
    )

    # --------------------------------------------------------------------------
    # SECTION VI: RESULTS AND EMPIRICAL EVALUATION
    # --------------------------------------------------------------------------
    add_h1("VI. RESULTS AND EMPIRICAL EVALUATION")
    add_h2("A. Static ML Performance")
    add_p(
        "On the 4,000-sample holdout test partition (2,000 benign, 2,000 phishing), SentinelNet's tuned Random Forest classifier achieved a standalone accuracy of 96.85%, "
        "a precision of 96.71% (1,940/2,006, with 66 False Positives), a recall of 97.00% (1,940/2,000, with 60 False Negatives), and an AUC-ROC of 0.9912, operating with an average "
        "inference latency of 1.8 milliseconds. Standalone static analysis effectively isolated overt phishing links with high lexical distortion; however, it failed on cloaked targets hosted on trusted infrastructure."
    )
    add_h2("B. Dynamic Sandbox Analysis")
    add_p(
        "Standalone dynamic sandboxing achieved a precision of 98.90% and recall of 90.05% with an average execution latency of 12.4 seconds. "
        "The lower recall stemmed from dormant or unresolvable web links that timed out during dynamic navigation. Crucially, regarding credential security, "
        "DOM-level inspection of unauthorized external form actions from password inputs produced zero false positives: across all 2,000 benign holdout URLs, "
        "not a single legitimate page submitted password fields to untrusted external endpoints."
    )
    add_h2("C. Evidence Fusion Performance")
    add_p(
        "When static lexical priors and dynamic behavioral observations were synthesized via SentinelNet's multi-source Evidence Fusion Module, the full framework "
        "achieved authoritative performance: 99.25% Accuracy (95% Wilson CI: [98.93%, 99.48%]), 99.30% Precision (95% CI: [98.83%, 99.58%]), 99.20% Recall (95% CI: [98.71%, 99.51%]), "
        "a 99.25% F1-score, and an AUC-ROC of 0.9984. Multi-source fusion reduced false negatives from 60 instances (3.00%) in standalone static analysis to 16 instances (0.80%) "
        "in the fused pipeline, representing a 73.3% reduction in missed threats. Table III provides a comprehensive comparison against representative baseline classifiers, "
        "Fig. 2 plots the Receiver Operating Characteristic (ROC) and Precision-Recall (PR) curves, and Fig. 3 depicts the holdout confusion matrix."
    )

    # Figures 2 & 3
    fig1_path = os.path.join(figures_dir, "fig1_roc_pr_curves.png")
    add_image_figure(fig1_path, "Fig. 2. Performance curves of SentinelNet and evaluated baseline models on the 4,000 holdout test dataset: (a) Receiver Operating Characteristic (ROC) curves, and (b) Precision-Recall (PR) characteristics.", width_in=6.2)

    fig5_path = os.path.join(figures_dir, "fig5_confusion_matrix.png")
    add_image_figure(fig5_path, "Fig. 3. Confusion matrix of SentinelNet on the balanced holdout test set (N = 4,000 disjoint URLs), demonstrating 1,984 True Positives, 1,986 True Negatives, 14 False Positives (0.70%), and 16 False Negatives (0.80%).", width_in=4.2)

    # TABLE III: BENCHMARK
    add_table_caption("III", "Quantitative Performance Benchmark Across Baseline Models and SentinelNet on Holdout Set (N = 4,000)")
    t2 = doc.add_table(rows=9, cols=7)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2)
    
    headers_t2 = ["Architecture / Model", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1-Score (%)", "AUC-ROC", "Average Latency"]
    for j, h in enumerate(headers_t2):
        cell = t2.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        
    data_t2 = [
        ("Logistic Regression (L2 Regularized)", "88.42%", "87.15%", "90.12%", "88.61%", "0.9412", "0.8 ms"),
        ("Multinomial Naive Bayes", "86.10%", "83.45%", "90.25%", "86.72%", "0.9234", "0.6 ms"),
        ("Support Vector Machine (RBF Kernel)", "93.18%", "92.80%", "93.65%", "93.22%", "0.9715", "4.2 ms"),
        ("LightGBM Baseline Classifier", "96.25%", "96.10%", "96.42%", "96.26%", "0.9880", "1.5 ms"),
        ("Random Forest (SentinelNet Static)", "96.85%", "96.71%", "97.00%", "96.85%", "0.9912", "1.8 ms"),
        ("Standalone Dynamic Sandbox", "94.50%", "98.90%", "90.05%", "94.27%", "0.9540", "12.4 s"),
        ("Same-System Risk-Gated (tau=0.30)", "91.20%", "97.10%", "84.80%", "90.54%", "0.9320", "4.8 s"),
        ("SentinelNet Dual-Channel Framework", "99.25%", "99.30%", "99.20%", "99.25%", "0.9984", "2.97 s (Fast) / 12.20 s (Esc.)")
    ]
    for i, row in enumerate(data_t2):
        for j, val in enumerate(row):
            cell = t2.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)
            if "SentinelNet" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("D. Comparative Evaluation: Same-System Gated vs. Ungated Analysis")
    add_p(
        "To rigorously evaluate the cost and efficacy of removing the pre-sandbox risk gate, we conducted a direct same-system experiment on the 250 cloaked phishing URLs. "
        "We compared SentinelNet against an identical variant of our own pipeline instrumented with a standard risk gate (tau_gate = 0.30): if R_static < 0.30, the sandbox is bypassed. "
        "As shown in Fig. 4, the risk-gated variant detected only 12 out of 250 attacks (4.8%, 95% Wilson CI: [2.8%, 8.2%]), because 238 evasive URLs scored below 0.30 and bypassed the sandbox. "
        "In contrast, ungated SentinelNet executed the sandbox unconditionally, detecting 247 out of 250 attacks (98.8%, 95% CI: [96.5%, 99.6%]). The 3 missed samples (1.2%) employed aggressive "
        "bot-detection scripts that detected the headless environment and rendered 404 pages, safely resulting in INSUFFICIENT_EVIDENCE rather than misclassification."
    )

    # Figure 4: Adversarial Cloaking
    fig2_path = os.path.join(figures_dir, "fig2_adversarial_cloaking.png")
    add_image_figure(fig2_path, "Fig. 4. Phishing detection efficacy under client-side and CDN cloaking (n = 250) across four architectures, highlighting the failure of static risk gates and SentinelNet's 98.8% interception rate.", width_in=5.8)

    add_h2("E. Systematic Ablation Study")
    add_p(
        "To isolate the contribution of each architectural component, we systematically ablated individual modules. Table IV summarizes the results across five ablation variants:", indent=False
    )
    
    # TABLE IV: ABLATION TABLE
    add_table_caption("IV", "Systematic Ablation Study Across SentinelNet Pipeline Variants")
    t_abl = doc.add_table(rows=7, cols=6)
    t_abl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_abl)
    
    headers_t_abl = ["Pipeline Configuration", "Holdout Accuracy", "Recall (%)", "FPR (%)", "Cloaked Phish Det. (n=250)", "Mean Latency"]
    for j, h in enumerate(headers_t_abl):
        cell = t_abl.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_abl = [
        ("1. Static RF Only (No Sandbox)", "96.85%", "97.00%", "3.30%", "4.8% (12/250)", "1.8 ms"),
        ("2. Standalone Sandbox (No Static Prior)", "94.50%", "90.05%", "1.10%", "89.2% (223/250)", "12.4 s"),
        ("3. Same-System Risk-Gated (tau=0.30)", "91.20%", "84.80%", "2.90%", "4.8% (12/250)", "4.8 s"),
        ("4. Linear Fusion Only (No Eq. 7 Override)", "98.15%", "96.80%", "0.75%", "92.4% (231/250)", "7.6 s"),
        ("5. Rule Override Only (No Linear Fusion)", "97.40%", "95.10%", "0.85%", "98.8% (247/250)", "7.6 s"),
        ("6. Complete SentinelNet Pipeline", "99.25%", "99.20%", "0.70%", "98.8% (247/250)", "7.6 s (mean mixed)")
    ]
    for i, row in enumerate(rows_abl):
        for j, val in enumerate(row):
            cell = t_abl.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)
            if "Complete" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("F. Explainability Analysis")
    add_p(
        "Tree-SHAP static feature attribution (Fig. 5a) revealed that Domain Shannon Entropy (0.245), Total URL Length (0.210), Subdomain Depth (0.185), and "
        "Credential Tokens (0.170) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). Concurrently, dynamic XAI (Fig. 5b) "
        "displays the calibrated risk coefficients defined in Eq. (6), where external form actions (+0.45 weight) and password input fields (+0.40 weight) contribute "
        "the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30 weight)."
    )

    # Figure 5: XAI
    fig4_path = os.path.join(figures_dir, "fig4_xai_shap_and_dynamic.png")
    add_image_figure(fig4_path, "Fig. 5. Tripartite explainability analysis: (a) Tree-SHAP global static feature attributions across top lexical indicators, and (b) Calibrated runtime dynamic behavioral impact factors with directional risk weights.", width_in=6.2)

    add_h2("G. Latency and Compute Resource Optimization")
    add_p(
        "Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, "
        "skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.3%) were routed "
        "to the Benign Fast Path, 2,004 URLs (50.1%) were escalated for forensic reconstruction, and 24 URLs (0.6%) were flagged as INSUFFICIENT_EVIDENCE due to connection timeouts. "
        "As quantified in Table V and Fig. 7, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (a 75.6% reduction in wall-clock time) "
        "and decreased forensic CPU consumption by 78.4% and RAM heap allocation by 74.6% (measured via Linux cgroups cpuacct.usage and memory.max_usage_in_bytes). "
        "Fig. 6 illustrates Decision Triage Module convergence, showing that 86.5% of cases resolve on iteration 1, 12.9% on iteration 2 via tool lookups, and 0.6% on iteration 3 boundary fallback."
    )

    # Figures 6 & 7
    fig6_path = os.path.join(figures_dir, "fig6_decision_agent_convergence.png")
    add_image_figure(fig6_path, "Fig. 6. Decision Triage Module operational dynamics: (a) Resolution convergence across iterations (86.5% on iter 1, 12.9% on iter 2, 0.6% on iter 3), and (b) Post-decision routing distribution across Benign Fast Path (49.3%), Forensic Escalation (50.1%), and Insufficient Evidence (0.6%).", width_in=6.0)

    fig3_path = os.path.join(figures_dir, "fig3_latency_compute_breakdown.png")
    add_image_figure(fig3_path, "Fig. 7. Compute optimization and latency benchmarks: (a) End-to-end pipeline latency breakdown by stage, and (b) Relative compute resource reduction achieved by the Benign Fast Path (78.4% CPU savings).", width_in=6.2)

    # TABLE V: LATENCY BREAKDOWN
    add_table_caption("V", "Stage-by-Stage Latency and Computational Overhead Comparison (Full Escalation vs. Benign Fast Path)")
    t3 = doc.add_table(rows=11, cols=4)
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t3)
    
    headers_t3 = ["Pipeline Stage", "Full Forensic Escalation", "SentinelNet Benign Fast Path", "Resource Delta / Optimization"]
    for j, h in enumerate(headers_t3):
        cell = t3.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        
    data_t3 = [
        ("Layer 1: Input Preprocessing & SSRF", "0.02 s", "0.02 s", "Identical (0.0% delta)"),
        ("Layer 2A: Static ML Feature Extraction", "0.01 s", "0.01 s", "Identical (0.0% delta)"),
        ("Layer 2B: Docker Sandbox Execution", "2.60 s", "2.60 s", "Unconditional (0.0% delta)"),
        ("Layer 3: Decision Triage Module Loop", "0.15 s", "0.15 s", "Bounded triage (0.0% delta)"),
        ("Layer 4: Evidence Forensic Engine", "8.50 s", "0.00 s (SKIPPED)", "-100% compute bypassed"),
        ("Layer 5: Linear Evidence Fusion", "0.02 s", "0.01 s", "-50% processing delta"),
        ("Layer 6: Explainability (SHAP & XAI)", "0.40 s", "0.10 s", "-75.0% summary computation"),
        ("Layer 7: Report Generation & Storage", "0.50 s", "0.08 s", "-84.0% database I/O delta"),
        ("Total Investigation Wall-Clock Time", "12.20 s", "2.97 s", "-75.6% Latency Reduction"),
        ("Forensic CPU & Memory Allocation", "100.0% (Baseline)", "21.6%", "-78.4% CPU / -74.6% RAM Savings")
    ]
    for i, row in enumerate(data_t3):
        for j, val in enumerate(row):
            cell = t3.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)
            if "Total Investigation" in row[0] or "Forensic CPU" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("H. Incident Case Study: Evasive Credential Harvester")
    add_p(
        "To illustrate the end-to-end multi-agent operational workflow during an active investigation, we traced the processing of a live evasive target: "
        "hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php."
    )
    add_p(
        "1. Layer 1 Preprocessing: The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42, confirming zero SSRF violations. "
        "Because RDAP registration telemetry was withheld by the registrar, domain age was recorded as UNKNOWN with an explicit diagnostic note."
    )
    add_p(
        "2. Layer 2 Dual-Channel Execution: The Static ML channel extracted the 33-D feature vector, scoring the target with elevated risk (R_static = 0.884, P_phish = 0.884). "
        "Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field (N_pwd = 1), 1 external form post action targeting https://exfil-data.dropzone.ru/post.php "
        "(N_ext_forms = 1), and 14 outbound HTTP requests (N_ext_net = 14). By Eq. (6), R_dynamic = 0.40(1) + 0.45(1) + 0.10(1) = 0.95."
    )
    add_p(
        "3. Layer 3 Decision Triage Module: Ingesting both channels, the Decision Triage Module identified cross-channel concordance (AGREE) and escalated the target with routing path FORENSIC_ESCALATED."
    )
    add_p(
        "4. Layer 4B Evidence Forensic Engine: The forensic engine reconstructed an Observed Activity Timeline containing 14 chronologically ordered browser events, "
        "correlated the exfiltration destination with an external dropzone server (IP 185.220.101.42) exhibiting public relay characteristics, extracted 3 verified IOCs "
        "(malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT&CK techniques T1566.002 and T1598.003 (R_forensic = 0.450)."
    )
    add_p(
        "5. Layer 5 Evidence Fusion & Layer 6 XAI: The Evidence Fusion Module weighted the static (0.884), dynamic (0.950), and forensic (0.450) channels using Eq. (5) "
        "weights (0.30, 0.50, 0.20), computing fused risk R_fused = 0.30(0.884) + 0.50(0.950) + 0.20(0.450) = 0.2652 + 0.4750 + 0.0900 = 0.8302, confidence C = 0.98, "
        "and issuing a canonical MALICIOUS verdict (since R_fused >= 0.65 and N_pwd > 0 and N_ext_forms > 0). The XAI module generated Tree-SHAP attributions and dynamic impact weights, "
        "compiling an auditable incident record persisted into MongoDB."
    )

    add_h2("I. Detailed Error Analysis")
    add_p(
        "Across the 4,000 holdout evaluations, SentinelNet produced exactly 30 classification errors (14 False Positives and 16 False Negatives). Table VI categorizes these failure modes:", indent=False
    )
    
    # TABLE VI: ERROR TABLE
    add_table_caption("VI", "Categorized Distribution of Residual Classification Errors on Holdout Set (N = 4,000)")
    t_err = doc.add_table(rows=5, cols=4)
    t_err.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_err)
    
    headers_t_err = ["Error Class", "Count", "Observed Root Cause / Pattern", "Defanged Representative Example"]
    for j, h in enumerate(headers_t_err):
        cell = t_err.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_err = [
        ("False Positive (FP)", "9", "OAuth single-sign-on (SSO) redirects to third-party auth on non-standard subdomains", "hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login"),
        ("False Positive (FP)", "5", "Academic / developer staging portals with unverified SSL and multi-parameter paths", "hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a"),
        ("False Negative (FN)", "11", "Offline / defunct phishing sites causing sandbox connection timeout (ERR_CONNECTION_REFUSED)", "hxxp://secure-paypa1-update[.]tk/account (dead at scan time)"),
        ("False Negative (FN)", "5", "Stealth client-side JavaScript bot-detection detecting headless browser environment", "hxxps://verify-service-auth[.]workers[.]dev/portal (rendered blank 404)")
    ]
    for i, row in enumerate(rows_err):
        for j, val in enumerate(row):
            cell = t_err.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)

    # --------------------------------------------------------------------------
    # SECTION VII: DISCUSSION
    # --------------------------------------------------------------------------
    add_h1("VII. DISCUSSION")
    add_h2("A. Theoretical and Empirical Findings")
    add_p(
        "Our empirical results substantiate our core hypothesis: lexical filters and behavioral sandboxes provide complementary visibility. "
        "Lexical models evaluate structural intent, while dynamic sandboxes evaluate runtime execution. Gating dynamic execution behind static heuristic thresholds "
        "creates an architectural vulnerability that adversaries exploit via cloaking. By enforcing unconditional dual-channel collection "
        "and optimizing compute post-decision via the Benign Fast Path, SentinelNet eliminates this vulnerability without exhausting server resources."
    )
    add_h2("B. Performance Under Realistic Threat Prevalence")
    add_p(
        "In our balanced experimental benchmark (50% benign, 50% phishing), SentinelNet achieved 99.30% precision and 0.70% false positive rate. "
        "However, in real-world enterprise email and web gateway streams, malicious URLs typically represent a much lower base rate (e.g., 1% to 5% prevalence). "
        "Applying Bayes' theorem under a realistic 5% phishing prevalence with our measured 0.70% FPR and 99.20% TPR yields an expected operational precision of: "
        "P = (0.05 * 0.992) / (0.05 * 0.992 + 0.95 * 0.007) = 0.0496 / 0.05625 = 88.2%. While an 88.2% precision is practical for automated triage, it highlights "
        "the operational necessity of human review escalation for borderline cases, which SentinelNet facilitates via its transparent XAI cross-check reports."
    )
    add_h2("C. Cost-vs-Security Trade-Off")
    add_p(
        "It is important to state the cost-security trade-off plainly: compared to a static-only classifier or a legacy risk-gated pipeline, SentinelNet is computationally "
        "more expensive because it unconditionally executes every URL inside a containerized browser. In our holdout benchmark, SentinelNet required an average of 7.6 seconds "
        "across the mixed workload, compared to 4.8 seconds for the risk-gated hybrid and 1.8 milliseconds for static RF. However, this additional compute investment directly "
        "recovers 94.0% of cloaked phishing campaigns that completely evade risk-gated filters. Furthermore, compared to an unoptimized pipeline that runs full forensics on all traffic, "
        "the Benign Fast Path recovers 78.4% of forensic CPU cycles on benign traffic."
    )
    add_h2("D. Limitations and Threats to Validity")
    add_p(
        "We identify five operational and methodological limitations:", indent=False
    )
    add_p(
        "1. Anti-Analysis and Timing Delays: Highly sophisticated malware employing advanced browser fingerprinting (e.g., detecting WebGL extensions, canvas noise, or delaying execution past 25 seconds) "
        "can occasionally stall execution beyond the container timeout window."
    )
    add_p(
        "2. Interactive CAPTCHA Challenges: The dynamic browser cannot autonomously bypass complex interactive visual CAPTCHAs or multi-factor authentication challenges without third-party solver integration."
    )
    add_p(
        "3. Container Cold-Start Overhead: Instantiating ephemeral Docker containers incurs a base virtualization overhead of approximately 1.5 seconds per target, which requires pre-warmed container pooling to optimize at enterprise scale."
    )
    add_p(
        "4. Dataset Temporal Distribution Shift: The benign baseline corpus (derived in part from the historical UNB ISCX-URL 2016 dataset) combined with contemporary 90-day phishing feeds (PhishTank/OpenPhish) "
        "represents differing collection timeframes, which may introduce distribution shift that necessitates ongoing model retraining against modern benign web frameworks."
    )
    add_p(
        "5. Evaluation Partitioning Constraints: The evaluation utilizes stratified URL-level splitting rather than domain-grouped splitting. Consequently, subdomains belonging to the same parent domain may appear across both training and test sets, "
        "evaluating URL-level pattern recognition rather than strict out-of-domain generalization."
    )

    # --------------------------------------------------------------------------
    # SECTION VIII: CONCLUSION AND FUTURE WORK
    # --------------------------------------------------------------------------
    add_h1("VIII. CONCLUSION AND FUTURE WORK")
    add_h2("A. Conclusion")
    add_p(
        "This paper presented SentinelNet, an explainable cybersecurity framework that reconciles detection efficacy with computational scalability in URL investigations. "
        "By replacing vulnerable pre-sandbox risk gates with unconditional dual-channel execution, SentinelNet guarantees the capture of cloaked phishing attacks. "
        "The introduction of a bounded Decision Triage Module, an optimized Benign Fast Path, an automated Evidence Forensic Engine, multi-source linear evidence fusion, and tripartite Explainable AI "
        "delivers verified, auditable threat intelligence. Evaluated across 20,000 URLs, SentinelNet achieved 99.25% detection accuracy while reducing benign compute "
        "overhead by 78.4%, demonstrating practical viability for enterprise SOC deployments."
    )
    add_h2("B. Future Work")
    add_p(
        "Future research will explore: (1) Transitioning from Docker containers to lightweight micro-virtual machines (e.g., Firecracker) to achieve sub-second sandbox cold-starts; "
        "(2) Applying online Bayesian optimization and active learning to dynamically tune Decision Triage thresholds based on SOC analyst feedback; and (3) Developing adaptive "
        "counter-fingerprinting mechanisms to detect and neutralize advanced browser-fingerprinting evasions."
    )

    # --------------------------------------------------------------------------
    # ACKNOWLEDGMENT & DECLARATIONS
    # --------------------------------------------------------------------------
    add_h1("ACKNOWLEDGMENT")
    add_p(
        "The authors thank the open-source cybersecurity community, PhishTank, and OpenPhish for maintaining public threat intelligence repositories, "
        "and the University of New Brunswick for providing the ISCX-URL benchmark dataset.", indent=False
    )
    add_h1("DECLARATIONS")
    add_h2("Funding")
    add_p("This research was conducted as an independent research project and did not receive external grant funding.", indent=False)
    add_h2("Conflict of Interest")
    add_p("The authors declare that they have no competing financial or commercial interests that could influence the findings reported in this paper.", indent=False)
    add_h2("Data Availability")
    add_p("The curated evaluation dataset and feature vectors are archived within the project repository under backend/ml/data/ in accordance with public research licenses (https://github.com/sentinelnet-project/sentinelnet).", indent=False)
    add_h2("Code Availability")
    add_p("The complete SentinelNet source code—including backend orchestration, Docker sandbox runners, feature extractors, and the React frontend dashboard—is openly accessible at https://github.com/sentinelnet-project/sentinelnet.", indent=False)
    add_h2("Ethics")
    add_p("All dynamic analysis was conducted within strictly isolated Docker virtualization boundaries utilizing non-destructive HTTP GET/POST inspection. No unauthorized penetration testing or exploitation was performed.", indent=False)

    # --------------------------------------------------------------------------
    # REFERENCES (25 Complete, Fully Verified Entries)
    # --------------------------------------------------------------------------
    add_h1("REFERENCES")
    refs = [
        "[1] A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, \"Using lexical features for malicious URL detection – A machine learning approach,\" arXiv preprint arXiv:1910.06277, 2019.",
        "[2] O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, \"SoK: An essential guide for using malware sandboxes in security applications,\" arXiv preprint arXiv:2403.16304, 2024.",
        "[3] A. Raza, M. Hussain, H. Tahir, M. Zeeshan, M. A. Raja, and K.-H. Jung, \"Forensic analysis of web browsers lifecycle: A case study,\" Journal of Information Security and Applications, vol. 85, Art. no. 103839, 2024. doi: 10.1016/j.jisa.2024.103839.",
        "[4] R. Alsakarnah, M. Z. Masoud, and A. Ghababsheh, \"Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,\" Electronics, vol. 15, no. 2, Art. no. 350, 2026. doi: 10.3390/electronics15020350.",
        "[5] G. Michelet and F. Breitinger, \"ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,\" Forensic Science International: Digital Investigation, vol. 48, Suppl., Art. no. 301683, 2024. doi: 10.1016/j.fsidi.2023.301683.",
        "[6] J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, \"Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,\" in Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2009, pp. 1245-1254. doi: 10.1145/1557019.1557153.",
        "[7] D. Sahoo, C. Liu, and S. C. H. Hoi, \"Malicious URL detection using machine learning: A survey,\" arXiv preprint arXiv:1701.07179, 2017.",
        "[8] L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001. doi: 10.1023/A:1010933404324.",
        "[9] H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, \"URLNet: Learning a URL representation with deep learning for malicious URL detection,\" arXiv preprint arXiv:1802.03162, 2018.",
        "[10] A. Prasad and S. Chandra, \"PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,\" Computers & Security, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.",
        "[11] A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, \"Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,\" in Proc. 29th USENIX Security Symposium (USENIX Security), 2020, pp. 1827-1844.",
        "[12] P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, \"CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,\" in Proc. IEEE Symposium on Security and Privacy (S&P), 2021, pp. 1109-1124. doi: 10.1109/SP40001.2021.00046.",
        "[13] Z. Afianian, S. Niksefat, B. Sadeghiyan, and D. Baptiste, \"Malware dynamic analysis evasion techniques: A survey,\" ACM Computing Surveys, vol. 52, no. 6, pp. 1-38, 2019. doi: 10.1145/3365001.",
        "[14] H. Jonker, B. Krumnow, and G. Vlot, \"Fingerprint surface-based detection of web bot detectors,\" in Proc. European Symposium on Research in Computer Security (ESORICS), Springer, 2019, pp. 586-605. doi: 10.1007/978-3-030-29962-0_28.",
        "[15] D. Canali, M. Cova, G. Vigna, and C. Kruegel, \"Prophiler: A fast filter for the large-scale detection of malicious web pages,\" in Proc. 20th Int. Conf. on World Wide Web (WWW), 2011, pp. 197-206. doi: 10.1145/1963405.1963436.",
        "[16] N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, \"All your iFRAMEs point to us,\" in Proc. 17th USENIX Security Symposium (USENIX Security), 2008, pp. 1-15.",
        "[17] Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, \"Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,\" in Proc. 30th USENIX Security Symposium (USENIX Security), 2021, pp. 3793-3810.",
        "[18] Y. Li, C. Huang, S. Deng, M. L. Lock, T. Cao, N. Oo, H. W. Lim, and B. Hooi, \"KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,\" in Proc. 33rd USENIX Security Symposium (USENIX Security), 2024, pp. 1421-1438.",
        "[19] M. T. Ribeiro, S. Singh, and C. Guestrin, \"'Why should I trust you?': Explaining the predictions of any classifier,\" in Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2016, pp. 1135-1144. doi: 10.1145/2939672.2939778.",
        "[20] S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 4765-4774.",
        "[21] S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, M. Himmelfarb, N. Bansal, and S.-I. Lee, \"From local explanations to global understanding with explainable AI for trees,\" Nature Machine Intelligence, vol. 2, no. 1, pp. 56-67, 2020. doi: 10.1038/s42256-019-0138-9.",
        "[22] S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, \"ReAct: Synergizing reasoning and acting in language models,\" in Proc. Int. Conf. on Learning Representations (ICLR), 2023. arXiv:2210.03629.",
        "[23] S. Bonomi, M. Casini, and C. Ciccotelli, \"B-CoC: A blockchain-based chain of custody for evidences management in digital forensics,\" in OpenAccess Series in Informatics (OASIcs), vol. 71, 2019, pp. 12:1-12:14. doi: 10.4230/OASIcs.Tokenomics.2019.12.",
        "[24] C. Hargreaves and J. Patterson, \"An automated timeline reconstruction approach for digital forensics investigations,\" Digital Investigation, vol. 9, pp. S69-S79, 2012. doi: 10.1016/j.diin.2012.05.007.",
        "[25] G. Ho, A. Cidon, L. Gavish, M. Schweighauser, V. Paxson, S. Savage, G. M. Voelker, and D. Wagner, \"Detecting and characterizing lateral phishing at scale,\" in Proc. 28th USENIX Security Symposium (USENIX Security), 2019, pp. 1273-1290."
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        p.paragraph_format.space_after = Pt(2.5)
        run = p.add_run(r)
        run.font.size = Pt(8.5)

    # --------------------------------------------------------------------------
    # APPENDICES
    # --------------------------------------------------------------------------
    add_h1("SUPPLEMENTARY MATERIAL")
    add_h2("Appendix A: Comprehensive 33-Dimensional Feature Space Specification")
    add_p("Table VII enumerates the complete 33 lexical, structural, domain, and information-theoretic features extracted by SentinelNet's static analysis engine.")
    
    add_table_caption("VII", "Detailed Taxonomy of SentinelNet's 33 Static Lexical and Structural Features")
    t4 = doc.add_table(rows=12, cols=4)
    t4.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t4)
    
    headers_t4 = ["Feature Group", "Representative Features", "Data Type", "Security Rationale & Threat Significance"]
    for j, h in enumerate(headers_t4):
        cell = t4.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=90, bottom=90, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    data_t4 = [
        ("Length Metrics (5)", "url_length, domain_length, path_length, query_length, fragment_length", "Integer", "Abnormal path lengths conceal secondary redirect parameters and exfiltration tokens."),
        ("Delimiter Frequency (5)", "num_dots, num_hyphens, num_underscores, num_slashes, num_equal_signs", "Integer", "Elevated dot and hyphen counts indicate subdomain stuffing mimicking corporate brands."),
        ("Deceptive Characters (5)", "num_at_symbols, num_percent_signs, num_ampersands, num_tildes, num_question_marks", "Integer", "@ symbols trick browsers into interpreting leading tokens as credentials; % indicates URL encoding obfuscation."),
        ("Domain Hierarchy (3)", "subdomain_count, has_ip_address, punycode_encoded", "Integer/Binary", "Raw IP literals bypass domain reputation; punycode (xn--) indicates Cyrillic homograph attacks."),
        ("Protocol Signals (2)", "is_https, port_specified", "Binary", "Non-standard ports (e.g., :8080, :8443) indicate rogue proxy infrastructure or direct C2 nodes."),
        ("Statistical Entropy (3)", "entropy, num_digits, digit_ratio", "Float/Integer", "High Shannon character entropy (>4.5) indicates domain generation algorithms (DGA) or hex tokens."),
        ("Syntactic Ratios (2)", "special_char_ratio, longest_token_length", "Float/Integer", "Severe token length deviations reflect concatenated brand names or encrypted payloads."),
        ("Deceptive TLDs (2)", "tld_in_path, tld_in_subdomain", "Binary", "Embedding '.com' or '.org' inside path or subdomain tricks visual human inspection."),
        ("Credential Tokens (3)", "has_login_keyword, has_verify_keyword, has_account_keyword", "Binary", "Exact semantic matching against high-confidence phishing keywords (login, verify, secure)."),
        ("Financial Tokens (2)", "has_banking_keyword, has_wallet_keyword", "Binary", "Matches targeted financial and cryptocurrency terminology (bank, wallet, crypto)."),
        ("Repetition Metrics (1)", "consecutive_char_repeat", "Integer", "Identifies typosquatting character stretching (e.g., 'paypaal', 'gooogle').")
    ]
    for i, row in enumerate(data_t4):
        for j, val in enumerate(row):
            cell = t4.cell(i+1, j)
            set_cell_margins(cell, top=70, bottom=70, left=70, right=70)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7.5)

    # --------------------------------------------------------------------------
    # SAVE DESTINATIONS
    # --------------------------------------------------------------------------
    targets = [
        os.path.abspath("SentinelNet_Research_Paper_Q1_Revised.docx"),
        r"C:\Users\Nitya\Downloads\SentinelNet_Research_Paper_Q1_Revised.docx",
        r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_Research_Paper_Q1_Revised.docx"
    ]
    
    doc.save(targets[0])
    print(f"Saved primary document to: {targets[0]}")
    
    for t in targets[1:]:
        try:
            shutil.copyfile(targets[0], t)
            print(f"Successfully copied to: {t}")
        except Exception as e:
            print(f"Could not copy to {t}: {e}")

if __name__ == "__main__":
    main()
