path = r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\backend\app\services\decision_agent.py"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target1 = """        self.trace: List[DecisionAgentTraceStep] = []
        self.working_state: Dict[str, Any] = {}"""

replacement1 = """        self.hybrid_analysis = self.doc.get("hybrid_analysis", {}) if self.doc else {}
        self.trace: List[DecisionAgentTraceStep] = []
        self.working_state: Dict[str, Any] = {}"""

assert target1 in text, "target1 not found in decision_agent.py"
text = text.replace(target1, replacement1)

target2 = """            # 3. REASON — Multi-dimensional cross-channel synthesis
            if has_credential_harvesting:"""

replacement2 = """            # 3. REASON — Multi-dimensional cross-channel synthesis
            if self.hybrid_analysis.get("is_cloaked_detected"):
                tentative_classification = "MALICIOUS"
                agreement = "AGREE"
                h_p = self.hybrid_analysis.get("html_phishing_probability", 0.0)
                reason_detail = (
                    f"Hybrid ML multi-modal analysis detected adversarial cloaking: "
                    f"URL lexical risk was low (p={static_p:.2%}), but static HTML/DOM analysis "
                    f"identified active credential prompts or dropzone structures (HTML p={h_p:.2%})."
                )
            elif has_credential_harvesting:"""

assert target2 in text, "target2 not found in decision_agent.py"
text = text.replace(target2, replacement2)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("Updated decision_agent.py successfully")
