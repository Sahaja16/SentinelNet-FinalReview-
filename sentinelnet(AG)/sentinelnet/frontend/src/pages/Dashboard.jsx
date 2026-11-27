import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Zap,
  ArrowUpRight,
  LayoutList,
  Table,
  ExternalLink,
  ShieldAlert,
  ShieldCheck,
  Download,
  Activity,
  Layers,
  Shield
} from 'lucide-react';
import { getScans } from '../api/client';
import VerdictBadge from '../components/VerdictBadge';

export default function Dashboard() {
  const [scans, setScans] = useState([]);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [filterVerdict, setFilterVerdict] = useState('ALL');
  const [viewMode, setViewMode] = useState('soc-table'); // 'soc-table' (default) | 'intel-feed'

  useEffect(() => {
    getScans()
      .then((data) => {
        setScans(data.scans || []);
        setStats(data.stats || {});
        setLoading(false);
      })
      .catch((err) => {
        console.error('Failed to load dashboard:', err);
        setLoadError(err.message || 'Failed to load investigations.');
        setLoading(false);
      });
  }, []);

  const getCleanUrl = (raw) => {
    if (!raw) return '';
    return raw.replace(/^https?:\/\//i, '').replace(/^www\./i, '');
  };

  const getRelativeTime = (isoString, fallback) => {
    if (fallback) return fallback;
    if (!isoString) return 'time unavailable';
    try {
      const diffMs = Date.now() - new Date(isoString).getTime();
      const mins = Math.max(1, Math.floor(diffMs / 60000));
      if (mins < 60) return `${mins}m ago`;
      const hours = Math.floor(mins / 60);
      if (hours < 24) return `${hours}h ago`;
      return `${Math.floor(hours / 24)}d ago`;
    } catch {
      return 'time unavailable';
    }
  };

  const getDomainAgeText = (item) => {
    if (item.domain_age_text) return item.domain_age_text;
    const pre = item.preprocessing || {};
    if (pre.domain_age_text && pre.domain_age_text !== 'UNKNOWN') {
      return pre.domain_age_text.includes('d') ? `${pre.domain_age_text.replace('d', '')} days ago` : pre.domain_age_text;
    }
    const classification = (item.final_assessment?.classification || '').toUpperCase();
    return 'Unavailable';
  };

  const filteredScans = scans.filter((s) => {
    const rawUrl = s.url || '';
    const matchesSearch =
      rawUrl.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (s.scan_id || '').toLowerCase().includes(searchTerm.toLowerCase());

    const finalClass = (s.final_assessment?.classification || s.decision_agent?.final_decision || '').toUpperCase();
    if (filterVerdict === 'ALL') return matchesSearch;
    if (filterVerdict === 'MALICIOUS') return matchesSearch && finalClass === 'MALICIOUS';
    if (filterVerdict === 'BENIGN') return matchesSearch && finalClass === 'BENIGN';
    if (filterVerdict === 'INSUFFICIENT_EVIDENCE' || filterVerdict === 'SUSPICIOUS') {
      return matchesSearch && finalClass === filterVerdict;
    }
    if (filterVerdict === 'ZERO_DAY') {
      const isZeroDay = s.is_zero_day === true;
      return matchesSearch && isZeroDay;
    }
    return matchesSearch;
  });
  const displayStat = (key, fallback = 0) => (
    loading ? '…' : loadError ? 'Unavailable' : (stats[key] ?? fallback)
  );

  const handleDownloadPdfForScan = (item) => {
    window.open(`/report/${item.scan_id}`, '_blank');
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-4">
      {/* Top Header & View Mode Switcher */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-5">
        <div>
          <h1 className="text-2xl sm:text-3xl font-black tracking-tight text-slate-100">
            SOC Threat Intelligence Dashboard
          </h1>
          <p className="text-slate-400 text-xs font-mono mt-1">
            Audit logs, dynamic telemetry, and automated hybrid forensic investigation records
          </p>
        </div>

        {loadError && (
          <div role="alert" className="p-3 rounded-xl border border-red-500/40 bg-red-950/20 text-red-300 text-xs font-mono">
            {loadError}
          </div>
        )}

        <div className="flex items-center gap-3">
          {/* View Mode Switcher */}
          <div className="flex items-center bg-slate-900 border border-slate-800 p-1 rounded-xl text-xs font-mono">
            <button
              onClick={() => setViewMode('soc-table')}
              className={`px-3 py-1.5 rounded-lg font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                viewMode === 'soc-table'
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Table className="w-3.5 h-3.5" />
              <span>SOC AUDIT TABLE</span>
            </button>
            <button
              onClick={() => setViewMode('intel-feed')}
              className={`px-3 py-1.5 rounded-lg font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                viewMode === 'intel-feed'
                  ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <LayoutList className="w-3.5 h-3.5" />
              <span>THREAT INTEL FEED</span>
            </button>
          </div>

          <Link
            to="/"
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold font-mono rounded-xl inline-flex items-center gap-2 shadow-sm transition-colors shrink-0"
          >
            <span>NEW URL SCAN</span>
            <ArrowUpRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>

      {/* VIEW 1: PRESERVED SOC DASHBOARD TABLE (DEFAULT) */}
      {viewMode === 'soc-table' && (
        <div className="space-y-8">
          {/* 6 Metric Boxes (Original UI) */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 font-mono">
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-slate-500 block">TOTAL SCANS</span>
              <span className="text-2xl font-black text-slate-100 mt-1 block">{displayStat('total_scans', 'Unavailable')}</span>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-red-400 block">MALICIOUS</span>
              <span className="text-2xl font-black text-red-400 mt-1 block">{displayStat('malicious_count')}</span>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-amber-400 block">INSUFFICIENT EVIDENCE</span>
              <span className="text-2xl font-black text-amber-400 mt-1 block">{loadError ? 'Unavailable' : loading ? '…' : (stats.insufficient_evidence_count ?? 0) + (stats.suspicious_count ?? 0)}</span>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-emerald-400 block">BENIGN</span>
              <span className="text-2xl font-black text-emerald-400 mt-1 block">{displayStat('benign_count')}</span>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-indigo-400 block">SANDBOX RUNS</span>
              <span className="text-2xl font-black text-indigo-400 mt-1 block">{displayStat('sandbox_executions')}</span>
            </div>
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4">
              <span className="text-[10px] text-sky-400 block">ZERO-DAY CATCH</span>
              <span className="text-2xl font-black text-sky-400 mt-1 block">{displayStat('zero_day_catches')}</span>
            </div>
          </div>

          {/* Search and Category Filters */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 font-mono text-xs">
            <div className="relative w-full sm:w-80">
              <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search URL or Scan ID..."
                className="w-full bg-slate-900 border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-slate-200 outline-none focus:border-indigo-500"
              />
            </div>

            <div className="flex items-center gap-1.5 self-start sm:self-auto">
              {['ALL', 'MALICIOUS', 'SUSPICIOUS', 'INSUFFICIENT_EVIDENCE', 'BENIGN'].map((category) => (
                <button
                  key={category}
                  onClick={() => setFilterVerdict(category)}
                  className={`px-3 py-1.5 rounded-lg font-bold text-[11px] transition-all cursor-pointer ${
                    filterVerdict === category
                      ? 'bg-indigo-600 text-white shadow-sm'
                      : 'bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800'
                  }`}
                >
                  {category === 'INSUFFICIENT_EVIDENCE' ? 'INCONCLUSIVE' : category}
                </button>
              ))}
            </div>
          </div>

          {/* Detailed Audit Table (Original UI) */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
            <div className="overflow-x-auto">
              <table className="w-full text-left font-mono text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 text-[11px]">
                    <th className="py-3 px-4">SCAN ID</th>
                    <th className="py-3 px-4">TARGET URL</th>
                    <th className="py-3 px-4">SANDBOX STATUS</th>
                    <th className="py-3 px-4">STATIC ML</th>
                    <th className="py-3 px-4">FINAL RISK</th>
                    <th className="py-3 px-4">VERDICT</th>
                    <th className="py-3 px-4 text-right">ACTION</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {loading ? (
                    <tr>
                      <td colSpan="7" className="py-8 text-center text-slate-500">
                        Loading investigations...
                      </td>
                    </tr>
                  ) : filteredScans.length === 0 ? (
                    <tr>
                      <td colSpan="7" className="py-8 text-center text-slate-500">
                        No investigations match your query.
                      </td>
                    </tr>
                  ) : (
                    filteredScans.map((item) => (
                      <tr key={item.scan_id} className="hover:bg-slate-800/30 transition-colors group">
                        <td className="py-3 px-4 font-bold text-indigo-400 whitespace-nowrap">
                          {item.scan_id}
                        </td>
                        <td className="py-3 px-4 text-slate-200 max-w-[260px] truncate">
                          <span title={item.url}>{item.url}</span>
                        </td>
                        <td className="py-3 px-4 text-[11px]">
                          <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-semibold">
                            {item.sandbox?.status || 'Unavailable'}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-slate-400">
                          {item.static_analysis?.phishing_probability != null
                            ? `${Math.round(item.static_analysis.phishing_probability * 100)}%`
                            : '--'}
                        </td>
                        <td className="py-3 px-4 text-slate-100 font-bold">
                          {item.final_assessment?.risk_score != null
                            ? `${Math.round(item.final_assessment.risk_score * 100)}%`
                            : '--'}
                        </td>
                        <td className="py-3 px-4 whitespace-nowrap">
                          <VerdictBadge verdict={item.final_assessment?.classification || item.decision_agent?.final_decision} size="sm" />
                        </td>
                        <td className="py-3 px-4 text-right">
                          <Link
                            to={`/report/${item.scan_id}`}
                            className="inline-flex items-center gap-1 px-3 py-1 rounded bg-slate-800 hover:bg-indigo-600 text-slate-300 hover:text-white transition-colors text-[11px] font-semibold"
                          >
                            <span>Inspect</span>
                            <ArrowUpRight className="w-3 h-3" />
                          </Link>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* VIEW 2: THREAT INTEL FEED (MATCHING REFERENCE IMAGE) */}
      {viewMode === 'intel-feed' && (
        <div className="max-w-4xl mx-auto space-y-6">
          {/* Top 4 Stats matching Reference Image */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-6 py-2 border-b border-[#22262e] pb-6">
            <div>
              <span className="text-xs text-zinc-400 font-medium block">Total scans</span>
              <span className="text-3xl font-bold text-white mt-1 block tracking-tight">
                {displayStat('total_scans', 'Unavailable')}
              </span>
            </div>
            <div>
              <span className="text-xs text-zinc-400 font-medium block">Malicious</span>
              <span className="text-3xl font-bold text-[#f87171] mt-1 block tracking-tight">
                {displayStat('malicious_count')}
              </span>
            </div>
            <div>
              <span className="text-xs text-zinc-400 font-medium block">Zero-day catches</span>
              <span className="text-3xl font-bold text-[#60a5fa] mt-1 block tracking-tight">
                {displayStat('zero_day_catches')}
              </span>
            </div>
            <div>
              <span className="text-xs text-zinc-400 font-medium block">Avg. Investigation time</span>
              <span className="text-3xl font-bold text-white mt-1 block tracking-tight">
                {displayStat('avg_investigation_time_seconds', 'Unavailable')}{!loading && !loadError && stats.avg_investigation_time_seconds != null ? 's' : ''}
              </span>
            </div>
          </div>

          {/* Search bar & Dropdown filter */}
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="relative flex-1 w-full">
              <Search className="w-4 h-4 text-zinc-400 absolute left-3.5 top-3" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search URLs or Scan IDs"
                className="w-full bg-[#14161b] border border-[#22262e] rounded-lg pl-10 pr-4 py-2.5 text-xs text-zinc-200 placeholder-zinc-500 outline-none focus:border-zinc-700 transition-colors"
              />
            </div>

            <select
              value={filterVerdict}
              onChange={(e) => setFilterVerdict(e.target.value)}
              className="bg-[#14161b] border border-[#22262e] text-zinc-300 text-xs rounded-lg px-3 py-2.5 outline-none focus:border-zinc-700 cursor-pointer w-full sm:w-auto"
            >
              <option value="ALL">All results</option>
              <option value="MALICIOUS">Malicious</option>
              <option value="SUSPICIOUS">Suspicious</option>
              <option value="INSUFFICIENT_EVIDENCE">Inconclusive</option>
              <option value="BENIGN">Benign</option>
              <option value="ZERO_DAY">Zero-day catches</option>
            </select>
          </div>

          {/* Feed Cards */}
          <div className="space-y-4">
            {loading ? (
              <p className="text-sm text-zinc-400">Loading investigations...</p>
            ) : filteredScans.length === 0 ? (
              <p className="text-sm text-zinc-400">{loadError ? 'Investigation data is unavailable.' : 'No investigations match your query.'}</p>
            ) : filteredScans.map((item) => {
              const displayUrl = getCleanUrl(item.url);
              const classification = (item.final_assessment?.classification || item.decision_agent?.final_decision || 'UNKNOWN').toUpperCase();
              const isMal = classification === 'MALICIOUS';
              const rawRisk = item.final_assessment?.risk_score ?? item.decision_agent?.risk_score;
              const riskScore = Number.isFinite(rawRisk) ? `${Math.round(rawRisk * 100)}%` : 'Unavailable';
              const relativeTime = getRelativeTime(item.created_at);
              const domainReg = getDomainAgeText(item);
              const isZeroDay = item.is_zero_day === true;

              return (
                <div
                  key={item.scan_id}
                  className="bg-[#14161b] border border-[#22262e] rounded-xl p-5 space-y-3 shadow-md hover:border-zinc-700 transition-all"
                >
                  {/* Card Top: URL & Badge */}
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <span className="text-white font-semibold text-sm sm:text-base break-all font-mono">
                      {displayUrl}
                    </span>
                    <div>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                        isMal ? 'bg-[#2d1215] text-[#f87171] border border-[#7f1d1d]/80' :
                        classification === 'BENIGN' ? 'bg-[#0d281a] text-[#4ade80] border border-[#14532d]/80' :
                        'bg-amber-950/50 text-amber-300 border border-amber-800/80'
                      }`}>
                        {classification} · {riskScore}
                      </span>
                    </div>
                  </div>

                  {/* Subline */}
                  <div className="text-zinc-400 text-xs">
                    <span>Scanned {relativeTime}</span>
                    <span> · domain age {domainReg}</span>
                  </div>

                  {/* Tag Pills */}
                  <div className="flex flex-wrap items-center gap-2 pt-0.5">
                    {isZeroDay && (
                      <span className="bg-[#0c4a6e]/40 text-[#38bdf8] border border-[#0284c7]/40 px-2.5 py-0.5 rounded-md text-[11px] font-medium inline-flex items-center gap-1.5">
                        <Zap className="w-3 h-3 text-sky-400 fill-sky-400" />
                        <span>Caught before any blocklist</span>
                      </span>
                    )}
                    <span className="bg-[#181a20] text-zinc-400 border border-[#22262e] px-2.5 py-0.5 rounded-md text-[11px] font-medium">
                      Safe Browsing: {item.safe_browsing_flagged == null ? 'unavailable' : (item.safe_browsing_flagged ? 'flagged' : 'not flagged')}
                    </span>
                    <span className="bg-[#181a20] text-zinc-400 border border-[#22262e] px-2.5 py-0.5 rounded-md text-[11px] font-medium">
                      PhishTank: {item.phishtank_listed == null ? 'unavailable' : (item.phishtank_listed ? 'listed' : 'not listed')}
                    </span>
                  </div>

                  {/* Action buttons */}
                  <div className="flex items-center gap-2.5 pt-1.5">
                    <Link
                      to={`/report/${item.scan_id}`}
                      className="px-3.5 py-1.5 bg-transparent hover:bg-zinc-800 border border-zinc-700 text-zinc-200 text-xs font-medium rounded-lg transition-colors inline-flex items-center gap-1.5"
                    >
                      View report
                    </Link>
                    <button
                      onClick={() => handleDownloadPdfForScan(item)}
                      className="px-3.5 py-1.5 bg-transparent hover:bg-zinc-800 border border-zinc-700 text-zinc-200 text-xs font-medium rounded-lg transition-colors inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      Download PDF
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
