import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Shield,
  Activity,
  Cpu,
  History,
  FileCheck2,
  FileText,
  Copy,
  Check,
  ExternalLink,
  Download,
  AlertTriangle,
  Layers,
  ArrowLeft,
  Camera,
  Play,
  FlaskConical,
  RefreshCw,
  Search,
  Globe,
  Cookie,
  Lock,
  Radio,
  Eye
} from 'lucide-react';
import { getScan, getEvidenceUrl, createScan } from '../api/client';
import VerdictBadge from '../components/VerdictBadge';
import RiskGauge from '../components/RiskGauge';
import XaiChart from '../components/XaiChart';
import ForensicTimeline from '../components/ForensicTimeline';
import IocTable from '../components/IocTable';
import EvidenceList from '../components/EvidenceList';
import ExecutiveThreatReport from '../components/ExecutiveThreatReport';

export default function InvestigationView() {
  const { id } = useParams();
  const [scan, setScan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reAnalyzing, setReAnalyzing] = useState(false);
  const [actionError, setActionError] = useState('');
  const [screenshotFailed, setScreenshotFailed] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');
  const [copied, setCopied] = useState(false);
  const [imgTimestamp, setImgTimestamp] = useState(Date.now());
  const [networkSearch, setNetworkSearch] = useState('');
  const [filterExtOnly, setFilterExtOnly] = useState(false);

  useEffect(() => {
    let timer = null;
    const fetchScanData = async (isInitial = false) => {
      if (isInitial) setLoading(true);
      try {
        const data = await getScan(id);
        setScan(data);
        setImgTimestamp(Date.now());
        if (data.status && data.status !== 'COMPLETED' && data.status !== 'FAILED') {
          timer = setTimeout(() => fetchScanData(false), 1500);
        }
      } catch (err) {
        if (isInitial) setError(err.message || 'Failed to load investigation record.');
      } finally {
        if (isInitial) setLoading(false);
      }
    };
    fetchScanData(true);
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [id]);

  const handleForceDynamicSandbox = async () => {
    if (!scan || !scan.url) return;
    const previousScan = scan;
    setReAnalyzing(true);
    setActionError('');
    setScreenshotFailed(false);
    setScan({
      ...scan,
      status: 'PROCESSING',
      static_analysis: null,
      sandbox: null,
      decision_agent: null,
      evidence_fusion: null,
      final_assessment: null,
      xai: null,
      forensics: null,
      report: null,
    });
    try {
      const updated = await createScan(scan.url, true, true);
      setScan(updated);
      setImgTimestamp(Date.now());
      setActiveTab('sandbox');
    } catch (err) {
      setScan(previousScan);
      setActionError(`Re-analysis failed: ${err.message || err}`);
    } finally {
      setReAnalyzing(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto py-24 text-center space-y-4 font-mono">
        <div className="w-10 h-10 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-slate-400 text-sm">RETRIEVING FORENSIC DOSSIER {id}...</p>
      </div>
    );
  }

  if (error || !scan) {
    return (
      <div className="max-w-xl mx-auto py-16 text-center space-y-4">
        <div className="p-4 rounded-xl border border-red-500/40 bg-red-950/20 text-red-400 text-xs font-mono">
          {error || 'Investigation record not found.'}
        </div>
        <Link to="/dashboard" className="inline-flex items-center gap-2 text-xs font-mono text-indigo-400 hover:underline">
          <ArrowLeft className="w-3.5 h-3.5" /> Return to Dashboard
        </Link>
      </div>
    );
  }

  const final = scan.final_assessment || {};
  const staticRes = scan.static_analysis || {};
  const gate = scan.risk_gate || {};
  const sandbox = scan.sandbox || {};
  const xai = scan.xai || {};
  const forensics = scan.forensics || {};
  const evidence = scan.evidence || {};
  const report = scan.report || {};
  const evidenceScanId = scan.evidence_source_scan_id || scan.scan_id;
  const riskChannels = final.risk_channels || scan.evidence_fusion?.channels || {};
  const threatFactors = final.threat_factors || scan.evidence_fusion?.threat_factors || [];
  const riskValue = final.risk_score ?? scan.decision_agent?.risk_score ?? scan.risk_score;
  const confidenceValue = final.confidence ?? scan.decision_agent?.confidence ?? scan.confidence;
  const riskPercent = Number.isFinite(riskValue) ? Math.round(riskValue * 100) : null;
  const confidencePercent = Number.isFinite(confidenceValue) ? Math.round(confidenceValue * 100) : null;

  const handleCopyReport = () => {
    if (report.markdown_content) {
      navigator.clipboard.writeText(report.markdown_content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    }
  };

  const handleDownloadReport = () => {
    if (report.markdown_content) {
      const blob = new Blob([report.markdown_content], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `SentinelNet_Report_${scan.scan_id}.md`;
      a.click();
      URL.revokeObjectURL(url);
    }
  };

  const filteredRequests = (sandbox.network_requests || []).filter((req) => {
    const matchText = (req.url || '').toLowerCase().includes(networkSearch.toLowerCase()) ||
                      (req.domain || '').toLowerCase().includes(networkSearch.toLowerCase());
    const matchExt = !filterExtOnly || req.is_external;
    return matchText && matchExt;
  });

  const tabs = [
    { id: 'overview', label: 'EXECUTIVE OVERVIEW', icon: Shield },
    { id: 'intel_report', label: 'THREAT INTEL BRIEF', icon: FileText },
    { id: 'static', label: 'STATIC ML & XAI', icon: Cpu },
    { id: 'sandbox', label: 'DYNAMIC SANDBOX', icon: Activity },
    { id: 'forensics', label: 'FORENSICS & IOCS', icon: History },
    { id: 'evidence', label: 'EVIDENCE VAULT', icon: FileCheck2 },
    { id: 'report', label: 'SECURITY REPORT', icon: FileText }
  ];

  return (
    <div className="max-w-6xl mx-auto space-y-6 py-2">
      {/* Dossier Header */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-5 shadow-2xl backdrop-blur relative overflow-hidden">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-5">
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
              <Link to="/dashboard" className="text-slate-400 hover:text-indigo-400 inline-flex items-center gap-1 font-medium transition-colors">
                <ArrowLeft className="w-3.5 h-3.5" /> Investigations
              </Link>
              <span className="text-slate-600">·</span>
              <span className="text-indigo-400 font-bold">{scan.scan_id}</span>
              <span className="text-slate-600">·</span>
              <span className="text-slate-400">
                Engine: <strong className="text-slate-200 font-bold uppercase">{sandbox.execution_engine ? sandbox.execution_engine.replace(/_/g, ' ') : 'UNAVAILABLE'}</strong>
              </span>
              <span className="text-slate-600">·</span>
              <span className="text-slate-400">Duration: <strong className="text-slate-200 font-bold">{scan.duration_seconds ?? '—'}{scan.duration_seconds != null ? 's' : ''}</strong></span>
            </div>
            <h1 className="text-xl sm:text-2xl font-black text-slate-100 break-all font-mono">
              {scan.url}
            </h1>
          </div>
          <div className="flex items-center gap-3 shrink-0">
            <VerdictBadge
              verdict={final.classification || scan.decision_agent?.final_decision || 'PENDING'}
              score={final.risk_score ?? scan.decision_agent?.risk_score}
              size="lg"
            />
            <button
              onClick={handleForceDynamicSandbox}
              disabled={reAnalyzing}
              title="Re-run dynamic Docker/Playwright sandbox and refresh screenshots"
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-mono text-xs font-bold rounded-xl flex items-center gap-2 transition-all shadow-lg shadow-indigo-600/20 cursor-pointer disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${reAnalyzing ? 'animate-spin text-white' : ''}`} />
              <span>{reAnalyzing ? 'ANALYZING...' : 'RE-RUN SANDBOX'}</span>
            </button>
          </div>
        </div>

        {/* 4 High-level metrics strip */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 font-mono">
          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-bold uppercase">FINAL RISK SCORE</span>
            <span className="text-2xl font-black text-slate-100 mt-1 block">
              {riskPercent == null ? 'Unavailable' : `${riskPercent}%`}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className={`h-full rounded-full ${
                  (riskValue ?? 0) >= 0.7 ? 'bg-red-500' : (riskValue ?? 0) >= 0.3 ? 'bg-amber-500' : 'bg-emerald-500'
                }`}
                style={{ width: `${riskPercent ?? 0}%` }}
              />
            </div>
            <span className="text-[10px] text-slate-500 mt-1.5 block">{riskPercent == null ? 'No usable evidence channels' : 'Fused available evidence channels'}</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-bold uppercase">EVIDENCE CONFIDENCE</span>
            <span className="text-2xl font-black text-slate-100 mt-1 block">
              {confidencePercent == null ? 'Unavailable' : `${confidencePercent}%`}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="h-full bg-indigo-500 rounded-full"
                style={{ width: `${confidencePercent ?? 0}%` }}
              />
            </div>
            <span className="text-[10px] text-slate-500 mt-1.5 block">Coverage and channel agreement</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-bold uppercase">STATIC ML RISK</span>
            <span className="text-2xl font-black text-slate-100 mt-1 block">
              {staticRes.phishing_probability == null ? 'UNAVAILABLE' : `${Math.round(staticRes.phishing_probability * 100)}%`}
            </span>
            <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
              <div
                className="h-full bg-sky-500 rounded-full"
                style={{ width: `${staticRes.phishing_probability == null ? 0 : Math.round(staticRes.phishing_probability * 100)}%` }}
              />
            </div>
            <span className="text-[10px] text-slate-500 mt-1.5 block">Model: {staticRes.prediction || 'Unavailable'}</span>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
            <span className="text-[11px] text-slate-400 block font-bold uppercase">DYNAMIC SANDBOX</span>
            <span className={`text-sm font-bold mt-1 block uppercase ${
              sandbox.status === 'SUCCESS' ? 'text-emerald-400' : (sandbox.status === 'PARTIAL' ? 'text-amber-400' : 'text-red-400')
            }`}>
              {sandbox.status || 'UNAVAILABLE'}
            </span>
            <span className="text-[11px] text-slate-400 block mt-1">
              Forms: <strong className="text-slate-200">{sandbox.page_content_captured ? sandbox.forms_detected : '—'}</strong> (Password: <strong className="text-slate-200">{sandbox.page_content_captured ? sandbox.password_fields : '—'}</strong>)
            </span>
            <span className="text-[10px] text-slate-500 block mt-0.5 truncate" title={sandbox.execution_engine}>
              Hops: {sandbox.page_content_captured ? sandbox.redirect_count : '—'} · Requests: {sandbox.network_capture_available ? sandbox.network_request_count : '—'}
            </span>
          </div>
        </div>

        {actionError && (
          <div role="alert" className="p-3 rounded-xl border border-red-500/40 bg-red-950/20 text-red-300 text-xs font-mono">
            {actionError}
          </div>
        )}
      </div>

      {/* 7 Clean Cyber Tabs Navigation with no-scrollbar */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-2 text-xs font-mono no-scrollbar overflow-x-auto">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 px-3.5 py-2.5 rounded-xl transition-all cursor-pointer whitespace-nowrap text-xs font-bold ${
                isActive
                  ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/20'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? 'text-white' : 'text-slate-400'}`} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab 1: Executive Overview */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Determining Threat Factors */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h3 className="font-mono font-bold text-xs uppercase tracking-wider text-slate-300 flex items-center gap-2">
                <Shield className="w-4 h-4 text-indigo-400" />
                <span>Observed Threat Factors</span>
              </h3>
              <div className="space-y-3 font-mono text-xs">
                {threatFactors.length > 0 ? (
                  <ul className="space-y-2.5">
                    {threatFactors.map((factor, idx) => (
                      <li key={idx} className="flex items-start gap-2.5 text-slate-300 bg-slate-950/60 p-3 rounded-xl border border-slate-800/80">
                        <span className="text-indigo-400 font-bold shrink-0">•</span>
                        <span className="leading-relaxed">
                          <strong className="text-slate-100">{factor.name}</strong>
                          {' — '}{factor.explanation}
                          {' Observed: '}{typeof factor.observed_value === 'object' ? JSON.stringify(factor.observed_value) : String(factor.observed_value)}
                          {' · Risk contribution: '}{factor.risk_contribution >= 0 ? '+' : ''}{Number(factor.risk_contribution || 0).toFixed(2)}
                          {' · Source: '}{factor.source}
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-slate-400 bg-slate-950/60 p-3 rounded-xl border border-slate-800/80">
                    No threat factors were extracted from the available evidence.
                  </p>
                )}
              </div>

              {/* Mathematical Evidence Weights Breakdown */}
              <div className="pt-3 border-t border-slate-800 space-y-2">
                <span className="text-[11px] font-mono font-bold text-slate-400 uppercase tracking-wider block">
                  Evidence Channel Status
                </span>
                <div className="space-y-2 text-xs font-mono">
                  {Object.entries(riskChannels).map(([name, channel]) => (
                    <div key={name} className="flex items-center justify-between gap-3 p-2.5 rounded-lg bg-slate-950/40 border border-slate-800/60">
                      <span className="text-slate-400">{name.replace(/_/g, ' ')}:</span>
                      <span className="font-bold text-indigo-300 text-right">
                        {channel.status || 'UNKNOWN'}
                        {channel.normalized_weight > 0 ? ` · ${Math.round(channel.normalized_weight * 100)}% weight` : ''}
                        {channel.score != null ? ` · ${Math.round(channel.score * 100)}% risk` : ''}
                      </span>
                    </div>
                  ))}
                  {Object.keys(riskChannels).length === 0 && (
                    <p className="text-slate-500">Channel-level fusion data is unavailable.</p>
                  )}
                </div>
              </div>
            </div>

            {/* Autonomous Decision Agent Evaluation */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-mono font-bold text-xs uppercase tracking-wider text-slate-300 flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-indigo-400" />
                  <span>Decision Agent Evaluation</span>
                </h3>
                <span className="text-[11px] font-mono px-2.5 py-0.5 rounded-full bg-indigo-950/60 text-indigo-300 border border-indigo-800/60 font-bold">
                  {scan.decision_agent?.iterations_count != null ? `${scan.decision_agent.iterations_count} recorded pass(es)` : 'Trace unavailable'}
                </span>
              </div>
              <div className="space-y-3 font-mono text-xs">
                <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <span className="text-slate-400">Final Decision:</span>
                  <span className="font-bold text-slate-100">{scan.decision_agent?.final_decision || final.classification || 'Unavailable'}</span>
                </div>
                <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <span className="text-slate-400">Evidence Agreement:</span>
                  <span className="font-bold text-slate-200">{scan.decision_agent?.evidence_agreement || 'Unavailable'}</span>
                </div>
                <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <span className="text-slate-400">Confidence Score:</span>
                  <span className="font-bold text-slate-100">{confidencePercent == null ? 'Unavailable' : `${confidencePercent}%`}</span>
                </div>

                <div className="pt-2 border-t border-slate-800 space-y-1.5">
                  <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                    Reasoning Synthesis
                  </span>
                  <p className="text-slate-300 leading-relaxed text-xs bg-slate-950/80 p-4 rounded-xl border border-slate-800/80">
                    {scan.decision_agent?.reasoning_summary || scan.decision_agent?.reasoning || 'No decision reasoning was recorded.'}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Decision Agent Bounded Iteration Trace */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4 font-mono">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-xs uppercase tracking-wider text-slate-300 flex items-center gap-2">
                <Activity className="w-4 h-4 text-indigo-400" />
                <span>Decision Agent Finite-State Trace (Bounded Observe-Reason-Evaluate Loop)</span>
              </h3>
              <span className="text-[10px] text-slate-400">{scan.decision_agent?.bounded_guard_reached ? 'Iteration guard reached' : ''}</span>
            </div>
            <div className="space-y-3 text-xs">
              {(scan.decision_agent?.trace && scan.decision_agent.trace.length > 0) ? (
                scan.decision_agent.trace.map((step, idx) => {
                  const stageStyles = {
                    OBSERVE: 'bg-sky-950/50 text-sky-400 border-sky-800/60',
                    ANALYZE_REASON: 'bg-indigo-950/50 text-indigo-300 border-indigo-800/60',
                    ACTION_TOOL_CALL: 'bg-amber-950/50 text-amber-300 border-amber-800/60',
                    UPDATE_STATE: 'bg-purple-950/50 text-purple-300 border-purple-800/60',
                    EVALUATE: 'bg-emerald-950/50 text-emerald-300 border-emerald-800/60'
                  };
                  return (
                    <div key={idx} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <span className="w-5 h-5 rounded-full bg-slate-800 text-slate-200 flex items-center justify-center text-[10px] font-bold">
                            {step.step_number || idx + 1}
                          </span>
                          <span className={`px-2 py-0.5 rounded text-[10px] font-bold border uppercase ${stageStyles[step.stage] || 'bg-slate-800 text-slate-300 border-slate-700'}`}>
                            {step.stage}
                          </span>
                          <span className="text-slate-200 font-bold">{step.action}</span>
                        </div>
                        <span className="text-[10px] text-slate-500">{step.timestamp ? step.timestamp.split('T').pop().replace('Z', '') : ''}</span>
                      </div>
                      {step.thought && (
                        <p className="text-slate-400 text-[11px] leading-relaxed pl-7">
                          {step.thought}
                        </p>
                      )}
                      {step.findings && Object.keys(step.findings).length > 0 && (
                        <div className="pl-7 flex flex-wrap gap-2 pt-1">
                          {Object.entries(step.findings).map(([fk, fv]) => (
                            <span key={fk} className="text-[10px] px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                              <strong className="text-slate-400">{fk}:</strong> {typeof fv === 'object' ? JSON.stringify(fv) : String(fv)}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })
              ) : (
                <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1.5">
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-950/50 text-emerald-300 border border-emerald-800/60 uppercase">
                      UNAVAILABLE
                    </span>
                    <span className="text-slate-200 font-bold">No decision trace recorded</span>
                  </div>
                  <p className="text-slate-400 text-[11px]">
                    No reasoning trace was returned for this investigation.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Target Domain Infrastructure Card */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <h3 className="font-mono font-bold text-xs uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Globe className="w-4 h-4 text-indigo-400" />
              <span>Target Domain Infrastructure Specs</span>
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80">
                <span className="text-slate-500 text-[11px] block">Registrable Domain</span>
                <span className="text-slate-100 font-bold block mt-1 truncate">{scan.preprocessing?.domain || 'Unavailable'}</span>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80">
                <span className="text-slate-500 text-[11px] block">Protocol Scheme</span>
                <span className="text-slate-100 font-bold uppercase block mt-1">{scan.preprocessing?.scheme || 'Unavailable'}</span>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80">
                <span className="text-slate-500 text-[11px] block">Destination Port</span>
                <span className="text-slate-100 font-bold block mt-1">{scan.preprocessing ? (scan.preprocessing.port || 'Default for scheme') : 'Unavailable'}</span>
              </div>
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80">
                <span className="text-slate-500 text-[11px] block">Subdomain Count</span>
                <span className="text-slate-100 font-bold block mt-1">{scan.preprocessing?.subdomain_count ?? 'Unavailable'}</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Executive Threat Intel Brief */}
      {activeTab === 'intel_report' && (
        <div className="space-y-6">
          <ExecutiveThreatReport scan={scan} />
        </div>
      )}

      {/* Tab 3: Static ML & XAI (Tripartite Explainability) */}
      {activeTab === 'static' && (
        <div className="space-y-6 font-mono">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
                <span>Phase 1: Static Feature Attribution (Tree-SHAP)</span>
                <span className="text-[10px] text-indigo-400 font-bold">TREE EXPLAINER</span>
              </h2>
              <p className="text-xs text-slate-400 leading-relaxed font-sans">
                {xai.explanation_summary || 'No SHAP explanation was returned for this investigation.'}
              </p>
              <XaiChart features={xai.important_features} />
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
                <span>Extracted Static Features ({Object.keys(staticRes.features || {}).length} signals)</span>
                <span className="text-[10px] text-slate-400 font-mono">RANDOM FOREST INPUT</span>
              </h2>
              <div className="max-h-[440px] overflow-y-auto space-y-1.5 pr-1 text-xs">
                {staticRes.features ? (
                  Object.entries(staticRes.features).map(([k, v]) => (
                    <div key={k} className="flex items-center justify-between py-2 px-3 rounded-lg bg-slate-950/60 border border-slate-800/60 hover:bg-slate-800/40 text-[11px]">
                      <span className="text-slate-400">{k}</span>
                      <span className="text-slate-100 font-bold">{String(v)}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-slate-400 text-xs">No feature data available.</p>
                )}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Phase 2: Dynamic Behavioral Impact Factors */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
                <span>Phase 2: Dynamic Behavioral Impact Weights</span>
                <span className="text-[10px] text-emerald-400 font-bold">SANDBOX TELEMETRY</span>
              </h2>
              <div className="space-y-2.5 max-h-[420px] overflow-y-auto pr-1">
                {threatFactors.length > 0 ? (
                  threatFactors.map((factor, idx) => {
                    const contribution = Number(factor.risk_contribution || 0);
                    const isRisk = contribution > 0;
                    const isBenign = contribution < 0;
                    return (
                      <div key={idx} className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1.5 text-xs">
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-bold text-slate-200">{factor.name}</span>
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded border ${
                            isRisk ? 'bg-red-950/50 text-red-400 border-red-800/60' :
                            isBenign ? 'bg-emerald-950/50 text-emerald-400 border-emerald-800/60' :
                            'bg-slate-800 text-slate-400 border-slate-700'
                          }`}>
                            {contribution > 0 ? `+${contribution.toFixed(2)}` : contribution.toFixed(2)}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-400 leading-relaxed">{factor.explanation}</p>
                        <div className="flex items-center gap-2 pt-0.5 text-[10px] text-slate-500">
                          <span>Observed Value: <strong className="text-slate-300">{String(factor.observed_value)}</strong></span>
                          <span>·</span>
                          <span className="text-slate-400">{factor.source}</span>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-slate-400 text-xs">
                    No risk factors were extracted from captured evidence.
                  </div>
                )}
              </div>
            </div>

            {/* Phase 3: Bidirectional Static-Dynamic Cross-Check Matrix */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
                <span>Phase 3: Static-Dynamic Cross-Check Matrix</span>
                <span className={`text-[10px] font-bold px-2.5 py-0.5 rounded border uppercase ${
                  xai.cross_check?.status === 'AGREEMENT' ? 'bg-emerald-950/50 text-emerald-300 border-emerald-800/60' :
                  xai.cross_check?.status === 'CONFLICT' ? 'bg-red-950/50 text-red-300 border-red-800/60' :
                  'bg-amber-950/50 text-amber-300 border-amber-800/60'
                }`}>
                  {xai.cross_check?.status || 'UNAVAILABLE'}
                </span>
              </h2>
              <div className="space-y-3 text-xs">
                <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">Static ML Perspective:</span>
                  <p className="text-slate-300 text-[11px] leading-relaxed">
                    {xai.cross_check?.static_finding || 'No static-model finding was recorded.'}
                  </p>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">Sandbox Behavioral Perspective:</span>
                  <p className="text-slate-300 text-[11px] leading-relaxed">
                    {xai.cross_check?.behavioral_finding || 'No sandbox behavioral finding was recorded.'}
                  </p>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase font-bold">Synthesis & Verification Rationale:</span>
                  <p className="text-slate-300 text-[11px] leading-relaxed">
                    {xai.cross_check?.synthesis_rationale || 'No cross-check rationale was recorded.'}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 4: Dynamic Sandbox with Screenshot & Live Telemetry */}
      {activeTab === 'sandbox' && (
        <div className="space-y-6">
          {/* Sub-metrics strip */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
              <span className="text-slate-400 block text-[11px] font-bold uppercase">Execution Engine</span>
              <span className="text-slate-100 font-bold text-sm uppercase mt-1 block truncate">
                {sandbox.execution_engine ? sandbox.execution_engine.replace(/_/g, ' ') : 'UNAVAILABLE'}
              </span>
            </div>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
              <span className="text-slate-400 block text-[11px] font-bold uppercase">Redirect Hops</span>
              <span className="text-slate-100 font-bold text-sm mt-1 block">{sandbox.page_content_captured ? sandbox.redirect_count : 'Unavailable'}</span>
            </div>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
              <span className="text-slate-400 block text-[11px] font-bold uppercase">Network Requests</span>
              <span className="text-slate-100 font-bold text-sm mt-1 block">
                {sandbox.network_capture_available ? sandbox.network_request_count : 'Unavailable'}{' '}
                {sandbox.network_capture_available && <span className="text-[11px] text-slate-500 font-normal">({sandbox.external_network_requests} ext)</span>}
              </span>
            </div>
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
              <span className="text-slate-400 block text-[11px] font-bold uppercase">Cookies / Storage</span>
              <span className="text-slate-100 font-bold text-sm mt-1 block">
                {sandbox.page_content_captured ? `${sandbox.cookies_count} cookies` : 'Unavailable'}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Screenshot panel */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-mono font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
                  <Camera className="w-4 h-4 text-indigo-400" />
                  <span>Page Screenshot Capture</span>
                </h3>
                {sandbox.screenshot_file && !screenshotFailed && (
                  <button
                    onClick={() => window.open(getEvidenceUrl(evidenceScanId, 'screenshot.png'), '_blank')}
                    className="text-xs font-mono text-indigo-400 hover:text-indigo-300 flex items-center gap-1 cursor-pointer transition-colors"
                  >
                    <span>Full Resolution</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              {sandbox.screenshot_file && !reAnalyzing && !screenshotFailed ? (
                <div className="rounded-xl border border-slate-800 overflow-hidden bg-slate-950 relative group">
                  <img
                    key={imgTimestamp}
                    src={`${getEvidenceUrl(evidenceScanId, 'screenshot.png')}?t=${imgTimestamp}`}
                    alt={`Captured page screenshot for ${sandbox.final_url || scan.url}`}
                    className="w-full max-h-[440px] object-cover object-top hover:opacity-95 transition-opacity cursor-pointer"
                    onLoad={() => setScreenshotFailed(false)}
                    onError={() => setScreenshotFailed(true)}
                    onClick={() => window.open(getEvidenceUrl(evidenceScanId, 'screenshot.png'), '_blank')}
                  />
                  <div className="absolute bottom-2 right-2 bg-black/85 px-3 py-1 rounded-lg text-[10px] font-mono text-slate-300 pointer-events-none border border-slate-800">
                    Click image to inspect full size
                  </div>
                </div>
              ) : reAnalyzing ? (
                <div className="h-64 rounded-xl border border-dashed border-indigo-500/40 bg-indigo-950/10 flex flex-col items-center justify-center p-6 text-center space-y-3 font-mono">
                  <div className="w-8 h-8 border-2 border-indigo-400 border-t-transparent rounded-full animate-spin" />
                  <p className="text-indigo-300 text-xs font-medium">
                    Running the requested sandbox analysis...
                  </p>
                </div>
              ) : (
                <div className="h-64 rounded-xl border border-dashed border-slate-800 bg-slate-950/60 flex flex-col items-center justify-center p-6 text-center space-y-3 font-mono">
                  <Camera className="w-8 h-8 text-slate-600" />
                  <p className="text-slate-400 text-xs font-medium">
                    {screenshotFailed ? 'The screenshot artifact could not be loaded.' : (sandbox.error || 'No screenshot artifact was captured.')}
                  </p>
                  <button
                    onClick={handleForceDynamicSandbox}
                    disabled={reAnalyzing}
                    className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold rounded-xl flex items-center gap-2 transition-all cursor-pointer shadow-lg shadow-indigo-600/20 disabled:opacity-50"
                  >
                    <Play className="w-3.5 h-3.5 fill-current" />
                    <span>{reAnalyzing ? 'ANALYZING TARGET...' : 'RE-RUN DYNAMIC SANDBOX'}</span>
                  </button>
                </div>
              )}
            </div>

            {/* Observed Navigation & Telemetry panel */}
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4 font-mono">
              <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
                Observed Navigation & Telemetry
              </h3>
              <div className="space-y-3 text-xs">
                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800">
                  <span className="text-[10px] text-slate-500 block font-bold uppercase">FINAL LANDING URL:</span>
                  <span className="text-indigo-400 break-all font-bold block mt-1">{sandbox.final_url || (sandbox.page_content_captured ? scan.url : 'Unavailable')}</span>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800">
                  <span className="text-[10px] text-slate-500 block font-bold uppercase">PAGE TITLE:</span>
                  <span className="text-slate-200 font-bold block mt-1">{sandbox.page_content_captured ? (sandbox.page_title || 'No title captured') : 'Unavailable'}</span>
                  <span className="text-[10px] text-slate-500 block mt-1">HTTP status: {sandbox.http_status ?? 'Unavailable'}</span>
                </div>
                {sandbox.redirect_chain && sandbox.redirect_chain.length > 1 && (
                  <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                    <span className="text-[10px] text-slate-500 block font-bold uppercase">REDIRECT CHAIN ({sandbox.redirect_chain.length} hops):</span>
                    {sandbox.redirect_chain.map((hop, i) => (
                      <p key={i} className="text-[11px] text-slate-300 break-all">
                        {i + 1}. {hop}
                      </p>
                    ))}
                  </div>
                )}
                {sandbox.page_content_captured && (
                  <details className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800">
                    <summary className="text-[10px] text-slate-400 font-bold uppercase cursor-pointer">
                      Captured Page Content & Metadata
                    </summary>
                    <div className="mt-3 space-y-2 text-[11px] text-slate-400">
                      <p>
                        Links: {sandbox.links.length} · Scripts: {sandbox.scripts_detected} ·
                        Images: {sandbox.images_detail.length} · Iframes: {sandbox.iframes_detail.length}
                      </p>
                      <pre className="max-h-48 overflow-auto whitespace-pre-wrap break-words text-slate-300">
                        {sandbox.page_text || 'No visible page text was captured.'}
                      </pre>
                      <pre className="max-h-32 overflow-auto whitespace-pre-wrap break-words text-slate-500">
                        {JSON.stringify(sandbox.page_metadata, null, 2)}
                      </pre>
                      <p>
                        Cookie metadata: {sandbox.cookies_detail.map((cookie) =>
                          `${cookie.name} (${cookie.domain}; ${cookie.secure ? 'secure' : 'not secure'}${cookie.http_only ? ', HttpOnly' : ''})`
                        ).join(', ') || 'No cookie metadata captured.'}
                      </p>
                      <p>
                        Storage keys: {JSON.stringify(sandbox.storage_keys)}
                      </p>
                    </div>
                  </details>
                )}
              </div>

              {/* Dynamic Behavioral Actions Log */}
              <div className="space-y-2 pt-2 border-t border-slate-800">
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">
                  Dynamic Behavioral Execution Log
                </span>
                <div className="space-y-1.5 max-h-48 overflow-y-auto pr-1 text-[11px]">
                  {(sandbox.behavioral_actions || []).length > 0 ? (
                    sandbox.behavioral_actions.map((act, i) => (
                      <div key={i} className="p-2.5 rounded-lg bg-slate-950/60 border border-slate-800/80 text-slate-300 flex items-start gap-2">
                        <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 mt-1.5 shrink-0" />
                        <span className="leading-snug">{act}</span>
                      </div>
                    ))
                  ) : (
                    <div className="p-3 rounded-lg bg-slate-950/60 text-slate-500 border border-slate-800/80">
                      No behavioral actions were recorded.
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Interactive Network Requests Explorer */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4 font-mono">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
              <div>
                <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
                  <Globe className="w-4 h-4 text-indigo-400" />
                  <span>Captured Network Telemetry ({sandbox.network_capture_available ? `${filteredRequests.length} shown` : 'Unavailable'})</span>
                </h3>
                <p className="text-[11px] text-slate-400 mt-1 font-sans">
                  Playwright-recorded requests, responses, and failures
                </p>
              </div>
              <div className="flex items-center gap-3">
                <label className="flex items-center gap-1.5 text-xs text-slate-400 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={filterExtOnly}
                    onChange={(e) => setFilterExtOnly(e.target.checked)}
                    className="rounded border-slate-700 bg-slate-900 text-indigo-600"
                  />
                  <span>External Only</span>
                </label>
                <div className="relative">
                  <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2" />
                  <input
                    type="text"
                    value={networkSearch}
                    onChange={(e) => setNetworkSearch(e.target.value)}
                    placeholder="Filter requests..."
                    className="bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-2.5 py-1 text-xs text-slate-200 outline-none focus:border-indigo-500 w-44"
                  />
                </div>
              </div>
            </div>

            <div className="max-h-72 overflow-y-auto pr-1">
              {!sandbox.network_capture_available ? (
                <p className="text-amber-300 text-xs py-4 text-center">
                  Network telemetry was not captured. {sandbox.error || ''}
                </p>
              ) : filteredRequests.length > 0 ? (
                <div className="space-y-1.5">
                  {filteredRequests.map((req, i) => (
                    <div
                      key={i}
                      className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[11px]"
                    >
                      <div className="flex items-center gap-2.5 truncate flex-1">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          req.method === 'POST' ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' : 'bg-sky-500/20 text-sky-300 border border-sky-500/30'
                        }`}>
                          {req.method}
                        </span>
                        <span className="text-slate-300 truncate max-w-lg" title={req.url}>
                          {req.url}
                        </span>
                      </div>
                      <div className="flex items-center gap-2 shrink-0">
                        <span className="text-[10px] text-slate-500">{req.resource_type || 'other'}</span>
                        {req.response_status != null && <span className="text-[10px] text-slate-400">HTTP {req.response_status}</span>}
                        {(req.failed || req.failure) && <span className="text-[10px] text-red-400" title={req.failure || 'Request failed'}>FAILED</span>}
                        {req.is_external && (
                          <span className="text-[10px] px-2 py-0.5 rounded bg-red-950/50 text-red-400 border border-red-800/50 font-bold">
                            EXTERNAL
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-slate-500 text-xs py-4 text-center">
                  No captured requests match the current search filter.
                </p>
              )}
            </div>
          </div>

          {/* Forms & Inputs Inspection */}
          {((sandbox.forms_detail || []).length > 0 || sandbox.page_content_captured) && (
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4 font-mono">
              <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center gap-2">
                <Lock className="w-4 h-4 text-indigo-400" />
                <span>Interactive Forms & Sensitive Inputs ({sandbox.forms_detail.length} Forms)</span>
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {sandbox.forms_detail.map((form, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2.5 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-bold text-slate-200">Form #{form.form_index} ({form.method})</span>
                      {form.is_external && (
                        <span className="text-[10px] px-2 py-0.5 rounded bg-red-950/60 text-red-400 border border-red-800 font-bold">
                          OFF-DOMAIN SUBMIT
                        </span>
                      )}
                    </div>
                    <p className="text-[11px] text-slate-400 break-all">Action: <strong className="text-slate-200">{form.action}</strong></p>
                    <div className="flex items-center gap-2 pt-1">
                      {form.has_password && (
                        <span className="text-[10px] px-2 py-0.5 rounded bg-red-950/50 text-red-400 border border-red-800/50 font-bold">
                          Password Input
                        </span>
                      )}
                      {form.has_payment && (
                        <span className="text-[10px] px-2 py-0.5 rounded bg-amber-950/50 text-amber-400 border border-amber-800/50 font-bold">
                          Payment Fields
                        </span>
                      )}
                      <span className="text-[10px] text-slate-500 truncate">
                        {form.fields ? form.fields.join(', ') : 'Field names unavailable'}
                      </span>
                    </div>
                  </div>
                ))}
                {sandbox.forms_detail.length === 0 && (
                  <p className="text-slate-400 text-xs">No forms were found in the captured page content.</p>
                )}
              </div>
            </div>
          )}

          {/* External Domains Contacted & Security Headers */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 font-mono text-xs">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3">
              <h4 className="text-[11px] font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
                <Globe className="w-3.5 h-3.5 text-indigo-400" />
                <span>External Domains Contacted ({sandbox.network_capture_available ? (sandbox.external_domains || []).length : 'Unavailable'})</span>
              </h4>
              <div className="flex flex-wrap gap-1.5 max-h-36 overflow-y-auto">
                {(sandbox.external_domains && sandbox.external_domains.length > 0) ? (
                  sandbox.external_domains.map((dom, i) => (
                    <span key={i} className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-[10px] text-slate-300">
                      {dom}
                    </span>
                  ))
                ) : (
                  <p className="text-slate-500 text-[11px]">{sandbox.network_capture_available ? 'No external domains were recorded.' : 'External-domain telemetry unavailable.'}</p>
                )}
              </div>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3">
              <h4 className="text-[11px] font-bold text-slate-300 uppercase tracking-wider flex items-center gap-2">
                <Lock className="w-3.5 h-3.5 text-emerald-400" />
                <span>Observed Security Headers ({sandbox.page_content_captured ? Object.keys(sandbox.security_headers || {}).length : 'Unavailable'})</span>
              </h4>
              <div className="space-y-1 max-h-36 overflow-y-auto pr-1">
                {Object.keys(sandbox.security_headers || {}).length > 0 ? (
                  Object.entries(sandbox.security_headers).map(([hk, hv]) => (
                    <div key={hk} className="flex items-center justify-between py-1 px-2 rounded bg-slate-950 text-[10px]">
                      <span className="text-slate-400">{hk}</span>
                      <span className="text-emerald-400 font-bold truncate max-w-[180px]" title={hv}>{hv}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-slate-500 text-[11px]">{sandbox.page_content_captured ? 'No security headers were captured.' : 'Response headers unavailable.'}</p>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 5: Forensics & IOCs */}
      {activeTab === 'forensics' && (
        <div className="space-y-6">
          {scan.evidence_agent?.status === 'SKIPPED' && (
            <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-700 text-xs font-mono space-y-2.5">
              <div className="flex items-center gap-2 text-slate-300 font-bold uppercase tracking-wider text-xs">
                <Shield className="w-4 h-4 text-indigo-400" />
                <span>Additional Evidence Agent Not Run</span>
              </div>
              <p className="text-slate-400 leading-relaxed font-sans text-xs">
                The additional evidence-agent stage was skipped for this investigation. This does not change or independently verify the classification. Review captured artifacts in the Evidence Vault.
              </p>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-300">
                Chronological Attack Timeline
              </h2>
              <ForensicTimeline events={forensics.timeline} />
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
              <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-300">
                Identified Attack Objectives & Impact
              </h2>
              <div className="space-y-3 text-xs font-mono">
                <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800">
                  <span className="text-[10px] text-slate-500 block uppercase font-bold">Impact Assessment</span>
                  <span className="text-slate-200 mt-1.5 block leading-relaxed">{forensics.impact_assessment || 'N/A'}</span>
                </div>
                <div className="space-y-2">
                  <span className="text-[10px] text-slate-500 block uppercase font-bold">Observed Attack Objectives</span>
                  {(forensics.attack_objectives || []).length > 0 ? (
                    forensics.attack_objectives.map((obj, idx) => (
                      <div key={idx} className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80 text-indigo-300 text-[11px]">
                        {obj}
                      </div>
                    ))
                  ) : (
                    <p className="text-slate-500 text-[11px] p-3 rounded-lg bg-slate-950/60 border border-slate-800/80">
                      No attack objectives were extracted from the available evidence.
                    </p>
                  )}
                </div>
              </div>
            </div>
          </div>

          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-300">
              Verified Indicators of Compromise (IOCs)
            </h2>
            <IocTable iocs={forensics.iocs} />
          </div>
        </div>
      )}

      {/* Tab 6: Evidence Vault */}
      {activeTab === 'evidence' && (
        <div className="space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-200">
                  Cryptographic Evidence Repository (SHA-256)
                </h2>
                <p className="text-[11px] text-slate-400 mt-1 font-mono">
                  Directory: evidence/{evidenceScanId}/ | Source evidence for this investigation
                </p>
              </div>
            </div>
            <EvidenceList scanId={evidenceScanId} artifacts={evidence.artifacts} />
          </div>
        </div>
      )}

      {/* Tab 7: Security Report */}
      {activeTab === 'report' && (
        <div className="space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-200">
                  Incident Investigation Dossier (.md)
                </h2>
                <p className="text-[11px] text-slate-400 font-mono mt-0.5">
                  Mode: {report.mode || 'deterministic_template'}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleCopyReport}
                  className="px-3 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-xs font-mono font-bold text-slate-300 flex items-center gap-1.5 transition-colors cursor-pointer"
                >
                  {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copied ? 'COPIED' : 'COPY'}</span>
                </button>
                <button
                  onClick={handleDownloadReport}
                  className="px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-mono font-bold flex items-center gap-1.5 transition-colors cursor-pointer shadow-lg shadow-indigo-600/20"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>DOWNLOAD .MD</span>
                </button>
              </div>
            </div>

            <div className="bg-slate-950 p-6 rounded-xl border border-slate-800 max-h-[500px] overflow-y-auto font-mono text-xs text-slate-300 whitespace-pre-wrap leading-relaxed">
              {report.markdown_content || 'No markdown report content available.'}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
