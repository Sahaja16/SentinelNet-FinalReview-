import requests
import time
import json

t0 = time.time()
url = "https://wikipedia.org"
print(f"Triggering investigation scan for {url}...")
res = requests.post("http://localhost:8001/api/scans", json={"url": url, "force_dynamic": True})
print("Initiated status code:", res.status_code)
data = res.json()
sid = data["scan_id"]
print(f"Scan ID: {sid}")

for i in range(25):
    time.sleep(1)
    status_res = requests.get(f"http://localhost:8001/api/scans/{sid}").json()
    status = status_res.get("status")
    print(f"Poll {i+1}: status={status}, elapsed={time.time()-t0:.2f}s")
    if status in ["COMPLETED", "FAILED"]:
        final = status_res.get("final_assessment", {})
        decision = status_res.get("decision_agent", {})
        sandbox = status_res.get("sandbox", {})
        xai = status_res.get("xai", {})
        print("=== INVESTIGATION RESULTS ===")
        print(f"Total time taken: {time.time()-t0:.2f}s")
        print(f"Status: {status}")
        print(f"Final Classification: {final.get('classification')}")
        print(f"Decision Agent Decision: {decision.get('final_decision')}")
        print(f"Routing Path: {status_res.get('routing_path')}")
        print(f"Sandbox Executed: {sandbox.get('executed')}, Engine: {sandbox.get('execution_engine')}, Duration: {sandbox.get('duration_seconds')}s")
        print(f"Screenshot File: {sandbox.get('screenshot_file')}")
        print(f"Decision Agent Trace Steps: {len(decision.get('trace', []))}")
        print(f"Dynamic XAI Factors: {len(xai.get('dynamic_factors', []))}")
        print(f"Cross-Check Status: {xai.get('cross_check', {}).get('status')}")
        break
