import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import SubmitScan from './pages/SubmitScan';
import InvestigationView from './pages/InvestigationView';
import Dashboard from './pages/Dashboard';

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-[#080c14] text-slate-100 flex flex-col">
        <Navbar />
        <main className="flex-1 px-4 sm:px-6 max-w-7xl w-full mx-auto pb-12">
          <Routes>
            <Route path="/" element={<SubmitScan />} />
            <Route path="/report/:id" element={<InvestigationView />} />
            <Route path="/investigation/:id" element={<InvestigationView />} />
            <Route path="/dashboard" element={<Dashboard />} />
          </Routes>
        </main>
        <footer className="border-t border-slate-800/80 py-6 text-center text-xs font-mono text-slate-600">
          SentinelNet AI-Driven Threat Intelligence & Forensic Investigation Framework
        </footer>
      </div>
    </BrowserRouter>
  );
}
