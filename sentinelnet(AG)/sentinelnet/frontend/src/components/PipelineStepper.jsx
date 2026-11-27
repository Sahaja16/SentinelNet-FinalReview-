import React from 'react';
import { CheckCircle2, CircleDashed, Loader2 } from 'lucide-react';

const STAGES = [
  { id: 'PREPROCESSING', label: '1. Preprocessing' },
  { id: 'STATIC_ANALYSIS', label: '2. Static ML' },
  { id: 'DYNAMIC_ANALYSIS', label: '3. Dynamic Sandbox' },
  { id: 'DECISION_AGENT', label: '4. Decision Agent' },
  { id: 'XAI_ANALYSIS', label: '5. Explainability' },
  { id: 'FINAL_ASSESSMENT', label: '6. Evidence Fusion' },
  { id: 'COMPLETED', label: '7. Final Report' },
];

export default function PipelineStepper({ currentStatus }) {
  const currentIndex = STAGES.findIndex((s) => s.id === currentStatus);
  const effectiveIndex = currentIndex === -1 && currentStatus === 'COMPLETED' ? STAGES.length - 1 : currentIndex;

  return (
    <div className="bg-[#14161b] border border-[#22262e] rounded-xl p-5 shadow-lg">
      <div className="flex items-center justify-between mb-4 border-b border-[#22262e] pb-3">
        <div>
          <h3 className="text-xs font-semibold text-zinc-300 uppercase tracking-wider">Automated Inspection Pipeline</h3>
          <p className="text-xs text-zinc-400 mt-0.5">Static ML signatures · Isolated Docker Sandbox · Autonomous Decision</p>
        </div>
        <span className="text-xs font-mono px-2.5 py-0.5 rounded bg-zinc-800 text-zinc-300 border border-zinc-700">
          {currentStatus}
        </span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
        {STAGES.map((stage, idx) => {
          const isDone = effectiveIndex > idx || currentStatus === 'COMPLETED';
          const isCurrent = effectiveIndex === idx && currentStatus !== 'COMPLETED';

          let stateStyle = 'border-[#22262e] bg-[#0c0d10] text-zinc-400';
          if (isDone) {
            stateStyle = 'border-[#14532d]/80 bg-[#0d281a] text-[#4ade80]';
          } else if (isCurrent) {
            stateStyle = 'border-blue-500/80 bg-blue-950/20 text-blue-300';
          }

          return (
            <div key={stage.id} className={`p-2.5 rounded-lg border text-xs font-sans flex items-center gap-2 ${stateStyle} transition-colors`}>
              {isDone ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
              ) : isCurrent ? (
                <Loader2 className="w-4 h-4 text-blue-400 animate-spin shrink-0" />
              ) : (
                <CircleDashed className="w-4 h-4 text-zinc-600 shrink-0" />
              )}
              <div className="truncate">
                <span className="block text-[10px] text-zinc-400 font-mono">0{idx + 1}</span>
                <span className="truncate font-medium text-[11px]">{stage.label.replace(/^\d+\.\s*/, '')}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
