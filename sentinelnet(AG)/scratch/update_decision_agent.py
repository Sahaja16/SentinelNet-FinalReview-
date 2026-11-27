from pathlib import Path

target_file = Path(r"c:\Users\thall\Downloads\sentinelnet(AG)\sentinelnet\backend\app\services\decision_agent.py")
text = target_file.read_text(encoding="utf-8")

# 1. Add import
old_import = "from app.db.repository import get_investigation_document, update_investigation\nfrom app.utils.logger import logger"
old_import_crlf = "from app.db.repository import get_investigation_document, update_investigation\r\nfrom app.utils.logger import logger"

new_import = "from app.db.repository import get_investigation_document, update_investigation\nfrom app.services.preprocessing import detect_brand_spoofing\nfrom app.utils.logger import logger"
new_import_crlf = "from app.db.repository import get_investigation_document, update_investigation\r\nfrom app.services.preprocessing import detect_brand_spoofing\r\nfrom app.utils.logger import logger"

if old_import_crlf in text:
    text = text.replace(old_import_crlf, new_import_crlf, 1)
    print("Replaced import (CRLF)")
elif old_import in text:
    text = text.replace(old_import, new_import, 1)
    print("Replaced import (LF)")
else:
    print("Could not find old import")

# 2. Add brand spoofing check & fix sandbox_failed
old_reason = """            # 3. REASON — Multi-dimensional cross-channel synthesis
            if self.hybrid_analysis.get("is_cloaked_detected"):"""

new_reason = """            # 3. REASON — Multi-dimensional cross-channel synthesis
            is_spoofing, brand_name, spoof_type, _ = detect_brand_spoofing(self.url)
            if is_spoofing:
                tentative_classification = "MALICIOUS"
                agreement = "AGREE"
                reason_detail = (
                    f"Brand impersonation & typosquatting detected targeting '{brand_name.capitalize()}'. "
                    f"The destination '{self.url}' deceptively mimics official infrastructure without authorization ({spoof_type})."
                )
            elif self.hybrid_analysis.get("is_cloaked_detected"):"""

if old_reason.replace("\n", "\r\n") in text:
    text = text.replace(old_reason.replace("\n", "\r\n"), new_reason.replace("\n", "\r\n"), 1)
    print("Replaced reason start (CRLF)")
elif old_reason in text:
    text = text.replace(old_reason, new_reason, 1)
    print("Replaced reason start (LF)")
else:
    print("Could not find old reason start")

old_sb_failed = """            elif sandbox_failed:
                # Missing or failed dynamic telemetry (Case E)
                if static_p >= 0.85 and (cred_words > 0 or suspicious_tld > 0 or ip_host > 0):
                    tentative_classification = "MALICIOUS"
                    agreement = "INSUFFICIENT"
                    reason_detail = f"Sandbox execution unverified ({sb_error}), but static ML features indicate overwhelming phishing structure (p={static_p:.2%}) with deceptive keywords."
                elif static_p < 0.15 and cred_words == 0 and brand_words == 0:
                    tentative_classification = "BENIGN"
                    agreement = "INSUFFICIENT"
                    reason_detail = f"Sandbox execution unverified, but target URL exhibits standard well-formed benign lexical characteristics (p={static_p:.2%})."
                else:
                    tentative_classification = "INSUFFICIENT_EVIDENCE"
                    agreement = "INSUFFICIENT"
                    reason_detail = f"Dynamic sandbox execution failed ({sb_error}) and static ML score (p={static_p:.2%}) is ambiguous. Insufficient evidence for definitive classification." """

new_sb_failed = """            elif sandbox_failed:
                # Missing or failed dynamic telemetry (Case E)
                if static_p >= 0.85 and (cred_words > 0 or suspicious_tld > 0 or ip_host > 0):
                    tentative_classification = "MALICIOUS"
                    agreement = "INSUFFICIENT"
                    reason_detail = f"Sandbox execution unverified ({sb_error}), but static ML features indicate overwhelming phishing structure (p={static_p:.2%}) with deceptive keywords."
                else:
                    tentative_classification = "INSUFFICIENT_EVIDENCE"
                    agreement = "INSUFFICIENT"
                    reason_detail = f"Dynamic sandbox execution failed ({sb_error}) and target payload could not be verified. Insufficient evidence for definitive classification." """

# Normalize whitespace-agnostic replacement
import re
pattern = re.compile(r"elif sandbox_failed:.*?agreement = \"INSUFFICIENT\"\s+reason_detail = f\"Dynamic sandbox execution failed \(\{sb_error\}\) and static ML score \(p=\{static_p:\.2%\}\) is ambiguous\. Insufficient evidence for definitive classification\.\"", re.DOTALL)

match = pattern.search(text)
if match:
    # Match the line endings of the file
    crlf = "\r\n" if "\r\n" in text else "\n"
    replacement = crlf.join([
        "elif sandbox_failed:",
        "                # Missing or failed dynamic telemetry (Case E)",
        "                if static_p >= 0.85 and (cred_words > 0 or suspicious_tld > 0 or ip_host > 0):",
        "                    tentative_classification = \"MALICIOUS\"",
        "                    agreement = \"INSUFFICIENT\"",
        "                    reason_detail = f\"Sandbox execution unverified ({sb_error}), but static ML features indicate overwhelming phishing structure (p={static_p:.2%}) with deceptive keywords.\"",
        "                else:",
        "                    tentative_classification = \"INSUFFICIENT_EVIDENCE\"",
        "                    agreement = \"INSUFFICIENT\"",
        "                    reason_detail = f\"Dynamic sandbox execution failed ({sb_error}) and target payload could not be verified. Insufficient evidence for definitive classification.\""
    ])
    text = text[:match.start()] + replacement + text[match.end():]
    print("Replaced sandbox_failed via regex")
else:
    print("Could not match sandbox_failed via regex")

target_file.write_text(text, encoding="utf-8")
print("Saved decision_agent.py")
