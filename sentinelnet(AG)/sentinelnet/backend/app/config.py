import os
import math
from pathlib import Path
from dotenv import load_dotenv

# Load .env from root of sentinelnet if present
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / '.env')
load_dotenv()

# Network / API
PORT = int(os.getenv("PORT", "8001"))
HOST = os.getenv("HOST", "0.0.0.0")
CORS_ORIGINS = [
    origin.strip() 
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if origin.strip()
]

# MongoDB Configuration (PyMongo)
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "threat_investigator")

# Dynamic Sandbox Execution
SANDBOX_DOCKER_IMAGE = os.getenv("SANDBOX_DOCKER_IMAGE", "phishing-sandbox-image")
SANDBOX_TIMEOUT_SECONDS = int(os.getenv("SANDBOX_TIMEOUT_SECONDS", "25"))
SANDBOX_MEMORY_LIMIT = os.getenv("SANDBOX_MEMORY_LIMIT", "1g")
SANDBOX_CPU_LIMIT = os.getenv("SANDBOX_CPU_LIMIT", "1.0")

# LLM Reporting
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# Storage & Paths
BASE_DIR = Path(__file__).resolve().parent.parent
RUNNER_DIR = ROOT_DIR / "sandbox" / "runner"
EVIDENCE_ROOT = ROOT_DIR / os.getenv("EVIDENCE_ROOT", "evidence")
DATA_DIR = ROOT_DIR / "data"
DATABASE_PATH = ROOT_DIR / os.getenv("DATABASE_PATH", "data/sentinelnet.db")
MODEL_PATH = BASE_DIR / "ml" / "model.pkl"

def _read_risk_weight(name: str, default: float) -> float:
    value = float(os.getenv(name, str(default)))
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite, non-negative number.")
    return value

RISK_WEIGHTS = {
    "url_features": _read_risk_weight("RISK_WEIGHT_URL_FEATURES", 0.25),
    "static_ml": _read_risk_weight("RISK_WEIGHT_STATIC_ML", 0.30),
    "html_analysis": _read_risk_weight("RISK_WEIGHT_HTML_ANALYSIS", 0.10),
    "dynamic_analysis": _read_risk_weight("RISK_WEIGHT_DYNAMIC_ANALYSIS", 0.35),
}
if sum(RISK_WEIGHTS.values()) <= 0:
    raise ValueError("At least one risk channel weight must be greater than zero.")

# Ensure directories exist
EVIDENCE_ROOT.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
(BASE_DIR / "ml").mkdir(parents=True, exist_ok=True)

# Demo & Research flags
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"
RESEARCH_MODE = os.getenv("RESEARCH_MODE", "false").lower() == "true"

# Intelligent URL Reputation Cache Configuration
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() in ("true", "1", "yes")
CACHE_TTL_MALICIOUS_SECONDS = int(os.getenv("CACHE_TTL_MALICIOUS_SECONDS", "3600"))     # 1 hour
CACHE_TTL_SUSPICIOUS_SECONDS = int(os.getenv("CACHE_TTL_SUSPICIOUS_SECONDS", "1800"))   # 30 minutes
CACHE_TTL_BENIGN_SECONDS = int(os.getenv("CACHE_TTL_BENIGN_SECONDS", "86400"))         # 24 hours
MODEL_VERSION = os.getenv("MODEL_VERSION", "3.1.0-corroborated-phishing")
FEATURE_SCHEMA_VERSION = os.getenv("FEATURE_SCHEMA_VERSION", "1.1.0")
