import React from 'react';

export default function XaiChart({ features, xaiData }) {
  const items = features || xaiData?.important_features || [];
  if (!items || !items.length) {
    return <p className="text-xs text-slate-500 font-mono">No XAI SHAP contributions available.</p>;
  }

  const maxMagnitude = Math.max(...items.map((f) => Math.abs(f.shap_value || 0)), 0.01);

  return (
    <div className="space-y-3">
      {items.map((feat, idx) => {
        const isPhishing = feat.direction === 'towards_phishing';
        const barWidth = Math.round((Math.abs(feat.shap_value || 0) / maxMagnitude) * 100);
        const barColor = isPhishing ? 'bg-red-500/80' : 'bg-emerald-500/80';

        return (
          <div key={idx} className="space-y-1 font-mono text-xs">
            <div className="flex items-center justify-between text-[11px]">
              <span className="text-slate-300 font-semibold">{feat.feature}</span>
              <span className="text-slate-400">
                value: <span className="text-slate-200">{String(feat.value ?? 'N/A')}</span> | SHAP:{' '}
                <span className={isPhishing ? 'text-red-400 font-bold' : 'text-emerald-400 font-bold'}>
                  {feat.shap_value > 0 ? `+${feat.shap_value}` : feat.shap_value}
                </span>
              </span>
            </div>
            <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
              <div className={`h-full rounded-full ${barColor}`} style={{ width: `${barWidth}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}
