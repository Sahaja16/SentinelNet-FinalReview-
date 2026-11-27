import requests
import json

BASE = "http://127.0.0.1:8001"

def check_scan(scan_id):
    print(f"\n--- Checking Scan: {scan_id} ---")
    resp = requests.get(f"{BASE}/api/scans/{scan_id}")
    if resp.status_code != 200:
        print(f"Failed to fetch scan {scan_id}: {resp.status_code} {resp.text}")
        return
    data = resp.json()
    forensics = data.get("forensics") or {}
    timeline = forensics.get("timeline", [])
    iocs = forensics.get("iocs", [])
    objectives = forensics.get("attack_objectives", [])
    impact = forensics.get("impact_assessment", "")
    agent_exec = forensics.get("evidence_agent_executed", None)

    print(f"Status: {data.get('status')}")
    fa = data.get('final_assessment') or {}
    print(f"Classification: {fa.get('classification')}")
    print(f"Forensics - Evidence Agent Executed: {agent_exec}")
    print(f"Forensics - Timeline count: {len(timeline)}")
    print(f"Forensics - IOCs count: {len(iocs)}")
    print(f"Forensics - Objectives count: {len(objectives)}")
    print(f"Forensics - Impact: {impact}")

    print("\nSample Timeline Events:")
    for e in timeline[:6]:
        print(f"  [{e.get('severity', '').upper()}] {e.get('event_type')}: {e.get('description')[:80]}")

    print("\nSample IOCs:")
    for i in iocs[:6]:
        print(f"  [{i.get('type')}] {i.get('value')} (ref: {i.get('evidence_reference')})")

    print("\nSample Attack Objectives:")
    for obj in objectives[:3]:
        print(f"  * {obj}")

def run_new_threat_scan(threat_url):
    print(f"\n==========================================")
    print(f"Submitting Threat URL: {threat_url}")
    print(f"==========================================")
    resp = requests.post(f"{BASE}/api/scans?sync=true", json={"url": threat_url, "force_sandbox": True})
    if resp.status_code not in (200, 201, 202):
        print(f"Error submitting scan: {resp.status_code} {resp.text}")
        return None
    data = resp.json()
    new_scan_id = data.get("scan_id")
    print(f"Created Scan ID: {new_scan_id}")
    check_scan(new_scan_id)
    return new_scan_id

if __name__ == "__main__":
    # 1. Check existing scans
    check_scan("SN-2026-97C07")
    # 2. Run new live threat scan
    run_new_threat_scan("http://paypa1-secure-login.verify-account.com/signin")
