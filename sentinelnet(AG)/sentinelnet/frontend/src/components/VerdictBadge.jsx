import React from 'react';

export default function VerdictBadge({ verdict, size = 'md' }) {
  const v = (verdict || 'UNKNOWN').toUpperCase();

  let colors = 'bg-slate-800 text-slate-300 border-slate-700';
  let dotColor = 'bg-slate-400';

  if (v === 'MALICIOUS') {
    colors = 'bg-red-500/15 text-red-400 border-red-500/40 shadow-[0_0_15px_rgba(239,68,68,0.15)]';
    dotColor = 'bg-red-500 animate-pulse';
  } else if (v === 'INSUFFICIENT_EVIDENCE' || v === 'INSUFFICIENT' || v === 'SUSPICIOUS') {
    colors = 'bg-amber-500/15 text-amber-400 border-amber-500/40 shadow-[0_0_15px_rgba(245,158,11,0.15)]';
    dotColor = 'bg-amber-500 animate-pulse';
  } else if (v === 'BENIGN') {
    colors = 'bg-emerald-500/15 text-emerald-400 border-emerald-500/40';
    dotColor = 'bg-emerald-500';
  }

  const padding = size === 'lg' ? 'px-4 py-1.5 text-sm' : size === 'sm' ? 'px-2.5 py-0.5 text-[11px]' : 'px-3 py-1 text-xs';

  return (
    <span className={`inline-flex items-center gap-2 rounded-full font-mono font-bold tracking-wider border ${colors} ${padding}`}>
      <span className={`w-2 h-2 rounded-full ${dotColor}`} />
      {v}
    </span>
  );
}
