from typing import Any, Dict, List, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field

ThreatClassification = Literal["BENIGN", "SUSPICIOUS", "MALICIOUS", "INSUFFICIENT_EVIDENCE", "UNKNOWN"]
InvestigationStatus = Literal["QUEUED", "PROCESSING", "STATIC_ANALYSIS", "DYNAMIC_ANALYSIS", "DECISION_AGENT", "XAI_ANALYSIS", "COMPLETED", "INSUFFICIENT_EVIDENCE", "FAILED"]

class ScanRequest(BaseModel):
    url: str = Field(..., description="Target URL to inspect")
    force_sandbox: bool = Field(False, description="Maintained for parameter compatibility; dynamic sandbox executes unconditionally")
    bypass_cache: bool = Field(False, description="When True, bypasses the URL reputation cache and forces a fresh sandbox analysis")

class URLPreprocessingResult(BaseModel):
    scan_id: str
    original_url: str
    normalized_url: str
    scheme: str
    hostname: str
    domain: str
    port: Optional[int] = None
    path: str
    query: str
    fragment: str
    subdomain_count: int
    url_length: int
    domain_age_days: Optional[int] = None
    domain_age_text: Optional[str] = "UNKNOWN"
    domain_age_reason: Optional[str] = "Domain registration data unavailable"

class StaticAnalysisResult(BaseModel):
    prediction: str
    benign_probability: Optional[float] = None
    phishing_probability: Optional[float] = None
    initial_risk_score: Optional[float] = None
    features: Dict[str, Any]
    model_available: bool = True
    model_error: Optional[str] = None
    feature_count: int = 0

class RiskGateResult(BaseModel):
    """[LEGACY / DEPRECATED] Kept for backward compatibility with offline test fixtures."""
    risk_level: str = "HIGH"
    initial_risk_score: Optional[float] = None
    requires_dynamic_analysis: bool = True
    reason: str = "Dynamic sandbox runs unconditionally in modern SentinelNet architecture"
    low_threshold: float = 0.35
    high_threshold: float = 0.70

class SandboxResult(BaseModel):
    executed: bool = False
    status: Literal["SUCCESS", "PARTIAL", "FAILED", "UNAVAILABLE"] = "UNAVAILABLE"
    failure_reason: Optional[Literal["BLOCKED", "NAVIGATION_TIMEOUT", "DNS_FAILURE", "TLS_ERROR", "BROWSER_CRASH", "INFRASTRUCTURE", "UNKNOWN"]] = None
    browser_started: bool = False
    page_content_captured: bool = False
    network_capture_available: bool = False
    execution_engine: str = "none"  # "docker_sandbox", "none"
    duration_seconds: float = 0.0
    final_url: str = ""
    page_title: str = ""
    http_status: Optional[int] = None
    page_text: str = ""
    page_metadata: Dict[str, Any] = Field(default_factory=dict)
    links: List[Dict[str, Any]] = Field(default_factory=list)
    scripts_detail: List[Dict[str, Any]] = Field(default_factory=list)
    scripts_with_suspicious_patterns: List[Dict[str, Any]] = Field(default_factory=list)
    images_detail: List[Dict[str, Any]] = Field(default_factory=list)
    iframes_detail: List[Dict[str, Any]] = Field(default_factory=list)
    storage_keys: Dict[str, List[str]] = Field(default_factory=dict)
    cookies_detail: List[Dict[str, Any]] = Field(default_factory=list)
    capture_warnings: List[str] = Field(default_factory=list)
    network_requests_truncated: bool = False
    redirect_count: int = 0
    redirect_chain: List[str] = []
    network_request_count: int = 0
    external_network_requests: int = 0
    successful_network_requests: int = 0
    failed_network_requests: int = 0
    forms_detected: int = 0
    external_forms: int = 0
    password_fields: int = 0
    payment_fields: int = 0
    scripts_detected: int = 0
    external_domains: List[str] = []
    screenshot_file: Optional[str] = None
    html_file: Optional[str] = None
    cookies_count: int = 0
    security_headers: Dict[str, str] = {}
    behavioral_actions: List[str] = []
    network_requests: List[Dict[str, Any]] = []
    forms_detail: List[Dict[str, Any]] = []
    error: Optional[str] = None

class DecisionAgentTraceStep(BaseModel):
    step_number: int
    stage: str  # OBSERVE, ANALYZE_REASON, ACTION_TOOL_CALL, UPDATE_STATE, EVALUATE
    action: str
    thought: str
    findings: Dict[str, Any] = {}
    timestamp: str

class DecisionAgentResult(BaseModel):
    classification: ThreatClassification = "BENIGN"
    final_decision: Optional[ThreatClassification] = "BENIGN"
    confidence: float = 0.0
    risk_score: Optional[float] = None
    evidence_agreement: Literal["AGREE", "CONFLICT", "PARTIAL", "INSUFFICIENT"] = "AGREE"
    reasoning: str = ""
    reasoning_summary: Optional[str] = ""
    investigation_status: Literal["COMPLETED", "INSUFFICIENT_EVIDENCE", "FAILED"] = "COMPLETED"
    iterations_count: int = 1
    bounded_guard_reached: bool = False
    routing_path: Literal["BENIGN_FAST_PATH", "EVIDENCE_AGENT_ESCALATED", "SUSPICIOUS_REVIEW", "INSUFFICIENT_EVIDENCE_REVIEW"] = "BENIGN_FAST_PATH"
    evidence_used: List[str] = []
    ml_assessment: Dict[str, Any] = {}
    sandbox_assessment: Dict[str, Any] = {}
    risk_channels: Dict[str, Any] = Field(default_factory=dict)
    threat_factors: List[Dict[str, Any]] = Field(default_factory=list)
    evidence_fusion: Dict[str, Any] = Field(default_factory=dict)
    next_action: Literal["STOP", "PROCEED_TO_EVIDENCE_AGENT"] = "STOP"
    agent_status: Literal["SUCCESS", "INSUFFICIENT_EVIDENCE", "ERROR"] = "SUCCESS"
    trace: List[DecisionAgentTraceStep] = []

class XaiFeature(BaseModel):
    feature: str
    value: Any
    shap_value: float
    direction: str  # towards_phishing, towards_benign

class DynamicXaiFactor(BaseModel):
    behavior: str
    observed_value: Any
    weight: float
    impact: str  # increases_risk, reduces_risk, neutral
    detail: str

class XaiCrossCheck(BaseModel):
    status: str  # AGREEMENT, DIVERGENCE_EXPLAINED, CONFLICT
    supports_ml: bool
    static_finding: str
    behavioral_finding: str
    synthesis_rationale: str

class XaiResult(BaseModel):
    important_features: List[XaiFeature] = []
    dynamic_factors: List[DynamicXaiFactor] = []
    cross_check: Optional[XaiCrossCheck] = None
    base_value: Optional[float] = None
    explanation_summary: str = ""

class ForensicEvent(BaseModel):
    timestamp: str
    event_type: str
    description: str
    severity: str = "info"  # info, warning, high, critical
    evidence_reference: str = ""

class IocItem(BaseModel):
    type: str  # URL, DOMAIN, IP, REDIRECT, DOWNLOAD, HASH, FORM_TARGET
    value: str
    evidence_reference: str = ""

class EvidenceManifestItem(BaseModel):
    artifact: str
    relative_path: str
    sha256: str
    size_bytes: int
    created_at: str

class EvidenceResult(BaseModel):
    scan_id: str
    evidence_directory: str
    artifacts: List[EvidenceManifestItem] = []

class EvidenceAgentResult(BaseModel):
    executed: bool = False
    status: Literal["COMPLETED", "SKIPPED", "FAILED"] = "SKIPPED"
    reason: Optional[str] = None
    raw_evidence_retained: bool = True
    timeline: List[ForensicEvent] = []
    iocs: List[IocItem] = []
    correlations: List[str] = []
    supporting_evidence: List[str] = []
    evidence_references: List[str] = []
    integrity: List[EvidenceManifestItem] = []

class ForensicResult(BaseModel):
    timeline: List[ForensicEvent] = []
    iocs: List[IocItem] = []
    attack_objectives: List[str] = []
    impact_assessment: str = ""
    evidence_agent_executed: bool = True

class EvidenceFusionResult(BaseModel):
    static_contribution: Dict[str, Any] = {}
    dynamic_contribution: Dict[str, Any] = {}
    forensic_contribution: Dict[str, Any] = {}
    evidence_agreement: Literal["AGREE", "CONFLICT", "PARTIAL", "INSUFFICIENT"] = "AGREE"
    conflicting_evidence: List[str] = []
    fused_risk_score: Optional[float] = None
    confidence: float = 0.0
    channels: Dict[str, Any] = Field(default_factory=dict)
    confidence_components: Dict[str, Any] = Field(default_factory=dict)
    threat_factors: List[Dict[str, Any]] = Field(default_factory=list)
    final_classification: ThreatClassification = "BENIGN"
    investigation_status: Literal["COMPLETED", "INSUFFICIENT_EVIDENCE", "FAILED"] = "COMPLETED"
    major_reasons: List[str] = []
    supporting_evidence: List[str] = []

class FinalAssessment(BaseModel):
    classification: ThreatClassification = "BENIGN"
    risk_score: Optional[float] = None
    confidence: float = 0.0
    static_contribution: float = 0.0
    dynamic_contribution: float = 0.0
    forensic_contribution: float = 0.0
    risk_channels: Dict[str, Any] = Field(default_factory=dict)
    threat_factors: List[Dict[str, Any]] = Field(default_factory=list)
    evidence_agreement: Optional[Literal["AGREE", "CONFLICT", "PARTIAL", "INSUFFICIENT"]] = "AGREE"
    major_reasons: List[str] = []
    supporting_evidence: List[str] = []

class ReportResult(BaseModel):
    status: str = "COMPLETED"
    mode: str = "deterministic_template"
    report_type: str = "concise_clearance_summary"  # concise_clearance_summary, full_forensic_report, inconclusive_investigation_report
    routing_path: str = "BENIGN_FAST_PATH"
    sections: Dict[str, str] = {}
    markdown_content: str = ""

class EvidenceAgentInput(BaseModel):
    investigation_id: str
    url: str
    decision: ThreatClassification = "MALICIOUS"
    confidence: float = 0.0
    risk_score: float = 0.0
    sandbox_evidence: Dict[str, Any] = {}
    integrity_hashes: Dict[str, str] = {}
    required_tasks: List[str] = [
        "forensic analysis",
        "timeline reconstruction",
        "evidence correlation"
    ]

class ScanRecord(BaseModel):
    scan_id: str
    url: str
    normalized_url: Optional[str] = None
    url_hash: Optional[str] = None
    investigation_id: Optional[str] = None
    evidence_source_scan_id: Optional[str] = None
    status: str = "QUEUED"  # QUEUED, PROCESSING, COMPLETED, INSUFFICIENT_EVIDENCE, FAILED
    classification: Optional[ThreatClassification] = None
    risk_score: Optional[float] = None
    confidence: Optional[float] = None
    error_message: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
    duration_seconds: float = 0.0

    # Cache Metadata
    cached: bool = False
    cache_hit: bool = False
    cached_at: Optional[str] = None
    expires_at: Optional[str] = None

    preprocessing: Optional[URLPreprocessingResult] = None
    static_analysis: Optional[StaticAnalysisResult] = None
    sandbox: Optional[SandboxResult] = None
    hybrid_analysis: Optional[Dict[str, Any]] = None
    decision_agent: Optional[DecisionAgentResult] = None
    routing_path: Optional[Literal["BENIGN_FAST_PATH", "EVIDENCE_AGENT_ESCALATED", "SUSPICIOUS_REVIEW", "INSUFFICIENT_EVIDENCE_REVIEW"]] = None
    evidence_agent: Optional[EvidenceAgentResult] = None
    forensics: Optional[ForensicResult] = None
    evidence_fusion: Optional[EvidenceFusionResult] = None
    final_assessment: Optional[FinalAssessment] = None
    xai: Optional[XaiResult] = None
    evidence: Optional[EvidenceResult] = None
    report: Optional[ReportResult] = None
    evidence_agent_input: Optional[EvidenceAgentInput] = None
    risk_gate: Optional[RiskGateResult] = None

class URLScanCacheEntry(BaseModel):
    normalized_url: str
    url_hash: str
    original_url: str
    final_url: str
    classification: ThreatClassification
    risk_score: float
    confidence_score: float
    static_features: Dict[str, Any] = {}
    dynamic_features: Dict[str, Any] = {}
    decision_reasons: List[str] = []
    evidence_references: Dict[str, Any] = {}
    scanned_at: str
    expires_at: str
    model_version: str
    feature_schema_version: str
    scan_status: str = "COMPLETED"
    scan_id: Optional[str] = None
    investigation_id: Optional[str] = None
    ttl_seconds: Optional[int] = None

class DashboardStats(BaseModel):
    total_scans: int = 0
    benign_count: int = 0
    suspicious_count: int = 0
    malicious_count: int = 0
    insufficient_evidence_count: int = 0
    sandbox_executions: int = 0
    zero_day_catches: int = 0
    avg_investigation_time_seconds: Optional[float] = None
