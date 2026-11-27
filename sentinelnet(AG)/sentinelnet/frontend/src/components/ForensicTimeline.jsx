import React from 'react';

export default function ForensicTimeline({ timeline, events }) {
  const list = timeline || events || [];
  if (!list || !list.length) {
    return <p className="text-xs text-slate-500 font-mono">No forensic timeline events recorded (bypassed or none observed).</p>;
  }

  const severityColor = (sev) => {
    switch ((sev || '').toLowerCase()) {
      case 'critical':
        return 'border-red-500 text-red-400 bg-red-950/40';
      case 'high':
        return 'border-orange-500 text-orange-400 bg-orange-950/40';
      case 'warning':
        return 'border-amber-500 text-amber-400 bg-amber-950/40';
      default:
        return 'border-indigo-500 text-indigo-400 bg-indigo-950/40';
    }
  };

  return (
    <div className="relative border-l-2 border-slate-800 ml-3 space-y-6 py-2">
      {list.map((event, idx) => {
        const timeFormatted = event.timestamp ? event.timestamp.split('T').pop().replace('Z', '') : '--:--:--';
        return (
          <div key={idx} className="relative pl-6 group">
            <div className="absolute -left-[9px] top-1 w-4 h-4 rounded-full bg-slate-900 border-2 border-indigo-500 group-hover:scale-110 transition-transform" />
            <div className="bg-slate-900/60 border border-slate-800 rounded-lg p-3 space-y-1.5">
              <div className="flex items-center justify-between gap-2 flex-wrap font-mono text-[11px]">
                <span className={`px-2 py-0.5 rounded border font-bold uppercase ${severityColor(event.severity)}`}>
                  {event.event_type || 'EVENT'}
                </span>
                <span className="text-slate-500">{timeFormatted}</span>
              </div>
              <p className="text-xs text-slate-200 leading-relaxed">{event.description}</p>
              {event.evidence_reference && (
                <p className="text-[10px] font-mono text-slate-500 pt-1">
                  Evidence Ref: <span className="text-indigo-400/80">{event.evidence_reference}</span>
                </p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
