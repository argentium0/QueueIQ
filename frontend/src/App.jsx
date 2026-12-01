import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import StudentPortal from './components/StudentPortal';
import OperatorConsole from './components/OperatorConsole';
import PublicDisplay from './components/PublicDisplay';
import AdminDashboard from './components/AdminDashboard';
import { Activity, ExternalLink, ShieldCheck } from 'lucide-react';

const VALID_TABS = ['student', 'operator', 'display', 'admin'];

function getInitialTab() {
  const hash = window.location.hash.replace('#', '').toLowerCase();
  if (VALID_TABS.includes(hash)) return hash;
  const path = window.location.pathname.replace(/^\//, '').toLowerCase();
  if (VALID_TABS.includes(path)) return path;
  return 'student';
}

export default function App() {
  const [activeTab, setActiveTab] = useState(getInitialTab);

  useEffect(() => {
    const onHashChange = () => {
      const hash = window.location.hash.replace('#', '').toLowerCase();
      if (VALID_TABS.includes(hash)) {
        setActiveTab(hash);
      }
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  const handleSelectTab = (tabId) => {
    setActiveTab(tabId);
    if (window.location.hash !== `#${tabId}`) {
      window.history.replaceState(null, '', `/#${tabId}`);
    }
  };

  return (
    <div className="min-h-screen bg-obsidian-grid flex flex-col font-sans text-slate-100 relative overflow-x-hidden">
      <Navbar activeTab={activeTab} setActiveTab={handleSelectTab} />

      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10 animate-fade-in-up" key={activeTab}>
        {activeTab === 'student' && <StudentPortal />}
        {activeTab === 'operator' && <OperatorConsole />}
        {activeTab === 'display' && <PublicDisplay />}
        {activeTab === 'admin' && <AdminDashboard />}
      </main>

      <footer className="border-t border-white/[0.06] bg-[#05070C]/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-500">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex items-center gap-1.5 text-emerald-400 font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              k3s Cluster Operational
            </span>
            <span className="text-slate-700">•</span>
            <span className="inline-flex items-center gap-1 text-slate-400">
              <ShieldCheck className="w-3.5 h-3.5 text-indigo-400" />
              Zero-PII Architecture
            </span>
          </div>

          <div className="text-center text-slate-500">
            <span className="text-slate-300 font-semibold">QueueIQ</span> • Cloud-Native Virtual Queue &amp; Service Telemetry
          </div>

          <div className="flex items-center gap-4">
            <a
              href="/docs"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-slate-400 hover:text-indigo-400 transition"
            >
              API Docs
              <ExternalLink className="w-3 h-3" />
            </a>
            <a
              href="/grafana"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-slate-400 hover:text-cyan-400 transition"
            >
              <Activity className="w-3 h-3" />
              Grafana
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}
