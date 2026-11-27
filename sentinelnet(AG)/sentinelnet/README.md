# 🛡️ SentinelNet

**Next-Generation AI-Driven Cybersecurity System for Phishing/Threat Detection, Risk-Adaptive Dynamic Analysis, Evidence Intelligence, Explainable AI, Forensic Investigation, and Automated Security Reporting.**

---

### 📋 Executive Overview

**SentinelNet** is an autonomous cybersecurity platform engineered to detect modern phishing, credential-harvesting, and web-borne threats through a hybrid, multi-stage architecture. By executing mandatory sub-second static machine learning triage alongside isolated dual-engine dynamic sandboxing (Docker as primary + Playwright fallback), SHAP explainability, chronological forensic timeline reconstruction, and a bounded autonomous Decision Agent, SentinelNet eliminates hallucinations, guarantees rigorous evidence agreement, and delivers authoritative, audit-ready security intelligence reports.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    User([User / Browser Extension]) -->|1. Submit Target URL| Preproc[URL Preprocessing & Normalization<br/>SN-2026-XXXXX]
    Preproc -->|2. Feature Extraction| StaticML[Static ML Triage<br/>Random Forest Classifier]
    Preproc -->|3. Mandatory Dynamic Execution| Sandbox[Dynamic Sandbox<br/>Primary Docker / Local Playwright]
    
    Sandbox -->|Screenshots, DOM, Network, Timeline| EvidRepo[(Cryptographic Evidence<br/>Repository SHA-256)]
    StaticML --> EvidRepo
    
    EvidRepo --> MongoInit[(MongoDB Persistence<br/>threat_investigator.investigations)]
    
    MongoInit -->|Pass investigation_id| DecAgent{Autonomous Decision Agent<br/>Evidence Agreement & Multi-Factor Matrix}
    
    DecAgent -->|BENIGN<br/>BENIGN_FAST_PATH| BenignFlow[SHAP XAI + Clearance Report<br/>Status: STOP]
    DecAgent -->|INSUFFICIENT_EVIDENCE<br/>INSUFFICIENT_EVIDENCE_REVIEW| InconclusiveFlow[Inconclusive Report<br/>Status: STOP]
    DecAgent -->|MALICIOUS<br/>EVIDENCE_AGENT_ESCALATED| MaliciousFlow[SHAP XAI + Evidence Agent Input<br/>Print: Proceed to Evidence Agent<br/>Status: STOP]
    
    BenignFlow --> MongoUpdate[(Update MongoDB Document<br/>Single In-Place Upsert)]
    InconclusiveFlow --> MongoUpdate
    MaliciousFlow --> MongoUpdate
    
    MongoUpdate --> SOC[SOC Dashboard & Browser Extension<br/>React + Tailwind + Manifest V3]
```

---

## 🚀 Key Capabilities & Pipeline Stages

1. **URL Preprocessing & Normalization**:
   - Strict scheme validation (`http`/`https` only; rejects `chrome://`, `file://`, `about:blank`, etc.).
   - Hostname, registrable domain, and subdomain extraction.
   - Unique tracking scan identifier generation: `SN-2026-XXXXX`.

2. **Static ML Model Triage**:
   - Extracts **33 lexical, structural, and security features** (entropy, hyphens, suspicious TLDs, keyword presence, digit ratios, etc.).
   - High-throughput Random Forest model scoring URLs in < 15ms.

3. **Mandatory Dynamic Sandbox Execution**:
   - **Primary Engine**: Isolated Docker container running headless Chromium Playwright via volume-mounted runner.
   - **Automatic Fallback**: Local Playwright runner if Docker daemon is not active.
   - **Robust Redirect Observer**: Live network response tracking with full relative URL resolution (`urljoin`), following full redirect chains to their final destination.
   - Captures screenshots (`screenshot.png`), DOM dumps (`page.html`), network activity (`network.json`), redirects, external forms, and password fields.

4. **Cryptographic Evidence Repository**:
   - Structured per-scan directory: `evidence/{scan_id}/` (`raw/`, `processed/`, `final/`).
   - Computes SHA-256 checksums for every artifact.
   - Generates tamper-evident `manifest.json` for chain-of-custody compliance.
   - Path-traversal attack defenses on all file streaming endpoints.

5. **MongoDB Persistence & In-Place Document Model**:
   - Investigation record initialized and stored in MongoDB (`threat_investigator.investigations`) before Decision Agent invocation.
   - All subsequent analysis updates mutate the same MongoDB document via `investigation_id`.

6. **Autonomous Decision Agent**:
   - Receives `investigation_id`, loads the investigation from MongoDB, and cross-correlates Static ML and Dynamic Sandbox findings.
   - Multi-factor evaluation matrix evaluates credentials/passwords, payment fields, external forms, script evasion, suspicious TLDs, and keyword indicators.
   - Bounded agent loop with targeted tool invocations (`tool_fetch_network_log`, `tool_fetch_timeline`) to resolve discrepancies.
   - Computes explicit `evidence_agreement` (`AGREE`, `CONFLICT`, `INSUFFICIENT`).
   - Reaches one of three authoritative verdicts: `BENIGN`, `MALICIOUS`, or `INSUFFICIENT_EVIDENCE`.

7. **Explainable AI (SHAP TreeExplainer)**:
   - Explains model decisions using Shapley Additive Explanations.
   - Provides exact numerical attribution values and directional indicators (`towards_phishing` vs `towards_benign`).

8. **Post-Decision Routing & Reporting**:
   - **BENIGN (`BENIGN_FAST_PATH`)**: Generates an authoritative Clearance Report affirming sufficient evidence for benign classification, updates MongoDB, and concludes (`STOP`).
   - **MALICIOUS (`EVIDENCE_AGENT_ESCALATED`)**: Prepares forensic package `evidence_agent_input` with artifact paths and SHA-256 checksums, updates MongoDB, logs `Proceed to Evidence Agent`, and stops cleanly for upstream agent consumption.
   - **INSUFFICIENT_EVIDENCE (`INSUFFICIENT_EVIDENCE_REVIEW`)**: Generates an Inconclusive Report without declaring the target cleared or benign, updates MongoDB, and concludes (`STOP`).

9. **Modern SOC Web Dashboard & Chromium Extension**:
   - **Dashboard**: React 18, Tailwind CSS, Vite, Lucide Icons, interactive live pipeline stepper, risk gauge, SHAP bar charts, and timeline widgets.
   - **Browser Extension**: Manifest V3 extension with automatic tab monitoring, dynamic badge indicators (`SAFE`, `WARN`, `MAL`), and instant SOC navigation.

---

## 📂 Project Directory Structure

```text
sentinelnet/
├── backend/
│   ├── app/
│   │   ├── config.py             # Configuration & environment settings
│   │   ├── main.py               # FastAPI application entrypoint
│   │   ├── db/
│   │   │   ├── mongo.py          # MongoDB connection & indexes
│   │   │   └── repository.py     # MongoDB CRUD repository
│   │   ├── models/schemas.py     # Pydantic data schemas (Strict 3 Verdicts)
│   │   ├── routers/scans.py      # REST API endpoints
│   │   ├── services/             # Pipeline service implementations
│   │   │   ├── decision_agent.py # Autonomous Decision Agent
│   │   │   ├── orchestrator.py   # End-to-end investigation orchestrator
│   │   │   ├── reporting.py      # Clearance & Inconclusive reporting
│   │   │   ├── sandbox.py        # Dual-engine sandbox dispatch
│   │   │   ├── xai.py            # SHAP explainability service
│   │   │   └── evidence_repo.py  # SHA-256 evidence vault
│   │   └── utils/logger.py       # Thread-safe colorized logger
│   └── ml/
│       ├── dataset.py            # 33-feature extractor and synthetic dataset
│       ├── train_model.py        # Model trainer script
│       └── model.pkl             # Trained Random Forest classifier
├── frontend/
│   ├── src/
│   │   ├── api/client.js         # API integration client
│   │   ├── components/           # UI widgets (VerdictBadge, Stepper, XaiChart, etc.)
│   │   ├── pages/                # Dashboard, SubmitScan, InvestigationView
│   │   ├── App.jsx               # Navigation router
│   │   └── main.jsx              # React DOM mounting
│   ├── package.json              # Node dependencies
│   ├── vite.config.js            # Vite bundler configuration
│   └── tailwind.config.js        # Tailwind CSS styles
├── extension/
│   ├── manifest.json             # Manifest V3 configuration
│   ├── background/               # Background service worker
│   ├── popup/                    # Dark SOC popup interface
│   └── icons/                    # Extension badge icons (16x16, 48x48, 128x128)
├── sandbox/
│   ├── Dockerfile                # Headless Chromium container image
│   └── runner/run_sandbox.py     # Standalone Playwright capture engine
├── evidence/                     # Cryptographic artifact storage
├── tests/                        # Pytest automated test suite
├── demo/
│   ├── fixtures.py               # Threat scenarios
│   └── run_demo.py               # Interactive CLI demonstration
├── pytest.ini                    # Pytest configuration
└── README.md                     # Comprehensive project documentation
```

---

## ⚡ Quick Start Guide

### 1. Prerequisites

- **Python**: 3.10+ (tested on Python 3.13)
- **Node.js**: 18+ (tested on Node 20+)
- **MongoDB**: 6.0+ (running locally on `mongodb://localhost:27017` or configured via `MONGODB_URI`)
- **Docker**: For containerized sandbox execution (`phishing-sandbox-image`)

### Build the Docker sandbox image

From the project root, build this image once and rebuild it whenever the Playwright version changes:

```powershell
docker build -t phishing-sandbox-image -f sandbox\Dockerfile sandbox
```

### 2. Backend Setup & Startup

```bash
# Navigate to backend directory
cd backend

# Create and activate a virtual environment (Windows PowerShell)
py -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt

# Install Chromium for the local Playwright fallback (not needed when using Docker)
python -m playwright install chromium

# Launch FastAPI server (Port 8001)
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```
API Documentation will be available at: `http://localhost:8001/docs`

### 3. Frontend SOC Dashboard Setup & Startup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start Vite development server (Port 5173)
npm run dev
```
SOC Dashboard will be available at: `http://localhost:5173`

### 4. Load Chromium Manifest V3 Extension

1. Open Google Chrome or Microsoft Edge and navigate to `chrome://extensions`.
2. Enable **Developer mode** (toggle in upper right).
3. Click **Load unpacked**.
4. Select the `extension/` directory inside `sentinelnet/`.
5. The SentinelNet shield icon will appear in your browser toolbar, dynamically evaluating active tabs.

---

## 🧪 Testing & Live Demonstration

### Automated Test Suite (Pytest)

Run all unit, integration, and end-to-end tests:

```bash
python -m pytest tests/ -v
```

### Interactive Live Demo CLI

Run the automated demonstration across threat scenarios:

```bash
# Run all demo scenarios (Benign, Insufficient Evidence, Malicious)
python demo/run_demo.py --target all

# Run specific scenario
python demo/run_demo.py --target 0  # Benign Target
python demo/run_demo.py --target 1  # Inconclusive / Insufficient Evidence
python demo/run_demo.py --target 2  # Active Credential Harvester (Malicious)
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/scans` | Submit URL for analysis (`?sync=true` for synchronous response) |
| `GET` | `/api/scans` | Retrieve scan history and aggregate SOC statistics |
| `GET` | `/api/scans/{scan_id}` | Retrieve complete investigation record |
| `GET` | `/api/scans/{scan_id}/status` | Lightweight status polling endpoint |
| `GET` | `/api/scans/{scan_id}/static` | Static ML feature extraction and initial score |
| `GET` | `/api/scans/{scan_id}/xai` | SHAP feature attribution explanation |
| `GET` | `/api/scans/{scan_id}/sandbox` | Dynamic sandbox telemetry and observations |
| `GET` | `/api/scans/{scan_id}/evidence` | Cryptographic evidence manifest and SHA-256 hashes |
| `GET` | `/api/scans/{scan_id}/evidence/{filename}` | Traversal-safe artifact file download/streaming |
| `GET` | `/api/scans/{scan_id}/timeline` | Chronological forensic event sequence |
| `GET` | `/api/scans/{scan_id}/iocs` | Verified Indicators of Compromise |
| `GET` | `/api/scans/{scan_id}/report` | Grounded 11-section intelligence report |
| `GET` | `/health` | Service health status check |

---

## 🔒 Security & Defensive Guarantees

- **No Hallucinations**: Every finding in forensic timelines, IOC lists, and reports is strictly derived from observed runtime evidence.
- **Path Traversal Protection**: Evidence retrieval endpoints validate paths against target canonical directories, neutralizing directory traversal attacks (`../`).
- **Cryptographic Tamper-Evidence**: Artifacts are hashed with SHA-256 upon generation; manifests record immutable digests.
- **Isolated Execution**: Sandboxes run in sandboxed Chromium instances with navigation timeouts, avoiding host leakage.

---

## 📄 License

MIT License. Designed and engineered for cybersecurity teams, SOC analysts, and automated threat triage.
