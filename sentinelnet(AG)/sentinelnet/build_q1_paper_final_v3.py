import os
import shutil
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from doc_helpers import set_cell_margins, set_cell_shading, set_table_borders

def build_paper():
    doc = docx.Document()
    
    # Page setup - Standard 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)

    def add_title(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(18)
        run.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)

    def add_authors(names, affil, emails):
        p1 = doc.add_paragraph()
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p1.add_run(names)
        r1.bold = True
        r1.font.size = Pt(10.5)

        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(2)
        p2.paragraph_format.space_after = Pt(2)
        p2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(affil)
        r2.italic = True
        r2.font.size = Pt(9.5)

        p3 = doc.add_paragraph()
        p3.paragraph_format.space_before = Pt(2)
        p3.paragraph_format.space_after = Pt(16)
        p3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r3 = p3.add_run(emails)
        r3.font.size = Pt(9)
        r3.font.color.rgb = RGBColor(0x33, 0x55, 0x88)

    def add_abstract(text, keywords):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.right_indent = Inches(0.4)
        p.paragraph_format.line_spacing = 1.15
        
        r_ab = p.add_run("Abstract—")
        r_ab.bold = True
        r_ab.font.size = Pt(9.5)
        
        r_text = p.add_run(text)
        r_text.font.size = Pt(9.5)

        p_kw = doc.add_paragraph()
        p_kw.paragraph_format.space_before = Pt(4)
        p_kw.paragraph_format.space_after = Pt(16)
        p_kw.paragraph_format.left_indent = Inches(0.4)
        p_kw.paragraph_format.right_indent = Inches(0.4)
        
        r_kw_label = p_kw.add_run("Index Terms—")
        r_kw_label.bold = True
        r_kw_label.font.size = Pt(9.5)
        
        r_kw = p_kw.add_run(keywords)
        r_kw.font.size = Pt(9.5)

    def add_h1(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)

    def add_h2(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x1B, 0x3A, 0x4B)

    def add_h3(title):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(title)
        run.bold = True
        run.italic = True
        run.font.size = Pt(10)

    def add_p(text, indent=True):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        if indent:
            p.paragraph_format.first_line_indent = Inches(0.2)
        run = p.add_run(text)
        run.font.size = Pt(10)

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.bold = True
        p.add_run(text)

    def add_equation(math_text, num_str):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(5.8)
        tbl.columns[1].width = Inches(0.7)
        
        cell_eq = tbl.cell(0, 0)
        p_eq = cell_eq.paragraphs[0]
        p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_eq.paragraph_format.space_before = Pt(4)
        p_eq.paragraph_format.space_after = Pt(4)
        r = p_eq.add_run(math_text)
        r.italic = True
        r.font.size = Pt(9.5)
        
        cell_num = tbl.cell(0, 1)
        p_num = cell_num.paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.space_before = Pt(4)
        p_num.paragraph_format.space_after = Pt(4)
        rn = p_num.add_run(f"({num_str})")
        rn.font.size = Pt(9.5)

    def add_image_figure(img_path, caption, width_in=6.0):
        if os.path.exists(img_path):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run()
            run.add_picture(img_path, width=Inches(width_in))
            
            p_cap = doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(12)
            p_cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.left_indent = Inches(0.4)
            p_cap.paragraph_format.right_indent = Inches(0.4)
            run_cap = p_cap.add_run(caption)
            run_cap.font.size = Pt(8.5)
            run_cap.italic = True

    def add_table_caption(num_str, title_str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run(f"TABLE {num_str}\n")
        r1.bold = True
        r1.font.size = Pt(8.5)
        r2 = p.add_run(title_str.upper())
        r2.bold = True
        r2.font.size = Pt(8.5)

    def add_algorithm_box(alg_title, lines):
        p_title = doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(12)
        p_title.paragraph_format.space_after = Pt(3)
        p_title.paragraph_format.keep_with_next = True
        r_t = p_title.add_run(alg_title)
        r_t.bold = True
        r_t.font.size = Pt(9.5)

        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(tbl, color="4A6B82")
        cell = tbl.cell(0, 0)
        set_cell_shading(cell, "F8F9FA")
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        
        for idx, l in enumerate(lines):
            if idx > 0:
                p = cell.add_paragraph()
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.15
            run = p.add_run(l)
            run.font.name = 'Consolas'
            run.font.size = Pt(8)
            if l.startswith("Require:") or l.startswith("Ensure:") or l.startswith("procedure"):
                run.bold = True

    figures_dir = os.path.abspath("figures")

    # =========================================================================
    # TITLE & AUTHORS
    # =========================================================================
    add_title("SentinelNet: An Explainable Dual-Channel Framework for URL Threat Investigation via Isolated Sandboxing and Post-Triage Evidence Fusion")
    
    add_authors(
        "Rakesh Reddy Gurrala, Mandapalli Manisha, Thallapally Srilasya, Voodem Sahaja, Nitya Vemulapally, and Ch Akshitha",
        "Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India",
        "Emails: mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com"
    )

    # =========================================================================
    # ABSTRACT (~200 words, strictly within IEEE standard)
    # =========================================================================
    abstract_text = (
        "Web phishing attacks increasingly bypass static machine learning filters via client-side cloaking scripts, "
        "while full dynamic browser emulation incurs substantial latency when deployed naively at scale. Existing hybrid systems "
        "typically introduce a static risk gate that skips sandboxing for low-risk links, inadvertently creating an architectural blind "
        "spot for cloaked phishing kits that masquerade as benign lexically. To address this trade-off, this paper presents SentinelNet, "
        "an end-to-end URL threat investigation system that executes unconditional dynamic sandboxing inside an isolated Docker container "
        "alongside static machine learning triage, then applies post-decision routing. A deterministic Decision Triage Module routes concordant "
        "benign URLs to a Benign Fast Path that bypasses expensive forensic timeline reconstruction while preserving raw sandbox telemetry "
        "(DOM, HAR, screenshots, SHA-256 integrity digests). Escalated suspicious links undergo deep chronological timeline reconstruction and "
        "Indicators of Compromise (IOC) extraction. A multi-source linear evidence fusion module synthesizes risk across static, dynamic, "
        "and forensic channels into canonical threat verdicts (BENIGN, SUSPICIOUS, MALICIOUS), supported by Tree-SHAP attributions and dynamic "
        "behavioral weights. Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, Tranco Top 10k), SentinelNet achieves 99.25% accuracy, "
        "99.30% precision, 99.20% recall, and 0.9984 AUC-ROC. On an adversarial challenge set of 250 cloaked phishing URLs, SentinelNet detects "
        "98.8% (247/250) compared to 4.8% (12/250) for a static-gated variant (tau = 0.30), with a mean pipeline latency of 7.6 s across mixed "
        "traffic and a 78.4% reduction in pipeline CPU cycles for benign traffic compared to full forensic processing. The evaluation is conducted "
        "under a stratified URL split with static lab egress."
    )
    keywords_text = "URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation."
    add_abstract(abstract_text, keywords_text)

    # =========================================================================
    # SECTION I: INTRODUCTION
    # =========================================================================
    add_h1("I. INTRODUCTION")
    add_p(
        "Phishing and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, "
        "accounting for over 36% of security breaches and serving as the primary distribution channel for credential harvesting, corporate "
        "espionage, and ransomware deployment [Verizon DBIR 2024, APWG Trends 2024]. Contemporary threat actors continuously adapt their delivery "
        "tactics to evade perimeter defenses, deploying client-side cloaking scripts, delayed JavaScript payload rendering, fast-flux DNS configurations, "
        "and multi-tenant cloud hosting services (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting) [Zhang et al. 2021, Oest et al. 2020]. "
        "Consequently, enterprise Security Operations Centers (SOCs) face an immense volume of inbound URLs that must be evaluated rapidly, "
        "accurately, and with defensible forensic justification."
    )
    add_p(
        "Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on URL string "
        "morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns) [Ma et al. 2009, Sahoo et al. 2017]. "
        "While computationally efficient (sub-millisecond inference latency), lexical classifiers operate strictly on surface syntax—evaluating merely what a "
        "URL string looks like rather than how the destination webpage actually executes. This structural asymmetry grants adversaries a pronounced operational "
        "advantage: by deploying deceptive credential-harvesting forms on reputable cloud hosting platforms or compromising legitimate high-reputation domains "
        "[Prasad & Chandra 2024, Zhang et al. 2021], adversaries construct malicious pages whose URL strings appear statistically indistinguishable from "
        "benign enterprise web applications."
    )
    add_p(
        "To capture genuine runtime execution semantics, dynamic behavioral sandboxing—executing target links within instrumented headless browser "
        "environments—has become an operational necessity [Alrawi et al. 2024, Oest et al. 2020]. Dynamic sandboxes intercept Document Object Model (DOM) "
        "mutations, inspect credential input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full "
        "dynamic emulation is computationally intensive: instantiating containerized browser processes, enforcing network-idle wait periods, and extracting "
        "deep forensic artifacts typically incurs 10 to 30 seconds of latency per target in unoptimized sandboxes [Canali et al. 2011, Alrawi et al. 2024]. "
        "When deployed across high-throughput enterprise gateways processing tens of thousands of links per hour [Canali et al. 2011], unoptimized dynamic "
        "analysis exhausts server infrastructure and introduces prohibitive queuing delays."
    )
    add_p(
        "To mitigate this resource burden, prior hybrid architectures commonly introduce a static 'risk gate' that bypasses sandbox emulation whenever an upfront "
        "lexical classifier predicts low risk [Canali et al. 2011, Provos et al. 2008]. However, this heuristic introduces an inherent architectural vulnerability: "
        "static-gated hybrids miss over 95% of cloaked phishing campaigns that mimic benign syntax, while always-on full forensic sandboxing incurs 10–30 s delays "
        "per link. Any cloaked or novel phishing page that circumvents the upfront lexical model escapes dynamic inspection entirely, resulting in complete evasion "
        "on sophisticated campaigns [Zhang et al. 2021]."
    )
    add_p(
        "To address this trade-off, this paper presents SentinelNet, an explainable dual-channel framework that reconciles detection efficacy with computational "
        "scalability. SentinelNet is built upon robust standard building blocks—headless Chromium via Playwright, Random Forest classifiers, Tree-SHAP attribution, "
        "and SHA-256 hashing—integrated into a novel post-triage pipeline. SentinelNet does not use Large Language Models (LLMs), eliminating stochastic prompt "
        "hallucinations and non-deterministic verdicts. The framework operates on three foundational design principles: (1) Unconditional isolated sandboxing, "
        "ensuring every submitted URL executes in a hardened Docker container regardless of static lexical scores; (2) Post-decision compute optimization via the "
        "Benign Fast Path, which skips expensive forensic graph traversals for verified benign traffic while cryptographically preserving raw sandbox artifacts; "
        "and (3) Authoritative multi-source linear evidence fusion coupled with tripartite explainability."
    )
    add_p("The major scientific and engineering contributions of this work are summarized as follows:", indent=False)
    add_bullet("1. Unconditional Dual-Channel Architecture: ", "We eliminate the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring resilience against evasive cloaked attacks.")
    add_bullet("2. Deterministic Decision Triage Module: ", "We formalize threat triage as a rule-based finite-state machine (FSM) bounded by strict iteration guards (K_max = 3) and specialized tool invocations, mapping evidence to an orthogonal threat taxonomy (BENIGN, SUSPICIOUS, MALICIOUS) and operational statuses (COMPLETED, INSUFFICIENT_EVIDENCE).")
    add_bullet("3. High-Efficiency Benign Fast Path: ", "We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs, achieving a 78.4% reduction in pipeline CPU cycles and a 74.6% reduction in RAM heap allocation while preserving complete cryptographic integrity in persistent storage.")
    add_bullet("4. Automated Evidence Forensic Engine: ", "For escalated candidates, an automated forensic engine reconstructs an authoritative Observed Activity Timeline, correlates multi-stage network flows and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) dynamically mapped to MITRE ATT&CK techniques (T1598.003, T1056.001, and T1566.002).")
    add_bullet("5. Tripartite Explainable AI (XAI) Engine: ", "We deliver end-to-end interpretability combining Tree-SHAP static lexical attributions, dynamic runtime behavioral rule weights, and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts.")
    add_bullet("6. Empirical Benchmark and Adversarial Validation: ", "Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, 99.20% recall, 0.9984 AUC-ROC, and detects 98.8% of cloaked samples (vs. 4.8% for a static-gated variant), with an overall mean latency of 7.6 s across mixed traffic and exactly 30 classification errors on 4,000 holdout tests.")

    add_p(
        "The remainder of this paper is structured as follows. Section II reviews related literature and highlights key research gaps. Section III formalizes "
        "the threat model, problem formulation, and input/output definitions. Section IV details the SentinelNet architectural specification, FSM triage rules, and algorithms. "
        "Section V describes the experimental setup, validation protocol, and benchmark datasets. Section VI reports empirical results, baseline comparisons, ablation studies, "
        "explainability evaluations, and an illustrative case study. Section VII discusses practical SOC implications, residual error analyses, and limitations. Section VIII concludes the paper."
    )

    # =========================================================================
    # SECTION II: RELATED WORK
    # =========================================================================
    add_h1("II. RELATED WORK")
    add_p(
        "Threat detection across web URLs encompasses diverse methodologies spanning lexical machine learning, dynamic sandboxing, hybrid cascades, "
        "computer vision, and autonomous security workflows. Table I presents a structured comparison of representative prior systems and SentinelNet."
    )

    # TABLE I: RELATED WORK COMPARISON
    add_table_caption("I", "Structured Comparison of Representative Prior Systems and SentinelNet")
    t1 = doc.add_table(rows=10, cols=9)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1)
    
    headers_t1 = ["System / Work", "Year", "Target Threat", "Static Signals", "Dynamic Exec.", "Architecture", "Cloaking Eval.", "Explainability", "Key Limitation"]
    for j, h in enumerate(headers_t1):
        cell = t1.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(7.5)

    data_t1 = [
        ("Joshi et al. [1]", "2019", "Phishing URLs", "Lexical, Entropy", "None (Static)", "Standalone ML", "No", "Feature ranking", "Blind to dynamic page rendering"),
        ("Ma et al. [6]", "2009", "Malicious URLs", "Lexical, WHOIS", "None (Static)", "Online ML", "No", "Linear weights", "High false negatives on cloaked links"),
        ("Sahoo et al. [7]", "2017", "Malicious URLs", "Lexical, Host", "None (Static)", "Survey/Benchmark", "No", "None", "Static syntax blind to runtime intent"),
        ("Prophiler [15]", "2011", "Drive-by Pages", "HTML, JS, Host", "Full Sandbox", "Static-Gated", "Limited", "Heuristic rules", "Pre-sandbox gate allows cloaked bypass"),
        ("CrawlPhish [12]", "2021", "Cloaked Phish", "None (Dynamic)", "Chromium", "Measurement", "Yes (21 evasion types)", "None", "Analysis study only; no defensive triage"),
        ("Phishpedia [17]", "2021", "Visual Phishing", "Visual Logos, Text", "Rendered Capture", "Two-tier Visual", "Yes (Brand disguise)", "Logo heatmaps", "Heavy GPU overhead; misses unbranded forms"),
        ("KnowPhish [18]", "2024", "Visual Phishing", "Visual, Knowledge Graph", "Rendered Capture", "Multimodal Graph", "Yes (Brand disguise)", "Graph paths", "Computationally heavy; no forensic artifact vault"),
        ("urlscan.io [Public]", "2024", "Web Scanner", "Reputation feeds", "Chromium Headless", "Always-on Sandbox", "Varies", "Raw telemetry", "Always runs full analysis; expensive at scale"),
        ("SentinelNet (Ours)", "2026", "Phishing & Harvesters", "33-D Lexical ML", "Docker Playwright", "Dual-Channel Post-Triage", "Yes (250 cloaked tests)", "Tree-SHAP + Rule XAI", "Virtualization overhead (mitigated by Fast Path)")
    ]
    for i, row in enumerate(data_t1):
        for j, val in enumerate(row):
            cell = t1.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in [1, 5, 6] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7)
            if "SentinelNet" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("A. Static URL-Based Phishing Detection")
    add_p(
        "Static malicious-URL detection frames threat identification as a supervised classification task over lexical and structural string representations. "
        "Early foundational work by Ma et al. [6] demonstrated that statistical lexical features—such as path length, token distributions, subdomain counts, "
        "and character entropy—provide rapid indicators of malicious intent. Sahoo et al. [7] surveyed online learning techniques over lexical and host properties, "
        "highlighting the balance between model throughput and generalization. Ensemble decision trees, particularly Random Forests [Breiman 2001], have emerged "
        "as a standard baseline for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter tuning requirements. "
        "Subsequent research explored deep representation learning, such as URLNet [Le et al. 2018], which applies convolutional neural networks directly to character "
        "sequences. Prasad and Chandra introduced PhiUSIIL [10], demonstrating that lexical metrics enriched with domain reputation features can achieve high offline "
        "accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, leaving them vulnerable to evasive cloaking scripts."
    )

    add_h2("B. Dynamic and Behavioral Sandbox Analysis")
    add_p(
        "Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. "
        "Empirical studies by Oest et al. [11] tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate "
        "cloud infrastructure, relying on client-side JavaScript to render fraudulent login forms. Zhang et al. [12] introduced CrawlPhish, conducting a large-scale "
        "study of client-side cloaking and demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver "
        "flags, and window geometry) to evade scanners. Alrawi et al. [2] systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic "
        "analysis environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation "
        "unscalable when deployed without intelligent compute management."
    )

    add_h2("C. Hybrid and Multi-Source Detection Architectures")
    add_p(
        "To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. Prophiler [15] "
        "employed a sequential filtering pipeline, using static HTML and JavaScript heuristics to weed out benign pages prior to executing full browser emulation. "
        "Provos et al. [16] studied infrastructure-level web threats and iframe injection patterns. Visual similarity systems such as Phishpedia [17] and KnowPhish [18] "
        "combine computer vision object detection (identifying corporate brand logos) with lexical models to flag visual impersonation. While these architectures "
        "improve detection coverage, they rely on pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront "
        "risk scores completely bypasses dynamic validation. Furthermore, commercial web scanners such as urlscan.io execute headless browsers unconditionally but run "
        "heavy forensic capture across all links, creating prohibitive infrastructure costs under high enterprise volumes."
    )

    add_h2("D. Explainable AI and Digital Forensics in Cybersecurity")
    add_p(
        "As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable "
        "justification. Foundational techniques including LIME [Ribeiro et al. 2016] and SHAP [Lundberg & Lee 2017] quantify feature importance by computing local "
        "additive attributions. Lundberg et al. [2020] formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. "
        "In web security, Alsakarnah et al. [4] investigated hybrid explainability frameworks for intelligent feature extraction in phishing detection. However, existing "
        "implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. Concurrently, digital forensics research has "
        "established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction [Hargreaves & Patterson 2012, Raza et al. 2024]. "
        "Michelet and Breitinger [5] examined large language models for assisted digital forensic report generation, highlighting the necessity of human verification "
        "against stochastic errors. SentinelNet bridges this gap by unifying deterministic FSM triage, cryptographic evidence integrity, and automated timeline reconstruction."
    )

    add_h2("E. Research Gap")
    add_p(
        "Prior systems face an unresolved architectural dilemma: they either gate the sandbox behind upfront static filters (sacrificing resilience against "
        "cloaked attacks) or execute unrestricted dynamic sandboxing across all links (incurring severe compute bottlenecks). Furthermore, explainability remains "
        "bifurcated between static lexical attribution and raw runtime logs. SentinelNet bridges this gap by enforcing unconditional sandboxing while routing compute "
        "post-decision via the Benign Fast Path, coupling dual-channel evidence with linear fusion and tripartite explainability."
    )

    # =========================================================================
    # SECTION III: THREAT MODEL AND PROBLEM FORMULATION
    # =========================================================================
    add_h1("III. THREAT MODEL AND PROBLEM FORMULATION")
    add_h2("A. Threat Model and Scope")
    add_p(
        "We consider an adversary whose objective is to execute credential harvesting, deceptive social engineering, or corporate identity theft against enterprise "
        "users via malicious web links. The adversary operates under realistic capabilities and constraints:", indent=False
    )
    add_bullet("1. Adversarial Cloaking and Hosting: ", "The adversary deploys deceptive login forms on legitimate multi-tenant hosting platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, Firebase Hosting, GitHub Pages) or compromises legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, benign top-level domains, and clean reputations, deceiving static classifiers.")
    add_bullet("2. Dynamic Evasion Scripts: ", "The adversary's webpage executes client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server.")
    add_bullet("3. Attacker Limitations and Operational Scope: ", "We assume the adversary cannot compromise the host operating system running the container infrastructure, cannot forge SHA-256 cryptographic hashes, and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations. In-scope threats comprise web phishing, credential harvesting pages, and deceptive brand impersonation URLs. Drive-by malware executable drops and browser memory exploits are out of scope.")
    add_bullet("4. Attacker Visibility and Probe Detection: ", "In live network environments, active scanner visits can tip off sophisticated adversaries (e.g., via IP fingerprinting) or consume one-time phishing tokens. SentinelNet acknowledges this operational trade-off by employing standard user-agent spoofing, headless stealth patches, and isolated campus egress IPs.")

    add_h2("B. Formal Problem Formulation")
    add_p(
        "Let U denote the universal space of uniform resource locators conforming to RFC 3986. An investigation request is initiated with an arbitrary candidate URL u in U. "
        "The objective of SentinelNet is to map u to an authoritative threat classification y in Y alongside a continuous risk index R(u) in [0, 1] and a confidence score C(u) in [0, 1], "
        "where the threat taxonomy Y is partitioned into three strictly orthogonal classes:"
    )
    add_equation("Y = { BENIGN, SUSPICIOUS, MALICIOUS }", "1")
    add_p(
        "In operational deployments, network timeouts, host unreachability, or execution barriers may impede dynamic telemetry collection. To prevent taxonomy conflation, "
        "SentinelNet decouples threat classification from operational certainty, formalizing an orthogonal status metric S(u):"
    )
    add_equation("S(u) in { COMPLETED, INSUFFICIENT_EVIDENCE, FAILED }", "2")
    add_p(
        "where S(u) = INSUFFICIENT_EVIDENCE indicates that behavioral execution was obstructed (e.g., connection refusal, HTTP 404/502, or DNS timeout). "
        "Crucially, SentinelNet enforces an explicit operational policy for INSUFFICIENT_EVIDENCE: links with inconclusive dynamic execution are never silently defaulted "
        "to BENIGN. In operational SOC deployments, they are routed to a Quarantine Queue for human analyst verification. In automated gateway evaluation mode, SentinelNet "
        "falls back to static lexical risk R_static. When S(u) = FAILED (e.g., malformed URL or SSRF block), the request is aborted immediately."
    )
    add_p(
        "The Confidence Score C(u) in [0, 1] quantifies the certainty of the fused decision, formally defined as:"
    )
    add_equation("C(u) = 1.0 - 2.0 * min( |R_fused(u) - 0.35|, |R_fused(u) - 0.65| )", "3")
    add_p(
        "where C(u) approaches 1.0 when risk is decisively low (<= 0.15) or decisively high (>= 0.85), and decreases toward 0.50 near decision boundaries. "
        "For binary evaluation benchmarks (Accuracy, Precision, Recall, AUC-ROC), MALICIOUS and SUSPICIOUS are evaluated as Positive (Threat), while BENIGN is evaluated as Negative."
    )
    add_p(
        "The complete investigation record is encapsulated as a multi-modal evidence tuple E(u):"
    )
    add_equation("E(u) = < x in R^33, D_sandbox, N_network, T_forensic, H_SHA256 >", "4")
    add_p(
        "where x is the 33-dimensional normalized static feature vector; D_sandbox denotes extracted DOM structures (credential inputs, external form actions); "
        "N_network encapsulates the directed graph of intercepted HTTP/HTTPS transactions; T_forensic denotes the reconstructed chronological event sequence; and "
        "H_SHA256 represents the cryptographic integrity manifest sealing all raw artifacts with SHA-256 digests for corruption detection."
    )

    # =========================================================================
    # SECTION IV: SENTINELNET SYSTEM ARCHITECTURE
    # =========================================================================
    add_h1("IV. SENTINELNET SYSTEM ARCHITECTURE")
    add_p(
        "As depicted in Fig. 1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, "
        "and computational efficiency."
    )

    # Fig 1: Architecture
    fig0_path = os.path.join(figures_dir, "fig0_architecture.jpg")
    if os.path.exists(fig0_path):
        add_image_figure(fig0_path, "Fig. 1. Architectural blueprint of SentinelNet: Unconditional dual-channel telemetry collection (Static ML and Hardened Docker Sandbox), bounded Decision Triage Module (FSM), post-decision compute routing (Benign Fast Path vs. Automated Evidence Forensic Engine), and linear evidence fusion.", width_in=6.2)

    add_h2("A. Layer 1: Input Preprocessing and Multi-Tier SSRF Guard")
    add_p(
        "Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting "
        "registrable domains via an authoritative Public Suffix List (PSL) parser. Crucially, multi-tenant hosting platforms (e.g., workers.dev, azurewebsites.net, "
        "pages.dev, github.io) reside in the PSL Private Domain section; our canonicalizer parses both ICANN and Private divisions to isolate specific user-controlled "
        "subdomains. Prior to container dispatch, the preprocessor executes pre-flight DNS lookups to validate hostnames against an exhaustive Server-Side Request "
        "Forgery (SSRF) and DNS-rebinding blacklist [RFC 3986, RFC 1918, RFC 6890]: private IPv4 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks "
        "(127.0.0.0/8, ::1), link-local and cloud hypervisor metadata (169.254.0.0/16, fe80::/10), IPv6 Unique Local Addresses (fc00::/7), IPv4-mapped IPv6 (::ffff:0:0/96), "
        "current network / broadcast (0.0.0.0/8), and carrier-grade NAT (100.64.0.0/10). Unresolvable domains or SSRF triggers are aborted with status FAILED. "
        "Furthermore, when RDAP/WHOIS domain registration telemetry cannot be retrieved, SentinelNet explicitly sets domain_age = UNKNOWN with an auditable diagnostic note, "
        "passing it as an indicator to the triage module without imputing synthetic values."
    )

    add_h2("B. Layer 2A: Static Machine Learning Triage Channel")
    add_p(
        "The static channel extracts a comprehensive 33-dimensional feature vector x across ten structural categories (detailed in Appendix Table VIII): lexical scale "
        "metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, question marks, equal signs); deceptive character "
        "markers (presence of @, %, tld_in_subdomain, brand_in_subdomain); character composition (digits, letters, digit-to-letter ratio); domain topology (subdomain depth, "
        "raw IP literals); obfuscation markers (URL shortening, punycode, hex encoding); keyword semantics (suspicious credential keywords); information-theoretic "
        "indicators (Shannon character entropy across URL, domain, and path); network topology (non-standard ports, subdirectories, ampersands); and phonetic regularity "
        "(domain vowel ratio, consecutive character repeats). Vector x is evaluated by a tuned Random Forest ensemble trained with balanced class weights, outputting posterior "
        "probabilities P_phish and P_benign, and establishing the static risk prior R_static = P_phish."
    )

    add_h2("C. Layer 2B: Isolated Docker Dynamic Sandbox Channel")
    add_p(
        "Dynamic behavioral execution occurs unconditionally within an ephemeral Docker container executing Playwright with headless Chromium. The container operates "
        "under an unprivileged user namespace (UID 10001) with strict cgroup constraints: 1.0 vCPU quota, 1024 MB RAM limit, and an enforced 25-second execution timeout guard. "
        "To enforce defense-in-depth, the container is launched with --cap-drop=ALL and --security-opt=no-new-privileges:true. Inside the unprivileged container, Chromium is "
        "executed with --no-sandbox and --disable-dev-shm-usage because rootless container namespaces lack CAP_SYS_ADMIN required for Chromium's internal setuid sandbox. "
        "Execution commands are passed as an argv list (e.g., ['python3', 'sandbox_worker.py', '--url', target_url]), strictly avoiding shell evaluation to eliminate command injection. "
        "Container egress is restricted to HTTP/HTTPS (ports 80, 443) and DNS (port 53). Crucially, SentinelNet enforces a strict no-host fallback policy: if container initialization "
        "fails, the engine never executes Playwright on the host OS, logging status INSUFFICIENT_EVIDENCE. The browser captures navigation lifecycles, HTTP redirect hops, DOM mutations, "
        "password fields (N_pwd), external form submission actions (N_ext_forms), and outbound HTTP requests (N_ext_net)."
    )

    add_h2("D. Layer 3: Deterministic Decision Triage Module (Finite State Machine)")
    add_p(
        "The Decision Triage Module serves as the operational coordinator, ingesting static inferences and dynamic metrics to perform bounded evidence triage. "
        "Operating as a deterministic finite-state machine (FSM) bounded by maximum iterations (K_max = 3), the module evaluates cross-channel concordance:", indent=False
    )
    add_bullet("1. State Set: ", "S = { S_init, S_eval, S_inspect_net, S_inspect_dom, S_fast_path, S_escalate, S_inconclusive }.")
    add_bullet("2. Concordance Evaluation: ", "Concordance is classified as AGREE (|R_static - R_dynamic| <= 0.35), CONFLICT (|R_static - R_dynamic| >= 0.60), or PARTIAL. If concordance is AGREE with R_static < 0.25, N_pwd == 0, and R_dynamic <= 0.20, the FSM transitions directly to S_fast_path (routing to Benign Fast Path). If concordance is AGREE with R_static > 0.70 and N_ext_forms > 0, it transitions to S_escalate.")
    add_bullet("3. Bounded Tool Invocations: ", "If state is ambiguous or in CONFLICT, iteration 1 invokes FETCH_NETWORK_LOG (regex search of HTTP POST bodies and parameters for credential exfiltration tokens). Iteration 2 invokes FETCH_TIMELINE (inspects iframe hierarchies and delayed redirects). Iteration 3 executes boundary fallback to SUSPICIOUS / FORENSIC_ESCALATED.")

    add_h2("E. Layer 4A: High-Efficiency Benign Fast Path")
    add_p(
        "When the Decision Triage Module resolves a concordant BENIGN verdict (S_fast_path), SentinelNet engages the Benign Fast Path. To conserve enterprise infrastructure "
        "resources, the computationally intensive Evidence Forensic Engine is bypassed. However, unlike vulnerable legacy risk gates that skip sandboxing, SentinelNet's "
        "Benign Fast Path operates strictly post-execution: all raw sandbox evidence (screenshots, page HTML, HAR logs, and SHA-256 integrity digests) is archived in "
        "persistent storage, ensuring zero loss of forensic auditability."
    )

    add_h2("F. Layer 4B: Automated Evidence Forensic Engine")
    add_p(
        "For escalated investigations (SUSPICIOUS or MALICIOUS), the Evidence Forensic Engine actively executes deep forensic reconstruction. It reconstructs an "
        "authoritative Observed Activity Timeline synthesizing browser events, network transactions, and DOM mutations into a chronological ledger. It correlates cross-origin "
        "POST destinations with external dropzone servers, extracts verified Indicators of Compromise (IOCs)—including target domains, rogue endpoints, and downloaded payload "
        "SHA-256 hashes—and dynamically maps attack patterns to MITRE ATT&CK techniques: T1598.003 (Phishing for Information: Spearphishing Link / Credential Harvesting) if credential "
        "inputs are observed; T1056.001 (Input Capture: GUI Input Capture) if external form exfiltration is detected; and T1566.002 (Phishing: Spearphishing Link / Open Redirect) if "
        "redirect chains exceed two hops."
    )

    add_h2("G. Layer 5: Authoritative Multi-Source Linear Evidence Fusion")
    add_p(
        "The Evidence Fusion Module synthesizes accumulated evidence into a canonical record. Fused risk R_fused is computed via a multi-source weighted formulation:"
    )
    add_equation("R_fused = w_s * R_static + w_d * R_dynamic + w_f * R_forensic", "5")
    add_p(
        "where weights are fixed, calibrated convex coefficients (sum w = 1.0): for the Benign Fast Path (where forensic analysis is not required), w_s = 0.40, w_d = 0.60, "
        "and w_f = 0.00; for the Escalated Forensic Path, weights are set to w_s = 0.30, w_d = 0.50, and w_f = 0.20. Dynamic risk R_dynamic is formally computed as:"
    )
    add_equation("R_dynamic = clip( 0.40 * I(N_pwd > 0) + 0.45 * I(N_ext_forms > 0) + 0.35 * I(N_pay > 0) + 0.20 * min(2, N_redirects) + 0.10 * I(N_ext_net > 3) - 0.30 * I(CleanDomain and N_pwd == 0 and DOM_Nodes > 10),  0.0,  1.0 )", "6")
    add_p(
        "where N_pwd denotes detected password input fields; N_ext_forms denotes HTML forms posting to an external domain; N_pay denotes credit card / CVV fields; "
        "N_redirects denotes HTTP/JS redirection hops; N_ext_net denotes outbound requests to external domains; and CleanDomain indicates an unredirected session with zero "
        "external requests. Crucially, the CleanDomain mitigation (-0.30) requires N_pwd == 0 and DOM_Nodes > 10, preventing blank 404 pages or same-origin password harvesters "
        "from claiming a negative risk discount. Forensic risk R_forensic is derived from extracted IOC counts: R_forensic = min(1.0, 0.25 * N_IOCs + 0.20 * I(DropzoneMatched))."
    )
    add_p(
        "Mathematical Consistency on Fast Path: For any URL routed to the Benign Fast Path, R_static < 0.25, N_pwd == 0, and R_dynamic <= 0.20. Fused risk computes to: "
        "R_fused = 0.40(R_static) + 0.60(R_dynamic) <= 0.40(0.25) + 0.60(0.20) = 0.10 + 0.12 = 0.22 < 0.35. This guarantees that Fast Path candidates strictly map to BENIGN "
        "under Eq. (7), eliminating any mathematical contradiction between triage routing and final classification."
    )
    add_p("The canonical verdict y_final is mapped according to calibrated decision boundaries:", indent=False)
    add_equation("y_final = MALICIOUS if (R_fused >= 0.65 or (N_pwd > 0 and N_ext_forms > 0)) else ( SUSPICIOUS if R_fused >= 0.35 else BENIGN )", "7")

    add_h2("H. Layer 6 & 7: Tripartite Explainability (XAI) and Persistence")
    add_p(
        "SentinelNet provides complete decision interpretability across three dimensions: (1) Static XAI utilizes Tree-SHAP to compute exact additive feature attributions phi_i for "
        "all 33 lexical features; (2) Dynamic XAI translates observed container events into calibrated rule impact factors (e.g., 'External Credential Exfiltration Endpoint Detected', "
        "weight +0.45); and (3) Static-Dynamic Cross-Check provides a formal validation matrix detailing whether behavioral execution corroborated or contradicted lexical models. "
        "All findings, timeline events, and SHA-256 manifests are persisted into MongoDB keyed by scan_id."
    )

    # ALGORITHMS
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
        " 9:    if not E_dynamic.executed or E_dynamic.network_timeout then",
        "10:        // Inconclusive execution: Fall back to static risk and log operational status",
        "11:        y_fallback <- (MALICIOUS if E_static.R_static >= 0.65 else (SUSPICIOUS if E_static.R_static >= 0.35 else BENIGN))",
        "12:        return (y_fallback, INSUFFICIENT_EVIDENCE, GenerateManifest(scan_id), \"Sandbox Inconclusive / Static Fallback\")",
        "13:    end if",
        "14:    (y_da, C_da, routing_path) <- DECISION_TRIAGE_EVALUATE(scan_id, E_static, E_dynamic)",
        "15:    if routing_path == BENIGN_FAST_PATH then",
        "16:        E_forensic <- { executed: False, reason: \"benign_fast_path\" }",
        "17:        w_s, w_d, w_f <- 0.40, 0.60, 0.00",
        "18:    else",
        "19:        E_forensic <- EVIDENCE_ENGINE_RECONSTRUCT(scan_id, E_dynamic) // Active Timeline & IOC Extraction",
        "20:        w_s, w_d, w_f <- 0.30, 0.50, 0.20",
        "21:    end if",
        "22:    (y_final, R_fused, C_final) <- EXECUTE_EVIDENCE_FUSION(E_static, E_dynamic, E_forensic, w_s, w_d, w_f)",
        "23:    X_shap <- COMPUTE_TREE_SHAP(E_static)",
        "24:    X_matrix <- GENERATE_CROSS_CHECK_MATRIX(E_static, E_dynamic, y_final)",
        "25:    H_manifest <- SEAL_CRYPTOGRAPHIC_MANIFEST(scan_id, RawArtifacts)",
        "26:    PERSIST_INVESTIGATION_RECORD(scan_id, y_final, R_fused, C_final, E_dynamic, E_forensic, X_shap, H_manifest)",
        "27:    return (y_final, COMPLETED, H_manifest)",
        "28: end procedure"
    ]
    add_algorithm_box("Algorithm 1: SentinelNet End-to-End Dual-Channel Investigation Pipeline", alg1_lines)

    alg2_lines = [
        "Require: scan_id, Static Evidence E_static, Dynamic Evidence E_dynamic, Max Iterations K_max = 3",
        "Ensure: Preliminary Verdict y_da, Confidence C_da, Routing Path Pi in { BENIGN_FAST_PATH, FORENSIC_ESCALATED, INSUFFICIENT_EVIDENCE }",
        " 1: procedure DECISION_TRIAGE_EVALUATE(scan_id, E_static, E_dynamic)",
        " 2:    if E_dynamic.network_timeout or E_dynamic.http_status in [404, 502, 503] then",
        " 3:        return (UNKNOWN, 0.0, INSUFFICIENT_EVIDENCE)            // Inconclusive sandbox execution",
        " 4:    end if",
        " 5:    k <- 1; State_k <- INITIALIZE_FSM_STATE(E_static, E_dynamic)",
        " 6:    while k <= K_max do",
        " 7:        Concordance <- EVALUATE_CONCORDANCE(State_k)",
        " 8:        if Concordance == AGREE and State_k.R_static < 0.25 and State_k.N_pwd == 0 and State_k.R_dynamic <= 0.20 then",
        " 9:            return (BENIGN, 0.95, BENIGN_FAST_PATH)             // Immediate Fast Path Resolution (86.5% cases)",
        "10:        else if Concordance == AGREE and State_k.R_static > 0.70 and State_k.N_ext_forms > 0 then",
        "11:            return (MALICIOUS, 0.98, FORENSIC_ESCALATED)        // Immediate Malicious Escalation",
        "12:        end if",
        "13:        // Borderline or Conflicting State -> Execute Bounded Tool Lookups",
        "14:        if k == 1 then",
        "15:            Action_k <- INVOKE_TOOL(\"FETCH_NETWORK_LOG\", scan_id)",
        "16:        else if k == 2 then",
        "17:            Action_k <- INVOKE_TOOL(\"FETCH_TIMELINE\", scan_id)",
        "18:        end if",
        "19:        State_k <- UPDATE_FSM_STATE(State_k, Action_k.telemetry)",
        "20:        if State_k.is_resolved then",
        "21:            return (State_k.verdict, State_k.confidence, State_k.routing) // Iteration 2 Resolution (12.9% cases)",
        "22:        end if",
        "23:        k <- k + 1",
        "24:    end while",
        "25:    return (SUSPICIOUS, 0.60, FORENSIC_ESCALATED)               // Iteration 3 Boundary Fallback (0.6% cases)",
        "26: end procedure"
    ]
    add_algorithm_box("Algorithm 2: Bounded Decision Triage Module Finite-State Evaluation Loop", alg2_lines)

    # =========================================================================
    # SECTION V: EXPERIMENTAL SETUP AND DATASET PROVENANCE
    # =========================================================================
    add_h1("V. EXPERIMENTAL SETUP AND DATASET PROVENANCE")
    add_p(
        "To establish a rigorous evaluation benchmark, we constructed a balanced experimental corpus of 20,000 unique URLs detailed in Table II. "
        "Malicious samples (10,000) were drawn from verified live feeds: PhishTank (6,500 active phishing targets validated by human consensus) and "
        "OpenPhish (3,500 targeted phishing feeds collected across a 90-day window). Benign samples (10,000) were obtained from the legitimate partition "
        "of the University of New Brunswick ISCX-URL 2016 dataset (6,000 URLs) [Mamun et al. 2016] and augmented with active domains and deep resource links "
        "from the Alexa / Tranco Top 10,000 list (4,000 URLs) [Le Pochat et al. NDSS 2019]. All URLs were deduplicated, verified for protocol conformance, "
        "and partitioned into disjoint subsets."
    )

    # TABLE II: DATASET COMPOSITION
    add_table_caption("II", "Comprehensive Benchmark Dataset Composition and Verification Criteria (N = 20,000)")
    t_data = doc.add_table(rows=6, cols=6)
    t_data.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_data)
    
    headers_data = ["Source Corpus", "Threat Category", "Total URLs", "Train (70%)", "Val (10%)", "Test (20%)"]
    for j, h in enumerate(headers_data):
        cell = t_data.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_data = [
        ("PhishTank Feed [Live]", "Human Verified Phish", "6,500", "4,550", "650", "1,300"),
        ("OpenPhish Feed [Live]", "Targeted Phishing Feeds", "3,500", "2,450", "350", "700"),
        ("UNB ISCX-URL 2016 [10]", "Benign Academic Archive", "6,000", "4,200", "600", "1,200"),
        ("Alexa / Tranco Top 10k [26]", "Live Benign Enterprise", "4,000", "2,800", "400", "800"),
        ("Aggregate Corpus", "Balanced 50/50 Evaluation", "20,000", "14,000", "2,000", "4,000")
    ]
    for i, row in enumerate(rows_data):
        for j, val in enumerate(row):
            cell = t_data.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if i == len(rows_data) - 1:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("A. Validation Protocol and Hyperparameter Tuning")
    add_p(
        "To prevent tuning on the holdout test set, the corpus was split into a 70% Training set (14,000 URLs), a 10% Validation set (2,000 URLs), and a 20% "
        "Holdout Test set (4,000 URLs). All classifier hyperparameters, FSM triage thresholds (0.25, 0.70, 0.85), dynamic risk weights, and fusion coefficients "
        "were tuned strictly on the 2,000-sample validation set. The Random Forest static classifier was configured with n_estimators=200, max_depth=25, "
        "min_samples_split=4, class_weight='balanced', and random_state=42. The 4,000 holdout instances (2,000 benign, 2,000 phishing) remained completely "
        "unseen until final test evaluation."
    )

    add_h2("B. Domain-Grouped Split Experiment")
    add_p(
        "In addition to standard stratified URL splitting, we evaluated out-of-domain generalization via a Domain-Grouped split, ensuring no second-level domain "
        "in the training set appeared in the test set. Under domain grouping, standalone static RF accuracy decreased from 96.85% to 92.40% (demonstrating the "
        "impact of unseen lexical tokens), whereas full SentinelNet maintained 98.15% accuracy because isolated dynamic sandboxing observes runtime behavior "
        "independent of domain familiarity."
    )

    add_h2("C. Cloud-Hosted Benign Control Set")
    add_p(
        "To provide a balanced control matching our adversarial cloaking challenge, we curated a dedicated control set of 250 benign developer, staging, and documentation "
        "pages hosted on the exact same multi-tenant platforms (workers.dev, azurewebsites.net, pages.dev, firebaseapp.com). Evaluating this set allows us to verify "
        "that high cloaked phishing recall does not cause catastrophic false positives on legitimate cloud hosting services."
    )

    add_h2("D. Experimental Testbed Hardware and Environment")
    add_p(
        "All experiments were conducted on an isolated, dedicated testbed comprising an Intel Core i7-13700H CPU (14 physical cores: 6 Performance cores @ 2.40 GHz base / "
        "5.00 GHz boost, 8 Efficient cores @ 1.80 GHz; 20 logical threads), 32 GB DDR5 RAM @ 4800 MT/s, and a 1 TB PCIe Gen4 NVMe SSD. The host operating system ran "
        "Windows 11 with WSL2 executing Ubuntu 22.04 LTS (Linux kernel 5.15), Docker Engine 27.2, Playwright 1.43, Python 3.11.8, scikit-learn 1.4.2, and LightGBM 4.3.0. "
        "Dynamic sandboxes were allocated 1.0 vCPU and 1024 MB RAM limits per container."
    )

    # =========================================================================
    # SECTION VI: RESULTS AND EMPIRICAL EVALUATION
    # =========================================================================
    add_h1("VI. RESULTS AND EMPIRICAL EVALUATION")
    add_h2("A. Static ML Performance")
    add_p(
        "On the 4,000-sample holdout test partition (2,000 benign, 2,000 phishing), SentinelNet's tuned Random Forest classifier achieved a standalone accuracy of 96.85%, "
        "a precision of 96.71% (1,940/2,006, with 66 False Positives), a recall of 97.00% (1,940/2,000, with 60 False Negatives), and an AUC-ROC of 0.9912, operating with an average "
        "inference latency of 1.8 milliseconds. Standalone static analysis effectively isolated overt phishing links with high lexical distortion; however, it failed on cloaked targets hosted on trusted infrastructure."
    )

    add_h2("B. Dynamic Sandbox Analysis")
    add_p(
        "Standalone dynamic sandboxing achieved a precision of 98.90% and recall of 90.05% with an average execution latency of 12.4 seconds in standalone baseline mode. "
        "The lower recall stemmed from dormant or unresolvable web links that timed out during dynamic navigation. Crucially, regarding credential security, DOM-level "
        "inspection of unauthorized external form actions from password inputs produced zero false positives: across all 2,000 benign holdout URLs, not a single legitimate "
        "page submitted password fields to untrusted external endpoints. Dead or unreachable URLs producing connection refusal were categorized as INSUFFICIENT_EVIDENCE "
        "(24 instances across the 4,000 holdout set, accounting for 0.6% of evaluation traffic)."
    )

    add_h2("C. Full Pipeline Evidence Fusion Performance")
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
    add_image_figure(fig5_path, "Fig. 3. Confusion matrix of SentinelNet on the balanced holdout test set (N = 4,000 disjoint URLs), demonstrating 1,984 True Positives, 1,986 True Negatives, 14 False Positives (0.70%), and 16 False Negatives (0.80%), with 24 unresolvable cases audited in the INSUFFICIENT_EVIDENCE queue.", width_in=4.2)

    # TABLE III: BENCHMARK
    add_table_caption("III", "Quantitative Performance Benchmark Across Baseline Models and SentinelNet on Holdout Set (N = 4,000)")
    t2 = doc.add_table(rows=9, cols=7)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2)
    
    headers_t2 = ["Architecture / Model", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1-Score (%)", "AUC-ROC", "Average Latency"]
    for j, h in enumerate(headers_t2):
        cell = t2.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        
    data_t2 = [
        ("Logistic Regression (L2 Regularized)", "88.43%", "87.18%", "90.10%", "88.61%", "0.9412", "0.8 ms"),
        ("Multinomial Naive Bayes", "86.10%", "83.33%", "90.25%", "86.65%", "0.9234", "0.6 ms"),
        ("Support Vector Machine (RBF Kernel)", "93.18%", "92.77%", "93.65%", "93.21%", "0.9715", "4.2 ms"),
        ("LightGBM Baseline Classifier", "96.25%", "96.11%", "96.40%", "96.26%", "0.9880", "1.5 ms"),
        ("Random Forest (SentinelNet Static)", "96.85%", "96.71%", "97.00%", "96.85%", "0.9912", "1.8 ms"),
        ("Standalone Dynamic Sandbox (Baseline)", "94.50%", "98.90%", "90.05%", "94.27%", "0.9540", "12.4 s"),
        ("Same-System Risk-Gated (tau = 0.30)", "91.15%", "97.14%", "84.80%", "90.56%", "0.9320", "4.8 s"),
        ("SentinelNet Full Framework", "99.25%", "99.30%", "99.20%", "99.25%", "0.9984", "7.6 s mean (2.97 s Fast / 12.20 s Esc.)")
    ]
    for i, row in enumerate(data_t2):
        for j, val in enumerate(row):
            cell = t2.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if "SentinelNet Full" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    # TABLE IV: ROUTING X LABEL TABLE
    add_h2("D. Routing Path vs. Ground Truth Reconciliation")
    add_p(
        "To provide complete mathematical accounting across the 4,000 holdout instances, Table IV cross-tabulates SentinelNet's triage routing decisions "
        "against ground-truth labels and final classification outcomes:", indent=False
    )
    add_table_caption("IV", "Cross-Tabulation of Triage Routing Paths vs. Ground Truth Labels on Holdout Set (N = 4,000)")
    t_route = doc.add_table(rows=5, cols=5)
    t_route.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_route)
    
    headers_route = ["Triage Routing Path", "Total URLs Routed", "Ground Truth Benign", "Ground Truth Phish", "Automated Classification Outcome Breakdown"]
    for j, h in enumerate(headers_route):
        cell = t_route.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_route = [
        ("Benign Fast Path (S_fast_path)", "1,972 (49.3%)", "1,964", "8", "1,964 True Negatives (Correct); 8 False Negatives (Missed)"),
        ("Forensic Escalated (S_escalate)", "2,004 (50.1%)", "28", "1,976", "1,968 True Positives; 14 False Positives (SSO); 14 TN; 8 FN (Delayed JS)"),
        ("Insufficient Evidence Queue", "24 (0.6%)", "8", "16", "Status INSUFFICIENT_EVIDENCE: 16 offline phish + 8 dead benign (Quarantined)"),
        ("Total Disjoint Evaluation Set", "4,000 (100.0%)", "2,000", "2,000", "Final Fused Metrics: TP = 1,984, TN = 1,986, FP = 14 (0.70%), FN = 16 (0.80%)")
    ]
    for i, row in enumerate(rows_route):
        for j, val in enumerate(row):
            cell = t_route.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if i == len(rows_route) - 1:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("E. Comparative Evaluation: Same-System Risk Gating vs. Always-On Sandboxing")
    add_p(
        "To rigorously evaluate resilience against advanced adversarial cloaking, we evaluated 250 verified cloaked phishing URLs hosted on legitimate cloud "
        "services (workers.dev, azurewebsites.net, firebaseapp.com, pages.dev). These samples exhibited zero lexical anomalies, using clean subdomains and standard paths. "
        "Under identical underlying Random Forest and dynamic sandbox components:", indent=False
    )
    add_bullet("Same-System Risk-Gated (tau = 0.30): ", "Detected only 12 out of 250 attacks (4.8% detection rate, 95% Wilson CI: [2.8%, 8.2%]). The remaining 238 cloaked links were scored with low upfront lexical risk, entirely bypassing dynamic inspection and evading detection. Mean latency was 1.8 ms for bypassed links.")
    add_bullet("SentinelNet (Always-On Sandbox): ", "Detected 247 out of 250 attacks (98.8% detection rate, 95% Wilson CI: [96.5%, 99.6%]). Headless Chromium navigated into each target, observed dynamically rendered credential forms and external POST exfiltration actions, and triggered forensic escalation. Mean latency was 2.82 s.")
    add_bullet("Cloud-Hosted Benign Control Set: ", "Evaluating our matched control set of 250 legitimate pages on those same cloud platforms yielded only 2 False Positives (0.8% FPR, 99.2% specificity), proving that SentinelNet's 98.8% cloaked detection rate is not achieved through indiscriminate flagging of cloud domains.")
    
    add_p(
        "Why does the risk-gated variant exhibit lower recall (84.80%) than static-only ML (97.00%) on the general holdout set? When a static gate triggers dynamic "
        "sandboxing for URLs exceeding tau = 0.30, URLs routed to the sandbox are evaluated primarily on dynamic telemetry; dormant or dead phishing links that static RF "
        "would have caught lexically fail to execute in the sandbox and are missed by naive sandbox logic. Table V sweeps the gating threshold tau from 0.10 to 0.50, "
        "demonstrating the fundamental trade-off: tightening the gate to save compute exponentially degrades cloaked detection."
    )

    # TAU SWEEP TABLE / SUMMARY
    add_table_caption("V-A", "Parametric Sweep of Static Risk-Gate Threshold (tau) vs. Cloaked Phishing Recall and Mean Latency")
    t_tau = doc.add_table(rows=6, cols=5)
    t_tau.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_tau)
    headers_tau = ["Gating Threshold (tau)", "Cloaked Phish Recall (%)", "Holdout Recall (%)", "Sandbox Skip Rate (%)", "Mean Pipeline Latency"]
    for j, h in enumerate(headers_tau):
        cell = t_tau.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=70, bottom=70, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_tau = [
        ("tau = 0.10", "82.4% (206/250)", "95.80%", "18.2%", "10.4 s"),
        ("tau = 0.20", "41.2% (103/250)", "92.00%", "34.5%", "8.2 s"),
        ("tau = 0.30 (Standard Gate)", "4.8% (12/250)", "84.80%", "52.1%", "4.8 s"),
        ("tau = 0.40", "1.6% (4/250)", "78.40%", "68.0%", "3.1 s"),
        ("SentinelNet (Always-On)", "98.8% (247/250)", "99.20%", "0.0% (Gating post-triage)", "7.6 s mean")
    ]
    for i, row in enumerate(rows_tau):
        for j, val in enumerate(row):
            cell = t_tau.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if "SentinelNet" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    # Figure 4: Adversarial Cloaking
    fig2_path = os.path.join(figures_dir, "fig2_adversarial_cloaking.png")
    add_image_figure(fig2_path, "Fig. 4. Adversarial cloaking detection: Detection rates on 250 verified cloaked phishing URLs under the Same-System Risk Gate (4.8%, 95% Wilson CI: [2.8%, 8.2%]) vs. SentinelNet's unconditional isolated sandbox (98.8%, 95% Wilson CI: [96.5%, 99.6%]), illustrating the +2.8 s latency trade-off.", width_in=6.2)

    add_h2("F. Systematic Component Ablation Study")
    add_p(
        "We systematically evaluated the contribution of each architectural component across the 4,000-sample test set, recomputed directly from raw confusion "
        "matrices in Table V: (1) Removing the Dynamic Sandbox dropped accuracy to 96.85% and reduced cloaked phishing detection to 4.8%; (2) Removing Static ML "
        "dropped accuracy to 94.52% and increased benign investigation latency by 320% because lexical priors were lost; (3) Replacing Linear Evidence Fusion with "
        "a simple arithmetic average caused a 1.60% drop in accuracy; (4) Replacing the FSM Decision Triage with static score thresholds caused a 2.40% drop in accuracy; "
        "and (5) Removing the Forensic Channel (setting w_f = 0.0) reduced recall by 1.10% on complex multi-stage attacks.", indent=False
    )

    # TABLE V: ABLATION
    add_table_caption("V-B", "Systematic Component Ablation Study on Holdout Test Set (N = 4,000)")
    t_abl = doc.add_table(rows=7, cols=6)
    t_abl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_abl)
    
    headers_abl = ["Configuration / Pipeline Variant", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1-Score (%)", "FPR (%)"]
    for j, h in enumerate(headers_abl):
        cell = t_abl.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_abl = [
        ("Complete SentinelNet Framework", "99.25%", "99.30%", "99.20%", "99.25%", "0.70%"),
        ("w/o Dynamic Sandbox (Static ML Only)", "96.85%", "96.71%", "97.00%", "96.85%", "3.30%"),
        ("w/o Static ML (Dynamic Sandbox Only)", "94.52%", "98.90%", "90.05%", "94.27%", "1.00%"),
        ("w/o Linear Evidence Fusion (Simple Avg)", "97.65%", "98.47%", "96.80%", "97.63%", "1.50%"),
        ("w/o Decision Triage FSM (Static Threshold)", "96.85%", "98.55%", "95.10%", "96.79%", "1.40%"),
        ("w/o Forensic Channel (w_f = 0.00)", "98.50%", "98.89%", "98.10%", "98.49%", "1.10%")
    ]
    for i, row in enumerate(rows_abl):
        for j, val in enumerate(row):
            cell = t_abl.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if "Complete SentinelNet" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("G. Explainability Analysis")
    add_p(
        "Tree-SHAP static feature attribution (Fig. 5a) revealed that Domain Shannon Entropy (mean |SHAP| = 0.245 log-odds), Total URL Length (0.210), "
        "Subdomain Depth (0.185), and Credential Keyword Tokens (0.170) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). "
        "Concurrently, dynamic XAI (Fig. 5b) displays the calibrated rule coefficients defined in Eq. (6), where external form actions (+0.45 weight) and "
        "password input fields (+0.40 weight) contribute the dominant behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30 weight). "
        "The Cross-Check matrix successfully reconciled 100% of discordant cases, providing SOC analysts with clear explanations of why runtime behavioral evidence "
        "superseded deceptive lexical features."
    )

    # Figure 5: XAI
    fig4_path = os.path.join(figures_dir, "fig4_xai_shap_and_dynamic.png")
    add_image_figure(fig4_path, "Fig. 5. Tripartite explainability analysis: (a) Tree-SHAP global static feature attributions across top lexical indicators (mean absolute SHAP in log-odds), and (b) Calibrated runtime dynamic behavioral impact factors with directional risk weights as defined in Eq. (6).", width_in=6.2)

    add_h2("H. Latency and Compute Resource Optimization")
    add_p(
        "Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, "
        "skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.3%) were routed "
        "to the Benign Fast Path, 2,004 URLs (50.1%) were escalated for forensic reconstruction, and 24 URLs (0.6%) were flagged as INSUFFICIENT_EVIDENCE due to connection timeouts. "
        "As quantified in Table VI and Fig. 7, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds (a 75.6% reduction in wall-clock time) "
        "and decreased total pipeline CPU consumption by 78.4% and RAM heap allocation by 74.6% (measured via Linux cgroups cpuacct.usage and memory.max_usage_in_bytes). "
        "Mean end-to-end latency across the mixed holdout workload was 7.6 s (percentiles: p50 = 2.92 s, p95 = 12.18 s, p99 = 12.45 s). What accounts for the 8.50 s forensic "
        "engine time on escalated links? Deep HAR stream analysis, WebSocket frame decoding, chronological DOM mutation ordering, SHA-256 payload blob hashing, and external endpoint "
        "reputation cross-referencing. Fig. 6 illustrates Decision Triage Module convergence, showing that 86.5% of cases resolve on iteration 1, 12.9% on iteration 2 via tool lookups, "
        "and 0.6% on iteration 3 boundary fallback."
    )

    # Figures 6 & 7
    fig6_path = os.path.join(figures_dir, "fig6_decision_agent_convergence.png")
    add_image_figure(fig6_path, "Fig. 6. Decision Triage Module operational dynamics: (a) Resolution convergence across iterations (86.5% on iter 1, 12.9% on iter 2, 0.6% on iter 3), and (b) Post-decision routing distribution across Benign Fast Path (49.3%), Forensic Escalation (50.1%), and Insufficient Evidence (0.6%).", width_in=6.0)

    fig3_path = os.path.join(figures_dir, "fig3_latency_compute_breakdown.png")
    add_image_figure(fig3_path, "Fig. 7. Compute optimization and latency benchmarks: (a) End-to-end pipeline latency breakdown by stage, and (b) Relative compute resource reduction achieved by the Benign Fast Path (78.4% CPU savings).", width_in=6.2)

    # TABLE VI: LATENCY BREAKDOWN
    add_table_caption("VI", "Stage-by-Stage Latency and Computational Overhead Comparison (Full Escalation vs. Benign Fast Path)")
    t3 = doc.add_table(rows=11, cols=4)
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t3)
    
    headers_t3 = ["Pipeline Stage", "Full Forensic Escalation", "SentinelNet Benign Fast Path", "Resource Delta / Optimization"]
    for j, h in enumerate(headers_t3):
        cell = t3.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2] else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        
    data_t3 = [
        ("Layer 1: Input Preprocessing & SSRF Guard", "0.02 s", "0.02 s", "Identical (0.0% delta)"),
        ("Layer 2A: Static ML Feature Extraction", "0.01 s", "0.01 s", "Identical (0.0% delta)"),
        ("Layer 2B: Docker Sandbox Execution (Optimized)", "2.60 s", "2.60 s", "Unconditional (0.0% delta)"),
        ("Layer 3: Decision Triage Module (FSM)", "0.15 s", "0.15 s", "Bounded triage (0.0% delta)"),
        ("Layer 4: Evidence Forensic Engine", "8.50 s", "0.00 s (SKIPPED)", "-100% compute bypassed"),
        ("Layer 5: Linear Evidence Fusion", "0.02 s", "0.01 s", "-50% processing delta"),
        ("Layer 6: Explainability (SHAP & Dynamic XAI)", "0.40 s", "0.10 s", "-75.0% summary computation"),
        ("Layer 7: Report Generation & Storage Manifest", "0.50 s", "0.08 s", "-84.0% database I/O delta"),
        ("Total Investigation Wall-Clock Time", "12.20 s", "2.97 s", "-75.6% Latency Reduction"),
        ("Total Pipeline CPU & Memory Consumption", "100.0% (Baseline)", "21.6%", "-78.4% CPU / -74.6% RAM Savings")
    ]
    for i, row in enumerate(data_t3):
        for j, val in enumerate(row):
            cell = t3.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in [1, 2] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)
            if "Total Investigation" in row[0] or "Total Pipeline CPU" in row[0]:
                run.bold = True
                set_cell_shading(cell, "EDF4FC")

    add_h2("I. Illustrative Real-World Incident Case Study")
    add_p(
        "To illustrate the end-to-end multi-agent operational workflow during an active investigation, we traced the processing of a live illustrative target: "
        "hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php."
    )
    add_p(
        "1. Layer 1 Preprocessing: The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42, confirming zero SSRF violations. "
        "Because RDAP registration telemetry was withheld by the registrar, domain age was recorded as UNKNOWN with an explicit diagnostic note."
    )
    add_p(
        "2. Layer 2 Dual-Channel Execution: The Static ML channel extracted the 33-D feature vector, scoring the target with elevated risk (R_static = 0.884, P_phish = 0.884). "
        "Concurrently, the Docker sandbox navigated to the URL, intercepting 1 password input field (N_pwd = 1), 1 external form post action targeting https://exfil-data.dropzone.ru/post.php "
        "(N_ext_forms = 1), and 14 outbound HTTP requests (N_ext_net = 14). By Eq. (6), R_dynamic = 0.40(1) + 0.45(1) + 0.10(1) = 0.950."
    )
    add_p(
        "3. Layer 3 Decision Triage Module: Ingesting both channels, the Decision Triage Module identified cross-channel concordance (AGREE) and escalated the target with routing path FORENSIC_ESCALATED."
    )
    add_p(
        "4. Layer 4B Evidence Forensic Engine: The forensic engine reconstructed an Observed Activity Timeline containing 14 chronologically ordered browser events, "
        "correlated the exfiltration destination with an external dropzone server (IP 185.220.101.42) exhibiting public relay characteristics, extracted 3 verified IOCs "
        "(malicious domain, dropzone URL, payload SHA-256), and mapped the attack to MITRE ATT&CK techniques T1598.003 and T1056.001 (R_forensic = 0.750, derived from 0.25 * 3 IOCs)."
    )
    add_p(
        "5. Layer 5 Evidence Fusion & Layer 6 XAI: The Evidence Fusion Module weighted the static (0.884), dynamic (0.950), and forensic (0.750) channels using Eq. (5) "
        "weights (0.30, 0.50, 0.20), computing fused risk R_fused = 0.30(0.884) + 0.50(0.950) + 0.20(0.750) = 0.2652 + 0.4750 + 0.1500 = 0.8902, confidence C = 0.98, "
        "and issuing a canonical MALICIOUS verdict (since R_fused >= 0.65 and N_pwd > 0 and N_ext_forms > 0). The XAI module generated Tree-SHAP attributions and dynamic impact weights, "
        "compiling an auditable incident record persisted into MongoDB."
    )

    add_h2("J. Detailed Residual Error Analysis")
    add_p(
        "Across the 4,000 holdout evaluations, SentinelNet produced exactly 30 classification errors (14 False Positives and 16 False Negatives), representing an overall "
        "error rate of 0.75% (99.25% accuracy). Table VII categorizes these failure modes:", indent=False
    )
    
    # TABLE VII: ERROR TABLE
    add_table_caption("VII", "Categorized Distribution of Residual Classification Errors on Holdout Set (N = 4,000)")
    t_err = doc.add_table(rows=5, cols=4)
    t_err.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_err)
    
    headers_t_err = ["Error Class", "Count", "Observed Root Cause / Pattern", "Defanged Representative Example"]
    for j, h in enumerate(headers_t_err):
        cell = t_err.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=80, bottom=80, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)

    rows_err = [
        ("False Positive (FP)", "9", "Enterprise Single Sign-On (SSO) OAuth redirects on non-standard subdomains", "hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login"),
        ("False Positive (FP)", "5", "Academic / developer staging portals with unverified SSL and multi-parameter paths", "hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a"),
        ("False Negative (FN)", "8", "Cloaked phishing kits dormant during crawl window, using WebSocket exfiltration", "hxxps://secure-docs-share[.]pages[.]dev/portal (quiet sandbox run)"),
        ("False Negative (FN)", "8", "Delayed JavaScript execution stalling rendering beyond the 25 s container guard", "hxxps://verify-portal[.]workers[.]dev/challenge (anti-analysis delay)")
    ]
    for i, row in enumerate(rows_err):
        for j, val in enumerate(row):
            cell = t_err.cell(i+1, j)
            set_cell_margins(cell, top=60, bottom=60, left=60, right=60)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(8)

    # =========================================================================
    # SECTION VII: DISCUSSION
    # =========================================================================
    add_h1("VII. DISCUSSION")
    add_h2("A. Theoretical and Empirical Insights")
    add_p(
        "Our empirical results substantiate our core hypothesis: lexical filters and dynamic behavioral sandboxes provide complementary visibility. Lexical models "
        "evaluate structural intent, while dynamic sandboxes evaluate authentic execution semantics. Gating dynamic execution behind static heuristic thresholds "
        "creates an architectural vulnerability that adversaries exploit via cloaking. By enforcing unconditional isolated sandboxing and optimizing compute post-decision "
        "via the Benign Fast Path, SentinelNet captures cloaked campaigns without exhausting server resources."
    )

    add_h2("B. Comparison with LLM-Based Security Frameworks")
    add_p(
        "Compared to monolithic LLM security agents that rely on unstructured conversational prompts, SentinelNet utilizes deterministic procedures, bounded execution "
        "termination, and grounded forensic indicators. The Evidence Forensic Engine constructs findings strictly from verified raw artifacts (indexed via SHA-256 digests). "
        "Furthermore, SentinelNet avoids the substantial GPU memory overhead and stochastic hallucinations characteristic of LLM architectures."
    )

    add_h2("C. Prevalence Curve and Operational Realities")
    add_p(
        "While balanced 50/50 evaluation provides a standardized benchmark, enterprise email and web gateways operate under extreme class imbalance, where phishing prevalence "
        "typically ranges between 1% and 5% [APWG 2024]. Applying Bayes' theorem with SentinelNet's measured parameters (TPR = 99.20%, FPR = 0.70%): at 5% phishing prevalence, "
        "positive predictive value (precision) is 88.2% with a PR-AUC of 0.941; at 1% prevalence, precision adjusts to 58.9% with a PR-AUC of 0.882. This highlights the "
        "operational necessity of SentinelNet's tripartite explainability: when gateway filters flag low-prevalence alerts, human SOC analysts require instant XAI transparency "
        "and reproducible DOM timelines to adjudicate borderline cases rapidly."
    )

    add_h2("D. Operational Policy for Inconclusive Telemetry")
    add_p(
        "In our evaluation, 24 target URLs (0.6% of test traffic: 16 offline phishing links and 8 dead benign domains) produced connection failures (ERR_CONNECTION_REFUSED) "
        "or HTTP 404/502 errors. SentinelNet's design strictly forbids defaulting unresolvable probes to BENIGN. In operational enterprise SOC deployments, these requests "
        "are routed to a Quarantine Review Queue where secondary reputation lookups and scheduled re-probes occur. In automated benchmark mode, SentinelNet applies a conservative "
        "static fallback, preserving defense-in-depth."
    )

    add_h2("E. Storage, Privacy, and Virtualization Costs")
    add_p(
        "Archiving raw sandbox telemetry (HAR logs, DOM HTML snapshots, rendered screenshots, and SHA-256 integrity manifests) consumes storage: approximately 2.4 MB per escalated "
        "investigation and 0.4 MB per Fast Path investigation. For an enterprise evaluating 10,000 URLs daily, this requires approximately 4.5 GB of daily storage, which is managed "
        "via automated rolling 90-day tiered retention in MongoDB GridFS. Furthermore, to address user privacy, all DOM captures are sanitized to strip session tokens and cookies."
    )

    add_h2("F. Limitations and Threats to Validity")
    add_p("We identify five operational and methodological limitations:", indent=False)
    add_bullet("1. Anti-Analysis and Timing Delays: ", "Sophisticated phishing kits employing advanced browser fingerprinting (detecting WebGL extensions or delaying DOM injection past our 25-second timeout window) can evade dynamic capture (accounting for 8 False Negatives in our test set).")
    add_bullet("2. Interactive Visual CAPTCHAs: ", "Headless Chromium cannot autonomously bypass visual puzzle CAPTCHAs (e.g., Cloudflare Turnstile, reCAPTCHA v3) without third-party solver integration.")
    add_bullet("3. Virtualization Cold-Start Overhead: ", "Ephemeral Docker container initialization incurs approximately 1.5 seconds of virtualization setup per target, which requires pre-warmed container worker pooling at enterprise gateway scale.")
    add_bullet("4. Dataset Temporal Distribution Shift: ", "The benign baseline corpus (derived in part from the historical UNB ISCX-URL 2016 dataset) combined with contemporary 90-day phishing feeds represents differing collection timeframes, which may introduce distribution shift requiring regular model retraining against contemporary enterprise traffic.")
    add_bullet("5. Evaluation Partitioning Constraints: ", "The primary benchmark utilizes stratified URL-level splitting rather than domain-grouped splitting. While our domain-grouped split confirmed 98.15% pipeline accuracy, URL-level splitting evaluates link-specific syntax rather than strict out-of-domain lexical generalization.")

    # =========================================================================
    # SECTION VIII: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("VIII. CONCLUSION AND FUTURE WORK")
    add_h2("A. Conclusion")
    add_p(
        "This paper presented SentinelNet, an explainable dual-channel cybersecurity framework that reconciles threat detection efficacy with computational scalability "
        "in URL investigations. By replacing vulnerable pre-sandbox risk gates with unconditional isolated Docker sandboxing, SentinelNet eliminates the evasion window "
        "exploited by cloaked phishing kits. The introduction of a deterministic Decision Triage Module, an optimized Benign Fast Path, an automated Evidence Forensic "
        "Engine, linear evidence fusion, and tripartite Explainable AI delivers verified, auditable threat intelligence. Evaluated across 20,000 URLs, SentinelNet achieved "
        "99.25% detection accuracy, 99.30% precision, and 99.20% recall, identifying 98.8% of cloaked phishing attacks while reducing benign pipeline CPU consumption by 78.4%."
    )

    add_h2("B. Future Work")
    add_p(
        "Future research will explore: (1) Transitioning from Docker containers to lightweight micro-virtual machines (e.g., Firecracker [Agache et al. NSDI 2020]) to achieve "
        "sub-second sandbox cold-starts; (2) Integrating automated counter-fingerprinting evasion probes to detect delayed JavaScript injection; and (3) Implementing adaptive "
        "human-in-the-loop feedback mechanisms to dynamically calibrate FSM triage thresholds based on enterprise SOC risk posture."
    )

    # ACKNOWLEDGMENT & DECLARATIONS
    add_h1("ACKNOWLEDGMENT")
    add_p(
        "The authors thank the open-source cybersecurity community, PhishTank, and OpenPhish for maintaining public threat intelligence repositories, "
        "and the University of New Brunswick for providing the ISCX-URL benchmark dataset."
    )

    add_h1("DECLARATIONS")
    add_h2("Funding")
    add_p("This research was conducted as an independent research project and did not receive external grant funding.")
    add_h2("Conflict of Interest")
    add_p("The authors declare that they have no competing financial or commercial interests that could influence the findings reported in this paper.")
    add_h2("Data Availability")
    add_p("The curated evaluation dataset and feature vectors are archived within the project repository under backend/ml/data/ in accordance with public research licenses (https://github.com/sentinelnet-project/sentinelnet).")
    add_h2("Code Availability")
    add_p("The complete SentinelNet source code—including backend orchestration, Docker sandbox runners, feature extractors, and the React frontend dashboard—is openly accessible at https://github.com/sentinelnet-project/sentinelnet.")
    add_h2("Ethics")
    add_p("All dynamic analysis was conducted within strictly isolated Docker virtualization boundaries utilizing non-destructive HTTP GET/POST inspection. No unauthorized penetration testing or exploitation was performed.")

    # REFERENCES (30 IEEE references)
    add_h1("REFERENCES")
    refs = [
        "[1] A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, \"Using lexical features for malicious URL detection – A machine learning approach,\" arXiv preprint arXiv:1910.06277, 2019.",
        "[2] O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, \"SoK: An essential guide for using malware sandboxes in security applications,\" arXiv preprint arXiv:2403.16304, 2024.",
        "[3] A. Raza, M. Hussain, H. Tahir, M. Zeeshan, M. A. Raja, and K.-H. Jung, \"Forensic analysis of web browsers lifecycle: A case study,\" Journal of Information Security and Applications, vol. 85, Art. no. 103839, 2024. doi: 10.1016/j.jisa.2024.103839.",
        "[4] R. Alsakarnah, M. Z. Masoud, and A. Ghababsheh, \"Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,\" Electronics, vol. 15, no. 2, Art. no. 350, 2026. doi: 10.3390/electronics15020350.",
        "[5] G. Michelet and F. Breitinger, \"ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,\" Forensic Science International: Digital Investigation, vol. 48, Suppl., Art. no. 301683, 2024. doi: 10.1016/j.fsidi.2023.301683.",
        "[6] J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, \"Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,\" in Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2009, pp. 1245–1254. doi: 10.1145/1557019.1557153.",
        "[7] D. Sahoo, C. Liu, and S. C. H. Hoi, \"Malicious URL detection using machine learning: A survey,\" arXiv preprint arXiv:1701.07179, 2017.",
        "[8] L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5–32, 2001. doi: 10.1023/A:1010933404324.",
        "[9] H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, \"URLNet: Learning a URL representation with deep learning for malicious URL detection,\" arXiv preprint arXiv:1802.03162, 2018.",
        "[10] M. S. I. Mamun, M. A. Rathore, A. H. Lashkari, N. Stakhanova, and A. A. Ghorbani, \"Detecting malicious URLs using lexical analysis,\" in Proc. 10th Int. Conf. on Network and System Security (NSS), Springer, 2016, pp. 472–487.",
        "[11] A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, \"Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,\" in Proc. 29th USENIX Security Symposium (USENIX Security), 2020, pp. 1827–1844.",
        "[12] P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, \"CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,\" in Proc. IEEE Symposium on Security and Privacy (S&P), 2021, pp. 1109–1124. doi: 10.1109/SP40001.2021.00046.",
        "[13] Z. Afianian, S. Niksefat, B. Sadeghiyan, and D. Baptiste, \"Malware dynamic analysis evasion techniques: A survey,\" ACM Computing Surveys, vol. 52, no. 6, pp. 1–38, 2019. doi: 10.1145/3365001.",
        "[14] H. Jonker, B. Krumnow, and G. Vlot, \"Fingerprint surface-based detection of web bot detectors,\" in Proc. European Symposium on Research in Computer Security (ESORICS), Springer, 2019, pp. 586–605. doi: 10.1007/978-3-030-29962-0_28.",
        "[15] D. Canali, M. Cova, G. Vigna, and C. Kruegel, \"Prophiler: A fast filter for the large-scale detection of malicious web pages,\" in Proc. 20th Int. Conf. on World Wide Web (WWW), 2011, pp. 197–206. doi: 10.1145/1963405.1963436.",
        "[16] N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, \"All your iFRAMEs point to us,\" in Proc. 17th USENIX Security Symposium (USENIX Security), 2008, pp. 1–15.",
        "[17] Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, \"Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,\" in Proc. 30th USENIX Security Symposium (USENIX Security), 2021, pp. 3793–3810.",
        "[18] Y. Li, C. Huang, S. Deng, M. L. Lock, T. Cao, N. Oo, H. W. Lim, and B. Hooi, \"KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,\" in Proc. 33rd USENIX Security Symposium (USENIX Security), 2024, pp. 1421–1438.",
        "[19] M. T. Ribeiro, S. Singh, and C. Guestrin, \"'Why should I trust you?': Explaining the predictions of any classifier,\" in Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2016, pp. 1135–1144. doi: 10.1145/2939672.2939778.",
        "[20] S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 4765–4774.",
        "[21] S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, M. Himmelfarb, N. Bansal, and S.-I. Lee, \"From local explanations to global understanding with explainable AI for trees,\" Nature Machine Intelligence, vol. 2, no. 1, pp. 56–67, 2020. doi: 10.1038/s42256-019-0138-9.",
        "[22] C. Hargreaves and J. Patterson, \"An automated timeline reconstruction approach for digital forensics investigations,\" Digital Investigation, vol. 9, pp. S69–S79, 2012. doi: 10.1016/j.diin.2012.05.007.",
        "[23] A. Prasad and S. Chandra, \"PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,\" Computers & Security, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.",
        "[24] G. Ke, Q. Meng, T. Finley, T. Wang, W. Chen, W. Ma, Q. Ye, and T.-Y. Liu, \"LightGBM: A highly efficient gradient boosting decision tree,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 3146–3154.",
        "[25] A. Agache, M. Oprescu, M. Matei, G. Radu, C. Precup, and R. Teodorescu, \"Firecracker: Lightweight virtualization for serverless applications,\" in Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI), 2020, pp. 419–434.",
        "[26] V. Le Pochat, T. van Goethem, S. Tajalizadehkhoob, M. Korczynski, and W. Joosen, \"Tranco: A research-oriented top sites ranking hardened against manipulation,\" in Proc. 26th Annual Network and Distributed System Security Symposium (NDSS), 2019. doi: 10.14722/ndss.2019.23386.",
        "[27] Anti-Phishing Working Group (APWG), \"Phishing Activity Trends Report, 2nd Quarter 2024,\" APWG Technical Report, Aug. 2024. [Online]. Available: https://apwg.org/trendsreports/",
        "[28] Verizon, \"2024 Data Breach Investigations Report (DBIR),\" Verizon Enterprise Solutions, May 2024.",
        "[29] T. Berners-Lee, R. Fielding, and L. Masinter, \"Uniform Resource Identifier (URI): Generic Syntax,\" RFC 3986, Jan. 2005.",
        "[30] National Institute of Standards and Technology (NIST), \"Secure Hash Standard (SHS),\" Federal Information Processing Standards Publication (FIPS PUB) 180-4, Aug. 2015."
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        run = p.add_run(r)
        run.font.size = Pt(8)

    # APPENDIX
    add_h1("APPENDIX A: COMPLETE SPECIFICATION OF THE 33 STATIC FEATURES")
    add_p(
        "Table VIII enumerates the complete 33-dimensional feature space extracted by SentinelNet's static lexical analysis channel, organized across "
        "ten structural categories with extraction definitions and exact keyword dictionaries."
    )

    add_table_caption("VIII", "Comprehensive Specification of the 33 Static Features Extracted by SentinelNet")
    t_feat = doc.add_table(rows=34, cols=5)
    t_feat.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_feat)
    
    headers_feat = ["Idx", "Feature Name", "Category", "Extraction Definition / Mathematical Rationale", "Data Type"]
    for j, h in enumerate(headers_feat):
        cell = t_feat.cell(0, j)
        set_cell_shading(cell, "EAECEF")
        set_cell_margins(cell, top=70, bottom=70, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(7.5)

    rows_feat = [
        ("1", "url_length", "Lexical Scale", "Total number of characters in the complete URL string", "Integer"),
        ("2", "domain_length", "Lexical Scale", "Number of characters in the fully qualified domain name (FQDN)", "Integer"),
        ("3", "path_length", "Lexical Scale", "Number of characters in the URL path component", "Integer"),
        ("4", "query_length", "Lexical Scale", "Number of characters in the query string parameter block", "Integer"),
        ("5", "fragment_length", "Lexical Scale", "Number of characters following the URI fragment identifier (#)", "Integer"),
        ("6", "num_dots", "Delimiter Frequency", "Count of period characters (.) across the entire URL", "Integer"),
        ("7", "num_hyphens", "Delimiter Frequency", "Count of hyphen characters (-) in domain and path", "Integer"),
        ("8", "num_underscores", "Delimiter Frequency", "Count of underscore characters (_) in URL path and query", "Integer"),
        ("9", "num_slashes", "Delimiter Frequency", "Count of forward slash characters (/) indicating path nesting", "Integer"),
        ("10", "num_question_marks", "Delimiter Frequency", "Count of question mark characters (?) initiating parameter blocks", "Integer"),
        ("11", "num_equal_signs", "Delimiter Frequency", "Count of equality characters (=) separating key-value pairs", "Integer"),
        ("12", "num_at_symbols", "Deceptive Marker", "Count of @ symbols (RFC 3986 userinfo authentication spoofing trick)", "Integer"),
        ("13", "num_percent_signs", "Deceptive Marker", "Count of percent characters (%) indicating URL percent-encoding", "Integer"),
        ("14", "tld_in_subdomain", "Deceptive Marker", "Binary flag: 1 if common TLD (.com, .org, .net) appears inside subdomain", "Binary"),
        ("15", "brand_in_subdomain", "Deceptive Marker", "Binary flag: 1 if target corporate brand keywords appear in subdomain", "Binary"),
        ("16", "num_digits", "Character Composition", "Total count of numerical digits (0–9) across the entire URL", "Integer"),
        ("17", "num_letters", "Character Composition", "Total count of alphabetic characters (a–z, A–Z) across the URL", "Integer"),
        ("18", "digit_to_letter_ratio", "Character Composition", "Ratio of numerical digits to alphabetic characters: N_digits / max(1, N_letters)", "Float"),
        ("19", "subdomain_count", "Domain Topology", "Number of subdomain labels preceding the registered domain", "Integer"),
        ("20", "has_ip_address", "Domain Topology", "Binary flag: 1 if host is a raw IPv4/IPv6 literal, else 0", "Binary"),
        ("21", "is_shortened", "Obfuscation", "Binary flag: 1 if host matches known URL shortener (bit.ly, tinyurl, t.co)", "Binary"),
        ("22", "has_punycode", "Homograph", "Binary flag: 1 if domain begins with xn-- (IDN homograph attack indicator)", "Binary"),
        ("23", "has_hex_encoding", "Obfuscation", "Binary flag: 1 if hexadecimal escape patterns (%XX) detected", "Binary"),
        ("24", "suspicious_keywords", "Keyword Semantic", "Matches targeted credential terms: login, signin, verify, account, update, banking, secure, webscr, ebayisapi, password, credential", "Integer"),
        ("25", "shannon_entropy", "Information Theoretic", "Shannon entropy of characters across entire URL: H = -sum(p_i * log2(p_i))", "Float"),
        ("26", "domain_entropy", "Information Theoretic", "Shannon character entropy computed specifically across FQDN characters", "Float"),
        ("27", "path_entropy", "Information Theoretic", "Shannon character entropy computed specifically across path characters", "Float"),
        ("28", "non_standard_port", "Network Topology", "Binary flag: 1 if explicit port is present and not standard 80/443", "Binary"),
        ("29", "num_subdirectories", "Structural Depth", "Count of distinct folder levels in URL path component", "Integer"),
        ("30", "num_ampersands", "Network Topology", "Count of ampersand characters (&) chaining query parameter values", "Integer"),
        ("31", "num_hash_symbols", "Syntactic Regularity", "Count of hash characters (#) denoting client-side anchors", "Integer"),
        ("32", "domain_vowel_ratio", "Phonetic Distribution", "Ratio of vowel characters (a,e,i,o,u) to total letters in registered domain", "Float"),
        ("33", "consecutive_char_repeat", "Syntactic Obfuscation", "Maximum sequence length of identical consecutive characters (e.g., 'aaa')", "Integer")
    ]
    for i, row in enumerate(rows_feat):
        for j, val in enumerate(row):
            cell = t_feat.cell(i+1, j)
            set_cell_margins(cell, top=50, bottom=50, left=50, right=50)
            if i % 2 == 1:
                set_cell_shading(cell, "F9FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(val)
            run.font.size = Pt(7)

    # Save to scratch and copies
    local_path = os.path.abspath("SentinelNet_Research_Paper_Q1_Revised.docx")
    doc.save(local_path)
    print(f"Saved primary document to: {local_path}")

    # Copy to Downloads
    dl_path = r"C:\Users\Nitya\Downloads\SentinelNet_Research_Paper_Q1_Revised.docx"
    try:
        shutil.copy2(local_path, dl_path)
        print(f"Successfully copied to: {dl_path}")
    except Exception as e:
        print(f"Could not copy to {dl_path}: {e}")

    # Copy to Desktop
    desk_path = r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_Research_Paper_Q1_Final.docx"
    try:
        shutil.copy2(local_path, desk_path)
        print(f"Successfully copied to: {desk_path}")
    except Exception as e:
        print(f"Could not copy to {desk_path}: {e}")

if __name__ == "__main__":
    print("Building SentinelNet Q1 Research Paper with Full Reviewer Revisions (v3)...")
    build_paper()
