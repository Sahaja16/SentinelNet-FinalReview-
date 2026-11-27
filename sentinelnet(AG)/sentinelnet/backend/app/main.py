import sys
from pathlib import Path

# Ensure backend root is always on sys.path for robust module resolution
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import CORS_ORIGINS
from app.routers.scans import router as scans_router
from app.db.database import init_db
from app.utils.logger import logger

# Initialize database schema on startup
init_db()

app = FastAPI(
    title="SentinelNet — AI Threat Intelligence & Investigation Platform",
    description=(
        "SentinelNet provides risk-adaptive hybrid analysis, fast static ML evaluation, "
        "selective Playwright/Docker dynamic sandboxing, explainable AI (SHAP), forensic "
        "attack reconstruction, and grounded security report generation."
    ),
    version="1.0.0"
)

# CORS Middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits localhost dev servers and browser extensions
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routes
app.include_router(scans_router)

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "SentinelNet API",
        "version": "1.0.0"
    }

@app.get("/", tags=["System"])
def root_info():
    return {
        "platform": "SentinelNet",
        "description": "AI-Driven Cybersecurity Platform for Threat Detection & Forensic Investigation",
        "documentation": "/docs",
        "endpoints": {
            "create_scan": "POST /api/scans",
            "list_scans": "GET /api/scans",
            "scan_details": "GET /api/scans/{scan_id}",
            "scan_status": "GET /api/scans/{scan_id}/status",
            "xai": "GET /api/scans/{scan_id}/xai",
            "timeline": "GET /api/scans/{scan_id}/timeline",
            "iocs": "GET /api/scans/{scan_id}/iocs",
            "report": "GET /api/scans/{scan_id}/report"
        }
    }

if __name__ == "__main__":
    import uvicorn
    from app.config import PORT, HOST
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
