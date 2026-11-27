"""
SentinelNet Orchestrator — Multi-Agent Framework Execution Pipeline
Architecture Flow:
URL Input
  -> Preprocessing & Canonical Normalization (RFC 3986 + SHA-256)
  -> Intelligent URL Reputation Cache Lookup:
     - IF CACHE HIT (valid & non-expired) -> Reconstitute ScanRecord -> MongoDB -> STOP (skips sandbox)
  -> IF CACHE MISS / EXPIRED / BYPASSED:
     -> Static ML + Dynamic Sandbox (Dual Execution)
     -> Save Investigation Document to MongoDB (Yields Investigation ID)
     -> Decision Agent (Retrieves document by Investigation ID, Bounded Loop)
     -> IF BENIGN: XAI/SHAP -> Report -> Save to MongoDB -> Store in Reputation Cache -> STOP
     -> IF MALICIOUS: XAI/SHAP -> Prepare Evidence Agent Input -> Save to MongoDB -> Store in Reputation Cache -> print("Proceed to Evidence Agent") -> STOP
     -> IF INSUFFICIENT_EVIDENCE: XAI/SHAP -> Report -> Save to MongoDB -> Do NOT Cache -> STOP
"""
import time
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List

from app.models.schemas import (
    ScanRecord,
    SandboxResult,
    ForensicResult,
    EvidenceResult,
    FinalAssessment,
    EvidenceAgentInput,
    StaticAnalysisResult,
    DecisionAgentResult,
    XaiResult,
    EvidenceFusionResult
)
from app.services.preprocessing import preprocess_url
from app.services.cache_normalizer import normalize_url
from app.services.static_ml import run_static_analysis
from app.services.sandbox import execute_dynamic_sandbox
from app.services.decision_agent import DecisionAgent
from app.services.xai import explain_investigation
from app.services.reporting import generate_security_report
from app.services.forensics import analyze_forensic_evidence
from app.services.evidence import build_evidence_manifest, get_scan_dir, get_evidence_file_path
from app.services.hybrid_ml import score_hybrid
from app.db.repository import (
    create_investigation,
    update_investigation,
    get_scan,
    save_scan,
    get_investigation_document
)
from app.db.cache_repository import (
    get_cached_url_scan,
    save_cached_url_scan,
    is_cacheable_verdict
)
from app.utils.logger import logger

def _build_scan_record_from_cache(
    scan_id: str,
    url: str,
    cached_doc: Dict[str, Any],
    pre_result,
    start_time: float
) -> ScanRecord:
    """Constructs a complete ScanRecord from a cached reputation result."""
    orig_scan_id = cached_doc.get("scan_id") or scan_id
    orig_inv_id = cached_doc.get("investigation_id") or orig_scan_id

    # Retrieve original full investigation document if available
    orig_doc = get_investigation_document(orig_inv_id) if orig_inv_id else None

    classification = cached_doc.get("classification", "UNKNOWN")
    cached_risk = cached_doc.get("risk_score")
    risk_score = float(cached_risk) if cached_risk is not None else None
    cached_confidence = cached_doc.get("confidence_score")
    confidence = float(cached_confidence) if cached_confidence is not None else 0.0
    reasons = cached_doc.get("decision_reasons") or ["Retrieved from intelligent URL reputation cache."]
    reason_text = reasons[0] if reasons else "Retrieved from URL reputation cache."

    # Reconstruct StaticAnalysisResult
    static_feats = cached_doc.get("static_features") or {}
    static_res = None
    if orig_doc and isinstance(orig_doc.get("static_analysis"), dict):
        try:
            static_res = StaticAnalysisResult.model_validate(orig_doc["static_analysis"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached static analysis is invalid: {exc}")
    if static_res is None:
        static_res = StaticAnalysisResult(
            prediction="CACHE_ONLY",
            features=static_feats,
            model_available=False,
            model_error="Original model output is not available in this cache record.",
        )

    # Reconstruct SandboxResult
    dyn_feats = cached_doc.get("dynamic_features") or {}
    ev_refs = cached_doc.get("evidence_references") or {}
    sandbox_res = None
    original_sandbox = (
        (orig_doc.get("sandbox") or orig_doc.get("sandbox_analysis"))
        if orig_doc
        else None
    )
    if isinstance(original_sandbox, dict):
        try:
            sandbox_res = SandboxResult.model_validate(original_sandbox)
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached sandbox result is invalid: {exc}")
    if sandbox_res is None:
        sandbox_res = SandboxResult(
            executed=dyn_feats.get("executed", False),
            status=dyn_feats.get("status", "UNAVAILABLE"),
            browser_started=dyn_feats.get("browser_started", False),
            page_content_captured=dyn_feats.get("page_content_captured", False),
            network_capture_available=dyn_feats.get("network_capture_available", False),
            execution_engine=dyn_feats.get("execution_engine", "cached_reputation"),
            duration_seconds=dyn_feats.get("duration_seconds", 0.0),
            final_url=cached_doc.get("final_url", url),
            page_title=dyn_feats.get("page_title", ""),
            http_status=dyn_feats.get("http_status"),
            page_text=dyn_feats.get("page_text", ""),
            page_metadata=dyn_feats.get("page_metadata", {}),
            successful_network_requests=dyn_feats.get("successful_network_requests", 0),
            failed_network_requests=dyn_feats.get("failed_network_requests", 0),
            redirect_count=dyn_feats.get("redirect_count", 0),
            redirect_chain=dyn_feats.get("redirect_chain", [url]),
            network_request_count=dyn_feats.get("network_request_count", 0),
            external_network_requests=dyn_feats.get("external_network_requests", 0),
            forms_detected=dyn_feats.get("forms_detected", 0),
            external_forms=dyn_feats.get("external_forms", 0),
            password_fields=dyn_feats.get("password_fields", 0),
            payment_fields=dyn_feats.get("payment_fields", 0),
            scripts_detected=dyn_feats.get("scripts_detected", 0),
            external_domains=dyn_feats.get("external_domains", []),
            cookies_count=dyn_feats.get("cookies_count", 0),
            behavioral_actions=dyn_feats.get("behavioral_actions", []),
            screenshot_file=ev_refs.get("screenshot_file"),
            html_file=ev_refs.get("html_file"),
            network_requests=dyn_feats.get("network_requests", []),
            error=dyn_feats.get("error")
        )

    routing_path = (
        "EVIDENCE_AGENT_ESCALATED" if classification == "MALICIOUS"
        else "SUSPICIOUS_REVIEW" if classification == "SUSPICIOUS"
        else "BENIGN_FAST_PATH" if classification == "BENIGN"
        else "INSUFFICIENT_EVIDENCE_REVIEW"
    )
    risk_description = f"{risk_score:.2f}" if risk_score is not None else "unavailable"
    evidence_used = [
        f"Cached Security Verdict: {classification} (Risk: {risk_description}, Conf: {confidence:.2f})",
        f"Original Source Scan: {orig_scan_id}",
        f"Cached Timestamp: {cached_doc.get('scanned_at')}",
        f"Cache Expiration: {cached_doc.get('expires_at')}"
    ]

    cached_trace = []
    original_decision = orig_doc.get("decision_agent") if orig_doc else None
    if isinstance(original_decision, dict) and original_decision.get("trace"):
        cached_trace = original_decision["trace"]
    else:
        from app.models.schemas import DecisionAgentTraceStep
        cached_trace = [
            DecisionAgentTraceStep(
                step_number=1,
                stage="OBSERVE",
                action="Reconstitute cached reputation verdict",
                thought=f"Verified valid cache entry for {url} (verdict={classification}, risk={risk_score}).",
                findings={"cached": True, "verdict": classification, "risk_score": risk_score}
            )
        ]

    decision_res = None
    if orig_doc and isinstance(orig_doc.get("decision_agent"), dict):
        try:
            decision_res = DecisionAgentResult.model_validate(orig_doc["decision_agent"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached decision is invalid: {exc}")
    if decision_res is None:
        decision_res = DecisionAgentResult(
        classification=classification,
        final_decision=classification,
        confidence=confidence,
        risk_score=risk_score,
        evidence_agreement="INSUFFICIENT",
        reasoning=reason_text,
        reasoning_summary=reason_text,
        routing_path=routing_path,
        next_action="PROCEED_TO_EVIDENCE_AGENT" if classification == "MALICIOUS" else "STOP",
        agent_status="SUCCESS",
        evidence_used=evidence_used,
        trace=cached_trace
        )

    final_assessment = None
    if orig_doc and isinstance(orig_doc.get("final_assessment"), dict):
        try:
            final_assessment = FinalAssessment.model_validate(orig_doc["final_assessment"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached assessment is invalid: {exc}")
    if final_assessment is None:
        final_assessment = FinalAssessment(
            classification=classification,
            risk_score=risk_score,
            confidence=confidence,
            major_reasons=reasons,
            supporting_evidence=evidence_used
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    duration = round(time.time() - start_time, 3)

    # Reconstitute original analyses when present; never derive model output from the fused risk.
    xai_res = None
    if orig_doc and orig_doc.get("xai"):
        try:
            xai_res = XaiResult.model_validate(orig_doc["xai"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached XAI is invalid: {exc}")

    forensics_res = None
    if orig_doc and orig_doc.get("forensics"):
        try:
            forensics_res = ForensicResult.model_validate(orig_doc["forensics"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached forensics are invalid: {exc}")

    evidence_res = None
    if orig_doc and orig_doc.get("evidence"):
        try:
            evidence_res = EvidenceResult.model_validate(orig_doc["evidence"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached evidence manifest is invalid: {exc}")

    evidence_agent_input_res = None
    if orig_doc and orig_doc.get("evidence_agent_input"):
        try:
            evidence_agent_input_res = EvidenceAgentInput.model_validate(orig_doc["evidence_agent_input"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original evidence-agent input is invalid: {exc}")

    evidence_fusion = None
    if orig_doc and isinstance(orig_doc.get("evidence_fusion"), dict):
        try:
            evidence_fusion = EvidenceFusionResult.model_validate(orig_doc["evidence_fusion"])
        except Exception as exc:
            logger.warning(f"[{scan_id}] Original cached evidence fusion is invalid: {exc}")

    if classification == "MALICIOUS":
        print("Proceed to Evidence Agent")

    cached_record = ScanRecord(
        scan_id=scan_id,
        url=url,
        normalized_url=cached_doc.get("normalized_url", pre_result.normalized_url),
        url_hash=cached_doc.get("url_hash"),
        investigation_id=orig_inv_id,
        status="COMPLETED",
        classification=classification,
        risk_score=risk_score,
        confidence=confidence,
        created_at=now_iso,
        completed_at=now_iso,
        duration_seconds=duration,
        evidence_source_scan_id=orig_scan_id if orig_doc else None,
        cached=True,
        cache_hit=True,
        cached_at=cached_doc.get("scanned_at"),
        expires_at=cached_doc.get("expires_at"),
        preprocessing=pre_result,
        static_analysis=static_res,
        sandbox=sandbox_res,
        decision_agent=decision_res,
        evidence_fusion=evidence_fusion,
        final_assessment=final_assessment,
        routing_path=routing_path,
        xai=xai_res,
        forensics=forensics_res,
        evidence=evidence_res,
        evidence_agent_input=evidence_agent_input_res
    )
    cached_record.report = generate_security_report(cached_record)
    return cached_record

def run_investigation_pipeline(
    url: str,
    force_sandbox: bool = False,
    custom_scan_id: str = None,
    bypass_cache: bool = False
) -> ScanRecord:
    """
    Executes the multi-agent SentinelNet investigation pipeline:
    1. Preprocessing & Normalization (RFC 3986 canonicalization + SHA-256 hash)
    2. Intelligent URL Reputation Cache Lookup:
       - If valid, non-expired cache exists and not bypassing cache -> return cached result immediately
    3. Dual Execution: Static ML + Dynamic Sandbox (if cache miss, expired, or bypassed)
    4. Save combined investigation document to MongoDB -> returns investigation_id
    5. Decision Agent retrieves document by investigation_id and compares both evidence sources
    6. Post-decision routing:
       - BENIGN: XAI/SHAP -> Report -> Save to MongoDB -> STOP
       - MALICIOUS: XAI/SHAP -> Prepare evidence_agent_input -> Save to MongoDB -> print("Proceed to Evidence Agent") -> STOP
       - INSUFFICIENT_EVIDENCE: XAI/SHAP -> Report -> Save to MongoDB -> STOP
    7. Persist completed verdict to 'url_scan_cache' with adaptive TTL
    """
    start_time = time.time()
    created_at = datetime.now(timezone.utc).isoformat()

    # 1. URL Preprocessing & Normalization
    pre_result = preprocess_url(url, custom_scan_id=custom_scan_id)
    scan_id = pre_result.scan_id

    # Compute Canonical Cache Normalization and SHA-256 Hash
    cache_norm = normalize_url(url)
    url_hash = cache_norm.url_hash

    logger.info(f"[{scan_id}] Preprocessing completed for {url} (normalized: {cache_norm.normalized_url}, hash: {url_hash[:12]}...)")
    update_investigation(scan_id, {
        "status": "STATIC_ANALYSIS",
        "preprocessing": pre_result.model_dump(),
        "url_hash": url_hash,
        "normalized_url": cache_norm.normalized_url
    })

    # 2. Check Intelligent URL Reputation Cache
    if not bypass_cache and not force_sandbox:
        cached_doc = get_cached_url_scan(url_hash)
        if cached_doc:
            logger.info(
                f"[{scan_id}] CACHE HIT! Reusing verdict '{cached_doc.get('classification')}' "
                f"for {cache_norm.normalized_url}. Skipping dynamic sandbox execution."
            )
            cached_record = _build_scan_record_from_cache(
                scan_id=scan_id,
                url=url,
                cached_doc=cached_doc,
                pre_result=pre_result,
                start_time=start_time
            )
            # Update investigation record in MongoDB
            save_scan(cached_record)
            return cached_record

    try:
        # 3. Dual Analysis (Runs on cache miss, expired cache, or forced refresh)
        # 3a. Static ML Analysis
        static_result, feature_vector = run_static_analysis(pre_result.normalized_url)
        static_probability = (
            f"{static_result.phishing_probability:.4f}"
            if static_result.phishing_probability is not None
            else "unavailable"
        )
        logger.info(f"[{scan_id}] Static ML completed: {static_result.prediction} (phishing_p={static_probability})")

        # 3b. Dynamic Sandbox Execution (Executes via Docker / Playwright fallback)
        update_investigation(scan_id, {
            "status": "DYNAMIC_ANALYSIS",
            "static_analysis": static_result.model_dump()
        })
        try:
            sandbox_res = execute_dynamic_sandbox(scan_id, pre_result.normalized_url)
        except Exception as sb_err:
            logger.error(f"[{scan_id}] Sandbox execution encountered error: {sb_err}", exc_info=True)
            sandbox_res = SandboxResult(
                executed=False,
                status="FAILED",
                failure_reason="INFRASTRUCTURE",
                execution_engine="none",
                error=str(sb_err),
            )
        logger.info(f"[{scan_id}] Dynamic Sandbox completed via {sandbox_res.execution_engine} ({sandbox_res.duration_seconds}s, error={sandbox_res.error})")

        # 3c. Static HTML / Hybrid ML Assessment
        html_content = ""
        html_path = get_evidence_file_path(scan_id, "page.html")
        if html_path and html_path.exists():
            try:
                html_content = html_path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                pass

        try:
            hybrid_res = score_hybrid(
                url=pre_result.normalized_url,
                html_content=html_content,
                url_phishing_p=static_result.phishing_probability
            )
        except Exception as hybrid_err:
            logger.exception(f"[{scan_id}] HTML/hybrid analysis failed: {hybrid_err}")
            hybrid_res = {
                "url_phishing_probability": static_result.phishing_probability,
                "html_phishing_probability": None,
                "html_prediction": "MODEL_UNAVAILABLE",
                "html_model_available": False,
                "html_model_error": str(hybrid_err),
                "html_content_available": bool(html_content),
                "html_features": {},
                "hybrid_phishing_probability": static_result.phishing_probability,
                "hybrid_prediction": static_result.prediction,
                "agreement": "PARTIAL",
                "is_cloaked_detected": False,
            }

        # 3d. Cryptographic Evidence Manifest (SHA-256 integrity)
        evidence_res = build_evidence_manifest(scan_id)

        # 4. Create/Update persistent investigation document in MongoDB
        initial_investigation_doc: Dict[str, Any] = {
            "scan_id": scan_id,
            "url": url,
            "normalized_url": cache_norm.normalized_url,
            "url_hash": url_hash,
            "created_at": created_at,
            "status": "DECISION_AGENT",
            "preprocessing": pre_result.model_dump(),
            "static_analysis": static_result.model_dump(),
            "sandbox_analysis": sandbox_res.model_dump(),
            "sandbox": sandbox_res.model_dump(),
            "hybrid_analysis": hybrid_res,
            "evidence_integrity": evidence_res.model_dump(),
            "evidence": evidence_res.model_dump()
        }
        investigation_id = create_investigation(initial_investigation_doc)
        logger.info(f"[{scan_id}] Created MongoDB investigation document: ID={investigation_id}")

        # 5. Decision Agent (Retrieves document directly from MongoDB via investigation_id)
        decision_agent = DecisionAgent(investigation_id=investigation_id)
        decision_res = decision_agent.run()
        verdict = decision_res.final_decision or decision_res.classification

        # Construct FinalAssessment for dashboard and client consumption
        final_assessment = FinalAssessment(
            classification=verdict,
            risk_score=decision_res.risk_score,
            confidence=decision_res.confidence,
            static_contribution=sum(
                float(decision_res.risk_channels.get(name, {}).get("contribution", 0.0))
                for name in ("url_features", "static_ml")
            ),
            dynamic_contribution=sum(
                float(decision_res.risk_channels.get(name, {}).get("contribution", 0.0))
                for name in ("html_analysis", "dynamic_analysis")
            ),
            forensic_contribution=0.0,
            risk_channels=decision_res.risk_channels,
            threat_factors=decision_res.threat_factors,
            evidence_agreement=decision_res.evidence_agreement,
            major_reasons=[decision_res.reasoning],
            supporting_evidence=decision_res.evidence_used,
        )

        # 6. Explainable AI (XAI / SHAP) — Produced for all investigations
        update_investigation(investigation_id, {"status": "XAI_ANALYSIS"})
        xai_res = explain_investigation(
            feature_vector=feature_vector,
            features_dict=static_result.features,
            sandbox_result=sandbox_res,
            static_result=static_result,
            decision_result=decision_res
        )

        # Working ScanRecord instance
        record = ScanRecord(
            scan_id=scan_id,
            url=url,
            normalized_url=cache_norm.normalized_url,
            url_hash=url_hash,
            investigation_id=investigation_id,
            status="PROCESSING",
            classification=verdict,
            risk_score=decision_res.risk_score,
            confidence=decision_res.confidence,
            created_at=created_at,
            cached=False,
            cache_hit=False,
            preprocessing=pre_result,
            static_analysis=static_result,
            sandbox=sandbox_res,
            hybrid_analysis=hybrid_res,
            decision_agent=decision_res,
            evidence_fusion=(
                EvidenceFusionResult.model_validate(decision_res.evidence_fusion)
                if decision_res.evidence_fusion else None
            ),
            routing_path=decision_res.routing_path,
            final_assessment=final_assessment,
            evidence=evidence_res,
            xai=xai_res
        )

        # 7. Post-Decision Routing & Forensics Telemetry Synthesis
        forensics_res = analyze_forensic_evidence(
            scan_id=scan_id,
            target_url=url,
            sandbox_result=sandbox_res,
            classification=verdict,
            static_result=static_result,
            evidence_agent_executed=False
        )
        record.forensics = forensics_res

        if verdict == "MALICIOUS":
            # MALICIOUS PATH:
            # Prepare Evidence Agent Input, save to MongoDB, generate report, print message, and STOP
            record.routing_path = "EVIDENCE_AGENT_ESCALATED"
            scan_dir = get_scan_dir(scan_id)
            evidence_agent_payload = {
                "investigation_id": investigation_id,
                "url": url,
                "decision": "MALICIOUS",
                "confidence": decision_res.confidence,
                "risk_score": decision_res.risk_score,
                "sandbox_evidence": {
                    "scan_directory": str(scan_dir),
                    "screenshot": sandbox_res.screenshot_file or f"evidence/{scan_id}/raw/screenshot.png",
                    "page_html": sandbox_res.html_file or f"evidence/{scan_id}/raw/page.html",
                    "network_log": f"evidence/{scan_id}/raw/network.json",
                    "downloads_directory": f"evidence/{scan_id}/raw/downloads"
                },
                "integrity_hashes": {item.artifact: item.sha256 for item in evidence_res.artifacts},
                "required_tasks": [
                    "forensic analysis",
                    "timeline reconstruction",
                    "evidence correlation"
                ]
            }
            record.evidence_agent_input = EvidenceAgentInput.model_validate(evidence_agent_payload)

            report_res = generate_security_report(record)
            record.report = report_res

            # Print explicit prompt signal for external agent handover
            print("Proceed to Evidence Agent")
            logger.info(f"[{scan_id}] Malicious target detected. Prepared Evidence Agent input and routed to external stage.")

        elif verdict in ("SUSPICIOUS", "INSUFFICIENT_EVIDENCE"):
            # Do not route uncertain or suspicious results as confirmed malicious.
            record.routing_path = (
                "SUSPICIOUS_REVIEW"
                if verdict == "SUSPICIOUS"
                else "INSUFFICIENT_EVIDENCE_REVIEW"
            )
            report_res = generate_security_report(record)
            record.report = report_res
            logger.info(f"[{scan_id}] Insufficient evidence for definitive classification. Generated review report.")

        else:
            # BENIGN PATH:
            # Route to BENIGN_FAST_PATH, clearance report, do NOT call Evidence Agent
            record.routing_path = "BENIGN_FAST_PATH"
            report_res = generate_security_report(record)
            record.report = report_res
            logger.info(f"[{scan_id}] Benign classification verified. Generated clearance summary.")

        # Finalize and persist all remaining updates in the SAME MongoDB document
        record.status = "COMPLETED"
        record.completed_at = datetime.now(timezone.utc).isoformat()
        record.duration_seconds = round(time.time() - start_time, 2)

        # Refresh evidence manifest to ensure all files cataloged
        record.evidence = build_evidence_manifest(scan_id)

        update_investigation(investigation_id, {
            "status": "COMPLETED",
            "completed_at": record.completed_at,
            "duration_seconds": record.duration_seconds,
            "routing_path": record.routing_path,
            "url_hash": url_hash,
            "normalized_url": cache_norm.normalized_url,
            "xai": xai_res.model_dump(),
            "evidence_fusion": record.evidence_fusion.model_dump() if record.evidence_fusion else None,
            "final_assessment": final_assessment.model_dump(),
            "report": record.report.model_dump() if record.report else None,
            "evidence_agent_input": record.evidence_agent_input.model_dump() if record.evidence_agent_input else None,
            "evidence": record.evidence.model_dump() if record.evidence else None,
            "forensics": record.forensics.model_dump() if record.forensics else None
        })

        # 8. Intelligent URL Reputation Cache Persistence
        # Store in url_scan_cache if verdict is conclusive (BENIGN, SUSPICIOUS, MALICIOUS)
        if is_cacheable_verdict(verdict, record.status):
            try:
                dyn_summary = {
                    "executed": sandbox_res.executed,
                    "status": sandbox_res.status,
                    "browser_started": sandbox_res.browser_started,
                    "page_content_captured": sandbox_res.page_content_captured,
                    "network_capture_available": sandbox_res.network_capture_available,
                    "execution_engine": sandbox_res.execution_engine,
                    "duration_seconds": sandbox_res.duration_seconds,
                    "final_url": sandbox_res.final_url,
                    "page_title": sandbox_res.page_title,
                    "http_status": sandbox_res.http_status,
                    "page_text": sandbox_res.page_text,
                    "page_metadata": sandbox_res.page_metadata,
                    "redirect_count": sandbox_res.redirect_count,
                    "redirect_chain": sandbox_res.redirect_chain,
                    "network_request_count": sandbox_res.network_request_count,
                    "external_network_requests": sandbox_res.external_network_requests,
                    "successful_network_requests": sandbox_res.successful_network_requests,
                    "failed_network_requests": sandbox_res.failed_network_requests,
                    "forms_detected": sandbox_res.forms_detected,
                    "external_forms": sandbox_res.external_forms,
                    "password_fields": sandbox_res.password_fields,
                    "payment_fields": sandbox_res.payment_fields,
                    "scripts_detected": sandbox_res.scripts_detected,
                    "external_domains": sandbox_res.external_domains,
                    "cookies_count": sandbox_res.cookies_count,
                    "behavioral_actions": sandbox_res.behavioral_actions,
                    "error": sandbox_res.error
                }

                evidence_refs = {
                    "scan_id": scan_id,
                    "investigation_id": investigation_id,
                    "screenshot_file": sandbox_res.screenshot_file,
                    "html_file": sandbox_res.html_file,
                    "network_file": "network.json" if get_evidence_file_path(scan_id, "network.json") else None,
                    "evidence_directory": f"evidence/{scan_id}",
                    "artifacts": [item.model_dump() for item in evidence_res.artifacts] if evidence_res else []
                }

                cached_id = save_cached_url_scan(
                    normalized_url=cache_norm.normalized_url,
                    url_hash=url_hash,
                    original_url=url,
                    final_url=sandbox_res.final_url or url,
                    classification=verdict,
                    risk_score=decision_res.risk_score,
                    confidence_score=decision_res.confidence,
                    static_features=static_result.features,
                    dynamic_features=dyn_summary,
                    decision_reasons=[decision_res.reasoning],
                    evidence_references=evidence_refs,
                    scan_status="COMPLETED",
                    scanned_at=created_at,
                    scan_id=scan_id,
                    investigation_id=investigation_id
                )
                logger.info(f"[{scan_id}] Cached verdict '{verdict}' to url_scan_cache (id={cached_id}).")
            except Exception as ce:
                logger.warning(f"[{scan_id}] Failed to store result in URL reputation cache: {ce}")
        else:
            logger.info(f"[{scan_id}] Verdict '{verdict}' (status: {record.status}) is inconclusive/failed. Omitted from reputation cache.")

        risk_summary = (
            f"{decision_res.risk_score * 100:.1f}%"
            if decision_res.risk_score is not None
            else "unavailable"
        )
        logger.info(
            f"[{scan_id}] Investigation complete in {record.duration_seconds}s "
            f"| Verdict: {verdict} ({risk_summary}) "
            f"| Agreement: {decision_res.evidence_agreement}"
        )

        return record

    except Exception as e:
        logger.error(f"[{scan_id}] Multi-agent pipeline failure: {e}", exc_info=True)
        record = ScanRecord(
            scan_id=scan_id,
            url=url,
            normalized_url=cache_norm.normalized_url if 'cache_norm' in locals() else None,
            url_hash=url_hash if 'url_hash' in locals() else None,
            status="FAILED",
            error_message=str(e),
            created_at=created_at,
            completed_at=datetime.now(timezone.utc).isoformat(),
            duration_seconds=round(time.time() - start_time, 2),
            preprocessing=pre_result
        )
        update_investigation(scan_id, {
            "status": "FAILED",
            "error_message": str(e),
            "completed_at": record.completed_at,
            "duration_seconds": record.duration_seconds
        })
        return record
