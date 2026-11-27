import sys
import subprocess
from pathlib import Path

root = Path(r"c:\Users\thall\Downloads\sentinelnet(AG)\sentinelnet")
cmd = [
    sys.executable,
    "-m", "pytest",
    "tests/test_cache_normalizer.py",
    "tests/test_url_cache_repository.py",
    "tests/test_url_cache_e2e.py",
    "tests/test_decision_agent.py",
    "tests/test_e2e.py",
    "-v"
]
print("Running command:", " ".join(cmd))
res = subprocess.run(cmd, cwd=root, env={**subprocess.os.environ, "PYTHONPATH": str(root / "backend")})
sys.exit(res.returncode)
