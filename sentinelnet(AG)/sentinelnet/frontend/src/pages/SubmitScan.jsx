import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, ArrowRight, Sparkles, AlertCircle, Play, FlaskConical, Camera } from 'lucide-react';
import { createScan, getScanStatus } from '../api/client';
import PipelineStepper from '../components/PipelineStepper';
const DEMO_PRESETS = [
  {
    label: 'HDFC Bank Spoof',
    url: 'http://secure-hdfcbank-verify.co.in/login',
    tag: 'MALICIOUS',
    tagStyle: 'bg-red-500/15 text-red-400 border-red-500/30',
    desc: 'Visually mimics HDFC Bank login portal, sends credentials off-domain.'
  },
  {
    label: 'India Post Parcel Phish',
    url: 'http://indiapost-track.info/parcel',
    tag: 'MALICIOUS',
    tagStyle: 'bg-red-500/15 text-red-400 border-red-500/30',
    desc: 'Fake postal parcel tracking portal harvesting credentials.'
  },
  {
    label: 'SBI KYC Update Scam',
    url: 'http://login-sbi-kyc-update.xyz',
    tag: 'MALICIOUS',
    tagStyle: 'bg-red-500/15 text-red-400 border-red-500/30',
    desc: 'Brand impersonation campaign on high-risk .xyz TLD.'
  },
  {
    label: 'Amazon India Track',
    url: 'https://www.amazon.in/orders/track',
    tag: 'BENIGN',
    tagStyle: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    desc: 'Established e-commerce tracking domain with verified TLS certificates.'
  },
  {
    label: 'Benign Wikipedia',
    url: 'https://www.wikipedia.org',
    tag: 'BENIGN',
    tagStyle: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    desc: 'High-reputation encyclopedia domain; verified clean.'
  },
  {
    label: 'PayPal Harvester',
    url: 'http://paypa1-secure-login.verify-account.com/signin',
    tag: 'MALICIOUS',
    tagStyle: 'bg-red-500/15 text-red-400 border-red-500/30',
    desc: 'Spoofed brand & password inputs; safe synthetic phishing simulator.'
  }
];

export default function SubmitScan() {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [scanId, setScanId] = useState(null);
  const [pipelineStatus, setPipelineStatus] = useState('IDLE');
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const validateUrl = (input) => {
    const trimmed = (input || '').trim();
    if (!trimmed) return 'Please enter a target URL to analyze.';
    
    // Check for single words without dots or schemes like 'htm'
    const withoutScheme = trimmed.replace(/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//, '');
    const hostname = withoutScheme.split('/')[0].split('?')[0].split('#')[0].split(':')[0];

    if (!hostname) return 'Invalid URL: missing valid hostname.';
    if (hostname.toLowerCase() === 'localhost') return null;
    // Check for valid IP
    if (/^(\d{1,3}\.){3}\d{1,3}$/.test(hostname)) return null;
    // Must contain at least one dot for a valid domain name
    if (!hostname.includes('.')) {
      return `Invalid target URL '${trimmed}'. A valid domain name (e.g., 'example.com' or 'https://company.com/login') is required. Single words like '${trimmed}' are not valid URLs.`;
    }
    const tld = hostname.split('.').pop();
    if (!tld || tld.length < 2 || !/^[a-zA-Z]+$/.test(tld)) {
      return `Invalid top-level domain in '${trimmed}'. Please provide a valid domain with a proper extension (e.g., .com, .org, .in).`;
    }
    return null;
  };

  const handleStartScan = async (targetUrl = url) => {
    const clean = targetUrl.trim();
    if (!clean) return;

    const validationError = validateUrl(clean);
    if (validationError) {
      setError(validationError);
      return;
    }

    setError(null);
    setLoading(true);
    setPipelineStatus('QUEUED');

    try {
      const res = await createScan(clean, true, false);
      const newScanId = res.scan_id;
      setScanId(newScanId);

      const pollInterval = setInterval(async () => {
        try {
          const statusRes = await getScanStatus(newScanId);
          setPipelineStatus(statusRes.status);

          if (statusRes.status === 'COMPLETED') {
            clearInterval(pollInterval);
            setTimeout(() => {
              navigate(`/report/${newScanId}`);
            }, 600);
          } else if (statusRes.status === 'FAILED') {
            clearInterval(pollInterval);
            setError(statusRes.error_message || 'Threat investigation encountered an error.');
            setLoading(false);
          }
        } catch {
          // ignore transient poll error
        }
      }, 1000);

    } catch (err) {
      setError(err.message || 'Failed to initiate scan.');
      setLoading(false);
      setPipelineStatus('IDLE');
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-10 py-6">
      <div className="text-center space-y-4">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-indigo-500/30 bg-indigo-500/10 text-indigo-400 text-xs font-mono font-bold tracking-wider">
          <Sparkles className="w-3.5 h-3.5" />
          <span>AI MULTI-AGENT THREAT INTELLIGENCE</span>
        </div>
        <h1 className="text-3xl sm:text-5xl font-black tracking-tight text-slate-100">
          Investigate Suspicious URLs <br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-sky-400 to-indigo-500">
            Before Interaction
          </span>
        </h1>
        <p className="text-slate-400 text-sm max-w-xl mx-auto leading-relaxed">
          Unconditional dual static ML feature evaluation and dynamic Docker/Playwright sandbox execution,
          SHAP explainability, and multi-agent evidence fusion.
        </p>
      </div>

      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl backdrop-blur relative overflow-hidden space-y-6">
        <div className="absolute -top-24 -right-24 w-48 h-48 bg-indigo-600/10 rounded-full blur-3xl pointer-events-none" />

        <form onSubmit={(e) => { e.preventDefault(); handleStartScan(); }} className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <input
                type="text"
                value={url}
                onChange={(e) => {
                  setUrl(e.target.value);
                  if (error) setError(null);
                }}
                placeholder="https://example-domain.com/login?verify=account"
                disabled={loading}
                className="w-full bg-slate-950 border border-slate-700/80 rounded-xl px-4 py-3.5 text-sm font-mono text-slate-100 placeholder:text-slate-600 outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all disabled:opacity-50"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !url.trim()}
              className="px-6 py-3.5 bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-600 text-white font-bold text-sm rounded-xl flex items-center justify-center gap-2 shadow-lg shadow-indigo-600/20 transition-all shrink-0 cursor-pointer"
            >
              {loading ? (
                <>
                  <span className="w-4 h-4 rounded-full border-2 border-white/20 border-t-white animate-spin" />
                  <span>ANALYZING...</span>
                </>
              ) : (
                <>
                  <span>INSPECT LINK</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>

          {/* Dynamic Sandbox Status Indicator */}
          <div className="p-4 rounded-xl border border-indigo-500/30 bg-indigo-950/20 font-mono text-xs">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Camera className="w-4 h-4 text-indigo-400 shrink-0" />
                <div>
                  <span className="font-bold text-slate-200 block">
                    Automatic Dynamic Sandbox Execution & Screenshot Capture
                  </span>
                  <span className="text-[11px] text-slate-400 block mt-0.5">
                    Every URL undergoes dynamic browser execution, full-page screenshot capture, form detection, and network analysis.
                  </span>
                </div>
              </div>
              <span className="text-[10px] font-bold px-2.5 py-1 rounded uppercase tracking-wider bg-emerald-950/40 text-emerald-400 border border-emerald-500/30 shrink-0">
                ACTIVE
              </span>
            </div>
          </div>
        </form>

        {/* Demo Threat Presets */}
        <div className="pt-2 border-t border-slate-800/80">
          <span className="text-[11px] font-mono font-bold text-slate-400 uppercase tracking-wider block mb-3 flex items-center justify-between">
            <span>TRY PRE-CONFIGURED DEMO SCENARIOS:</span>
            <span className="text-[10px] text-slate-500 lowercase font-normal">click any card to inspect</span>
          </span>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {DEMO_PRESETS.map((preset, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => {
                  setUrl(preset.url);
                  handleStartScan(preset.url);
                }}
                disabled={loading}
                className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 hover:bg-slate-800/60 hover:border-slate-700 transition-all text-left flex flex-col justify-between gap-2 group cursor-pointer disabled:opacity-50"
              >
                <div className="flex items-center justify-between w-full">
                  <span className="text-xs font-bold text-slate-200 group-hover:text-indigo-300">{preset.label}</span>
                  <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${preset.tagStyle}`}>
                    {preset.tag}
                  </span>
                </div>
                <p className="text-[11px] text-slate-400 line-clamp-2 leading-relaxed">{preset.desc}</p>
                <span className="text-[10px] font-mono text-slate-600 truncate block w-full mt-1">{preset.url}</span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {loading && (
        <div className="animate-in fade-in duration-300">
          <PipelineStepper currentStatus={pipelineStatus} />
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl border border-red-500/40 bg-red-950/20 text-red-300 text-xs font-mono flex items-center gap-3">
          <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
