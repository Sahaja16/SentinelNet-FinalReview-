import React from 'react';
import { Download, FileText, Image, Code } from 'lucide-react';
import { getEvidenceUrl } from '../api/client';

export default function EvidenceList({ scanId, artifacts }) {
  if (!artifacts || !artifacts.length) {
    return <p className="text-xs text-slate-500 font-mono">No evidence artifacts cataloged.</p>;
  }

  const getIcon = (name) => {
    if (name.endsWith('.png')) return <Image className="w-4 h-4 text-sky-400" />;
    if (name.endsWith('.html')) return <Code className="w-4 h-4 text-emerald-400" />;
    return <FileText className="w-4 h-4 text-indigo-400" />;
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left font-mono text-xs border-collapse">
        <thead>
          <tr className="border-b border-slate-800 text-slate-400 text-[11px]">
            <th className="py-2 px-3">ARTIFACT</th>
            <th className="py-2 px-3">RELATIVE PATH</th>
            <th className="py-2 px-3">SHA-256 CHECKSUM</th>
            <th className="py-2 px-3">SIZE</th>
            <th className="py-2 px-3 text-right">DOWNLOAD</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/60">
          {artifacts.map((art, i) => (
            <tr key={i} className="hover:bg-slate-800/30 transition-colors">
              <td className="py-2.5 px-3 flex items-center gap-2 font-medium text-slate-200">
                {getIcon(art.artifact)}
                <span>{art.artifact}</span>
              </td>
              <td className="py-2.5 px-3 text-slate-400 text-[11px]">{art.relative_path}</td>
              <td className="py-2.5 px-3 font-mono text-slate-500 text-[11px]">
                <span title={art.sha256}>{art.sha256.substring(0, 18)}...</span>
              </td>
              <td className="py-2.5 px-3 text-slate-400">{(art.size_bytes / 1024).toFixed(1)} KB</td>
              <td className="py-2.5 px-3 text-right">
                <a
                  href={getEvidenceUrl(scanId, art.artifact)}
                  target="_blank"
                  rel="noreferrer"
                  download={art.artifact}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-indigo-300 text-[11px] transition-colors"
                >
                  <Download className="w-3 h-3" />
                  <span>Get</span>
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
