import os
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.config import EVIDENCE_ROOT
from app.models.schemas import EvidenceResult, EvidenceManifestItem
from app.utils.logger import logger

def get_scan_dir(scan_id: str) -> Path:
    scan_dir = EVIDENCE_ROOT / scan_id
    scan_dir.mkdir(parents=True, exist_ok=True)
    (scan_dir / "raw").mkdir(parents=True, exist_ok=True)
    (scan_dir / "processed").mkdir(parents=True, exist_ok=True)
    (scan_dir / "final").mkdir(parents=True, exist_ok=True)
    return scan_dir

def calculate_sha256(file_path: Path) -> str:
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def build_evidence_manifest(scan_id: str) -> EvidenceResult:
    """
    Scans the evidence directory for all raw and processed artifacts,
    calculates cryptographic SHA-256 hashes, and writes manifest.json.
    """
    scan_dir = get_scan_dir(scan_id)
    items: List[EvidenceManifestItem] = []

    for sub in ["raw", "processed", "final"]:
        sub_dir = scan_dir / sub
        if not sub_dir.exists():
            continue
        for file_path in sub_dir.glob("*"):
            if file_path.is_file() and file_path.name != "manifest.json":
                try:
                    checksum = calculate_sha256(file_path)
                    stat = file_path.stat()
                    mod_time = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
                    rel_path = f"{sub}/{file_path.name}"
                    items.append(EvidenceManifestItem(
                        artifact=file_path.name,
                        relative_path=rel_path,
                        sha256=checksum,
                        size_bytes=stat.st_size,
                        created_at=mod_time
                    ))
                except Exception as e:
                    logger.error(f"Error computing hash for {file_path}: {e}")

    manifest_path = scan_dir / "final" / "manifest.json"
    manifest_data = {
        "scan_id": scan_id,
        "evidence_directory": str(scan_dir),
        "artifacts": [item.model_dump() for item in items]
    }
    manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

    return EvidenceResult(
        scan_id=scan_id,
        evidence_directory=str(scan_dir),
        artifacts=items
    )

def save_processed_evidence(scan_id: str, filename: str, data: Any) -> Path:
    scan_dir = get_scan_dir(scan_id)
    target = scan_dir / "processed" / filename
    if isinstance(data, (dict, list)):
        target.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    else:
        target.write_text(str(data), encoding="utf-8")
    return target

def save_final_artifact(scan_id: str, filename: str, data: Any) -> Path:
    scan_dir = get_scan_dir(scan_id)
    target = scan_dir / "final" / filename
    if isinstance(data, (dict, list)):
        target.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    else:
        target.write_text(str(data), encoding="utf-8")
    return target

def get_evidence_file_path(scan_id: str, filename: str) -> Optional[Path]:
    """
    Safely resolves an evidence file path preventing directory traversal.
    Supports both direct filenames ('screenshot.png') and subpaths ('raw/screenshot.png').
    """
    if ".." in filename:
        return None

    clean_path = filename.replace("\\", "/").strip("/")
    parts = clean_path.split("/")
    if len(parts) > 2:
        return None

    scan_dir = EVIDENCE_ROOT / scan_id
    if not scan_dir.exists():
        # Fallback 1: Check if scan_id is a cached scan pointing to original evidence scan_id
        try:
            from app.db.repository import get_scan
            record = get_scan(scan_id)
            if record and record.evidence and record.evidence.scan_id and record.evidence.scan_id != scan_id:
                orig_dir = EVIDENCE_ROOT / record.evidence.scan_id
                if orig_dir.exists():
                    scan_dir = orig_dir
        except Exception:
            pass

    if not scan_dir.exists():
        # Fallback 2: Check investigations collection
        try:
            from app.db.database import get_investigations_collection
            col = get_investigations_collection()
            doc = col.find_one({"scan_id": scan_id})
            if doc and doc.get("evidence", {}).get("scan_id"):
                orig_dir = EVIDENCE_ROOT / doc["evidence"]["scan_id"]
                if orig_dir.exists():
                    scan_dir = orig_dir
        except Exception:
            pass

    if not scan_dir.exists():
        return None

    if len(parts) == 2 and parts[0] in ["raw", "processed", "final"]:
        candidate = scan_dir / parts[0] / parts[1]
        if candidate.is_file():
            return candidate

    target_name = parts[-1]
    for sub in ["raw", "processed", "final"]:
        candidate = scan_dir / sub / target_name
        if candidate.is_file():
            return candidate

    return None
