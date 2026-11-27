import React from 'react';

export default function RiskGauge({ label = 'Risk Score', value, score, max = 1.0, isPercentage = false, subtitle = '' }) {
  const raw = typeof value === 'number' ? value : (typeof score === 'number' ? score : (Number(value || score) || 0));
  const normalized = Math.min(1.0, Math.max(0.0, raw / max));
  const pct = Math.round(normalized * 100);

  let barColor = 'bg-emerald-500';
  let textColor = 'text-emerald-400';
  if (normalized >= 0.7) {
    barColor = 'bg-red-500';
    textColor = 'text-red-400';
  } else if (normalized >= 0.35) {
    barColor = 'bg-amber-500';
    textColor = 'text-amber-400';
  }

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 flex flex-col justify-between w-full">
      <div className="flex items-center justify-between">
        <span className="text-xs font-mono font-bold tracking-wider text-slate-400 uppercase">{label}</span>
        <span className={`text-xl font-mono font-black ${textColor}`}>
          {pct}%
        </span>
      </div>

      <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden my-3">
        <div className={`h-full rounded-full transition-all duration-700 ${barColor}`} style={{ width: `${pct}%` }} />
      </div>

      {subtitle && <p className="text-[11px] text-slate-500 font-mono">{subtitle}</p>}
    </div>
  );
}
