import pytest
from pathlib import Path
from app.services.evidence import (
    get_scan_dir,
    calculate_sha256,
    build_evidence_manifest,
    get_evidence_file_path
)

def test_evidence_dirs_and_manifest():
    test_id = 'SN-2026-TEST9'
    scan_dir = get_scan_dir(test_id)
    raw_dir = scan_dir / 'raw'
    assert raw_dir.exists()

    # Write a test artifact
    sample_file = raw_dir / 'sample.txt'
    sample_file.write_text('SentinelNet cryptographic integrity test', encoding='utf-8')

    # Hash calculation
    digest = calculate_sha256(sample_file)
    assert len(digest) == 64
    assert digest == calculate_sha256(sample_file)

    # Manifest generation
    manifest = build_evidence_manifest(test_id)
    assert manifest.scan_id == test_id
    assert len(manifest.artifacts) >= 1
    found = any(f.artifact == 'sample.txt' and f.sha256 == digest for f in manifest.artifacts)
    assert found is True

def test_evidence_path_traversal_prevention():
    test_id = 'SN-2026-TEST9'
    assert get_evidence_file_path(test_id, '../../../../windows/system.ini') is None
    assert get_evidence_file_path(test_id, '../app/config.py') is None
