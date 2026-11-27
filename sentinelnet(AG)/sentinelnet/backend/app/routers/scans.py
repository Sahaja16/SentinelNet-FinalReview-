from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse
from typing import Optional
from datetime import datetime, timezone

from app.models.schemas import (
    ScanRequest,
    ScanRecord,
    DashboardStats
)
from app.services.preprocessing import preprocess_url
from app.services.cache_normalizer import normalize_url
from app.services.orchestrator import run_investigation_pipeline
from app.services.evidence import get_evidence_file_path
from app.db.repository import (
    save_scan,
    get_scan,
    list_scans,
    get_dashboard_stats,
    get_investigation_document
)
from app.db.cache_repository import (
    get_cached_url_scan,
    clear_url_cache
)
from app.utils.logger import logger

router = APIRouter(prefix="/api/scans", tags=["Scans"])

@router.post("", status_code=202)
def create_scan(payload: ScanRequest, background_tasks: BackgroundTasks, sync: bool = Query(False)):
    """
    Submits a URL for comprehensive SentinelNet analysis.
    Supports both asynchronous background execution and synchronous waiting via '?sync=true'.
    Checks Intelligent URL Reputation Cache before dispatching dynamic sandbox execution.
    """
    url = payload.url.strip() if payload.url else ""
    if not url:
        raise HTTPException(status_code=400, detail="A valid target URL is required.")

    try:
        pre = preprocess_url(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Fast-Path: Intelligent URL Reputation Cache check
    if not payload.bypass_cache and not payload.force_sandbox:
        try:
            cache_norm = normalize_url(url)
            cached_doc = get_cached_url_scan(cache_norm.url_hash)
            if cached_doc:
                logger.info(f"API Fast-Path Cache HIT for {cache_norm.normalized_url} (hash={cache_norm.url_hash[:12]}).")
                full_record = run_investigation_pipeline(
                    url=url,
                    force_sandbox=False,
                    custom_scan_id=pre.scan_id,
                    bypass_cache=False
                )
                if sync:
                    return full_record

                return {
                    "scan_id": pre.scan_id,
                    "status": "COMPLETED",
                    "url": pre.normalized_url,
                    "classification": full_record.classification,
                    "risk_score": full_record.risk_score,
                    "cached": True,
                    "cache_hit": True,
                    "message": "Result retrieved from URL reputation cache without sandbox execution."
                }
        except Exception as ce:
            logger.debug(f"Cache lookup check notice: {ce}")

    now_iso = datetime.now(timezone.utc).isoformat()
    initial_record = ScanRecord(
        scan_id=pre.scan_id,
        url=url,
        status="QUEUED",
        created_at=now_iso,
        preprocessing=pre
    )
    save_scan(initial_record)

    if sync:
        # Synchronous execution
        full_record = run_investigation_pipeline(
            url=url,
            force_sandbox=payload.force_sandbox,
            custom_scan_id=pre.scan_id,
            bypass_cache=payload.bypass_cache
        )
        return full_record

    # Asynchronous background execution
    background_tasks.add_task(
        run_investigation_pipeline,
        url=url,
        force_sandbox=payload.force_sandbox,
        custom_scan_id=pre.scan_id,
        bypass_cache=payload.bypass_cache
    )

    return {
        "scan_id": pre.scan_id,
        "status": "QUEUED",
        "url": pre.normalized_url,
        "message": "Scan registered and queued for analysis."
    }

@router.get("")
def get_all_scans(limit: int = 50, offset: int = 0):
    """Returns past investigations and aggregate SOC dashboard metrics."""
    scans = list_scans(limit=limit, offset=offset)
    stats = get_dashboard_stats()
    return {
        "scans": scans,
        "stats": stats
    }

# Cache management endpoints (defined before /{scan_id} to prevent path collisions)
@router.get("/cache/lookup")
def lookup_cache(url: str = Query(..., description="Target URL to query in reputation cache")):
    """Queries the URL reputation cache for an active, non-expired cached verdict."""
    try:
        norm = normalize_url(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    cached = get_cached_url_scan(norm.url_hash)
    if not cached:
        raise HTTPException(status_code=404, detail="No active or non-expired reputation cache found for URL.")
    return cached

@router.delete("/cache")
def invalidate_cache(url: Optional[str] = Query(None, description="Optional target URL to invalidate. If omitted, clears all cache.")):
    """Invalidates cached URL reputation entries."""
    if url:
        try:
            norm = normalize_url(url)
            count = clear_url_cache(norm.url_hash)
            return {"deleted": count, "url_hash": norm.url_hash, "normalized_url": norm.normalized_url}
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    else:
        count = clear_url_cache()
        return {"deleted": count, "message": "Entire URL reputation cache cleared."}

@router.get("/{scan_id}")
def get_scan_details(scan_id: str):
    """Returns the full investigation record for the specified scan ID."""
    record = get_scan(scan_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Scan with ID '{scan_id}' not found.")
    return record

@router.get("/{scan_id}/document")
def get_raw_document(scan_id: str):
    """Returns the raw MongoDB investigation document by scan_id or MongoDB ID."""
    doc = get_investigation_document(scan_id)
    if not doc:
        raise HTTPException(status_code=404, detail=f"Investigation document '{scan_id}' not found.")
    return doc

@router.get("/{scan_id}/status")
def get_scan_status(scan_id: str):
    """Returns lightweight real-time progress status for polling."""
    record = get_scan(scan_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Scan with ID '{scan_id}' not found.")

    classification = None
    risk_score = None
    if record.decision_agent:
        classification = record.decision_agent.final_decision or record.decision_agent.classification
        risk_score = record.decision_agent.risk_score
    elif record.final_assessment:
        classification = record.final_assessment.classification
        risk_score = record.final_assessment.risk_score

    return {
        "scan_id": record.scan_id,
        "investigation_id": record.investigation_id,
        "status": record.status,
        "duration_seconds": record.duration_seconds,
        "error_message": record.error_message,
        "classification": classification,
        "risk_score": risk_score,
        "cached": getattr(record, "cached", False),
        "cache_hit": getattr(record, "cache_hit", False)
    }

@router.get("/{scan_id}/static")
def get_static_analysis(scan_id: str):
    """Returns the static ML feature extraction and initial risk prediction."""
    record = get_scan(scan_id)
    if not record or not record.static_analysis:
        raise HTTPException(status_code=404, detail="Static analysis results not found.")
    return record.static_analysis

@router.get("/{scan_id}/xai")
def get_xai(scan_id: str):
    """Returns the Explainable AI (SHAP) feature importance contributions."""
    record = get_scan(scan_id)
    if not record or not record.xai:
        raise HTTPException(status_code=404, detail="XAI explanations not found.")
    return record.xai

@router.get("/{scan_id}/decision")
def get_decision_agent(scan_id: str):
    """Returns the Layer 3 Decision Agent bounded loop trace, agreement, and classification."""
    record = get_scan(scan_id)
    if not record or not record.decision_agent:
        raise HTTPException(status_code=404, detail="Decision agent results not found.")
    return record.decision_agent

@router.get("/{scan_id}/sandbox")
def get_sandbox_results(scan_id: str):
    """Returns dynamic sandbox observations and metrics."""
    record = get_scan(scan_id)
    if not record or not record.sandbox:
        raise HTTPException(status_code=404, detail="Sandbox results not found.")
    return record.sandbox

@router.get("/{scan_id}/evidence")
def get_evidence_manifest(scan_id: str):
    """Returns the catalog of evidence files and their SHA-256 cryptographic hashes."""
    record = get_scan(scan_id)
    if not record or not record.evidence:
        raise HTTPException(status_code=404, detail="Evidence manifest not found.")
    return record.evidence

@router.get("/{scan_id}/evidence/{filename:path}")
def stream_evidence_file(scan_id: str, filename: str):
    """Streams a raw or processed evidence artifact (e.g. screenshot.png, page.html, network.json)."""
    file_path = get_evidence_file_path(scan_id, filename)
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Evidence artifact '{filename}' not found.")

    media_type = "application/octet-stream"
    if filename.endswith(".png"):
        media_type = "image/png"
    elif filename.endswith(".html"):
        media_type = "text/html"
    elif filename.endswith(".json"):
        media_type = "application/json"
    elif filename.endswith(".md"):
        media_type = "text/markdown"

    response = FileResponse(path=str(file_path), media_type=media_type, filename=filename)
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@router.get("/{scan_id}/timeline")
def get_timeline(scan_id: str):
    """Returns the chronological forensic event sequence."""
    record = get_scan(scan_id)
    if not record or not record.forensics:
        raise HTTPException(status_code=404, detail="Forensic findings not found.")
    return record.forensics.timeline

@router.get("/{scan_id}/iocs")
def get_iocs(scan_id: str):
    """Returns the verified Indicators of Compromise extracted from observed evidence."""
    record = get_scan(scan_id)
    if not record or not record.forensics:
        raise HTTPException(status_code=404, detail="Forensic findings not found.")
    return record.forensics.iocs

@router.get("/{scan_id}/report")
def get_report(scan_id: str):
    """Returns the structured 11-section AI security report."""
    record = get_scan(scan_id)
    if not record or not record.report:
        raise HTTPException(status_code=404, detail="Security report not found.")
    return record.report
