import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

from app.models.schemas import (
    ForensicResult,
    ForensicEvent,
    IocItem,
    SandboxResult,
    StaticAnalysisResult
)
from app.services.evidence import get_scan_dir, save_processed_evidence
from app.utils.logger import logger

def analyze_forensic_evidence(
    scan_id: str,
    target_url: str,
    sandbox_result: SandboxResult,
    classification: Optional[str] = None,
    static_result: Optional[StaticAnalysisResult] = None,
    evidence_agent_executed: bool = False
) -> ForensicResult:
    """
    Consumes raw dynamic sandbox artifacts, network telemetry, and static analysis
    to generate a chronological forensic timeline, extract verified IOCs, and identify attack objectives.
    """
    scan_dir = get_scan_dir(scan_id)
    raw_dir = scan_dir / "raw"

    timeline_events: List[ForensicEvent] = []
    iocs: List[IocItem] = []
    objectives: List[str] = []

    # Read raw event timeline if available
    raw_timeline_file = raw_dir / "event_timeline.json"
    if raw_timeline_file.exists():
        try:
            raw_events = json.loads(raw_timeline_file.read_text(encoding="utf-8"))
            for evt in raw_events:
                timeline_events.append(ForensicEvent(
                    timestamp=evt.get("timestamp", ""),
                    event_type=evt.get("event_type", "event"),
                    description=evt.get("description", ""),
                    severity=evt.get("severity", "info"),
                    evidence_reference=evt.get("evidence_reference", "event_timeline.json")
                ))
        except Exception as e:
            logger.error(f"[{scan_id}] Failed to load raw event_timeline.json: {e}")

    # Fallback / Lifecycle enrichment: ensure comprehensive chronological provenance
    import datetime
    now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
    base_timestamp = timeline_events[0].timestamp if (timeline_events and timeline_events[0].timestamp) else now_str

    # 1. Pipeline submission start event
    has_start = any(e.event_type in ("navigation_started", "navigation_start", "investigation_initiated") for e in timeline_events)
    if not has_start:
        timeline_events.insert(0, ForensicEvent(
            timestamp=base_timestamp,
            event_type="navigation_start",
            description=f"Initial sandbox navigation to {target_url}",
            severity="info",
            evidence_reference="sandbox:navigation"
        ))

    # 2. Static ML Evaluation event
    if static_result:
        has_static = any(e.event_type in ("static_ml_evaluation", "static_analysis") for e in timeline_events)
        if not has_static:
            ml_sev = "high" if static_result.phishing_probability >= 0.6 else "info"
            insert_idx = 1 if len(timeline_events) > 0 else 0
            timeline_events.insert(insert_idx, ForensicEvent(
                timestamp=base_timestamp,
                event_type="static_ml_evaluation",
                description=f"Static feature model evaluated lexical features (Phishing Risk: {static_result.phishing_probability:.1%}, Prediction: {static_result.prediction.upper()})",
                severity=ml_sev,
                evidence_reference="static_ml:model"
            ))

    # 3. Dynamic sandbox metrics fallback & redirect chain validation
    if sandbox_result.redirect_count > 0:
        existing_descs = " ".join(e.description for e in timeline_events)
        for hop_i, hop in enumerate(sandbox_result.redirect_chain):
            if hop != target_url and hop not in existing_descs:
                timeline_events.append(ForensicEvent(
                    timestamp=now_str,
                    event_type="redirect",
                    description=f"Observed redirect hop {hop_i}: {hop}",
                    severity="warning",
                    evidence_reference=f"sandbox:redirect_chain[{hop_i}]"
                ))

    if sandbox_result.password_fields > 0:
        has_pwd = any("password" in e.event_type.lower() or "credential" in e.event_type.lower() for e in timeline_events)
        if not has_pwd:
            timeline_events.append(ForensicEvent(
                timestamp=now_str,
                event_type="credential_prompt",
                description=f"Discovered {sandbox_result.password_fields} password input field(s)",
                severity="high",
                evidence_reference="page.html:password_input"
            ))

    if sandbox_result.forms_detected > 0:
        has_form = any("form" in e.event_type.lower() for e in timeline_events)
        if not has_form:
            timeline_events.append(ForensicEvent(
                timestamp=now_str,
                event_type="form_detected",
                description=f"Detected {sandbox_result.forms_detected} interactive forms ({sandbox_result.external_forms} external)",
                severity="warning" if sandbox_result.external_forms > 0 else "info",
                evidence_reference="page.html:form"
            ))

    # 4. Decision Agent synthesis event
    if classification:
        dec_sev = "critical" if classification == "MALICIOUS" else ("warning" if classification == "INSUFFICIENT_EVIDENCE" else "info")
        timeline_events.append(ForensicEvent(
            timestamp=now_str,
            event_type="decision_agent_evaluation",
            description=f"Decision Agent synthesized static ML and dynamic telemetry. Verdict: {classification}",
            severity=dec_sev,
            evidence_reference="decision_agent:verdict"
        ))

    # 5. Malicious escalation packaging event
    if classification == "MALICIOUS":
        timeline_events.append(ForensicEvent(
            timestamp=now_str,
            event_type="threat_isolation",
            description="Malicious threat verified. Prepared Evidence Agent input package with SHA-256 integrity hashes.",
            severity="high",
            evidence_reference="evidence_vault:manifest"
        ))

    # Read network requests for IOC extraction
    raw_network_file = raw_dir / "network.json"
    network_requests = []
    if raw_network_file.exists():
        try:
            network_requests = json.loads(raw_network_file.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error(f"[{scan_id}] Failed to load raw network.json: {e}")

    # 1. Extract IOCs strictly from observed activity
    seen_iocs = set()

    def add_ioc(ioc_type: str, val: str, ref: str):
        if not val:
            return
        clean_val = str(val).strip()
        key = (ioc_type, clean_val.lower())
        if key in seen_iocs:
            return
        seen_iocs.add(key)
        iocs.append(IocItem(type=ioc_type, value=clean_val, evidence_reference=ref))

    # Submitted & final URLs
    add_ioc("URL", target_url, "scan_result.json:submitted_url")
    if sandbox_result.final_url and sandbox_result.final_url != target_url:
        add_ioc("URL", sandbox_result.final_url, "scan_result.json:final_url")

    # Redirect chain targets
    for i, hop in enumerate(sandbox_result.redirect_chain):
        if hop != target_url:
            add_ioc("REDIRECT", hop, f"scan_result.json:redirect_chain[{i}]")

    # Domains
    target_domain = (urlparse(target_url).hostname or "").lower()
    if target_domain:
        add_ioc("DOMAIN", target_domain, "scan_result.json:submitted_domain")
    
    final_domain = (urlparse(sandbox_result.final_url or target_url).hostname or "").lower()
    if final_domain and final_domain != target_domain:
        add_ioc("DOMAIN", final_domain, "scan_result.json:final_domain")

    for dom in (sandbox_result.external_domains or []):
        if dom:
            add_ioc("DOMAIN", dom.lower(), "network.json:external_domains")

    # Extract external domains and exfiltration URLs from network.json
    for req in network_requests:
        r_dom = (req.get("domain") or "").lower()
        if r_dom and r_dom != target_domain and r_dom != final_domain:
            add_ioc("DOMAIN", r_dom, f"network.json:{req.get('id', 'req')}")
        if req.get("is_external") and req.get("method") == "POST":
            add_ioc("URL", req.get("url"), f"network.json:{req.get('id', 'post_exfil')}")

    # Raw IP hostname if used
    import re
    ip_pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
    if re.match(ip_pattern, target_domain):
        add_ioc("IP", target_domain, "scan_result.json:ip_hostname")
    for dom in (sandbox_result.external_domains or []):
        if re.match(ip_pattern, dom):
            add_ioc("IP", dom, "network.json:ip_destination")

    # 2. Identify Attack Objectives from observed evidence
    if sandbox_result.password_fields > 0 or sandbox_result.forms_detected > 0:
        if sandbox_result.external_forms > 0 or sandbox_result.password_fields > 0:
            objectives.append("Credential Harvesting: Input form configured to collect user passwords and submit credentials.")
    
    if sandbox_result.payment_fields > 0:
        objectives.append("Financial / Payment Fraud: Sensitive payment card and billing fields observed.")

    if sandbox_result.redirect_count > 0:
        if final_domain != target_domain:
            objectives.append(f"Evasion & Cloaking: Unilateral redirect across distinct administrative domains ({target_domain} -> {final_domain}).")
        else:
            objectives.append(f"Redirection & Obfuscation: Observed {sandbox_result.redirect_count} sequential redirect hops to obscure destination.")

    if sandbox_result.external_network_requests > 3 or sandbox_result.external_forms > 0:
        objectives.append(f"External Resource Exfiltration / Telemetry: Observed requests directed to off-domain destinations.")

    if static_result and static_result.phishing_probability >= 0.70:
        objectives.append(f"Deceptive Phishing Lure: Lexical and algorithmic analysis identified deceptive brand imitation heuristics (Phishing Risk: {static_result.phishing_probability:.1%}).")

    if classification == "MALICIOUS" and not objectives:
        objectives.append("Malicious Infrastructure: High-risk indicators confirmed fraudulent intent and deceptive web behavior.")

    # 3. Impact Assessment
    if classification == "MALICIOUS":
        impact_level = "HIGH RISK  -  Malicious target identified. Direct threat of user credential harvesting, session hijacking, or deceptive brand impersonation."
    elif classification == "INSUFFICIENT_EVIDENCE":
        impact_level = "The investigation did not contain sufficient evidence for a definitive benign or malicious classification."
    elif classification == "BENIGN":
        impact_level = "The investigation found sufficient evidence supporting benign classification."
    elif "Financial / Payment Fraud" in str(objectives) or "Credential Harvesting" in str(objectives):
        impact_level = "HIGH RISK  -  Direct risk of user account takeover and credential theft upon interaction."
    elif sandbox_result.redirect_count > 2 or sandbox_result.external_forms > 0:
        impact_level = "ELEVATED RISK  -  Deceptive navigation path and external form handling detected."
    elif sandbox_result.executed:
        impact_level = "LOW IMPACT  -  Dynamic sandbox inspection observed standard web content without deceptive credential-harvesting mechanisms."
    else:
        impact_level = "MINIMAL IMPACT  -  Dynamic execution completed without critical threat detections."

    result = ForensicResult(
        timeline=timeline_events,
        iocs=iocs,
        attack_objectives=objectives,
        impact_assessment=impact_level,
        evidence_agent_executed=evidence_agent_executed
    )

    # Save to processed evidence directory
    save_processed_evidence(scan_id, "forensic_findings.json", result.model_dump())
    save_processed_evidence(scan_id, "timeline.json", [e.model_dump() for e in timeline_events])
    save_processed_evidence(scan_id, "iocs.json", [i.model_dump() for i in iocs])

    return result

def run_evidence_agent(
    scan_id: str,
    target_url: str,
    sandbox_result: SandboxResult,
    routing_path: str = "EVIDENCE_AGENT_ESCALATED"
) -> ForensicResult:
    """
    Executes the Evidence Agent conditionally based on the Decision Agent routing point.
    If routing_path == 'BENIGN_FAST_PATH': Evidence Agent is SKIPPED (no timeline reconstruction,
    no IOC extraction; raw evidence still retained).
    If routing_path == 'EVIDENCE_AGENT_ESCALATED': reconstructs attack timeline, correlates network/forms,
    and extracts verified IOCs.
    """
    if routing_path == "BENIGN_FAST_PATH":
        logger.info(f"[{scan_id}] Evidence Agent SKIPPED (Benign Fast Path active; raw evidence retained).")
        result = ForensicResult(
            timeline=[],
            iocs=[],
            attack_objectives=[],
            impact_assessment="Benign Fast Path: Target classified as BENIGN. Evidence Agent skipped to optimize compute; raw evidence artifacts preserved in vault.",
            evidence_agent_executed=False
        )
        save_processed_evidence(scan_id, "forensic_findings.json", result.model_dump())
        return result

    logger.info(f"[{scan_id}] Evidence Agent EXECUTING (Escalated forensic investigation).")
    return analyze_forensic_evidence(scan_id, target_url, sandbox_result)

