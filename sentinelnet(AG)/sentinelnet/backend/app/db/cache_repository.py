"""
SentinelNet — Intelligent URL Reputation Cache Repository

Manages cache persistence in the dedicated 'url_scan_cache' MongoDB collection.
Enforces:
- Unique indexing on url_hash
- Explicit code-level expiration validation before returning results
- Adaptive TTL calculation based on classification risk level
- Reference-based evidence retention (avoids large document bloat)
- Exclusion of inconclusive or failed scans from security verdict caching
"""
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, List, Union
import pymongo
from pymongo.collection import Collection

from app.config import (
    CACHE_ENABLED,
    CACHE_TTL_MALICIOUS_SECONDS,
    CACHE_TTL_SUSPICIOUS_SECONDS,
    CACHE_TTL_BENIGN_SECONDS,
    MODEL_VERSION,
    FEATURE_SCHEMA_VERSION
)
from app.db.database import get_url_cache_collection
from app.utils.logger import logger

def calculate_cache_ttl_seconds(classification: str) -> Optional[int]:
    """
    Calculates adaptive TTL duration in seconds based on classification.
    Returns None for inconclusive or non-cacheable classifications.
    """
    c = (classification or "").upper().strip()
    if c in ("MALICIOUS", "PHISHING"):
        return CACHE_TTL_MALICIOUS_SECONDS
    elif c == "SUSPICIOUS":
        return CACHE_TTL_SUSPICIOUS_SECONDS
    elif c in ("BENIGN", "LEGITIMATE"):
        return CACHE_TTL_BENIGN_SECONDS
    # INSUFFICIENT_EVIDENCE, UNKNOWN, or failed scans must NOT be cached as security verdicts
    return None

def is_cacheable_verdict(classification: str, scan_status: str) -> bool:
    """
    Validates whether a scan verdict and status are eligible for caching.
    Inconclusive, unknown, or failed scans are strictly ineligible.
    """
    if scan_status != "COMPLETED":
        return False
    c = (classification or "").upper().strip()
    return c in ("BENIGN", "LEGITIMATE", "SUSPICIOUS", "MALICIOUS", "PHISHING")

def parse_datetime_to_utc(dt_val: Union[datetime, str, None]) -> Optional[datetime]:
    """Ensures datetime is timezone-aware UTC datetime."""
    if dt_val is None:
        return None
    if isinstance(dt_val, datetime):
        if dt_val.tzinfo is None:
            return dt_val.replace(tzinfo=timezone.utc)
        return dt_val.astimezone(timezone.utc)
    if isinstance(dt_val, str):
        try:
            # Parse ISO 8601 string
            parsed = datetime.fromisoformat(dt_val.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                return parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc)
        except Exception:
            return None
    return None

def get_cached_url_scan(url_hash: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves a cached scan result from 'url_scan_cache' by url_hash.

    CRITICAL SECURITY CHECK:
    Explicitly checks expires_at against current UTC time before returning.
    Expired entries are never presented as fresh results, even if the MongoDB
    TTL background thread has not yet removed them.
    """
    if not CACHE_ENABLED or not url_hash:
        return None

    try:
        col: Collection = get_url_cache_collection()
        doc = col.find_one({"url_hash": url_hash})
        if not doc:
            logger.debug(f"Cache miss for url_hash={url_hash}")
            return None

        # Explicit expiration check
        expires_at = parse_datetime_to_utc(doc.get("expires_at"))
        now = datetime.now(timezone.utc)

        if expires_at is None or expires_at <= now:
            logger.info(
                f"Cache expired for url_hash={url_hash} "
                f"(expired at {expires_at.isoformat() if expires_at else 'unknown'}, current time {now.isoformat()})"
            )
            # Entry is expired: do not return as fresh result
            # Best-effort delete of expired document
            try:
                col.delete_one({"_id": doc["_id"]})
            except Exception as de:
                logger.debug(f"Background cleanup of expired cache doc error: {de}")
            return None

        # Check model version compatibility
        doc_model_version = doc.get("model_version")
        if doc_model_version != MODEL_VERSION:
            logger.info(
                f"Cache invalidated for url_hash={url_hash} due to model version mismatch: "
                f"cache={doc_model_version or 'missing'}, current={MODEL_VERSION}"
            )
            try:
                col.delete_one({"_id": doc["_id"]})
            except Exception as de:
                logger.warning(f"Could not remove stale cache record for {url_hash}: {de}")
            return None

        doc["_id"] = str(doc["_id"])
        # Format datetimes to ISO strings for API serialization
        if isinstance(doc.get("scanned_at"), datetime):
            doc["scanned_at"] = doc["scanned_at"].isoformat()
        if isinstance(doc.get("expires_at"), datetime):
            doc["expires_at"] = doc["expires_at"].isoformat()

        logger.info(
            f"Cache HIT for url_hash={url_hash} (verdict={doc.get('classification')}, "
            f"expires_at={doc.get('expires_at')})"
        )
        return doc

    except Exception as e:
        logger.error(f"Error querying URL reputation cache for {url_hash}: {e}")
        return None

def save_cached_url_scan(
    normalized_url: str,
    url_hash: str,
    original_url: str,
    final_url: str,
    classification: str,
    risk_score: float,
    confidence_score: float,
    static_features: Dict[str, Any],
    dynamic_features: Dict[str, Any],
    decision_reasons: List[str],
    evidence_references: Dict[str, Any],
    scan_status: str = "COMPLETED",
    scanned_at: Optional[Union[datetime, str]] = None,
    scan_id: Optional[str] = None,
    investigation_id: Optional[str] = None,
    custom_ttl_seconds: Optional[int] = None
) -> Optional[str]:
    """
    Saves a completed scan result in 'url_scan_cache'.
    Computes adaptive expiration based on classification.
    Refuses to cache inconclusive or failed scans.

    Returns the inserted/updated document _id as string, or None if not cached.
    """
    if not CACHE_ENABLED:
        logger.debug("Cache disabled; skipping cache store.")
        return None

    # Verify verdict eligibility
    if not is_cacheable_verdict(classification, scan_status):
        logger.info(
            f"Verdict '{classification}' with status '{scan_status}' is inconclusive/failed. "
            f"Skipping caching per policy."
        )
        return None

    # Calculate TTL
    ttl_seconds = custom_ttl_seconds if custom_ttl_seconds is not None else calculate_cache_ttl_seconds(classification)
    if not ttl_seconds or ttl_seconds <= 0:
        logger.info(f"No valid TTL for classification '{classification}'. Skipping caching.")
        return None

    now_utc = datetime.now(timezone.utc)
    scanned_dt = parse_datetime_to_utc(scanned_at) or now_utc
    expires_dt = scanned_dt + timedelta(seconds=ttl_seconds)

    # Sanitize evidence references: ensure no giant binary files or HTML strings are embedded
    safe_evidence_refs = dict(evidence_references or {})
    if "raw_html" in safe_evidence_refs:
        del safe_evidence_refs["raw_html"]
    if "screenshot_bytes" in safe_evidence_refs:
        del safe_evidence_refs["screenshot_bytes"]

    # Canonical cache document payload
    cache_doc: Dict[str, Any] = {
        "normalized_url": normalized_url,
        "url_hash": url_hash,
        "original_url": original_url,
        "final_url": final_url or original_url,
        "classification": (classification or "").upper().strip(),
        "risk_score": float(risk_score),
        "confidence_score": float(confidence_score),
        "static_features": static_features or {},
        "dynamic_features": dynamic_features or {},
        "decision_reasons": decision_reasons or [],
        "evidence_references": safe_evidence_refs,
        "scanned_at": scanned_dt,       # BSON Date
        "expires_at": expires_dt,       # BSON Date for TTL index & comparison
        "model_version": MODEL_VERSION,
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "scan_status": scan_status,
        "scan_id": scan_id,
        "investigation_id": investigation_id,
        "ttl_seconds": ttl_seconds,
        "updated_at": now_utc
    }

    try:
        col: Collection = get_url_cache_collection()
        # Upsert by unique url_hash
        res = col.update_one(
            {"url_hash": url_hash},
            {"$set": cache_doc},
            upsert=True
        )
        doc_id = str(res.upserted_id) if res.upserted_id else url_hash
        logger.info(
            f"Stored URL reputation cache for {normalized_url} (hash={url_hash}, "
            f"verdict={cache_doc['classification']}, ttl={ttl_seconds}s, expires_at={expires_dt.isoformat()})"
        )
        return doc_id
    except Exception as e:
        logger.error(f"Failed to persist URL cache document for {normalized_url}: {e}")
        return None

def clear_url_cache(url_hash: Optional[str] = None) -> int:
    """Clears either a single cache entry by url_hash or the entire cache."""
    try:
        col: Collection = get_url_cache_collection()
        if url_hash:
            res = col.delete_one({"url_hash": url_hash})
            return res.deleted_count
        else:
            res = col.delete_many({})
            return res.deleted_count
    except Exception as e:
        logger.error(f"Error clearing URL cache: {e}")
        return 0
