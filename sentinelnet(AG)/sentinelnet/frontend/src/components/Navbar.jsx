import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Shield, LayoutDashboard, Search, FileCode2, ExternalLink } from 'lucide-react';

export default function Navbar() {
  const location = useLocation();
  const isActive = (path) => location.pathname === path;

  return (
    <header className="border-b border-slate-800 bg-[#0a0f1d]/90 backdrop-blur sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3 group">
          <div className="w-9 h-9 rounded-lg bg-indigo-600/20 border border-indigo-500/40 flex items-center justify-center text-indigo-400 group-hover:scale-105 transition-transform">
            <Shield className="w-5 h-5 text-indigo-400" />
          </div>
          <div>
            <span className="text-lg font-black tracking-wider text-slate-100">SENTINEL<span className="text-indigo-400">NET</span></span>
            <span className="block text-[9px] font-mono tracking-widest text-slate-400 -mt-1">THREAT INTELLIGENCE & FORENSICS</span>
          </div>
        </Link>

        <nav className="flex items-center gap-2">
          <Link
            to="/"
            className={`flex items-center gap-2 px-3 py-1.5 rounded-md text-xs font-semibold tracking-wide transition-colors ${
              isActive('/') ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
            }`}
          >
            <Search className="w-3.5 h-3.5" />
            <span>CHECK URL</span>
          </Link>

          <Link
            to="/dashboard"
            className={`flex items-center gap-2 px-3 py-1.5 rounded-md text-xs font-semibold tracking-wide transition-colors ${
              isActive('/dashboard') ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
            }`}
          >
            <LayoutDashboard className="w-3.5 h-3.5" />
            <span>SOC DASHBOARD</span>
          </Link>

          <a
            href="http://localhost:8001/docs"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-semibold tracking-wide text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 transition-colors"
          >
            <FileCode2 className="w-3.5 h-3.5" />
            <span>API DOCS</span>
            <ExternalLink className="w-3 h-3 text-slate-500" />
          </a>
        </nav>
      </div>
    </header>
  );
}
