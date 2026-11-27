import React, { useState } from 'react';
import { Copy, Check } from 'lucide-react';

export default function IocTable({ iocs }) {
  const [copiedIdx, setCopiedIdx] = useState(null);

  if (!iocs || !iocs.length) {
    return <p className="text-xs text-slate-500 font-mono">No Indicators of Compromise observed.</p>;
  }

  const handleCopy = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left font-mono text-xs border-collapse">
        <thead>
          <tr className="border-b border-slate-800 text-slate-400 text-[11px]">
            <th className="py-2 px-3">TYPE</th>
            <th className="py-2 px-3">INDICATOR VALUE</th>
            <th className="py-2 px-3">EVIDENCE SOURCE</th>
            <th className="py-2 px-3 text-right">ACTION</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/60">
          {iocs.map((ioc, i) => (
            <tr key={i} className="hover:bg-slate-800/30 transition-colors">
              <td className="py-2.5 px-3">
                <span className="px-2 py-0.5 rounded bg-slate-800 text-indigo-400 font-bold text-[10px]">
                  {ioc.type}
                </span>
              </td>
              <td className="py-2.5 px-3 text-slate-200 break-all">{ioc.value}</td>
              <td className="py-2.5 px-3 text-slate-500 text-[11px]">{ioc.evidence_reference}</td>
              <td className="py-2.5 px-3 text-right">
                <button
                  onClick={() => handleCopy(ioc.value, i)}
                  className="p-1 rounded hover:bg-slate-700 text-slate-400 hover:text-slate-100 transition-colors"
                  title="Copy IOC"
                >
                  {copiedIdx === i ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
