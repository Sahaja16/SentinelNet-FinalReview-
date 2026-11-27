"""
Layer 4: AI Report Generator — SentinelNet Multi-Agent Framework
Architecture Blueprint:
- BENIGN path -> concise clearance summary: URL, verdict, confidence, why it was cleared
- ESCALATED path -> full forensic report: attack timeline, network + suspicious indicators,
  IOCs, evidence references & hashes, investigation conclusion
Summarizes the decision already made — cannot introduce or overturn a verdict.
"""
from typing import Dict

from app.models.schemas import ScanRecord, ReportResult
from app.services.evidence import save_final_artifact

def generate_security_report(record: ScanRecord) -> ReportResult:
    """
    Dual-mode report generator reflecting the multi-agent architecture.
    """
    scan_id = record.scan_id
    url = record.url
    routing_path = record.routing_path or (
        "BENIGN_FAST_PATH" if (record.decision_agent and record.decision_agent.classification == "BENIGN")
        else ("EVIDENCE_AGENT_ESCALATED" if record.decision_agent and record.decision_agent.classification == "MALICIOUS" else "SUSPICIOUS_REVIEW")
    )

    verdict = (
        record.decision_agent.classification if record.decision_agent
        else (record.final_assessment.classification if record.final_assessment else "INSUFFICIENT_EVIDENCE")
    )
    risk_score = (
        record.decision_agent.risk_score if record.decision_agent
        else (record.final_assessment.risk_score if record.final_assessment else None)
    )
    confidence = (
        record.decision_agent.confidence if record.decision_agent
        else (record.final_assessment.confidence if record.final_assessment else 0.0)
    )
    risk_text = f"{risk_score * 100:.1f}%" if risk_score is not None else "Unavailable"
    confidence_text = f"{confidence * 100:.1f}%" if confidence is not None else "Unavailable"

    static_res = record.static_analysis
    sandbox_res = record.sandbox
    decision_res = record.decision_agent
    xai_res = record.xai
    forensic_res = record.forensics
    evidence_res = record.evidence
    fusion = record.evidence_fusion

    sections: Dict[str, str] = {}
    if fusion and fusion.channels:
        sections["Evidence Channel Availability"] = "\n".join(
            f"- {name}: {channel.get('status')}"
            + (
                f", risk {channel['score'] * 100:.1f}%, normalized weight "
                f"{channel.get('normalized_weight', 0) * 100:.1f}%"
                if channel.get("score") is not None
                else f", {channel.get('reason') or 'not included in the score'}"
            )
            for name, channel in fusion.channels.items()
        )

    if verdict == "BENIGN":
        report_type = "concise_clearance_summary"
        routing_path = "BENIGN_FAST_PATH"
        
        # 1. Clearance Summary (Fix 4 semantic requirement)
        sections["1. Clearance Summary"] = (
            f"Target URL '{url}' was classified BENIGN with a fused risk score of {risk_text} "
            f"and evidence confidence of {confidence_text}. This is an automated assessment, not a guarantee "
            "that the site is legitimate or free of threats. See the channel and evidence details below."
        )

        # 2. Scope & Target Attributes
        pre = record.preprocessing
        dom = pre.domain if pre else 'N/A'
        host = pre.hostname if pre else 'N/A'
        sections["2. Scope & Target Attributes"] = "\n".join([
            f"- Target URL: {url}",
            f"- Registered Domain: {dom}",
            f"- Hostname: {host}",
            f"- Scan Identifier: {scan_id}"
        ])

        # 3. Decision Agent Agreement
        agreement = decision_res.evidence_agreement if decision_res else "UNAVAILABLE"
        reasoning = (decision_res.reasoning_summary or decision_res.reasoning) if decision_res else "No decision rationale was recorded."
        sections["3. Decision Agent Agreement"] = "\n".join([
            f"- Evidence Agreement: {agreement}",
            "- Agent Decision: BENIGN",
            f"- Reasoning: {reasoning}"
        ])

        # 4. Dynamic Sandbox Validation
        if sandbox_res and (sandbox_res.page_content_captured or sandbox_res.network_capture_available):
            sections["4. Dynamic Sandbox Validation"] = "\n".join([
                f"- Sandbox Status: {sandbox_res.status}",
                f"- Page Content Captured: {'Yes' if sandbox_res.page_content_captured else 'No'}",
                f"- Page Title: '{sandbox_res.page_title if sandbox_res.page_content_captured else 'Unavailable'}'",
                f"- Final Landing URL: {sandbox_res.final_url if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Password Fields Observed: {sandbox_res.password_fields if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Form Actions: {sandbox_res.forms_detected if sandbox_res.page_content_captured else 'Unavailable'} (External: {sandbox_res.external_forms if sandbox_res.page_content_captured else 'Unavailable'})",
                f"- Network Requests Intercepted: {sandbox_res.network_request_count if sandbox_res.network_capture_available else 'Unavailable'}",
                f"- Session Cookies Collected: {sandbox_res.cookies_count if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Screenshot Captured: {'Yes' if sandbox_res.screenshot_file else 'No'}",
                f"- Capture Notice: {sandbox_res.error or 'None'}",
            ])
        else:
            sections["4. Dynamic Sandbox Validation"] = (
                f"Dynamic execution was {sandbox_res.status if sandbox_res else 'UNAVAILABLE'}: "
                f"{sandbox_res.error if sandbox_res and sandbox_res.error else 'No browser telemetry was captured.'}"
            )

        # 5. Explainability & Cross-Check
        if xai_res and xai_res.cross_check:
            sections["5. Explainability & Cross-Check"] = "\n".join([
                f"- Synthesis Status: {xai_res.cross_check.status}",
                f"- Static Finding: {xai_res.cross_check.static_finding}",
                f"- Behavioral Finding: {xai_res.cross_check.behavioral_finding}",
                f"- Audit Trail: {xai_res.cross_check.synthesis_rationale}"
            ])
        else:
            sections["5. Explainability & Cross-Check"] = "No explainability cross-check was recorded."

        # Assemble Markdown
        md_lines = [
            f"# SentinelNet Threat Intelligence — Clearance Summary",
            f"**Scan ID**: {scan_id} | **Target**: {url} | **Verdict**: **BENIGN** | **Risk**: {risk_text} | **Confidence**: {confidence_text}\n"
        ]
        for title, body in sections.items():
            md_lines.append(f"## {title}\n{body}\n")
        markdown_content = "\n".join(md_lines)

    elif verdict in ("SUSPICIOUS", "INSUFFICIENT_EVIDENCE", "UNKNOWN"):
        is_suspicious = verdict == "SUSPICIOUS"
        report_type = (
            "suspicious_review_report" if is_suspicious
            else "unknown_review_report" if verdict == "UNKNOWN"
            else "inconclusive_investigation_report"
        )
        routing_path = "SUSPICIOUS_REVIEW" if is_suspicious else "INSUFFICIENT_EVIDENCE_REVIEW"

        summary_title = (
            "Suspicious Review Summary" if is_suspicious
            else "Unknown Verdict Review Summary" if verdict == "UNKNOWN"
            else "Inconclusive Investigation Summary"
        )
        sections[f"1. {summary_title}"] = (
            f"Target URL '{url}' received classification {verdict} with a fused risk score of {risk_text} "
            f"and evidence confidence of {confidence_text}. The target is not verified safe; "
            "review the available evidence and the unavailable channels before taking action."
        )

        # 2. Scope & Target Attributes
        pre = record.preprocessing
        dom = pre.domain if pre else 'N/A'
        host = pre.hostname if pre else 'N/A'
        sections["2. Scope & Target Attributes"] = "\n".join([
            f"- Target URL: {url}",
            f"- Registered Domain: {dom}",
            f"- Hostname: {host}",
            f"- Scan Identifier: {scan_id}"
        ])

        # 3. Decision Agent Audit
        agreement = decision_res.evidence_agreement if decision_res else "UNAVAILABLE"
        reasoning = (decision_res.reasoning_summary or decision_res.reasoning) if decision_res else "No decision rationale was recorded."
        sections["3. Decision Agent Audit"] = "\n".join([
            f"- Evidence Agreement: {agreement}",
            f"- Agent Decision: {verdict} REVIEW (manual triage / re-scan may be appropriate)",
            f"- Reasoning: {reasoning}"
        ])

        # 4. Dynamic Sandbox Observations
        if sandbox_res and (sandbox_res.page_content_captured or sandbox_res.network_capture_available):
            err_note = f" (Notice: {sandbox_res.error})" if sandbox_res.error else ""
            sections["4. Dynamic Sandbox Observations"] = "\n".join([
                f"- Sandbox Status: {sandbox_res.status}{err_note}",
                f"- Page Title: '{sandbox_res.page_title if sandbox_res.page_content_captured else 'Unavailable'}'",
                f"- Final Landing URL: {sandbox_res.final_url if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Forms Detected: {sandbox_res.forms_detected if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Network Requests Intercepted: {sandbox_res.network_request_count if sandbox_res.network_capture_available else 'Unavailable'}",
                f"- Evidence manifest entries: {len(evidence_res.artifacts) if evidence_res else 0}"
            ])
        else:
            sections["4. Dynamic Sandbox Observations"] = f"Dynamic execution incomplete or timed out: {sandbox_res.error if sandbox_res else 'No telemetry'}."

        # 5. Remediation Guidance & Actionable Next Steps
        sections["5. Recommended Operational Actions"] = "\n".join([
            "1. Apply temporary monitoring on target domain in enterprise outbound gateways.",
            "2. Conduct scheduled automated re-scan via SentinelNet to detect dynamic cloaking or weaponization.",
            "3. Manually review network requests in evidence vault if accessed by corporate users."
        ])

        # Assemble Markdown
        md_lines = [
            f"# SentinelNet Threat Intelligence — {'Suspicious Review' if is_suspicious else 'Unknown Verdict Review' if verdict == 'UNKNOWN' else 'Inconclusive Investigation'} Report",
            f"**Scan ID**: {scan_id} | **Target**: {url} | **Verdict**: **{verdict}** | **Risk Score**: {risk_text}\n"
        ]
        for title, body in sections.items():
            md_lines.append(f"## {title}\n{body}\n")
        markdown_content = "\n".join(md_lines)

    elif verdict == "MALICIOUS":
        # MALICIOUS PATH
        report_type = "full_forensic_report"
        routing_path = "EVIDENCE_AGENT_ESCALATED"

        # 1. Executive Summary (Fix 4 semantic requirement)
        sections["1. Executive Summary"] = (
            f"Target URL '{url}' was classified MALICIOUS with a fused risk score of {risk_text} "
            f"and evidence confidence of {confidence_text}. The classification is based on the recorded "
            "channel outputs and observed threat factors below."
        )

        # 2. Target Identification & Scope
        pre = record.preprocessing
        norm_url = pre.normalized_url if pre else url
        dom = pre.domain if pre else 'N/A'
        sch = pre.scheme if pre else 'N/A'
        port = pre.port if (pre and pre.port) else 'Default'
        sub_cnt = pre.subdomain_count if pre else 'N/A'
        sections["2. Target Identification & Scope"] = "\n".join([
            f"- Target URL: {url}",
            f"- Normalized URL: {norm_url}",
            f"- Registered Domain: {dom}",
            f"- Scheme: {sch} | Port: {port}",
            f"- Subdomain Count: {sub_cnt}",
            f"- Scan Identifier: {scan_id}"
        ])

        # 3. Static Machine Learning Analysis
        if static_res:
            feat_sample = [f"{k}: {v}" for k, v in list(static_res.features.items())[:8]]
            model_probability = (
                f"{static_res.phishing_probability * 100:.1f}%"
                if static_res.phishing_probability is not None
                else f"MODEL UNAVAILABLE ({static_res.model_error or 'no probability returned'})"
            )
            sections["3. Static Machine Learning Analysis"] = (
                f"Static feature vector extraction:\n"
                f"- Extracted Feature Vector: {len(static_res.features)} features\n"
                f"- Prediction: {static_res.prediction} (Phishing Probability: {model_probability})\n"
                f"- Key Lexical Properties: {', '.join(feat_sample)}"
            )
        else:
            sections["3. Static Machine Learning Analysis"] = "Static analysis feature data not available."

        # 4. Dynamic Sandbox Telemetry
        if sandbox_res and (sandbox_res.page_content_captured or sandbox_res.network_capture_available):
            engine = sandbox_res.execution_engine.replace('_', ' ').upper()
            ext_doms = (
                ', '.join(sandbox_res.external_domains[:5])
                if sandbox_res.network_capture_available and sandbox_res.external_domains
                else ('None recorded' if sandbox_res.network_capture_available else 'Unavailable')
            )
            sections["4. Dynamic Sandbox Telemetry"] = "\n".join([
                f"- Execution Engine: {engine}",
                f"- Duration: {sandbox_res.duration_seconds}s",
                f"- Final Landing URL: {sandbox_res.final_url if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Redirect Hops: {sandbox_res.redirect_count if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- Network Requests: {sandbox_res.network_request_count if sandbox_res.network_capture_available else 'Unavailable'} (External: {sandbox_res.external_network_requests if sandbox_res.network_capture_available else 'Unavailable'})",
                f"- Forms Detected: {sandbox_res.forms_detected if sandbox_res.page_content_captured else 'Unavailable'} (External Action Targets: {sandbox_res.external_forms if sandbox_res.page_content_captured else 'Unavailable'})",
                f"- Password Fields: {sandbox_res.password_fields if sandbox_res.page_content_captured else 'Unavailable'} | Payment Fields: {sandbox_res.payment_fields if sandbox_res.page_content_captured else 'Unavailable'}",
                f"- External Domains Contacted: {ext_doms}",
                f"- Capture Status: {sandbox_res.status}; error: {sandbox_res.error or 'None'}",
            ])
        else:
            sections["4. Dynamic Sandbox Telemetry"] = (
                f"Sandbox status: {sandbox_res.status if sandbox_res else 'UNAVAILABLE'}; "
                f"error: {sandbox_res.error if sandbox_res and sandbox_res.error else 'No telemetry captured.'}"
            )

        # 5. Decision Agent Audit & Evidence Agreement
        if decision_res:
            sections["5. Decision Agent Audit & Evidence Agreement"] = "\n".join([
                f"- Classification: {decision_res.classification}",
                f"- Evidence Agreement: {decision_res.evidence_agreement}",
                f"- Reasoning: {decision_res.reasoning_summary or decision_res.reasoning}",
                f"- Bounded Agent Steps: {len(decision_res.trace)} steps recorded in audit trace"
            ])
        else:
            sections["5. Decision Agent Audit & Evidence Agreement"] = "Decision agent audit is unavailable."

        # 6. Explainable AI (SHAP & Cross-Check)
        xai_lines = []
        if xai_res and xai_res.important_features:
            xai_lines = [
                f"- {f.feature}: value={f.value} (SHAP {f.shap_value:+0.3f}, pushes {f.direction})"
                for f in xai_res.important_features[:5]
            ]
        cross_note = f"\nCross-Check Synthesis: {xai_res.cross_check.synthesis_rationale}" if (xai_res and xai_res.cross_check) else ""
        sections["6. Explainable AI (SHAP & Cross-Check)"] = (
            "Top Contributing Static Features:\n" + "\n".join(xai_lines) + cross_note
        )

        # 7. Chronological Attack Timeline
        if forensic_res and forensic_res.timeline:
            t_lines = [
                f"- [{e.timestamp.split('T')[-1][:8] if 'T' in e.timestamp else e.timestamp}] ({e.severity.upper()}) {e.event_type}: {e.description} (Ref: {e.evidence_reference})"
                for e in forensic_res.timeline[:10]
            ]
            sections["7. Chronological Attack Timeline"] = "Chronological Incident Reconstruction:\n" + "\n".join(t_lines)
        else:
            sections["7. Chronological Attack Timeline"] = "No timeline events were extracted from the available evidence."

        # 8. Verified Indicators of Compromise (IOCs)
        if forensic_res and forensic_res.iocs:
            ioc_lines = [f"- [{ioc.type}] {ioc.value} (Source: {ioc.evidence_reference})" for ioc in forensic_res.iocs]
            sections["8. Verified Indicators of Compromise (IOCs)"] = "Observed Threat Indicators (Strictly Evidence-Backed):\n" + "\n".join(ioc_lines)
        else:
            sections["8. Verified Indicators of Compromise (IOCs)"] = "No IOCs were extracted from the available evidence."

        # 9. Threat Intelligence & Attack Objectives
        objs = [f"- Objective: {obj}" for obj in forensic_res.attack_objectives] if (forensic_res and forensic_res.attack_objectives) else ["- No attack objective was extracted from the available evidence."]
        art_count = len(evidence_res.artifacts) if evidence_res else 0
        sections["9. Threat Intelligence & Attack Objectives"] = (
            "Correlated Threat Objectives:\n" + "\n".join(objs) +
            f"\n\nForensic Repository Integrity:\n- Total Artifacts Cataloged: {art_count}\n"
            "- Cryptographic Scheme: SHA-256"
        )

        # 10. Multi-Channel Synthesis & Final Verdict
        sections["10. Multi-Channel Synthesis & Final Verdict"] = "\n".join([
            f"Authoritative Classification: {verdict}",
            f"Unified Risk Score: {risk_text} | Confidence: {confidence_text}",
            "Routing Path: EVIDENCE AGENT ESCALATED"
        ])

        # 11. Remediation Guidance & Actionable Next Steps
        sections["11. Remediation Guidance & Actionable Next Steps"] = "\n".join([
            "1. IMMEDIATE ACTION: Add target domain and IP to enterprise DNS firewalls and web proxies.",
            "2. Revoke any corporate credentials submitted from workstations to this URL.",
            "3. Ingest extracted IOCs into SIEM / EDR detection rules.",
            "4. Preserve cryptographically signed evidence vault artifacts for forensic record."
        ])

        # Assemble Markdown
        md_lines = [
            f"# SentinelNet Forensic Threat Intelligence Report",
            f"**Scan ID**: {scan_id} | **Target**: {url} | **Verdict**: **{verdict}** | **Risk Score**: {risk_text}\n"
        ]
        for title, body in sections.items():
            md_lines.append(f"## {title}\n{body}\n")
        markdown_content = "\n".join(md_lines)

    # Persist report artifacts
    save_final_artifact(scan_id, "report.json", {
        "scan_id": scan_id,
        "url": url,
        "verdict": verdict,
        "report_type": report_type,
        "routing_path": routing_path,
        "sections": sections
    })
    save_final_artifact(scan_id, "report.md", markdown_content)

    return ReportResult(
        status="COMPLETED",
        mode="deterministic_template",
        report_type=report_type,
        routing_path=routing_path,
        sections=sections,
        markdown_content=markdown_content
    )
