import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_api_health_check():
    response = client.get('/health')
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    assert 'SentinelNet' in data['service']

def test_api_invalid_scan_requests():
    # Empty url
    r = client.post('/api/scans', json={'url': ''})
    assert r.status_code == 400
    
    # Unsupported protocol
    r = client.post('/api/scans', json={'url': 'chrome://settings'})
    assert r.status_code == 400

def test_api_create_and_query_scan():
    r = client.post('/api/scans', json={'url': 'https://en.wikipedia.org/wiki/Phishing'})
    assert r.status_code == 202
    data = r.json()
    assert 'scan_id' in data
    scan_id = data['scan_id']

    # Query scan status
    status_res = client.get(f'/api/scans/{scan_id}/status')
    assert status_res.status_code == 200
    assert status_res.json()['scan_id'] == scan_id

    # Query scans list
    list_res = client.get('/api/scans')
    assert list_res.status_code == 200
    assert 'scans' in list_res.json()
    assert 'stats' in list_res.json()

def test_api_get_investigation_document():
    import uuid
    from app.db.repository import create_investigation
    
    test_id = f"SN-2026-TEST-DOC-{uuid.uuid4().hex[:8]}"
    create_investigation({
        "scan_id": test_id,
        "url": "https://example.org/doc-api-test",
        "created_at": "2026-09-18T14:00:00Z",
        "status": "COMPLETED",
        "decision_agent": {
            "final_decision": "BENIGN",
            "confidence": 0.95
        }
    })

    # Retrieve by scan_id
    doc_res = client.get(f'/api/scans/{test_id}/document')
    assert doc_res.status_code == 200
    data = doc_res.json()
    assert data['scan_id'] == test_id
    assert data['status'] == "COMPLETED"
    assert data['decision_agent']['final_decision'] == "BENIGN"

    # Non-existent ID returns 404
    missing_res = client.get('/api/scans/NON-EXISTENT-ID/document')
    assert missing_res.status_code == 404

def test_api_create_scan_and_execute_sync():
    """Simulates what happens when a user clicks Inspect and the pipeline runs end-to-end."""
    r = client.post('/api/scans?sync=true', json={'url': 'https://example.com'})
    assert r.status_code in [200, 202]
    data = r.json()
    assert data['status'] == 'COMPLETED'
    assert data['scan_id'].startswith('SN-2026-')
    assert 'decision_agent' in data
    assert data['decision_agent']['final_decision'] == 'BENIGN'


