import time
import urllib.request
import json
import subprocess
import sys
from pathlib import Path

backend_dir = Path(__file__).parent.parent / "sentinelnet" / "backend"

print("Starting backend subprocess...")
proc = subprocess.Popen([sys.executable, "run.py"], cwd=backend_dir)

time.sleep(3)
try:
    with urllib.request.urlopen("http://localhost:8001/health", timeout=5) as resp:
        data = json.loads(resp.read().decode())
        print("Backend Health Check Response:", data)
finally:
    print("Terminating backend subprocess...")
    proc.terminate()
    proc.wait()
    print("Backend test completed successfully.")
