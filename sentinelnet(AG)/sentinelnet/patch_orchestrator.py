path = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\backend\app\services\orchestrator.py"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target1 = """        # 2c. Cryptographic Evidence Manifest (SHA-256 integrity)
        evidence_res = build_evidence_manifest(scan_id)

        # 3. Create/Update persistent investigation document in MongoDB
        initial_investigation_doc: Dict[str, Any] = {
            "scan_id": scan_id,
            "url": url,
            "created_at": created_at,
            "status": "DECISION_AGENT",
            "preprocessing": pre_result.model_dump(),
            "static_analysis": static_result.model_dump(),
            "sandbox_analysis": sandbox_res.model_dump(),
            "sandbox": sandbox_res.model_dump(),
            "evidence_integrity": evidence_res.model_dump(),
            "evidence": evidence_res.model_dump()
        }"""

replacement1 = """        # 2c. Static HTML / Hybrid ML Assessment
        html_content = ""
        html_path = get_evidence_file_path(scan_id, "page.html")
        if html_path and html_path.exists():
            try:
                html_content = html_path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                pass

        hybrid_res = score_hybrid(
            url=url,
            html_content=html_content,
            url_phishing_p=static_result.phishing_probability
        )

        # 2d. Cryptographic Evidence Manifest (SHA-256 integrity)
        evidence_res = build_evidence_manifest(scan_id)

        # 3. Create/Update persistent investigation document in MongoDB
        initial_investigation_doc: Dict[str, Any] = {
            "scan_id": scan_id,
            "url": url,
            "created_at": created_at,
            "status": "DECISION_AGENT",
            "preprocessing": pre_result.model_dump(),
            "static_analysis": static_result.model_dump(),
            "sandbox_analysis": sandbox_res.model_dump(),
            "sandbox": sandbox_res.model_dump(),
            "hybrid_analysis": hybrid_res,
            "evidence_integrity": evidence_res.model_dump(),
            "evidence": evidence_res.model_dump()
        }"""

assert target1 in text, "target1 not found in orchestrator.py"
text = text.replace(target1, replacement1)

target2 = """            sandbox=sandbox_res,
            decision_agent=decision_res,"""

replacement2 = """            sandbox=sandbox_res,
            hybrid_analysis=hybrid_res,
            decision_agent=decision_res,"""

assert target2 in text, "target2 not found in orchestrator.py"
text = text.replace(target2, replacement2)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Updated orchestrator.py successfully")
