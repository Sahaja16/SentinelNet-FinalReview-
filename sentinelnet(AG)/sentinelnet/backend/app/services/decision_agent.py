"""Deterministic, evidence-grounded decision synthesis for SentinelNet."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import EVIDENCE_ROOT
from app.db.repository import get_investigation_document, update_investigation
from app.models.schemas import (
    DecisionAgentResult,
    DecisionAgentTraceStep,
    SandboxResult,
    StaticAnalysisResult,
)
from app.services.fusion import fuse_available_evidence
from app.utils.logger import logger

MAX_ITER = 1


class DecisionAgent:
    def __init__(
        self,
        investigation_id: Optional[str] = None,
        scan_id: Optional[str] = None,
        url: Optional[str] = None,
        static_result: Optional[StaticAnalysisResult] = None,
        sandbox_result: Optional[SandboxResult] = None,
    ):
        self.investigation_id = investigation_id or scan_id
        self.doc: Dict[str, Any] = {}

        if self.investigation_id:
            fetched_doc = get_investigation_document(self.investigation_id)
            if fetched_doc:
                self.doc = fetched_doc

        self.scan_id = self.doc.get("scan_id", scan_id or self.investigation_id or "UNKNOWN")
        self.url = self.doc.get("url", url or "")

        static_data = self.doc.get("static_analysis")
        if static_result is not None:
            self.static_result = static_result
        elif isinstance(static_data, dict):
            self.static_result = StaticAnalysisResult.model_validate(static_data)
        else:
            self.static_result = StaticAnalysisResult(
                prediction="MODEL_UNAVAILABLE",
                features={},
                model_available=False,
                model_error="Static analysis result was not recorded.",
            )

        sandbox_data = self.doc.get("sandbox_analysis") or self.doc.get("sandbox")
        if sandbox_result is not None:
            self.sandbox_result = sandbox_result
        elif isinstance(sandbox_data, dict):
            self.sandbox_result = SandboxResult.model_validate(sandbox_data)
        else:
            self.sandbox_result = SandboxResult(
                executed=False,
                status="UNAVAILABLE",
                execution_engine="none",
                error="No sandbox result was recorded.",
            )

        self.hybrid_analysis = self.doc.get("hybrid_analysis") or {}
        self.trace: List[DecisionAgentTraceStep] = []

    def _record_step(self, stage: str, action: str, thought: str, findings: Dict[str, Any]) -> None:
        self.trace.append(DecisionAgentTraceStep(
            step_number=len(self.trace) + 1,
            stage=stage,
            action=action,
            thought=thought,
            findings=findings,
            timestamp=datetime.now(timezone.utc).isoformat(),
        ))

    def tool_fetch_network_log(self) -> Dict[str, Any]:
        """Summarize observed network requests, if the evidence file exists."""
        network_file = Path(EVIDENCE_ROOT) / self.scan_id / "raw" / "network.json"
        if not network_file.exists():
            return {
                "available": False,
                "reason": "No network telemetry file was written.",
                "total_requests": (
                    self.sandbox_result.network_request_count
                    if self.sandbox_result.network_capture_available
                    else None
                ),
            }

        data = json.loads(network_file.read_text(encoding="utf-8"))
        external = [req for req in data if req.get("is_external", req.get("external", False))]
        posts = [req for req in data if req.get("method") == "POST"]
        external_posts = [
            req for req in posts
            if req.get("is_external", req.get("external", False))
        ]
        return {
            "available": True,
            "total_requests": len(data),
            "external_requests": len(external),
            "post_requests": len(posts),
            "external_post_requests": len(external_posts),
            "sample_external_domains": sorted({
                req.get("domain", "")
                for req in external
                if req.get("domain")
            })[:5],
        }

    def tool_fetch_timeline(self) -> Dict[str, Any]:
        """Summarize the observed browser event timeline."""
        timeline_file = Path(EVIDENCE_ROOT) / self.scan_id / "raw" / "event_timeline.json"
        if not timeline_file.exists():
            return {
                "available": False,
                "reason": "No browser event timeline was written.",
                "events_count": 0,
            }
        data = json.loads(timeline_file.read_text(encoding="utf-8"))
        return {"available": True, "events_count": len(data), "events": data[:10]}

    def run(self) -> DecisionAgentResult:
        """Score the available channels once and record a distinct audit trace."""
        fusion = fuse_available_evidence(
            url=self.url,
            static_result=self.static_result,
            sandbox_result=self.sandbox_result,
            hybrid_analysis=self.hybrid_analysis,
        )
        classification = fusion.final_classification
        risk_score = fusion.fused_risk_score

        self._record_step(
            "OBSERVE",
            "Collect investigation evidence",
            "Collected URL features, model output, rendered HTML analysis, and sandbox telemetry that were available for this scan.",
            {
                "url": self.url,
                "feature_count": self.static_result.feature_count or len(self.static_result.features),
                "model_available": self.static_result.model_available,
                "sandbox_status": self.sandbox_result.status,
                "network_requests": (
                    self.sandbox_result.network_request_count
                    if self.sandbox_result.network_capture_available
                    else "unavailable"
                ),
                "page_content_captured": self.sandbox_result.page_content_captured,
            },
        )

        self._record_step(
            "VALIDATE",
            "Validate channel availability and provenance",
            "Unavailable channels are excluded from the weighted score; their configured weights are renormalized over evaluated channels.",
            {
                "channels": fusion.channels,
                "confidence_components": fusion.confidence_components,
                "evidence_agreement": fusion.evidence_agreement,
            },
        )

        evaluated = [
            f"{name}={data['score']:.1%}"
            for name, data in fusion.channels.items()
            if data.get("score") is not None
        ]
        missing = [
            f"{name} unavailable ({data.get('reason') or data['status'].lower()})"
            for name, data in fusion.channels.items()
            if data.get("score") is None
        ]
        reasoning_parts = []
        if evaluated:
            reasoning_parts.append("Evaluated risk channels: " + "; ".join(evaluated) + ".")
        if missing:
            reasoning_parts.append("Not included: " + "; ".join(missing) + ".")
        if risk_score is not None:
            reasoning_parts.append(
                f"Renormalized risk is {risk_score:.1%}; evidence confidence is {fusion.confidence:.1%}."
            )
        else:
            reasoning_parts.append("No usable evidence channels were available to calculate risk.")
        if fusion.investigation_status == "INSUFFICIENT_EVIDENCE":
            reasoning_parts.append(
                "Available evidence is insufficient to make a meaningful classification."
            )
        if self.sandbox_result.error:
            reasoning_parts.append(
                f"Sandbox status is {self.sandbox_result.status}: {self.sandbox_result.error}"
            )
        if fusion.threat_factors:
            observed = [
                f"{factor['name']}={factor['observed_value']}"
                for factor in fusion.threat_factors
                if factor.get("risk_contribution", 0) > 0
            ]
            if observed:
                reasoning_parts.append("Observed risk factors: " + "; ".join(observed) + ".")
        reasoning_parts.append(f"Final classification: {classification}.")
        reasoning = " ".join(reasoning_parts)

        self._record_step(
            "REASON",
            "Compare channel scores and observed factors",
            reasoning,
            {
                "risk_score": risk_score,
                "confidence": fusion.confidence,
                "classification": classification,
                "threat_factors": fusion.threat_factors,
            },
        )

        if classification == "MALICIOUS":
            routing_path = "EVIDENCE_AGENT_ESCALATED"
            next_action = "PROCEED_TO_EVIDENCE_AGENT"
        elif classification == "SUSPICIOUS":
            routing_path = "SUSPICIOUS_REVIEW"
            next_action = "STOP"
        elif classification == "INSUFFICIENT_EVIDENCE":
            routing_path = "INSUFFICIENT_EVIDENCE_REVIEW"
            next_action = "STOP"
        else:
            routing_path = "BENIGN_FAST_PATH"
            next_action = "STOP"

        self._record_step(
            "EVALUATE",
            "Finalize evidence-based assessment",
            f"Selected {classification} with {fusion.evidence_agreement.lower()} channel agreement and {fusion.confidence:.1%} confidence.",
            {
                "classification": classification,
                "risk_score": risk_score,
                "confidence": fusion.confidence,
                "routing_path": routing_path,
            },
        )

        evidence_used = [
            f"{name}: {data['score']:.1%} (weight {data.get('normalized_weight', 0):.1%})"
            for name, data in fusion.channels.items()
            if data.get("score") is not None
        ]
        ml_assessment = {
            "prediction": self.static_result.prediction,
            "model_available": self.static_result.model_available,
            "model_error": self.static_result.model_error,
            "phishing_probability": self.static_result.phishing_probability,
            "benign_probability": self.static_result.benign_probability,
            "feature_count": self.static_result.feature_count or len(self.static_result.features),
            "features": self.static_result.features,
        }
        sandbox_assessment = {
            "executed": self.sandbox_result.executed,
            "status": self.sandbox_result.status,
            "engine": self.sandbox_result.execution_engine,
            "error": self.sandbox_result.error,
            "failure_reason": self.sandbox_result.failure_reason,
            "page_content_captured": self.sandbox_result.page_content_captured,
            "network_capture_available": self.sandbox_result.network_capture_available,
            "network_request_count": self.sandbox_result.network_request_count,
            "successful_network_requests": self.sandbox_result.successful_network_requests,
            "failed_network_requests": self.sandbox_result.failed_network_requests,
            "redirect_count": self.sandbox_result.redirect_count,
            "forms_detected": self.sandbox_result.forms_detected,
            "password_fields": self.sandbox_result.password_fields,
            "payment_fields": self.sandbox_result.payment_fields,
            "external_forms": self.sandbox_result.external_forms,
        }

        agent_doc_update = {
            "final_decision": classification,
            "classification": classification,
            "confidence": fusion.confidence,
            "risk_score": risk_score,
            "reasoning": reasoning,
            "reasoning_summary": reasoning,
            "evidence_used": evidence_used,
            "ml_assessment": ml_assessment,
            "sandbox_assessment": sandbox_assessment,
            "evidence_agreement": fusion.evidence_agreement,
            "next_action": next_action,
            "agent_status": "INSUFFICIENT_EVIDENCE" if classification == "INSUFFICIENT_EVIDENCE" else "SUCCESS",
            "iterations_count": 1,
            "bounded_guard_reached": False,
            "routing_path": routing_path,
            "risk_channels": fusion.channels,
            "threat_factors": fusion.threat_factors,
            "evidence_fusion": fusion.model_dump(),
            "trace": [step.model_dump() for step in self.trace],
        }

        if self.investigation_id:
            try:
                update_investigation(
                    self.investigation_id,
                    {"decision_agent": agent_doc_update, "status": "DECISION_COMPLETED"},
                )
            except Exception:
                logger.exception(f"[{self.scan_id}] Could not persist Decision Agent assessment.")

        return DecisionAgentResult(
            classification=classification,
            final_decision=classification,
            confidence=fusion.confidence,
            risk_score=risk_score,
            evidence_agreement=fusion.evidence_agreement,
            reasoning=reasoning,
            reasoning_summary=reasoning,
            investigation_status=fusion.investigation_status,
            iterations_count=1,
            bounded_guard_reached=False,
            routing_path=routing_path,
            evidence_used=evidence_used,
            ml_assessment=ml_assessment,
            sandbox_assessment=sandbox_assessment,
            risk_channels=fusion.channels,
            threat_factors=fusion.threat_factors,
            evidence_fusion=fusion.model_dump(),
            next_action=next_action,
            agent_status="INSUFFICIENT_EVIDENCE" if classification == "INSUFFICIENT_EVIDENCE" else "SUCCESS",
            trace=self.trace,
        )
