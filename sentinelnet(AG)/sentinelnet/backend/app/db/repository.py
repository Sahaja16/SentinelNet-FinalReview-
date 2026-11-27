import json
from typing import Optional, List, Dict, Any
from bson import ObjectId
import pymongo

from app.db.database import get_investigations_collection, init_db
from app.models.schemas import ScanRecord, DashboardStats, SandboxResult, FinalAssessment
from app.utils.logger import logger

# Ensure indexes exist
init_db()

def _build_id_query(identifier: str) -> Dict[str, Any]:
    """Builds a MongoDB query matching either _id (as ObjectId or str) or scan_id."""
    queries = [{"scan_id": identifier}]
    if ObjectId.is_valid(identifier):
        queries.append({"_id": ObjectId(identifier)})
    queries.append({"_id": identifier})
    return {"$or": queries}

def create_investigation(doc: Dict[str, Any]) -> str:
    """
    Inserts or initializes an investigation document in the 'investigations' MongoDB collection.
    If a record with this scan_id already exists (e.g. queued by the API router),
    updates that document in place to prevent duplicate key errors on the unique scan_id index.
    Returns the MongoDB-generated investigation ID as a string.
    """
    col = get_investigations_collection()
    doc_copy = dict(doc)
    if "_id" in doc_copy and not doc_copy["_id"]:
        del doc_copy["_id"]

    scan_id = doc_copy.get("scan_id")
    if scan_id:
        existing = col.find_one({"scan_id": scan_id})
        if existing:
            inv_id = str(existing["_id"])
            doc_copy["investigation_id"] = inv_id
            col.update_one({"_id": existing["_id"]}, {"$set": doc_copy})
            logger.debug(f"Updated existing MongoDB investigation document: _id={inv_id}, scan_id={scan_id}")
            return inv_id

    res = col.insert_one(doc_copy)
    inv_id = str(res.inserted_id)
    col.update_one({"_id": res.inserted_id}, {"$set": {"investigation_id": inv_id}})
    logger.debug(f"Created MongoDB investigation document: _id={inv_id}, scan_id={scan_id}")
    return inv_id

def update_investigation(identifier: str, updates: Dict[str, Any]) -> bool:
    """
    Updates an existing investigation document in MongoDB by _id or scan_id.
    """
    col = get_investigations_collection()
    q = _build_id_query(identifier)
    res = col.update_one(q, {"$set": updates})
    return res.matched_count > 0

def get_investigation_document(identifier: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves the raw investigation document from MongoDB by investigation_id or scan_id.
    """
    col = get_investigations_collection()
    q = _build_id_query(identifier)
    doc = col.find_one(q)
    if not doc:
        return None
    doc["_id"] = str(doc["_id"])
    if "investigation_id" not in doc:
        doc["investigation_id"] = doc["_id"]
    return doc

def _doc_to_scan_record(doc: Dict[str, Any]) -> Optional[ScanRecord]:
    """Helper to convert MongoDB investigation document to ScanRecord."""
    if not doc:
        return None
    try:
        # Create a copy so we don't mutate input
        data = dict(doc)
        data["_id"] = str(data["_id"])
        data["investigation_id"] = str(data.get("investigation_id", data["_id"]))

        # Map sandbox_analysis and sandbox bidirectionally
        if ("sandbox" not in data or not data["sandbox"]) and data.get("sandbox_analysis"):
            data["sandbox"] = data["sandbox_analysis"]
        if ("sandbox_analysis" not in data or not data["sandbox_analysis"]) and data.get("sandbox"):
            data["sandbox_analysis"] = data["sandbox"]

        # Map decision_agent fields
        if "decision_agent" in data and isinstance(data["decision_agent"], dict):
            da = data["decision_agent"]
            if not da.get("reasoning") and da.get("reasoning_summary"):
                da["reasoning"] = da["reasoning_summary"]
            if not da.get("reasoning_summary") and da.get("reasoning"):
                da["reasoning_summary"] = da["reasoning"]
            if not da.get("classification") and da.get("final_decision"):
                da["classification"] = da["final_decision"]
            if not da.get("final_decision") and da.get("classification"):
                da["final_decision"] = da["classification"]

        # Map decision_agent to final_assessment if needed
        if ("final_assessment" not in data or not data["final_assessment"]) and "decision_agent" in data and data["decision_agent"]:
            da = data["decision_agent"]
            data["final_assessment"] = {
                "classification": da.get("final_decision") or da.get("classification") or "UNKNOWN",
                "risk_score": da.get("risk_score"),
                "confidence": da.get("confidence", 0.0),
                "static_contribution": 0.0,
                "dynamic_contribution": 0.0,
                "forensic_contribution": 0.0,
                "major_reasons": [da.get("reasoning_summary") or da.get("reasoning")] if (da.get("reasoning_summary") or da.get("reasoning")) else [],
                "supporting_evidence": da.get("evidence_used", [])
            }

        # Dynamically backfill forensics timeline and IOCs if empty or missing
        sb_dict = data.get("sandbox") or data.get("sandbox_analysis")
        forensics_dict = data.get("forensics")
        if sb_dict and isinstance(sb_dict, dict) and sb_dict.get("executed"):
            has_timeline = bool(forensics_dict and isinstance(forensics_dict, dict) and forensics_dict.get("timeline"))
            has_iocs = bool(forensics_dict and isinstance(forensics_dict, dict) and forensics_dict.get("iocs"))
            if not has_timeline or not has_iocs:
                try:
                    from app.services.forensics import analyze_forensic_evidence
                    sb_obj = SandboxResult.model_validate(sb_dict)
                    static_obj = None
                    if data.get("static_analysis") and isinstance(data["static_analysis"], dict):
                        from app.models.schemas import StaticAnalysisResult
                        try:
                            static_obj = StaticAnalysisResult.model_validate(data["static_analysis"])
                        except Exception:
                            pass
                    verdict_val = (
                        (data.get("decision_agent") or {}).get("final_decision")
                        or (data.get("decision_agent") or {}).get("classification")
                        or (data.get("final_assessment") or {}).get("classification")
                    )
                    reconstructed = analyze_forensic_evidence(
                        scan_id=data.get("scan_id", "UNKNOWN"),
                        target_url=data.get("url", ""),
                        sandbox_result=sb_obj,
                        classification=verdict_val,
                        static_result=static_obj,
                        evidence_agent_executed=False
                    )
                    data["forensics"] = reconstructed.model_dump()
                except Exception as fe:
                    logger.debug(f"Forensics backfill notice: {fe}")

        return ScanRecord.model_validate(data)
    except Exception as e:
        logger.error(f"Error converting MongoDB doc {doc.get('scan_id')} to ScanRecord: {e}")
        # Resilient fallback preserving sandbox data
        sb = None
        sb_data = doc.get("sandbox") or doc.get("sandbox_analysis")
        if sb_data and isinstance(sb_data, dict):
            try:
                sb = SandboxResult.model_validate(sb_data)
            except Exception:
                pass
        return ScanRecord(
            scan_id=doc.get("scan_id", "UNKNOWN"),
            url=doc.get("url", ""),
            investigation_id=str(doc.get("investigation_id", doc.get("_id", ""))),
            status=doc.get("status", "COMPLETED"),
            created_at=doc.get("created_at", ""),
            sandbox=sb
        )

def save_scan(record: ScanRecord) -> None:
    """
    Saves or updates a full ScanRecord in MongoDB.
    Maintains compatibility with orchestrator and API callers.
    """
    col = get_investigations_collection()
    record_dict = record.model_dump()
    scan_id = record.scan_id

    # If sandbox exists, also mirror as sandbox_analysis for user schema
    if record_dict.get("sandbox"):
        record_dict["sandbox_analysis"] = record_dict["sandbox"]
    if record_dict.get("evidence"):
        record_dict["evidence_integrity"] = record_dict["evidence"]

    q = {"scan_id": scan_id}
    existing = col.find_one(q)
    if existing:
        inv_id = str(existing.get("investigation_id", existing["_id"]))
        record_dict["investigation_id"] = inv_id
        col.update_one({"_id": existing["_id"]}, {"$set": record_dict})
    else:
        if "_id" in record_dict and not record_dict["_id"]:
            del record_dict["_id"]
        res = col.insert_one(record_dict)
        inv_id = str(res.inserted_id)
        col.update_one({"_id": res.inserted_id}, {"$set": {"investigation_id": inv_id}})

def get_scan(identifier: str) -> Optional[ScanRecord]:
    """Retrieves a ScanRecord by scan_id or MongoDB investigation_id."""
    doc = get_investigation_document(identifier)
    return _doc_to_scan_record(doc) if doc else None

def list_scans(limit: int = 50, offset: int = 0) -> List[ScanRecord]:
    """Returns past investigations sorted by creation date descending."""
    col = get_investigations_collection()
    cursor = col.find().sort("created_at", pymongo.DESCENDING).skip(offset).limit(limit)
    results = []
    for doc in cursor:
        rec = _doc_to_scan_record(doc)
        if rec:
            results.append(rec)
    return results

def get_dashboard_stats() -> DashboardStats:
    """Aggregates SOC dashboard telemetry across all investigations in MongoDB."""
    col = get_investigations_collection()

    total = col.count_documents({})
    
    benign = col.count_documents({
        "$or": [
            {"final_assessment.classification": "BENIGN"},
            {"decision_agent.final_decision": "BENIGN"},
            {"decision_agent.classification": "BENIGN"}
        ]
    })
    
    malicious = col.count_documents({
        "$or": [
            {"final_assessment.classification": "MALICIOUS"},
            {"decision_agent.final_decision": "MALICIOUS"},
            {"decision_agent.classification": "MALICIOUS"}
        ]
    })
    
    insufficient = col.count_documents({
        "$or": [
            {"final_assessment.classification": "INSUFFICIENT_EVIDENCE"},
            {"decision_agent.final_decision": "INSUFFICIENT_EVIDENCE"},
            {"decision_agent.classification": "INSUFFICIENT_EVIDENCE"}
        ]
    })

    suspicious = col.count_documents({
        "$or": [
            {"final_assessment.classification": "SUSPICIOUS"},
            {"decision_agent.final_decision": "SUSPICIOUS"},
            {"decision_agent.classification": "SUSPICIOUS"}
        ]
    })

    sandbox_runs = col.count_documents({
        "$or": [
            {"sandbox.executed": True},
            {"sandbox_analysis.executed": True}
        ]
    })

    zero_days = col.count_documents({"is_zero_day": True})
    duration_stats = next(col.aggregate([
        {"$match": {"duration_seconds": {"$type": "number"}}},
        {"$group": {"_id": None, "average": {"$avg": "$duration_seconds"}}}
    ]), None)

    return DashboardStats(
        total_scans=total,
        benign_count=benign,
        insufficient_evidence_count=insufficient,
        suspicious_count=suspicious,
        malicious_count=malicious,
        sandbox_executions=sandbox_runs,
        zero_day_catches=zero_days,
        avg_investigation_time_seconds=duration_stats["average"] if duration_stats else None
    )

