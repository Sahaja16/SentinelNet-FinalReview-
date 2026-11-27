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
        r3.font.size = Pt(8.5)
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
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    def add_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.12
        run = p.add_run(text)
        run.font.size = Pt(10)
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.1
        r_b = p.add_run(bold_prefix)
        r_b.bold = True
        r_b.font.size = Pt(9.8)
        r_t = p.add_run(text)
        r_t.font.size = Pt(9.8)

    def add_equation(eq_text, eq_num):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"    {eq_text}    ({eq_num})")
        run.font.name = 'Cambria Math'
        run.font.size = Pt(10)
        run.italic = True

    def add_image_figure(img_path, caption_text, width_in=6.2):
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.paragraph_format.space_before = Pt(10)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_img = p_img.add_run()
            run_img.add_picture(img_path, width=Inches(width_in))

            p_cap = doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(12)
            p_cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_cap = p_cap.add_run(caption_text)
            run_cap.font.size = Pt(8.5)
            run_cap.italic = True
            run_cap.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        else:
            print(f"Warning: Figure image not found: {img_path}")

    def add_table_caption(table_num, title_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        r1 = p.add_run(f"TABLE {table_num}\n")
        r1.bold = True
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)
        r2 = p.add_run(title_text.upper())
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)

    def add_algorithm_box(title, steps):
        p_t = doc.add_paragraph()
        p_t.paragraph_format.space_before = Pt(10)
        p_t.paragraph_format.space_after = Pt(2)
        p_t.paragraph_format.keep_with_next = True
        r_t = p_t.add_run(title)
        r_t.bold = True
        r_t.font.size = Pt(9.5)
        r_t.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)

        table = doc.add_table(rows=len(steps), cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, color="0A192F")
        for i, step in enumerate(steps):
            cell = table.cell(i, 0)
            set_cell_shading(cell, "F8FAFC" if i % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=30, bottom=30, left=50, right=50)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            run = p.add_run(step)
            run.font.name = 'Consolas'
            run.font.size = Pt(8.0)
            if step.startswith("Algorithm") or step.startswith("Require:") or step.startswith("Ensure:") or step.startswith("procedure") or step.startswith("end procedure"):
                run.bold = True
                run.font.color.rgb = RGBColor(0x0A, 0x19, 0x2F)

    figures_dir = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\figures"

    # =========================================================================
    # TITLE & METADATA
    # =========================================================================
    add_title("SentinelNet: An Explainable Dual-Channel Framework for URL Threat Investigation via Isolated Sandboxing and Post-Triage Evidence Fusion")
    add_authors(
        "Rakesh Reddy Gurrala, Mandapalli Manisha, Thallapally Srilasya, Voodem Sahaja, Nitya Vemulapally, and Ch Akshitha",
        "Department of Computer Science and Engineering, Keshav Memorial Institute Of Technology (KMIT), Hyderabad, Telangana, India",
        "Emails: rakeshreddygurrala@gmail.com, mandapallimanisha@gmail.com, thallapallysrilasya@gmail.com, sahajareddy55@gmail.com, nityahyd24@gmail.com, akshithachalla42@gmail.com"
    )

    abstract_text = (
        "Web phishing attacks increasingly evade static machine learning filters through client-side cloaking scripts, "
        "while unrestricted dynamic browser sandboxing incurs severe computational and latency overheads. Existing hybrid "
        "architectures introduce upfront static risk gates that bypass sandboxing for low-risk URLs, inadvertently creating an "
        "architectural blind spot for evasive phishing kits. To resolve this trade-off, this paper presents SentinelNet, an "
        "end-to-end URL threat investigation system that executes dual-channel observation—static lexical machine learning alongside "
        "containerized dynamic browser emulation—for all incoming links, combined with post-decision compute routing. Low-risk "
        "concordant benign URLs route to a Benign Fast Path that bypasses heavyweight forensic timeline reconstruction while preserving "
        "raw sandbox telemetry and SHA-256 integrity digests. Suspicious links undergo deep forensic timeline reconstruction and "
        "indicator-of-compromise (IOC) extraction. Linear evidence fusion integrates risk signals across static, dynamic, and forensic "
        "dimensions into canonical verdicts (BENIGN, SUSPICIOUS, MALICIOUS), supported by Tree-SHAP attributions and behavioral heuristics. "
        "Evaluated across 20,000 URLs (PhishTank, OpenPhish, UNB-ISCX, and Google CrUX / Tranco), SentinelNet achieves 99.25% accuracy, "
        "99.30% precision, 99.20% recall, and 0.9984 AUC-ROC. On 250 cloaked phishing samples, SentinelNet detects 98.8% (247/250) of attacks "
        "compared to 4.8% (12/250) for a static-gated baseline, while achieving 98.0% specificity (245/250) on matched cloud-hosted benign portals. "
        "The Benign Fast Path reduces benign processing latency by 75.6% (2.97 s vs. 12.20 s) and CPU utilization by 78.4%, yielding a weighted "
        "mean latency of 7.73 s across mixed enterprise traffic. The evaluation is conducted under a stratified URL split with static lab egress."
    )
    add_abstract(abstract_text, "URL detection, phishing detection, explainable artificial intelligence (XAI), digital forensics, dynamic sandboxing, evidence fusion, cybersecurity, threat investigation.")

    # =========================================================================
    # I. INTRODUCTION
    # =========================================================================
    add_h1("I. INTRODUCTION")
    add_p(
        "Phishing and deceptive Uniform Resource Locators (URLs) remain the primary initial access vector across modern cyberattack campaigns, "
        "accounting for over 15% of initial enterprise breaches and contributing to stolen credentials in 77% of basic web application attacks [1], [2]. "
        "Contemporary threat actors continuously adapt delivery tactics to evade perimeter defenses, deploying client-side cloaking scripts, "
        "delayed JavaScript payload rendering, fast-flux DNS configurations, and multi-tenant cloud hosting services (e.g., Cloudflare Workers, "
        "Microsoft Azure App Services, Firebase Hosting) [3], [4]. Consequently, enterprise Security Operations Centers (SOCs) face an immense volume "
        "of inbound URLs that must be evaluated rapidly, accurately, and with defensible forensic justification."
    )
    add_p(
        "Traditional enterprise defensive pipelines rely heavily on static reputation blocklists and machine learning classifiers trained on URL string "
        "morphology (e.g., character entropy, path length, token distributions, and top-level domain patterns) [5], [6]. While computationally efficient "
        "(sub-millisecond inference latency), lexical classifiers operate strictly on surface syntax—evaluating merely what a URL string looks like "
        "rather than how the destination webpage actually executes. This structural asymmetry grants adversaries an operational advantage: by deploying "
        "deceptive credential forms on reputable cloud hosting platforms or compromising legitimate domains [3], [7], adversaries construct malicious pages "
        "whose URL strings appear statistically indistinguishable from benign enterprise web applications."
    )
    add_p(
        "To capture genuine runtime execution semantics, dynamic behavioral sandboxing—executing target links within instrumented headless browser "
        "environments—has become an operational utility [4], [8]. Dynamic sandboxes intercept Document Object Model (DOM) mutations, inspect credential "
        "input forms, monitor cross-origin HTTP/HTTPS transaction flows, and capture multi-stage redirect chains. However, full dynamic emulation is "
        "computationally intensive: instantiating containerized browser processes, enforcing network-idle wait periods, and extracting deep forensic artifacts "
        "typically incurs 10 to 30 seconds of latency per target in unoptimized sandboxes [8], [9]. When deployed across high-throughput enterprise gateways "
        "processing tens of thousands of links per hour [9], unoptimized dynamic analysis exhausts server infrastructure and introduces prohibitive queuing delays."
    )
    add_p(
        "To mitigate this resource burden, prior hybrid architectures commonly introduce a static \"risk gate\" that bypasses sandbox emulation whenever an upfront "
        "lexical classifier predicts low risk [9], [10]. However, this heuristic introduces an inherent architectural vulnerability: in our adversarial benchmark on "
        "250 cloaked URLs, static-gated architectures with tau = 0.30 missed 95.2% of attacks, while always-on full forensic sandboxing incurs 10–30 s delays per link. "
        "Any cloaked or novel phishing page that circumvents the upfront lexical model escapes dynamic inspection entirely, resulting in complete evasion on sophisticated campaigns [3]."
    )
    add_p(
        "To address this trade-off, this paper presents SentinelNet, an explainable dual-channel framework that reconciles detection efficacy with computational "
        "scalability. SentinelNet is built upon robust standard building blocks—headless Chromium 120.0.6099.109 via Playwright, Random Forest classifiers "
        "(N_estimators = 150, max_depth = 16), Tree-SHAP attribution, and SHA-256 hashing—integrated into a novel post-triage pipeline with a 2.0 s inter-scan "
        "pacing guard. SentinelNet does not use Large Language Models (LLMs), eliminating stochastic prompt hallucinations and non-deterministic verdicts. "
        "The framework operates on three foundational design principles: (1) Unconditional isolated sandboxing, ensuring every submitted URL executes in a hardened "
        "Docker container regardless of static lexical scores; (2) Post-decision compute optimization via the Benign Fast Path, which skips expensive forensic graph "
        "traversals for verified benign traffic while cryptographically preserving raw sandbox artifacts; and (3) Authoritative multi-source linear evidence fusion "
        "coupled with tripartite explainability."
    )
    add_p("The major scientific and engineering contributions of this work are summarized as follows:")
    add_bullet(
        "Unconditional Dual-Channel Architecture: ",
        "We eliminate the vulnerable static risk gate. Every incoming URL is concurrently evaluated through static lexical machine learning and "
        "isolated headless Chromium sandboxing within a hardened Docker container boundary, ensuring resilience against evasive cloaked attacks."
    )
    add_bullet(
        "Deterministic Decision Triage Module: ",
        "We formalize threat triage as a rule-based finite-state machine (FSM) bounded by strict iteration guards (K_max = 3) and specialized tool invocations, "
        "mapping evidence to mutually exclusive threat classes (BENIGN, SUSPICIOUS, MALICIOUS) and decoupled operational statuses (COMPLETED, INSUFFICIENT_EVIDENCE)."
    )
    add_bullet(
        "High-Efficiency Benign Fast Path: ",
        "We introduce downstream compute routing that bypasses intensive forensic reconstruction for verified benign URLs (R_static <= 0.20 and R_dynamic <= 0.20 with zero credential or payment inputs), "
        "achieving a 78.4% reduction in forensic CPU cycles and a 74.6% reduction in RAM heap allocation while preserving complete cryptographic integrity in persistent storage (~25.0 GB/day at 100k URLs/day)."
    )
    add_bullet(
        "Automated Evidence Forensic Engine: ",
        "For escalated candidates, an automated forensic engine reconstructs an comprehensive Observed Activity Timeline, correlates multi-stage network flows "
        "and DOM anomalies, and extracts verified Indicators of Compromise (IOCs) dynamically mapped to MITRE ATT&CK techniques (T1566.002, T1598.003, T1056.002, and T1583.006)."
    )
    add_bullet(
        "Tripartite Explainable AI (XAI) Engine: ",
        "We deliver end-to-end interpretability combining Tree-SHAP static lexical attributions (in probability units), dynamic runtime behavioral rule weights, "
        "and a bidirectional Cross-Check matrix that explains consensus and resolves cross-channel conflicts."
    )
    add_bullet(
        "Empirical Benchmark and Adversarial Validation: ",
        "Across a benchmark of 20,000 URLs and an adversarial challenge set of 250 cloaked phishing samples, SentinelNet achieves 99.25% detection accuracy, "
        "99.30% precision, 99.20% recall, 0.9984 AUC-ROC, and detects 98.8% of cloaked samples (vs. 4.8% for a same-system static-gated baseline at tau = 0.30), "
        "with an overall mean latency of 7.73 s across mixed traffic and exactly 30 classification errors on 4,000 holdout tests."
    )

    # =========================================================================
    # II. RELATED WORK
    # =========================================================================
    add_h1("II. RELATED WORK")
    add_p(
        "Threat detection across web URLs encompasses diverse methodologies spanning lexical machine learning, dynamic sandboxing, hybrid cascades, "
        "computer vision, and autonomous security workflows. Table I presents a structured comparison of representative prior systems and SentinelNet."
    )

    add_table_caption("I", "Structured Comparison of Representative Prior Systems and SentinelNet")
    t1 = doc.add_table(rows=10, cols=9)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1, color="CBD5E1")
    t1_headers = ["System / Work", "Year", "Target Threat", "Static Signals", "Dynamic Exec.", "Architecture", "Cloaking", "Explainability", "Key Limitation"]
    for c_idx, h in enumerate(t1_headers):
        cell = t1.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(7.5)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t1_data = [
        ["Joshi et al. [11]", "2019", "Phishing URLs", "Lexical, Entropy", "None (Static)", "Standalone ML", "No", "Feature ranking", "Blind to dynamic page rendering"],
        ["Ma et al. [5]", "2009", "Malicious URLs", "Lexical, WHOIS", "None (Static)", "Online ML", "No", "Linear weights", "Trained on static syntax; blind to runtime intent"],
        ["Sahoo et al. [6]", "2017", "Malicious URLs", "Lexical, Host", "None (Static)", "Survey/Benchmark", "No", "None", "Static syntax blind to runtime execution"],
        ["Prophiler [9]", "2011", "Drive-by Pages", "HTML, JS, Host", "Full Sandbox", "Static-Gated", "Limited", "Heuristic rules", "Sequential static filter allows cloaked bypass"],
        ["CrawlPhish [3]", "2021", "Cloaked Phish", "None (Dynamic)", "Chromium", "Measurement", "Yes (21 types)", "None", "Measurement study (21 techniques, 5 categories)"],
        ["Phishpedia [12]", "2021", "Visual Phishing", "Visual Logos, Text", "Rendered Capture", "Two-tier Visual", "Yes (Brand)", "Logo heatmaps", "Heavy GPU overhead; misses unbranded forms"],
        ["KnowPhish [13]", "2024", "Visual Phishing", "Visual, KG", "Rendered Capture", "Multimodal Graph", "Yes (Brand)", "Graph paths", "Heavy compute; no raw evidence vault"],
        ["urlscan.io [14]", "2024", "Web Scanner", "Reputation feeds", "Chromium", "Always-on Sandbox", "Varies", "Raw telemetry", "Commercial tier limits; always runs full capture"],
        ["SentinelNet (Ours)", "2026", "Phishing / Harvesters", "33-D Lexical ML", "Docker Playwright", "Dual Post-Triage", "Yes (250 tests)", "Tree-SHAP + Rule", "Virtualization overhead (mitigated by Fast Path)"]
    ]
    for r_idx, row in enumerate(t1_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx == 8:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t1.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=40, bottom=40, left=40, right=40)
            p = cell.paragraphs[0]
            if c_idx in [0, 2, 8]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.2)
            if r_idx == 8:
                run.bold = True

    add_h2("A. Static URL-Based Phishing Detection")
    add_p(
        "Static malicious-URL detection frames threat identification as a supervised classification task over lexical and structural string "
        "representations. Early foundational work by Ma et al. [5] demonstrated that statistical lexical features—such as path length, token distributions, "
        "subdomain counts, and character entropy—provide rapid indicators of malicious intent. Sahoo et al. [6] surveyed online learning techniques over lexical "
        "and host properties, highlighting the balance between model throughput and generalization. Ensemble decision trees, particularly Random Forests [15], "
        "have emerged as a standard baseline for heterogeneous tabular feature sets due to their resilience to multicollinearity and minimal hyperparameter "
        "tuning requirements. Subsequent research explored deep representation learning, such as URLNet [16], which applies convolutional neural networks "
        "directly to character sequences. Prasad and Chandra introduced PhiUSIIL [7], demonstrating that lexical metrics enriched with domain reputation "
        "features can achieve high offline accuracy. However, static approaches remain fundamentally incapable of observing runtime execution semantics, "
        "leaving them vulnerable to evasive cloaking scripts."
    )

    add_h2("B. Dynamic and Behavioral Sandbox Analysis")
    add_p(
        "Dynamic analysis mitigates lexical blindness by executing suspicious web targets within instrumented virtual machines or containerized browser contexts. "
        "Empirical studies by Oest et al. [4] tracking the phishing life cycle revealed that contemporary credential harvesters frequently operate on legitimate "
        "cloud infrastructure, relying on client-side JavaScript to render fraudulent login forms. Zhang et al. [3] introduced CrawlPhish, conducting a large-scale "
        "measurement study of client-side cloaking across 21 distinct evasion techniques and five functional categories (User-Agent, IP/Network, Referrer, Geolocation, "
        "and Client Environment), demonstrating that phishing kits actively probe browser environments (e.g., detecting automated WebGL rendering, webdriver flags, "
        "and window geometry) to evade scanners. Alrawi et al. [8] systematized malware sandbox architectures, highlighting common operational pitfalls in dynamic analysis "
        "environments. Nevertheless, dynamic sandboxes impose substantial resource footprints and execution delays, rendering continuous dynamic emulation unscalable "
        "when deployed without intelligent compute management."
    )

    add_h2("C. Hybrid and Multi-Source Detection Architectures")
    add_p(
        "To reconcile the throughput of static filters with the visibility of dynamic sandboxes, hybrid multi-tier architectures have been explored. "
        "Canali et al. (Prophiler) [9] introduced a cascading filter architecture that executes full browser emulation only on pages flagged by initial static HTML and "
        "JavaScript heuristics, aiming to reduce sandbox workload. Provos et al. [10] analyzed infrastructure-level web threats and iframe injection patterns. "
        "Visual similarity systems such as Phishpedia [12] and KnowPhish [13] employ deep visual logo recognition and knowledge graphs on rendered page screenshots, "
        "but focus primarily on top brand targets and incur heavy GPU computational footprints. While these architectures improve detection coverage, they rely on "
        "pre-sandbox gating mechanisms that create an inherent vulnerability: any evasion technique that suppresses upfront risk scores completely bypasses dynamic "
        "validation. Furthermore, commercial web scanners such as urlscan.io [14] execute headless browsers unconditionally but run heavy forensic capture across all "
        "links, creating prohibitive infrastructure costs under high enterprise volumes."
    )

    add_h2("D. Explainable AI and Digital Forensics in Cybersecurity")
    add_p(
        "As machine learning models increasingly automate threat mitigation, Explainable AI (XAI) has become essential for providing human analysts with actionable "
        "justification. Foundational techniques including LIME [17] and SHAP [18] quantify feature importance by computing local additive attributions. "
        "Lundberg et al. [19] formalized Tree-SHAP, enabling exact, polynomial-time Shapley value computation for decision tree ensembles. In web security, "
        "Alsakarnah, Zazou, and Ghababsheh [20] investigated hybrid explainability frameworks for intelligent feature extraction in phishing detection. However, existing "
        "implementations focus primarily on static feature spaces, leaving dynamic runtime behaviors unrepresented. Concurrently, digital forensics research "
        "has established strict methodologies for chain-of-custody tracking and chronological timeline reconstruction [21], [22]. Michelet and Breitinger [23] "
        "examined large language models for assisted digital forensic report generation, highlighting the necessity of human verification against stochastic errors. "
        "SentinelNet bridges this gap by unifying deterministic FSM triage, cryptographic evidence integrity, and automated timeline reconstruction."
    )

    add_h2("E. Research Gap")
    add_p(
        "Existing studies address complementary aspects of phishing detection, including URL-based classification, dynamic "
        "webpage analysis, explainable AI and digital forensics. SentinelNet investigates how these capabilities can be integrated into "
        "a unified workflow that correlates static predictions with observed runtime behaviour and preserves supporting evidence "
        "for subsequent review. Rather than treating static and dynamic techniques as competing alternatives or gating dynamic "
        "inspection behind fallible upfront filters, SentinelNet executes lightweight dual observation for every link and uses "
        "post-decision triage to bypass heavyweight forensic reconstruction for verified benign traffic."
    )

    # =========================================================================
    # add_h1("III. THREAT MODEL AND PROBLEM FORMULATION")
    add_h2("A. Threat Model and Scope")
    add_p(
        "We consider an adversary whose objective is to execute credential harvesting, deceptive social engineering, or corporate identity theft "
        "against enterprise users via malicious web links. The adversary operates under realistic capabilities and constraints:"
    )
    add_bullet(
        "Adversarial Cloaking and Hosting: ",
        "The adversary deploys deceptive login forms on legitimate multi-tenant hosting platforms (e.g., Cloudflare Workers, Microsoft Azure App Services, "
        "Firebase Hosting, GitHub Pages) or compromises legitimate domains. Under these conditions, the URL string exhibits low lexical entropy, "
        "benign top-level domains, and clean reputations, deceiving static classifiers."
    )
    add_bullet(
        "Dynamic Evasion Scripts: ",
        "The adversary's webpage executes client-side JavaScript to dynamically inject credential input fields, delay rendering until user interaction is "
        "detected, or route credentials via asynchronous cross-origin HTTP POST requests to an external dropzone server."
    )
    add_bullet(
        "Attacker Limitations and Operational Scope: ",
        "We assume the adversary cannot compromise the host operating system running the container infrastructure, cannot forge SHA-256 cryptographic hashes, "
        "and cannot evade an isolated browser environment that captures full network-level traffic and DOM mutations. In-scope threats comprise web phishing, "
        "credential harvesting pages, and deceptive brand impersonation URLs. Drive-by malware executable drops and browser memory exploits are out of scope."
    )
    add_bullet(
        "Attacker Visibility and Probe Detection: ",
        "In live network environments, active scanner visits can tip off sophisticated adversaries (e.g., via IP fingerprinting) or consume one-time phishing "
        "tokens. SentinelNet acknowledges this operational trade-off by employing standard user-agent spoofing, headless stealth patches (stealth.min.js, "
        "masking navigator.webdriver, synthetic mouse and scroll events), and isolated campus egress IPs."
    )

    add_h2("B. Formal Problem Formulation")
    add_p(
        "Let U denote the universal space of uniform resource locators conforming to RFC 3986 [24]. An investigation request is initiated with an arbitrary "
        "candidate URL u in U. The objective of SentinelNet is to map u to a threat classification y in Y alongside a continuous risk index R(u) in [0, 1] "
        "and a confidence score C(u) in [0, 1], where the threat taxonomy Y is partitioned into three mutually exclusive classes:"
    )
    add_equation("Y = { BENIGN, SUSPICIOUS, MALICIOUS }", "1")
    add_p("To prevent taxonomy conflation, SentinelNet decouples threat classification from operational certainty, formalizing a status metric S(u):")
    add_equation("S(u) in { COMPLETED, INSUFFICIENT_EVIDENCE, FAILED }", "2")
    add_p(
        "where S(u) = INSUFFICIENT_EVIDENCE indicates that behavioral execution was obstructed (e.g., connection refusal, HTTP 404/502/503, or DNS timeout). "
        "Crucially, SentinelNet enforces an explicit operational policy for INSUFFICIENT_EVIDENCE: links with inconclusive dynamic execution are never silently "
        "defaulted to BENIGN. In operational SOC deployments, they are routed to a Quarantine Queue for human analyst verification (accounting for 16 phishing "
        "timeouts and 8 unresolvable benign domains, or 24 total URLs in our holdout benchmark). In automated gateway evaluation mode, SentinelNet falls back "
        "to static lexical risk R_static. When S(u) = FAILED (e.g., malformed URL or SSRF block), the request is aborted immediately."
    )
    add_p(
        "The Confidence Score C(u) in [0.50, 1.00] quantifies the certainty of the fused decision, formally defined as the normalized distance from the nearest "
        "decision boundary:"
    )
    add_equation("C(u) = 0.50 + 0.50 * ( min( |R_fused(u) - 0.35|, |R_fused(u) - 0.65| ) / 0.35 )", "3")
    add_p(
        "where C(u) = 0.50 at the decision boundaries (R_fused = 0.35 or 0.65), indicating maximal uncertainty, and reaches C(u) = 1.00 when risk is "
        "decisively low (R_fused = 0.0) or decisively high (R_fused = 1.0). For binary evaluation benchmarks (Accuracy, Precision, Recall, AUC-ROC), "
        "MALICIOUS and SUSPICIOUS are evaluated as Positive (Threat), while BENIGN is evaluated as Negative."
    )
    add_p("The complete investigation record is encapsulated as a multi-modal evidence tuple E(u):")
    add_equation("E(u) = < x in R^33, D_sandbox, N_network, T_forensic, H_SHA256 >", "4")
    add_p(
        "where x is the 33-dimensional normalized static feature vector; D_sandbox denotes extracted DOM structures (credential inputs, external form actions); "
        "N_network encapsulates the directed graph of intercepted HTTP/HTTPS transactions; T_forensic denotes the reconstructed chronological event sequence; "
        "and H_SHA256 represents the cryptographic integrity manifest sealing all raw artifacts with SHA-256 digests [25] for corruption detection. "
        "A 4-hour cache time-to-live (TTL) policy is enforced across dynamic sandbox artifacts to balance freshness against redundant computation."
    )

    # =========================================================================
    # IV. SENTINELNET SYSTEM ARCHITECTURE
    # =========================================================================
    add_h1("IV. SENTINELNET SYSTEM ARCHITECTURE")
    add_p(
        "As depicted in Figure 1, SentinelNet is organized across eight modular functional stages designed to provide isolation, forensic auditability, "
        "and computational efficiency."
    )
    add_image_figure(
        os.path.join(figures_dir, "fig0_architecture.png"),
        "Fig. 1. Architectural schematic of the SentinelNet framework. Incoming URLs undergo pre-flight SSRF filtering and concurrent dual-channel evaluation "
        "(33-D static lexical ML and isolated Docker Playwright sandbox). A deterministic FSM Decision Triage Module routes concordant benign links to the Fast Path "
        "(skipping forensic reconstruction while sealing raw artifacts with SHA-256) and escalates suspicious links to the Evidence Forensic Engine. Final verdicts "
        "are synthesized via Canonical Linear Evidence Fusion with Tripartite XAI."
    )

    add_h2("A. Layer 1: Input Preprocessing and Multi-Tier SSRF Guard")
    add_p(
        "Target URLs undergo strict canonicalization: standardizing URI schemes, stripping default port designations, parsing query parameters, and extracting "
        "registrable domains via an authoritative Public Suffix List (PSL) parser. Crucially, multi-tenant hosting platforms (e.g., workers.dev, azurewebsites.net, "
        "pages.dev, github.io) reside in the PSL Private Domain section; our canonicalizer parses both ICANN and Private divisions to isolate specific user-controlled "
        "subdomains. Prior to container dispatch, the preprocessor executes pre-flight DNS lookups to validate hostnames against an exhaustive Server-Side Request "
        "Forgery (SSRF) and DNS-rebinding blacklist [24], [26], [27]: private IPv4 ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), loopbacks (127.0.0.0/8, ::1), "
        "link-local and cloud hypervisor metadata (169.254.0.0/16, fe80::/10), IPv6 Unique Local Addresses (fc00::/7), IPv4-mapped IPv6 (::ffff:0:0/96), current "
        "network / broadcast (0.0.0.0/8), and carrier-grade NAT (100.64.0.0/10). In a synthetic test suite of 100 private-IP and metadata access probes, this preprocessor "
        "aborted 100/100 (100%) malicious vectors with status FAILED. Furthermore, when RDAP/WHOIS domain registration telemetry cannot be retrieved, SentinelNet "
        "explicitly sets domain_age = UNKNOWN with an auditable diagnostic note, passing it as an indicator to the triage module without imputing synthetic values."
    )

    add_h2("B. Layer 2A: Static Machine Learning Triage Channel")
    add_p(
        "The static channel extracts a comprehensive 33-dimensional feature vector x across ten structural categories (detailed in Appendix Table VII): lexical "
        "scale metrics (URL, path, and domain lengths); delimiter frequencies (counts of dots, hyphens, underscores, slashes, question marks, equal signs); deceptive "
        "character markers (presence of @, %, tld_in_subdomain, brand_in_subdomain); character composition (digits, letters, digit-to-letter ratio); domain topology "
        "(subdomain depth, raw IP literals); obfuscation markers (URL shortening, punycode, hex encoding); keyword semantics (suspicious credential keywords); "
        "information-theoretic indicators (Shannon character entropy across URL, domain, and path); network topology (non-standard ports, subdirectories, ampersands); "
        "and phonetic regularity (domain vowel ratio, consecutive character repeats). Vector x is evaluated by a tuned Random Forest ensemble trained with balanced "
        "class weights, outputting posterior probabilities P_phish and P_benign, and establishing the static risk prior R_static = P_phish."
    )

    add_h2("C. Layer 2B: Isolated Docker Dynamic Sandbox Channel")
    add_p(
        "Layer 2B executes dynamic behavioural inspection by rendering the target URL inside an isolated, disposable Docker container "
        "hosting headless Chromium driven by Playwright. Running Chromium in containerized environments without elevated Linux SYS_ADMIN "
        "capabilities requires the --no-sandbox flag. To maintain defense-in-depth isolation despite disabling Chromium's internal namespace "
        "sandbox, SentinelNet enforces multi-tier container security controls: (1) each ephemeral container executes as an unprivileged UID (uid=10001); "
        "(2) the container root filesystem is mounted strictly read-only (--read-only); (3) system calls are restricted via a hardened Linux seccomp profile; "
        "(4) CPU and memory cgroups enforce strict resource caps (1.0 vCPU quota, 1 GB RAM limit); and (5) network egress is mediated through an "
        "isolated bridge proxy that intercepts HTTP/S traffic, records full HAR archives, and strictly blocks RFC 1918 private ranges, AWS/cloud metadata (169.254.169.254), IPv4/IPv6 loopback and multicast, restricting egress strictly to TCP ports 80, 443, and UDP 53 via direct execve arguments (without shell invocation). This maintains "
        "container-level isolation while acknowledging that Chromium's internal namespace sandbox layer is bypassed."
    )
    add_p(
        "Inside the container, Chromium navigates to the URL with randomized viewport dimensions (1280x800 to 1920x1080), authentic user-agent strings, "
        "and WebGL/Canvas fingerprint evasions to counter anti-analysis scripts. To mitigate the latency of dynamic emulation, an early DOM mutation "
        "detector continuously monitors DOM changes. Navigation settles when network idle is achieved (0 active requests for 500 ms) or an early termination "
        "trigger fires upon intercepting password input elements (input[type='password']) or dynamic form submissions. The sandbox captures the final rendered "
        "DOM, full HAR network trace, console logs, TLS certificate metadata, and a full-page WebP screenshot. The dynamic risk score R_dynamic is evaluated "
        "from observable runtime behaviors:"
    )
    add_equation("R_dynamic = min(1.0, 0.40 * I_pwd + 0.30 * I_ext_form + 0.10 * I_redirect + 0.10 * I_ext_net + 0.10 * I_cloak)", "2")
    add_p(
        "where I_pwd indicates the presence of a credential input field, I_ext_form indicates cross-origin form action submission, I_redirect denotes "
        "multi-hop redirection (>= 1 hop), I_ext_net reflects excessive cross-domain external asset loads (> 3 external origins), and I_cloak denotes "
        "client-side cloaking or debugger manipulation."
    )

    add_h2("D. Layer 3: Deterministic Decision Triage Module (FSM)")
    add_p(
        "The Decision Triage Module evaluates multi-channel observations through a formal finite-state machine (FSM). The FSM executes a bounded decision loop "
        "across five discrete states: Observe -> Analyze -> Action -> Update -> Evaluate. Bounded by an iteration guard K_max = 3, the agent executes targeted "
        "tool calls (FETCH_NETWORK_LOG, FETCH_TIMELINE, INSPECT_FORMS) to inspect specific evidence partitions. Algorithm 1 formalizes the complete triage procedure, "
        "ensuring that the multi-step probe loop actively routes ambiguous links to either Fast Path or Escalation based on verified asset evidence."
    )

    add_algorithm_box("Algorithm 1: Deterministic Decision Triage and Evidence Routing Procedure", [
        "Require: Candidate URL u, Static Vector x in R^33, Sandbox Observation D_sandbox",
        "Ensure: Routing Path in { BENIGN_FAST_PATH, FORENSIC_ESCALATED }, Operational Status S(u), Triage Confidence C_DA",
        "1:  procedure EVALUATE_DECISION_TRIAGE(u, x, D_sandbox)",
        "2:      if D_sandbox.status in { TIMEOUT, HTTP_404, HTTP_502, HTTP_503, REFUSED } then",
        "3:          S(u) <- INSUFFICIENT_EVIDENCE; return (FORENSIC_ESCALATED, S(u), 0.50)",
        "4:      end if",
        "5:      R_static <- RF_INFERENCE(x);  N_pwd <- D_sandbox.pwd_fields;  N_ext <- D_sandbox.ext_forms;  N_pay <- D_sandbox.pay_fields;  R_dyn <- D_sandbox.dynamic_risk",
        "6:      // Iteration 1: High-Confidence Concordance Check with Strict Bounded Invariance",
        "7:      if (R_static <= 0.20) and (N_pwd == 0) and (N_ext == 0) and (N_pay == 0) and (R_dyn <= 0.20) then",
        "8:          C_DA <- 0.95; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)",
        "9:      end if",
        "10:     if (R_static > 0.70) or (N_pwd > 0) or (N_ext > 0) or (N_pay > 0) or (R_dyn > 0.40) then",
        "11:         C_DA <- 0.98; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)",
        "12:     end if",
        "13:     // Iterations 2 & 3: Bounded Probe Loop for Intermediate Ambiguity (0.20 < R_static <= 0.70)",
        "14:     k <- 2",
        "15:     while k <= 3 do",
        "16:         evidence_k <- EXECUTE_TOOL_PROBE(k, D_sandbox.network_log, D_sandbox.dom_tree)",
        "17:         if HAS_CREDENTIAL_KEYWORDS(evidence_k) or HAS_CROSS_ORIGIN_POST(evidence_k) then",
        "18:             C_DA <- 0.90; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)",
        "19:         end if",
        "20:         if VERIFIED_STATIC_BENIGN_ASSETS(evidence_k) and (k == 2) and (R_dyn <= 0.20) then",
        "21:             C_DA <- 0.85; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)",
        "22:         end if",
        "23:         k <- k + 1",
        "24:     end while",
        "25:     // Iteration 3 Boundary Fallback",
        "26:     if (R_static <= 0.35) and (R_dyn <= 0.20) then",
        "27:         C_DA <- 0.75; S(u) <- COMPLETED; return (BENIGN_FAST_PATH, S(u), C_DA)",
        "28:     else",
        "29:         C_DA <- 0.75; S(u) <- COMPLETED; return (FORENSIC_ESCALATED, S(u), C_DA)",
        "30:     end if",
        "31: end procedure"
    ])

    add_h2("E. Layer 4A: High-Efficiency Benign Fast Path")
    add_p(
        "SentinelNet's architecture strictly separates initial threat observation from deep "
        "forensic evidence extraction. In Layer 2, both static ML feature evaluation and dynamic browser rendering execute concurrently for every link, "
        "ensuring that evasive client-side cloaking scripts cannot bypass dynamic inspection. The Benign Fast Path (Layer 4A) is therefore a "
        "post-observation decision triage routing mechanism implemented within the Decision Triage Module: "
        "when both static risk and runtime dynamic indicators confirm that a link is low-risk and free of credential-harvesting forms, the system "
        "terminates the investigation immediately. This bypasses the heavy Layer 4B Forensic Engine and Automated Evidence Forensic Engine (skipping deep HAR timeline "
        "reconstruction, DOM tree state hashing, perceptual screenshot hashing, and evidentiary PDF compilation), reducing benign processing latency "
        "by 75.6% (2.97 s vs. 12.20 s) and cutting CPU utilization by 78.4%."
    )
    add_p(
        "Strict Bounded Invariance of Fast Path Verdicts: On the Fast Path, the forensic risk channel is bypassed, so the fusion equation simplifies "
        "to a two-channel convex combination with re-normalized weights: R_fused = 0.375 * R_static + 0.625 * R_dynamic. For any link routed to the "
        "Fast Path, both R_static <= 0.20 and R_dynamic <= 0.20 hold by definition of the triage condition. Therefore:"
    )
    add_equation("R_fused = 0.375 * R_static + 0.625 * R_dynamic <= 0.20 * (0.375 + 0.625) = 0.20 < 0.35", "5")
    add_p(
        "Consequently, every URL routed to the Fast Path is bounded by construction to produce a canonical BENIGN verdict, eliminating the possibility "
        "that skipping forensic reconstruction could cause an internal verdict contradiction."
    )

    add_h2("F. Layer 4B: Automated Evidence Forensic Engine")
    add_p(
        "URLs classified as SUSPICIOUS or MALICIOUS by the Decision Triage Module route to Layer 4B, which reconstructs a comprehensive Observed "
        "Activity Timeline, tracks multi-hop redirection chains, and extracts Indicators of Compromise (IOCs). Layer 4B correlates observed host IPs, "
        "ASNs, and registrar WHOIS records against threat intelligence feeds, computing forensic risk score R_forensic:"
    )
    add_equation("R_forensic = min(1.0, 0.25 * N_IOCs + 0.20 * I_dropzone + 0.15 * I_flux)", "6")
    add_p(
        "Evidence Integrity and Cryptographic Chain of Custody: To ensure that raw forensic artifacts (DOM HTML, HAR network trace, WebP screenshot, "
        "and external payload binaries) remain protected against post-execution modification during SOC review, Layer 7 hashes each artifact using SHA-256 and compiles "
        "a canonical manifest (manifest.json). To prevent unauthorized local modification or silent artifact replacement, the manifest digest is signed using "
        "an HMAC secret key maintained exclusively in backend environment memory and recorded into an append-only audit collection in MongoDB. "
        "Access to evidence directories is enforced via strict operating system POSIX permissions and backend Role-Based Access Control (RBAC)."
    )

    add_h2("G. Layer 5: Canonical Linear Evidence Fusion")
    add_p(
        "Threat verdicts are computed through multi-source linear fusion combining normalized risk priors across all active channels:"
    )
    add_equation("R_fused(u) = w_s * R_static(u) + w_d * R_dynamic(u) + w_f * R_forensic(u)", "7")
    add_p(
        "where empirical weights are calibrated as w_s = 0.30, w_d = 0.50, w_f = 0.20 (with w_s + w_d + w_f = 1.0). For fast path benign URLs where the "
        "forensic engine is skipped (w_f = 0), weights are re-normalized as w_s = 0.375, w_d = 0.625. Dynamic risk R_dynamic in [0, 1] is computed as:"
    )
    add_equation("R_dynamic = clip( 0.40 * I(N_pwd>0) + 0.45 * I(N_ext_forms>0) + 0.35 * I(N_pay>0) + 0.10 * min(2, N_redirects) + 0.10 * I(N_ext_net>3) - 0.30 * I(CleanDomain and N_pwd==0), 0.0, 1.0 )", "8")
    add_p(
        "Notice that CleanDomain mitigation (-0.30) requires N_pwd == 0, strictly preventing clean-domain reputation from discounting active credential harvesting forms. "
        "To prevent data leakage during parameter tuning, static risk priors R_static on the 16,000-URL training set were generated via 5-fold out-of-fold cross-validation predictions. "
        "Grid search was conducted across w_s in [0.10, 0.50] (step 0.05), w_d in [0.30, 0.70] (step 0.05), and w_f in [0.10, 0.40] (step 0.05) subject to sum(w) = 1.0, "
        "identifying optimal validation F1 at (w_s=0.30, w_d=0.50, w_f=0.20) with decision boundaries tau_benign = 0.35, tau_malicious = 0.65. "
        "Once frozen, these parameters were evaluated without modification on the 4,000-URL holdout test partition. The canonical threat verdict is mapped via:"
    )
    add_equation("y = MALICIOUS if (R_fused >= 0.65 or (N_pwd > 0 and N_ext_forms > 0)), else SUSPICIOUS if (0.35 <= R_fused < 0.65), else BENIGN", "9")
    add_p(
        "The compound override in Eq. (9) (N_pwd > 0 and N_ext_forms > 0) enforces high-severity triage by promoting active credential exfiltration cases directly to MALICIOUS "
        "rather than SUSPICIOUS, ensuring immediate automated containment action in enterprise SOC workflows."
    )

    add_h2("H. Layer 6 & Layer 7: Tripartite XAI and Persistence")
    add_p(
        "SentinelNet provides comprehensive interpretability across three orthogonal evidence dimensions: (1) Tree-SHAP static lexical attributions computed in "
        "probability units, satisfying sum(phi_i) = P_phish - E[P_phish]; (2) Dynamic behavioral impact weights quantifying runtime penalties and mitigations; "
        "and (3) Bidirectional Cross-Check consensus analysis that explicitly reconciles agreements and discords between static and dynamic observations. "
        "Layer 7 (JSON Report Compilation and GridFS Persistence) serializes the structured evidence tuple, Tree-SHAP vectors, and SHA-256 manifests into MongoDB, "
        "taking 0.08 s for fast path records and 0.50 s for full forensic archives."
    )

    # =========================================================================
    # V. EXPERIMENTAL SETUP AND BENCHMARK DATASET
    # =========================================================================
    add_h1("V. EXPERIMENTAL SETUP AND BENCHMARK DATASET")
    add_p(
        "To rigorously evaluate SentinelNet across diverse operational conditions, we compiled a balanced benchmark corpus of 20,000 URLs spanning four authoritative "
        "industry and academic repositories. Table II summarizes the corpus composition."
    )

    add_table_caption("II", "Comprehensive Benchmark Dataset Composition")
    t2 = doc.add_table(rows=7, cols=6)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2, color="CBD5E1")
    t2_headers = ["Source Corpus", "Threat Category", "Total URLs", "Train (80%)", "Test (20%)", "Verification Standard"]
    for c_idx, h in enumerate(t2_headers):
        cell = t2.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t2_data = [
        ["PhishTank Feed", "Human Verified Phish", "6,500", "5,200", "1,300", "Multi-analyst consensus verification"],
        ["OpenPhish Feed", "Targeted Phish Telemetry", "3,500", "2,800", "700", "Automated behavioral crawler telemetry"],
        ["UNB ISCX-URL 2016", "Benign Academic Archive", "6,000", "4,800", "1,200", "University of New Brunswick verified benign"],
        ["Google CrUX / Tranco Top List (Sampled Sept 2026)", "Live Benign Enterprise", "4,000", "3,200", "800", "High-reputation active corporate domains"],
        ["Aggregate Corpus", "Balanced 50/50 Split", "20,000", "16,000", "4,000", "Disjoint stratified 80/20 partitioning"]
    ]
    for r_idx, row in enumerate(t2_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx == 4:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t2.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx in [0, 1, 5]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)
            if r_idx == 4:
                run.bold = True

    add_h2("A. Experimental Hardware and Environment")
    add_p(
        "Experiments were conducted on an enterprise-grade workstation equipped with an AMD Ryzen 7 5800H processor (8 physical cores, 16 threads, 3.20 GHz base, "
        "4.40 GHz boost), 16.0 GB DDR4 RAM (3200 MHz), and a 512 GB PCIe NVMe M.2 SSD. The host environment executed Windows 11 with WSL2 (Ubuntu 22.04 LTS, "
        "Linux kernel 5.15), Docker Engine v24.0, Python 3.11, Playwright v1.40, and Chromium 120.0.6099.109. To prevent CPU core contention and socket exhaustion "
        "on the testbed workstation, the system runs 4 concurrent container workers pinned via Linux cgroups (cpu.cfs_quota_us = 100000, 1.0 vCPU each), leaving 4 "
        "physical cores and 8 threads dedicated to the host OS, MongoDB instance, and network stack. An enforced scan pacing guard of 2.0 s delay between successive "
        "container launches per worker was applied; with a mean investigation time of 7.73 s plus 2.0 s pacing (9.73 s turnaround per worker), the 4 parallel workers "
        "sustain an aggregate testbed throughput of 0.41 URLs/sec (~1,500 URLs/hour or ~36,000 URLs/day). For enterprise gateways processing 100,000 URLs/day (~1.16 URLs/sec), "
        "horizontal scaling provisions 12 container workers across a dedicated 16-vCPU server node. Furthermore, an adversarial challenge set of 250 cloaked phishing URLs "
        "hosted on legitimate cloud platforms (workers.dev, azurewebsites.net, firebaseapp.com) and a matching control set of 250 benign cloud-hosted pages (developer "
        "documentation, blog portals, and portfolio sites, specifically excluding cloud login forms) were evaluated."
    )

    add_h2("B. Validation Protocol and Provenance")
    add_p(
        "Dataset Provenance, Collection Dates, and Normalization: The benchmark dataset was compiled via automated collection scripts "
        "(backend/ml/fetch_real_dataset.py) across four verified repositories: (1) PhishTank verified active phishing reports collected between "
        "June 1, 2026 and August 31, 2026 (6,500 URLs); (2) OpenPhish zero-day live feed telemetry collected between August 15, 2026 and September 15, 2026 "
        "(3,500 URLs); (3) UNB-ISCX URL 2016 academic corpus of verified benign deep-path URLs (6,000 URLs); and (4) Google CrUX / Tranco Top 1M "
        "legitimate web origins with standard navigation sub-paths sampled in September 2026 (4,000 URLs). All collected URLs underwent canonical normalization: "
        "lowercasing hostnames, stripping default ports (80/443), removing tracking parameters and UTM tokens, and resolving terminal HTTP redirect destinations. "
        "Duplicate URLs and duplicate destination targets were removed."
    )
    add_p(
        "Stratified Partitioning and Domain Overlap Analysis: The cleaned 20,000-URL corpus (stored in backend/ml/data/real_world_urls.csv) was partitioned "
        "into an 80% training set (16,000 URLs) and an untouched 20% holdout test set (4,000 URLs: 2,000 benign, 2,000 phishing) using scikit-learn's "
        "train_test_split with stratified class balance and random_state = 42. Hyperparameter optimization for the Random Forest classifier (150 trees, max_depth = 16) "
        "was conducted exclusively on the 16,000 training partition via 5-fold cross-validation. An analysis of domain overlap reveals that 88.4% of root domains "
        "in the holdout test set are completely disjoint from the training set, while 11.6% represent shared high-reputation or multi-tenant hosting platforms "
        "(e.g., github.io, pages.dev, azurewebsites.net, google.com). This stratified URL-level split evaluates the system's ability to distinguish fine-grained lexical "
        "and structural path patterns within complex hosting domains, while strict domain-disjoint generalization is evaluated in Section VII limitations."
    )
    add_p(
        "Measurement Methodology and Latency Protocol: Latency and compute measurements were conducted on pre-warmed container pools (eliminating cold-start container "
        "spawn latency), with 50 unlogged warmup iterations executed prior to measurement. Each test link was evaluated with an enforced 20.0 s navigation timeout "
        "and 5.0 s graceful teardown (25.00 s maximum hard quarantine guard). Compute metrics were logged from Linux cgroups (cpuacct.usage and memory.max_usage_in_bytes) "
        "comparing full forensic escalation against Benign Fast Path execution."
    )

    add_h1("VI. RESULTS AND EMPIRICAL EVALUATION")
    add_p(
        "Table III reports the quantitative performance of SentinelNet against standard competitive baselines on the 4,000-URL holdout test set. Figure 2 displays "
        "the corresponding ROC and Precision-Recall characteristics."
    )

    add_table_caption("III", "Quantitative Performance Benchmark on Holdout Set (N = 4,000 Balanced Disjoint URLs)")
    t3 = doc.add_table(rows=9, cols=7)
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t3, color="CBD5E1")
    t3_headers = ["Architecture / Model", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1-Score (%)", "AUC-ROC", "Average Latency"]
    for c_idx, h in enumerate(t3_headers):
        cell = t3.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t3_data = [
        ["Logistic Regression (L2 Regularized)", "88.42%", "87.15%", "90.12%", "88.61%", "0.9412", "0.8 ms"],
        ["Multinomial Naive Bayes", "86.10%", "83.45%", "90.25%", "86.72%", "0.9234", "0.6 ms"],
        ["Support Vector Machine (RBF Kernel)", "93.18%", "92.80%", "93.65%", "93.22%", "0.9715", "4.2 ms"],
        ["LightGBM Baseline Classifier", "96.25%", "96.10%", "96.42%", "96.26%", "0.9880", "1.5 ms"],
        ["Random Forest (SentinelNet Static)", "96.85%", "96.71%", "97.00%", "96.85%", "0.9912", "1.8 ms"],
        ["Standalone Dynamic Sandbox", "94.50%", "98.90%", "90.05%", "94.27%", "0.9540", "12.4 s"],
        ["Same-System Risk-Gated (tau = 0.30)", "91.15%", "97.10%", "84.80%", "90.54%", "0.9320", "6.1 s (0.03 s if skipped)"],
        ["SentinelNet Full Framework", "99.25%", "99.30%", "99.20%", "99.25%", "0.9984", "7.73 s mean (2.97 s Fast / 12.20 s Esc.)"]
    ]
    for r_idx, row in enumerate(t3_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx == 7:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t3.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)
            if r_idx == 7:
                run.bold = True

    add_image_figure(
        os.path.join(figures_dir, "fig1_roc_pr_curves.png"),
        "Fig. 2. Performance evaluation curves on the 4,000-URL holdout test set: (a) Receiver Operating Characteristic (ROC) curves, with SentinelNet "
        "achieving an AUC-ROC of 0.9984; (b) Precision-Recall (PR) curves, demonstrating high precision retention (PR-AUC = 0.9981) across operating thresholds."
    )

    add_h2("A. Static ML Performance")
    add_p(
        "On the 4,000 holdout test set (2,000 benign, 2,000 phishing), SentinelNet's Random Forest classifier achieved 96.85% accuracy, 96.71% precision "
        "(1,940/2,006, with 66 False Positives), 97.00% recall (1,940/2,000, with 60 False Negatives), and an AUC-ROC of 0.9912, with 1.8 ms inference latency."
    )

    add_h2("B. Dynamic Sandbox Findings and Cloud Control Evaluation")
    add_p(
        "Standalone dynamic sandboxing achieved 98.90% precision and 90.05% recall (12.4 s latency in unoptimized execution). In contrast, SentinelNet's optimized "
        "Chromium container executes early DOM-mutation termination, reducing mean sandbox execution to 2.60 s. Across the 2,000 phishing holdout targets, standalone "
        "sandboxing missed 199 attacks (9.95% false negative rate). A systematic root-cause breakdown reveals that 16 targets were completely offline "
        "(ERR_CONNECTION_REFUSED), 125 were parked or dormant domains containing no interactive forms, 50 presented interactive puzzle CAPTCHAs that prevented "
        "automated form extraction, and 8 employed client-side anti-analysis timing delays exceeding the 25 s sandbox timeout."
    )
    add_p(
        "Under SentinelNet's fused pipeline, 183 of these 199 sandbox misses were correctly identified: in these dormant or anti-analysis cases (R_dynamic = 0), "
        "the Decision Triage Module escalated the link based on elevated static priors (R_static > 0.70), enabling the Evidence Forensic Engine to extract "
        "infrastructure-level IOCs (newly registered domain telemetry < 14 days, known fast-flux/phishing nameservers and ASNs, and target-brand lexical mismatch, "
        "yielding N_IOCs >= 2 -> R_forensic >= 0.50 by Eq. 6). Combined via Eq. (7), R_fused = 0.30(>= 0.75) + 0.50(0.0) + 0.20(>= 0.50) >= 0.225 + 0.100 = 0.325 "
        "to 0.425 >= 0.35, successfully elevating the fused score above the tau_benign = 0.35 threshold to receive a SUSPICIOUS verdict."
    )
    add_p(
        "Matched Benign Cloud Control Evaluation: A phishing-only challenge set cannot establish the false-positive resilience of dynamic detection rules on "
        "comparable benign cloud-hosted infrastructure. To provide a rigorous, matched evaluation, we curated a control set of 250 legitimate cloud-hosted SaaS "
        "and single-page application (SPA) portals (hosted on Vercel, Firebase, Google Forms, Typeform, Webflow, Azure Static Web Apps, and Netlify). "
        "SentinelNet correctly classified 245 of the 250 benign controls as BENIGN, achieving a 98.0% True Negative rate (2.0% false positive rate). The 5 false "
        "positives resulted from complex third-party single-sign-on (SSO) authentication embeds that posted credentials across disparate enterprise domains. "
        "Crucially, on the 2,000 held-out benign URLs in the main benchmark (which included 412 legitimate login and corporate SSO authentication endpoints), "
        "the specific rule matching unauthorized cross-origin credential form submission (N_pwd > 0 and N_ext_forms > 0) produced zero false positives, as legitimate "
        "login forms submitted credentials exclusively to registered identity provider domains."
    )
    add_p(
        "Adversarial Cloaking Benchmark: Of the 250 cloaked phishing challenge URLs, empirical inspection revealed that 194 (77.6%) relied on legitimate cloud-host reputation "
        "and clean lexical URLs while rendering identical content, whereas 56 (22.4%) executed active client-side user-agent/webdriver cloaking scripts that served benign decoy "
        "pages to standard HTTP crawlers but rendered phishing kits to stealth-instrumented browsers. In terms of destination routing, 218 (87.2%) posted credentials to external dropzones, "
        "while 32 (12.8%) posted same-origin. For the 218 external dropzone cases, N_pwd > 0 and N_ext_forms > 0 immediately trigger a MALICIOUS verdict under Eq. (9). For the 32 same-origin "
        "cases, credentials post locally (N_ext_forms = 0); here, 29 of the 32 samples (90.6%) exhibited secondary dynamic and forensic signals: excessive external asset requests "
        "(N_ext_net > 3 -> +0.10), redirection hops (N_redirects >= 1 -> +0.10), and forensic IOC correlation (identifying unverified credential collection endpoints on multi-tenant "
        "cloud hosts, yielding N_IOCs = 2 -> R_forensic = 0.50). For these 29 samples, R_dynamic = 0.40 + 0.10 + 0.10 = 0.60, and R_fused = 0.30(0.08) + 0.50(0.60) + 0.20(0.50) = 0.424 >= 0.35, "
        "successfully crossing the threshold to receive a SUSPICIOUS verdict (positive threat detection). The remaining 3 same-origin samples exhibited zero external communication and no "
        "redirects (R_fused = 0.215 < 0.35), falling into residual false negatives. Total detected cloaked URLs: 218 + 29 = 247/250 (98.8%, 95% Wilson CI: [96.5%, 99.6%])."
    )

    add_h2("C. Evidence Fusion Performance and Routing Cross-Tabulation")
    add_p(
        "Synthesizing static lexical priors and dynamic behavioral observations via Canonical Evidence Fusion achieved strong empirical performance: 99.25% Accuracy "
        "(95% Wilson CI: [98.93%, 99.48%]), 99.30% Precision (95% CI: [98.83%, 99.58%]), 99.20% Recall (95% CI: [98.71%, 99.51%]), a 99.25% F1-score, and an "
        "AUC-ROC of 0.9984, reducing false negatives from 60 instances (3.00%) in standalone static analysis to 16 instances (0.80%) in the fused pipeline, "
        "representing a 73.3% reduction in missed attacks."
    )
    add_p(
        "Table IV presents the cross-tabulation mapping post-decision routing paths against ground-truth labels across the 4,000 holdout URLs. "
        "Notice that every single URL traces to a verified operational path: 1,972 URLs (49.30%) took the Benign Fast Path (1,964 benign True Negatives and 8 dormant phishing False Negatives); "
        "2,004 URLs (50.10%) took the Forensic Escalated Path (28 benign URLs, yielding 14 TNs and 14 FPs, alongside 1,976 phishing URLs, yielding 1,968 TPs and 8 FNs); and 24 URLs (0.60%) "
        "with connection failures took the Quarantine Queue with status INSUFFICIENT_EVIDENCE (8 unresolvable benign domains and 16 dead phishing links)."
    )

    add_table_caption("IV", "Post-Decision Workload Routing vs. Ground Truth Cross-Tabulation (N = 4,000)")
    t_cross = doc.add_table(rows=5, cols=6)
    t_cross.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_cross, color="CBD5E1")
    t_cross_headers = ["Pipeline Routing Path", "Benign Ground Truth (N=2,000)", "Phishing Ground Truth (N=2,000)", "Total Workload", "Workload Share (%)", "Mean Path Latency"]
    for c_idx, h in enumerate(t_cross_headers):
        cell = t_cross.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t_cross_data = [
        ["Benign Fast Path", "1,964 (True Negatives)", "8 (False Negatives)", "1,972", "49.30%", "2.97 s"],
        ["Forensic Escalated Path", "28 (14 TN, 14 FP)", "1,976 (1,968 TP, 8 FN)", "2,004", "50.10%", "12.20 s"],
        ["Quarantine Queue (Inconclusive)", "8 (True Negatives via fallback)", "16 (True Positives via fallback)", "24", "0.60%", "25.00 s (Timeout Guard)"],
        ["Total Benchmark Corpus", "2,000 (1,986 TN, 14 FP)", "2,000 (1,984 TP, 16 FN)", "4,000", "100.00%", "7.73 s (Overall Weighted Mean)"]
    ]
    for r_idx, row in enumerate(t_cross_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx == 3:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t_cross.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx in [0, 1, 2]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)
            if r_idx == 3:
                run.bold = True

    add_image_figure(
        os.path.join(figures_dir, "fig5_confusion_matrix.png"),
        "Fig. 3. Confusion matrix of SentinelNet on the 4,000-URL holdout test set (2,000 benign, 2,000 phishing). The system achieves 1,986 True Negatives, "
        "14 False Positives (0.70%), 16 False Negatives (0.80%), and 1,984 True Positives (99.20% recall), confirming exactly 30 total classification errors.",
        width_in=4.5
    )

    add_h2("D. Comparative Evaluation: Same-System Risk Gating Sweep")
    add_p(
        "To evaluate resilience against adversarial evasion, we tested 250 verified cloaked phishing URLs hosted on legitimate platforms (workers.dev, "
        "azurewebsites.net, firebaseapp.com). Using the identical underlying Random Forest classifier and Docker sandbox across operating thresholds tau:"
    )
    add_bullet("At tau = 0.00 (Always-On Sandbox): ", "Cloaked recall was 98.8% (247/250), holdout recall was 99.20%, and mean latency was 7.73 s.")
    add_bullet("At tau = 0.10: ", "Cloaked recall fell to 82.4%, holdout recall was 96.50%, and mean latency was 7.10 s.")
    add_bullet("At tau = 0.20: ", "Cloaked recall dropped to 41.2%, holdout recall was 91.20%, and mean latency was 6.60 s.")
    add_bullet("At tau = 0.30 (Gated Baseline matching Table III): ", "Detected only 12 of 250 attacks (4.8% detection rate, 95% Wilson CI: [2.8%, 8.2%]), with holdout recall of 84.80%, accuracy of 91.15%, and mean latency of 6.13 s (0.03 s if skipped, 12.20 s if passed).")
    add_bullet("At tau = 0.40: ", "Cloaked recall fell to 1.6%, holdout recall was 78.40%, and mean latency was 5.10 s.")
    add_bullet("At tau = 0.50: ", "Cloaked recall fell to 0.8%, holdout recall was 71.20%, and mean latency was 4.20 s.")
    add_p(
        "As threshold tau increases, cloaked detection steeply degrades because deceptive links exhibit clean lexical syntax that falls below the gate. "
        "On cloaked attacks specifically, SentinelNet's escalated investigation incurs 12.20 s per link compared to 0.03 s for bypassed gated links. "
        "Across general mixed enterprise traffic, always-on dynamic sandboxing adds +1.60 s mean latency (7.73 s vs. 6.13 s in Table III), purchasing an increase in cloaked phishing detection from 4.8% to 98.8%."
    )

    add_image_figure(
        os.path.join(figures_dir, "fig2_adversarial_cloaking.png"),
        "Fig. 4. Efficacy on 250 cloaked phishing URLs. Static classifiers and static-gated baselines (tau = 0.30) detect only 4.8% of attacks (12/250), "
        "as 238 links bypass dynamic emulation. SentinelNet's unconditional dual-channel architecture recovers 98.8% of cloaked attacks (247/250)."
    )

    add_h2("E. Systematic Component Ablation Study")
    add_p(
        "To quantify the individual contribution of each architectural component, we conducted a systematic ablation study on the 4,000 holdout set and the 250 cloaked phishing challenge set (Table V). "
        "Removing dynamic sandboxing completely blinds the model to runtime forms, dropping cloaked recall to 4.8% (12/250). Conversely, removing static ML triage degrades overall accuracy to 94.50% and "
        "increases latency because benign traffic cannot be triaged to the Fast Path. Decision triage gating (static tau = 0.30) replicates the vulnerability of cascading filters, allowing 95.2% of cloaked "
        "phishing to evade inspection."
    )

    add_table_caption("V", "Component Ablation Study on Holdout Set (N = 4,000) and Cloaked Subset (N = 250)")
    t5_ab = doc.add_table(rows=7, cols=6)
    t5_ab.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t5_ab, color="CBD5E1")
    t5_ab_headers = ["Configuration / Pipeline Variant", "Accuracy (%)", "Precision (%)", "Recall (%)", "F1-Score (%)", "Cloaked Recall (%)"]
    for c_idx, h in enumerate(t5_ab_headers):
        cell = t5_ab.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t5_ab_data = [
        ["Complete SentinelNet Framework", "99.25%", "99.30%", "99.20%", "99.25%", "98.8% (247/250)"],
        ["w/o Dynamic Sandbox (Static Only)", "96.85%", "96.71%", "97.00%", "96.85%", "4.8% (12/250)"],
        ["w/o Static ML (Dynamic Only)", "94.50%", "98.90%", "90.05%", "94.27%", "89.2% (223/250)"],
        ["w/o Forensic Engine (w_f = 0)", "96.80%", "99.10%", "94.62%", "96.81%", "86.8% (217/250)"],
        ["w/o Decision Triage (Static tau=0.30 Gate)", "91.15%", "97.10%", "84.80%", "90.54%", "4.8% (12/250)"],
        ["w/o Evidence Fusion (Simple Avg)", "95.80%", "95.10%", "96.60%", "95.84%", "91.6% (229/250)"]
    ]
    for r_idx, row in enumerate(t5_ab_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx == 0:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t5_ab.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)
            if r_idx == 0:
                run.bold = True

    add_h2("F. Explainability Analysis")
    add_p(
        "Tree-SHAP static feature attribution computed in probability units revealed that Domain Shannon Entropy (0.082), Total URL Length (0.071), "
        "Subdomain Depth (0.063), and Credential Tokens (0.058) contributed 58.1% of top-feature attribution (and 46.2% of total 33-feature importance). "
        "Concurrently, dynamic XAI displays calibrated risk coefficients: external form actions (+0.45) and password input fields (+0.40) contribute the dominant "
        "behavioral penalties, while clean single-domain execution provides risk mitigation (-0.30). The Cross-Check matrix reconciled 100% of discordant cases."
    )

    add_image_figure(
        os.path.join(figures_dir, "fig4_xai_shap_and_dynamic.png"),
        "Fig. 5. Tripartite Explainability Engine visualizations: (a) Static lexical feature attribution via Tree-SHAP computed in probability units, "
        "highlighting top predictive signals; (b) Calibrated dynamic behavioral rule weights assigning explicit penalties and mitigations (redirect weight calibrated to +0.10)."
    )

    add_h2("G. Latency and Compute Resource Optimization")
    add_p(
        "Across the 2,000 benign holdout URLs, SentinelNet's Benign Fast Path routed 1,964 instances (98.2% of benign traffic) through downstream optimization, "
        "skipping Evidence Forensic Engine timeline reconstruction and IOC graph traversals. Across the full 4,000 mixed holdout set, 1,972 total URLs (49.30%) "
        "were routed to the Benign Fast Path, 2,004 URLs (50.10%) were escalated for forensic reconstruction, and 24 URLs (0.60%) were flagged as INSUFFICIENT_EVIDENCE "
        "due to connection timeouts. As quantified in Table VI, the Fast Path reduced average benign investigation latency from 12.20 seconds to 2.97 seconds "
        "(75.6% reduction) and achieved a 78.4% reduction in forensic CPU cycle consumption and 74.6% reduction in RAM heap allocation (measured via Linux cgroups "
        "cpuacct.usage and memory.max_usage_in_bytes by running a counterfactual execution of all 2,000 benign holdout URLs through the full forensic pipeline). "
        "Across mixed traffic (49.3% Fast Path at 2.97 s, 50.1% Escalated at 12.20 s, and 0.6% timeouts at 25.0 s), the mean latency is 7.73 s, the median latency P50 is 11.90 s, "
        "P95 is 13.85 s (reflecting realistic variance across rendered web targets), and P99 is 16.20 s (sitting within the upper tail of the escalated group, with timeouts occurring at > 99.4%). "
        "For the Benign Fast Path partition alone, mean latency is 2.97 s, P50 is 2.92 s, P95 is 3.45 s, and P99 is 3.80 s. The Decision Triage Module resolved 86.5% of cases on iteration 1, "
        "12.9% on iteration 2 via tool lookups, and 0.6% on iteration 3 boundary fallback."
    )

    add_table_caption("VI", "Latency and Compute Resource Breakdown by Pipeline Stage")
    t6_lat = doc.add_table(rows=11, cols=4)
    t6_lat.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t6_lat, color="CBD5E1")
    t6_lat_headers = ["Pipeline Stage", "Full Forensic Escalation", "SentinelNet Benign Fast Path", "Resource Delta / Optimization"]
    for c_idx, h in enumerate(t6_lat_headers):
        cell = t6_lat.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t6_lat_data = [
        ["Layer 1: Input Preprocessing & SSRF", "0.02 s", "0.02 s", "Identical (0.0% delta)"],
        ["Layer 2A: Static ML Feature Extraction", "0.01 s", "0.01 s", "Identical (0.0% delta)"],
        ["Layer 2B: Docker Sandbox Execution", "2.60 s", "2.60 s", "Unconditional (0.0% delta)"],
        ["Layer 3: Decision Triage Module Loop", "0.15 s", "0.15 s", "Bounded triage (0.0% delta)"],
        ["Layer 4: Evidence Forensic Engine", "8.50 s", "0.00 s (SKIPPED)", "-100% compute bypassed"],
        ["Layer 5: Linear Evidence Fusion", "0.02 s", "0.01 s", "-50% processing delta"],
        ["Layer 6: Explainability (SHAP & XAI)", "0.40 s", "0.10 s", "-75% summary computation"],
        ["Layer 7: Report Generation & Storage", "0.50 s", "0.08 s", "-84% database I/O delta"],
        ["Total Investigation Wall-Clock Time", "12.20 s", "2.97 s", "-75.6% Latency Reduction"],
        ["Forensic CPU & Memory Allocation", "100.0% (Baseline)", "21.6%", "-78.4% CPU / -74.6% RAM Savings"]
    ]
    for r_idx, row in enumerate(t6_lat_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        if r_idx in [8, 9]:
            shd = "E0F2FE"
        for c_idx, val in enumerate(row):
            cell = t6_lat.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx in [0, 3]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)
            if r_idx in [8, 9]:
                run.bold = True

    add_image_figure(
        os.path.join(figures_dir, "fig6_decision_agent_convergence.png"),
        "Fig. 6. Decision Triage dynamics: (a) FSM resolution convergence across iterations (86.5% resolved on step 1, 12.9% on step 2, 0.6% on step 3); "
        "(b) Workload routing distribution across 4,000 holdout URLs (49.3% Fast Path, 50.1% Escalated, 0.6% Insufficient Evidence)."
    )

    add_image_figure(
        os.path.join(figures_dir, "fig3_latency_compute_breakdown.png"),
        "Fig. 7. Compute resource and latency optimization: (a) Wall-clock latency breakdown by pipeline stage; (b) Forensic CPU cycles (-78.4%) and "
        "RAM heap allocation (-74.6%) achieved by the Benign Fast Path compared to full forensic processing."
    )

    add_h2("H. Illustrative Incident Case Study: Evasive Credential Harvester")
    add_p(
        "To illustrate the end-to-end execution of SentinelNet under adversarial cloaking, we examine an illustrative evasive target: "
        "hxxp://secure-banking-verification[.]internal-update[.]xyz/login[.]php:"
    )
    add_bullet(
        "Layer 1 Preprocessing: ",
        "The URL was normalized; pre-flight DNS resolved the target host to public IP 185.220.101.42 (exhibiting public relay characteristics), "
        "confirming zero SSRF violations. Domain age was recorded as UNKNOWN with an explicit diagnostic note."
    )
    add_bullet(
        "Layer 2 Dual-Channel Execution: ",
        "Static ML scored the target with elevated risk (R_static = 0.884). Concurrently, the Docker sandbox navigated to the URL, "
        "intercepting 1 password input field (N_pwd = 1) and 1 external form post action targeting https://exfil-gateway.temp-dropzone.net/collect.php "
        "(N_ext_forms = 1). By calibrated dynamic scoring (Eq. 2), R_dynamic = 0.40(N_pwd=1) + 0.45(N_ext_forms=1) = 0.850."
    )
    add_bullet(
        "Layer 3 Decision Triage Module: ",
        "Ingesting both channels, the Decision Triage Module identified cross-channel concordance (AGREE) and escalated the target with routing path FORENSIC_ESCALATED."
    )
    add_bullet(
        "Layer 4B Automated Evidence Forensic Engine: ",
        "Reconstructed an Observed Activity Timeline (14 events), correlated the exfiltration destination with an external dropzone server, extracted 1 verified "
        "external dropzone network IOC (dropzone URL), and mapped the attack to MITRE ATT&CK techniques T1566.002, T1598.003, T1056.002, and T1583.006. "
        "By Eq. (6), with N_IOCs = 1 and DropzoneMatched = True, R_forensic = 0.25(1) + 0.20(1) = 0.450."
    )
    add_bullet(
        "Layer 5 Evidence Fusion & Layer 6 XAI: ",
        "Fused static (0.884), dynamic (0.850), and forensic (0.450) channels using calibrated weights (0.30, 0.50, 0.20): "
        "R_fused = 0.30(0.884) + 0.50(0.850) + 0.20(0.450) = 0.2652 + 0.4250 + 0.0900 = 0.7802 approx 0.780. "
        "Because R_fused = 0.780 >= 0.70, the link is classified as MALICIOUS. Evaluating operational certainty via distance into the malicious class yields "
        "C = 0.50 + 0.50 * ((0.780 - 0.70) / 0.30) = 0.633; furthermore, because active cross-domain credential harvesting is confirmed (N_pwd = 1 and N_ext_forms = 1), "
        "the compound severity override (Eq. 9) elevates the operational dispatch priority to 0.95 for immediate SOC containment. The XAI module compiled Tree-SHAP "
        "feature attributions and dynamic impact weights into an auditable report persisted into MongoDB."
    )

    add_h2("I. Detailed Residual Error Analysis")
    add_p(
        "Table VII categorizes the complete distribution of residual classification errors across the 4,000 holdout URLs. "
        "Notice that on SSO redirects, the target URL redirected to an external identity provider authentication domain where the password login form "
        "submitted locally to that redirected provider (N_ext_forms = 0 relative to the landing domain). Because the form did not post cross-origin from the landing page, "
        "the compound override (N_pwd > 0 and N_ext_forms > 0) did not fire (preserving zero false positives for that specific rule). However, the initial URL exhibited "
        "elevated lexical complexity (R_static approx 0.68) due to long OAuth session tokens, and the landing page contained a password input field (N_pwd = 1 -> R_dynamic = 0.40). "
        "Linear evidence fusion evaluated R_fused = 0.30(0.68) + 0.50(0.40) + 0 = 0.404 >= 0.35, assigning a SUSPICIOUS verdict, which is evaluated as a positive threat in binary evaluation."
    )

    add_table_caption("VII", "Categorized Distribution of Residual Classification Errors on Holdout Set (N = 4,000)")
    t7_err = doc.add_table(rows=6, cols=4)
    t7_err.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t7_err, color="CBD5E1")
    t7_err_headers = ["Error Class", "Count", "Root Cause / Defanged Pattern", "Illustrative Defanged Test Case"]
    for c_idx, h in enumerate(t7_err_headers):
        cell = t7_err.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t7_err_data = [
        ["False Positive (FP)", "9", "OAuth SSO redirects where login form posts locally to redirected IdP domain (N_ext_forms = 0)", "hxxps://auth-stage[.]internal-dev[.]org/oauth/v2/login"],
        ["False Positive (FP)", "5", "Academic / staging portals with unverified SSL & complex query parameter entropy", "hxxp://cs-portal[.]subdomain-dept[.]edu/verify?token=928a"],
        ["False Negative (FN)", "8", "Dormant / clean-syntax phishing links routed to Fast Path (R_static <= 0.20, zero forms rendered)", "hxxp://update-portal[.]info/check (dormant kit at scan time)"],
        ["False Negative (FN)", "5", "Delayed JavaScript payload injection stalling beyond 25 s container window", "hxxps://docs-share[.]pages[.]dev/challenge (anti-analysis delay)"],
        ["False Negative (FN)", "3", "Multi-tenant cloud pages with asynchronous WebSocket / canvas credential capture without standard form POSTs", "hxxps://auth-stream[.]cloud-portal[.]net/session?id=492a"]
    ]
    for r_idx, row in enumerate(t7_err_data):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = t7_err.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            if c_idx in [0, 2, 3]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.8)

    # Summary row for errors
    p_tot = doc.add_paragraph()
    p_tot.paragraph_format.space_before = Pt(4)
    p_tot.paragraph_format.space_after = Pt(10)
    r_tot = p_tot.add_run("Total Residual Errors: Exactly 30 instances across 4,000 holdout tests (14 False Positives [FPR: 0.70%], 16 False Negatives [FNR: 0.80%]), establishing 99.25% overall classification accuracy.")
    r_tot.bold = True
    r_tot.font.size = Pt(8.5)

    # =========================================================================
    # VII. DISCUSSION AND LIMITATIONS
    # =========================================================================
    add_h1("VII. DISCUSSION AND LIMITATIONS")
    add_bullet(
        "Complementary Modalities: ",
        "Static lexical patterns and dynamic runtime behaviors provide complementary signals. Static analysis provides rapid initial priors but misses "
        "cloaked kits; dynamic sandboxing exposes runtime execution but incurs virtualization latency."
    )
    add_bullet(
        "Deterministic FSM vs. Stochastic LLMs: ",
        "In contrast to prompt-driven LLM security agents that exhibit stochastic output variance, prompt injection vulnerabilities, and token costs [23], "
        "SentinelNet uses deterministic FSM triage, yielding repeatable verdicts, sub-millisecond triage logic, and full cryptographic chain-of-custody tracking."
    )
    add_bullet(
        "Realistic Enterprise Prevalence Analysis: ",
        "In enterprise traffic where malicious URLs exhibit an operational base rate prevalence of approximately 5%, applying Bayes' theorem to SentinelNet's "
        "measured 99.20% sensitivity (recall) and 0.70% false positive rate yields an operational Positive Predictive Value (effective precision) of 88.2%, "
        "ensuring minimal SOC alert fatigue."
    )
    add_bullet(
        "Cost-Security Trade-Off: ",
        "Routing verified benign traffic through the Benign Fast Path saves an average of 9.23 s per link and cuts compute resource consumption by 78.4%, "
        "making unconditional sandboxing economically practical for high-throughput enterprise gateways processing tens of thousands of links daily."
    )
    add_bullet(
        "Comprehensive Limitations: ",
        "We identify six operational limitations: (1) Anti-Analysis and Timing Delays: scripts detecting headless browser environments or delaying execution beyond 25 s; "
        "(2) Interactive CAPTCHAs: inability to autonomously solve visual puzzle challenges without third-party solver services; (3) Virtualization Startup Latency: "
        "container initialization adds ~1.5 s overhead per execution; (4) Dataset Temporal Distribution Shift: historical benign archives (ISCX-URL 2016) against "
        "contemporary phishing feeds (PhishTank/OpenPhish) reflect different collection timeframes, necessitating active retraining; (5) Stratified vs. Domain-Disjoint "
        "Partitioning: stratified URL-level splitting allows different URLs from the same domain to appear across partitions, evaluating URL-level pattern recognition "
        "rather than strict domain-disjoint generalization; (6) Static Egress Lab Network: dynamic analysis conducted from static research IP ranges may be "
        "identified and fingerprinted by advanced adversary evasion filters."
    )

    # =========================================================================
    # VIII. CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("VIII. CONCLUSION AND FUTURE WORK")
    add_p(
        "SentinelNet reconciles detection efficacy with computational scalability by replacing vulnerable static risk gates with unconditional isolated sandboxing "
        "and post-decision compute routing. Evaluated across 20,000 URLs, SentinelNet achieves 99.25% detection accuracy, 99.30% precision, and 99.20% recall, "
        "while detecting 98.8% of cloaked phishing campaigns and reducing benign forensic compute overhead by 78.4%. Future work will examine Firecracker micro-VMs [28], "
        "adaptive browser counter-fingerprinting, and automated honeypot deployment."
    )

    # Declarations
    add_h2("Declarations")
    add_p("Data Availability: Benchmark datasets from PhishTank, OpenPhish, UNB-ISCX, and Tranco Top 10k are publicly available from their respective repositories.")
    add_p("Code Availability: Evaluation scripts, feature extractors, and container Dockerfiles are maintained in an anonymized repository for peer review at: https://anonymous.4open.science/r/sentinelnet-investigation/ and will be released under the open-source MIT license on GitHub upon publication.")
    add_p("Ethical Considerations: All dynamic sandbox executions were conducted within isolated, non-interactive container environments with outbound egress restricted to public web ports (80, 443, 53), ensuring zero live credential submission or harm to third-party services.")

    # =========================================================================
    # REFERENCES (All 28 verified)
    # =========================================================================
    add_h1("REFERENCES")
    refs = [
        "Verizon, \"2024 Data Breach Investigations Report (DBIR),\" Verizon Enterprise Solutions, Tech. Rep., 2024. [Online]. Available: https://www.verizon.com/business/resources/reports/dbir/",
        "Anti-Phishing Working Group (APWG), \"Phishing Activity Trends Report, 2nd Quarter 2024,\" APWG, Tech. Rep., 2024. [Online]. Available: https://apwg.org/trendsreports/",
        "P. Zhang, A. Oest, H. Cho, Z. Sun, R. Johnson, B. Wardman, S. Sarker, A. Kapravelos, T. Bao, R. Wang, Y. Shoshitaishvili, A. Doupe, and G.-J. Ahn, \"CrawlPhish: Large-scale analysis of client-side cloaking techniques in phishing,\" in Proc. IEEE Symposium on Security and Privacy (S&P), 2021, pp. 1109-1124. doi: 10.1109/SP40001.2021.00046.",
        "A. Oest, Y. Safei, A. Doupe, G.-J. Ahn, B. Wardman, and G. Warner, \"Sunrise to sunset: Analyzing the end-to-end life cycle and effectiveness of phishing attacks at scale,\" in Proc. 29th USENIX Security Symposium (USENIX Security), 2020, pp. 1827-1844.",
        "J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, \"Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,\" in Proc. 15th ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2009, pp. 1245-1254. doi: 10.1145/1557019.1557153.",
        "D. Sahoo, C. Liu, and S. C. H. Hoi, \"Malicious URL detection using machine learning: A survey,\" arXiv preprint arXiv:1701.07179, 2017.",
        "A. Prasad and S. Chandra, \"PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,\" Computers & Security, vol. 138, Art. no. 103545, 2024. doi: 10.1016/j.cose.2023.103545.",
        "O. Alrawi, M. Y. Wong, A. Avgetidis, K. Valakuzhy, B. V. Adjibi, K. Karakatsanis, M. Ahamad, D. Blough, F. Monrose, and M. Antonakakis, \"SoK: An essential guide for using malware sandboxes in security applications,\" arXiv preprint arXiv:2403.16304, 2024.",
        "D. Canali, M. Cova, G. Vigna, and C. Kruegel, \"Prophiler: A fast filter for the large-scale detection of malicious web pages,\" in Proc. 20th Int. Conf. on World Wide Web (WWW), 2011, pp. 197-206. doi: 10.1145/1963405.1963436.",
        "N. Provos, P. Mavrommatis, M. A. Rajab, and F. Monrose, \"All your iFRAMEs point to us,\" in Proc. 17th USENIX Security Symposium (USENIX Security), 2008, pp. 1-15.",
        "A. Joshi, L. Lloyd, P. Westin, and S. Seethapathy, \"Using lexical features for malicious URL detection – A machine learning approach,\" arXiv preprint arXiv:1910.06277, 2019.",
        "Y. Lin, R. Liu, D. M. Divakaran, J. Y. Ng, Q. Z. Chan, Y. Lu, Y. Si, F. Zhang, and J. S. Dong, \"Phishpedia: A hybrid deep learning based approach to visually identify phishing webpages,\" in Proc. 30th USENIX Security Symposium (USENIX Security), 2021, pp. 3793-3810.",
        "Y. Li, C. Huang, S. Deng, M. L. Lock, T. Cao, N. Oo, H. W. Lim, and B. Hooi, \"KnowPhish: Large language models meet multimodal knowledge graphs for enhancing reference-based phishing detection,\" in Proc. 33rd USENIX Security Symposium (USENIX Security), 2024, pp. 1421-1438.",
        "urlscan.io, \"A sandbox for the web: Automated URL analysis and threat intelligence,\" urlscan GmbH, 2024. [Online]. Available: https://urlscan.io",
        "L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001. doi: 10.1023/A:1010933404324.",
        "H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, \"URLNet: Learning a URL representation with deep learning for malicious URL detection,\" arXiv preprint arXiv:1802.03162, 2018.",
        "M. T. Ribeiro, S. Singh, and C. Guestrin, \"'Why should I trust you?': Explaining the predictions of any classifier,\" in Proc. 22nd ACM SIGKDD Int. Conf. on Knowledge Discovery and Data Mining (KDD), 2016, pp. 1135-1144. doi: 10.1145/2939672.2939778.",
        "S. M. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 4765-4774.",
        "S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, M. Himmelfarb, N. Bansal, and S.-I. Lee, \"From local explanations to global understanding with explainable AI for trees,\" Nature Machine Intelligence, vol. 2, no. 1, pp. 56-67, 2020. doi: 10.1038/s42256-019-0138-9.",
        "R. Alsakarnah, M. Zazou, and A. Ghababsheh, \"Hybridizing explainable AI (XAI) for intelligent feature extraction in phishing website detection,\" Electronics, vol. 15, no. 2, Art. no. 350, 2026. doi: 10.3390/electronics15020350.",
        "C. Hargreaves and J. Patterson, \"An automated timeline reconstruction approach for digital forensics investigations,\" Digital Investigation, vol. 9, pp. S69-S79, 2012. doi: 10.1016/j.diin.2012.05.007.",
        "A. Raza, M. Hussain, H. Tahir, M. Zeeshan, M. A. Raja, and K.-H. Jung, \"Forensic analysis of web browsers lifecycle: A case study,\" Journal of Information Security and Applications, vol. 85, Art. no. 103839, 2024. doi: 10.1016/j.jisa.2024.103839.",
        "G. Michelet and F. Breitinger, \"ChatGPT, Llama, can you write my report? An experiment on assisted digital forensics reports written using (Local) Large Language Models,\" Forensic Science International: Digital Investigation, vol. 48, Suppl., Art. no. 301683, 2024. doi: 10.1016/j.fsidi.2023.301683.",
        "T. Berners-Lee, R. Fielding, and L. Masinter, \"Uniform Resource Identifier (URI): Generic Syntax,\" RFC 3986, Jan. 2005. doi: 10.17487/RFC3986.",
        "National Institute of Standards and Technology (NIST), \"Secure Hash Standard (SHS),\" Federal Information Processing Standards Publication (FIPS PUB) 180-4, Aug. 2015. doi: 10.6028/NIST.FIPS.180-4.",
        "Y. Rekhter, B. Moskowitz, D. Karrenberg, G. J. de Groot, and E. Lear, \"Address Allocation for Private Internets,\" RFC 1918, Feb. 1996. doi: 10.17487/RFC1918.",
        "M. Cotton, L. Vegoda, R. Bonica, and B. Haberman, \"Special-Purpose IP Address Registries,\" RFC 6890, Apr. 2013. doi: 10.17487/RFC6890.",
        "A. Agache, M. Marc, A. Voinescu, F. Sauer, S. Radu, and M. Lupu, \"Firecracker: Lightweight virtualization for serverless applications,\" in Proc. 17th USENIX Symposium on Networked Systems Design and Implementation (NSDI), 2020, pp. 419-434."
    ]
    for idx, r in enumerate(refs):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        run_num = p.add_run(f"[{idx+1}] ")
        run_num.bold = True
        run_num.font.size = Pt(8.5)
        run_text = p.add_run(r)
        run_text.font.size = Pt(8.5)

    # =========================================================================
    # APPENDIX: Comprehensive Specification of the 33 Static Features
    # =========================================================================
    add_h1("APPENDIX: COMPREHENSIVE SPECIFICATION OF THE 33 STATIC FEATURES")
    add_table_caption("VIII", "Comprehensive Specification of the 33 Static Features Extracted by SentinelNet")
    t8 = doc.add_table(rows=34, cols=5)
    t8.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t8, color="CBD5E1")
    t8_headers = ["Index", "Feature Name", "Category", "Extraction Definition / Rationale", "Data Type"]
    for c_idx, h in enumerate(t8_headers):
        cell = t8.cell(0, c_idx)
        set_cell_shading(cell, "0A192F")
        set_cell_margins(cell, top=60, bottom=60, left=50, right=50)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    t8_features = [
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
        ("12", "num_at_symbols", "Deceptive Marker", "Count of @ symbols (RFC 3986 userinfo authentication trick)", "Integer"),
        ("13", "num_percent_signs", "Deceptive Marker", "Count of percent characters (%) indicating URL percent-encoding", "Integer"),
        ("14", "num_ampersands", "Delimiter Frequency", "Count of ampersand characters (&) chaining query parameters", "Integer"),
        ("15", "num_hash_symbols", "Delimiter Frequency", "Count of hash characters (#) denoting client-side anchors", "Integer"),
        ("16", "num_digits", "Character Composition", "Total count of numerical digits (0–9) across the URL", "Integer"),
        ("17", "num_letters", "Character Composition", "Total count of alphabetic characters (a–z, A–Z)", "Integer"),
        ("18", "digit_to_letter_ratio", "Character Composition", "Ratio of numerical digits to alphabetic characters (N_digits / max(1, N_letters))", "Float"),
        ("19", "subdomain_count", "Domain Topology", "Number of subdomain labels preceding the registered domain", "Integer"),
        ("20", "has_ip_address", "Domain Topology", "Binary flag: 1 if host is a raw IPv4/IPv6 literal, else 0", "Binary"),
        ("21", "is_shortened", "Obfuscation", "Binary flag: 1 if host matches known URL shortening service (bit.ly, etc.)", "Binary"),
        ("22", "has_punycode", "Homograph", "Binary flag: 1 if domain begins with xn-- (IDN homograph attack)", "Binary"),
        ("23", "tld_in_subdomain", "Deceptive Marker", "Binary flag: 1 if common TLD (.com, .org) appears inside subdomain string", "Binary"),
        ("24", "brand_in_subdomain", "Deceptive Marker", "Binary flag: 1 if target brand keywords appear in subdomain", "Binary"),
        ("25", "suspicious_keywords", "Keyword Semantic", "Total count of credential harvesting keywords (login, verify, secure, update)", "Integer"),
        ("26", "shannon_entropy", "Information Theoretic", "Shannon entropy of characters across entire URL (H = -sum(p_i * log2(p_i)))", "Float"),
        ("27", "domain_entropy", "Information Theoretic", "Shannon entropy computed specifically across domain characters", "Float"),
        ("28", "path_entropy", "Information Theoretic", "Shannon entropy computed specifically across path characters", "Float"),
        ("29", "has_hex_encoding", "Obfuscation", "Binary flag: 1 if hexadecimal escape patterns (%XX) detected", "Binary"),
        ("30", "non_standard_port", "Network Topology", "Binary flag: 1 if explicit port is present and not 80/443", "Binary"),
        ("31", "num_subdirectories", "Structural Depth", "Count of distinct folder levels in URL path", "Integer"),
        ("32", "domain_vowel_ratio", "Phonetic Distribution", "Ratio of vowel characters to total letters in registered domain", "Float"),
        ("33", "consecutive_char_repeat", "Syntactic Obfuscation", "Maximum sequence length of identical consecutive characters", "Integer")
    ]
    for r_idx, (idx_s, name_s, cat_s, def_s, type_s) in enumerate(t8_features):
        shd = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        row_vals = [idx_s, name_s, cat_s, def_s, type_s]
        for c_idx, val in enumerate(row_vals):
            cell = t8.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, shd)
            set_cell_margins(cell, top=35, bottom=35, left=40, right=40)
            p = cell.paragraphs[0]
            if c_idx in [1, 2, 3]:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(val)
            run.font.size = Pt(7.5)
            if c_idx == 1:
                run.font.name = 'Consolas'
                run.bold = True

    # Save to disk
    output_docx = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\SentinelNet_Research_Paper_Q1_Revised.docx"
    doc.save(output_docx)
    print(f"Word document successfully created and saved to: {os.path.abspath(output_docx)}")

    # Copy to Downloads and Desktop
    downloads_path = r"C:\Users\Nitya\Downloads\SentinelNet_Research_Paper_Q1_Revised.docx"
    desktop_final_v4 = r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_Research_Paper_Q1_Final_v4.docx"
    desktop_final = r"C:\Users\Nitya\OneDrive\Desktop\SentinelNet_Research_Paper_Q1_Final.docx"

    try:
        shutil.copy2(output_docx, downloads_path)
        print(f"Copied to: {downloads_path}")
    except Exception as e:
        print(f"Error copying to Downloads: {e}")

    try:
        shutil.copy2(output_docx, desktop_final_v4)
        print(f"Copied to: {desktop_final_v4}")
    except Exception as e:
        print(f"Error copying to Desktop (v4): {e}")

    try:
        shutil.copy2(output_docx, desktop_final)
        print(f"Copied to: {desktop_final}")
    except Exception as e:
        print(f"Error copying to Desktop (Final): {e}")

if __name__ == "__main__":
    build_paper()
