import sys
import time
import argparse
from pathlib import Path

# Ensure root and backend directories are in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / 'backend'))

from app.services.orchestrator import run_investigation_pipeline
from demo.fixtures import DEMO_TARGETS

def print_separator(char='=', length=75):
    print(char * length)

def print_header(title):
    print_separator()
    print(f'  SENTINELNET SOC INVESTIGATION: {title.upper()}')
    print_separator()

def run_single_demo(target):
    print_header(target['name'])
    print(f"Target URL  : {target['url']}")
    print(f"Description : {target['description']}")
    print(f"Category    : {target['category']}")
    print('-' * 75)
    print('>> Launching unconditional dual-execution pipeline (Static ML + Sandbox)...')
    start_time = time.time()
    
    record = run_investigation_pipeline(url=target['url'])
    elapsed = time.time() - start_time

    print(f'>> Investigation Completed in {elapsed:.2f}s | Scan ID: {record.scan_id}')
    print(f'>> MongoDB Investigation ID: {record.investigation_id}')
    print_separator('-')
    
    # 1. Preprocessing
    pre = record.preprocessing
    print(f'[1] URL PREPROCESSING & NORMALIZATION:')
    print(f'    Normalized URL : {pre.normalized_url}')
    print(f'    Domain: {pre.domain} | Hostname: {pre.hostname} | Scheme: {pre.scheme}')
    print(f'    Subdomains: {pre.subdomain_count} | Length: {pre.url_length}')

    # 2. Static ML
    st = record.static_analysis
    print(f'[2] STATIC ML MODEL (UNCONDITIONAL):')
    print(f'    Prediction: {st.prediction.upper()} | Phishing Prob: {st.phishing_probability * 100:.1f}%')
    print(f'    Initial Risk Score: {st.initial_risk_score:.4f}')

    # 3. Dynamic Sandbox
    sb = record.sandbox
    print(f'[3] DYNAMIC SANDBOX (UNCONDITIONAL):')
    if sb and sb.executed:
        print(f'    Execution Engine : {sb.execution_engine} (Duration: {sb.duration_seconds:.2f}s)')
        print(f'    Landing URL      : {sb.final_url}')
        print(f'    Redirects        : {sb.redirect_count} | Requests: {sb.network_request_count} | Forms: {sb.forms_detected}')
        print(f'    Password Fields  : {sb.password_fields} | Payment Fields: {sb.payment_fields}')
    else:
        print(f'    Status: Notice/Error ({sb.error if sb else "None"})')

    # 4. Decision Agent
    da = record.decision_agent
    print(f'[4] DECISION AGENT (BOUNDED LOOP INGESTING MONGODB INVESTIGATION):')
    if da:
        print(f'    Final Decision   : {da.final_decision or da.classification}')
        print(f'    Evidence Agree   : {da.evidence_agreement}')
        print(f'    Risk Score       : {da.risk_score * 100:.1f}% | Confidence: {da.confidence * 100:.1f}%')
        print(f'    Reasoning        : {da.reasoning_summary or da.reasoning}')
        print(f'    Agent Trace Steps: {len(da.trace)} steps recorded')

    # 5. XAI
    xai = record.xai
    if xai and xai.important_features:
        print(f'[5] EXPLAINABLE AI (SHAP FEATURE ATTRIBUTIONS):')
        for feat in xai.important_features[:4]:
            print(f'    * {feat.feature:<25} SHAP: {feat.shap_value:+0.3f} ({feat.direction})')

    # 6. Post-Decision Routing
    verdict = record.final_assessment.classification if record.final_assessment else 'UNKNOWN'
    print(f'[6] POST-DECISION ROUTING & STAGE STATUS:')
    if verdict == 'MALICIOUS':
        print('    Branch: MALICIOUS -> Prepared Evidence Agent Input -> Saved to MongoDB')
        if record.evidence_agent_input:
            print(f'    Evidence Tasks Required: {record.evidence_agent_input.required_tasks}')
            print(f'    Integrity Catalog Size : {len(record.evidence_agent_input.integrity_hashes)} hashes')
        print('    Status: "Proceed to Evidence Agent"')
    else:
        print(f'    Branch: {verdict} -> Clearance Report Generated -> Saved to MongoDB')
        if record.report:
            print(f'    Report Sections Count  : {len(record.report.sections)}')

    # 7. Evidence Manifest
    ev = record.evidence
    if ev and ev.artifacts:
        print(f'[7] CRYPTOGRAPHIC EVIDENCE REPOSITORY ({len(ev.artifacts)} artifacts, SHA-256):')
        for art in ev.artifacts[:3]:
            print(f'    * {art.artifact:<22} SHA-256: {art.sha256[:16]}... ({art.size_bytes}B)')

    print_separator()
    print()

def main():
    parser = argparse.ArgumentParser(description='SentinelNet Security Platform Live CLI Demonstration')
    parser.add_argument('--target', choices=['0', '1', '2', '3', '4', 'all'], default='all',
                        help='Demo scenario index or "all"')
    args = parser.parse_args()

    print_separator()
    print('   SENTINELNET AI-DRIVEN THREAT DETECTION & FORENSICS DEMO')
    print_separator()

    if args.target == 'all':
        for target in DEMO_TARGETS:
            run_single_demo(target)
    else:
        idx = int(args.target)
        run_single_demo(DEMO_TARGETS[idx])

if __name__ == '__main__':
    main()
