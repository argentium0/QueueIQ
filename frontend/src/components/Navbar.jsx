import React from 'react';
import { Users, LayoutDashboard, Monitor, UserCheck, Sparkles } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab }) {
  const tabs = [
    { id: 'student', label: 'Student Portal', short: 'Student', icon: Users },
    { id: 'operator', label: 'Operator Console', short: 'Operator', icon: UserCheck },
    { id: 'display', label: 'Public Display', short: 'Display', icon: Monitor },
    { id: 'admin', label: 'Admin Analytics', short: 'Admin', icon: LayoutDashboard },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-white/[0.07] bg-[#07090F]/80 backdrop-blur-2xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 sm:h-[72px] flex items-center justify-between gap-4">
        {/* Brand Identity */}
        <button
          type="button"
          onClick={() => setActiveTab('student')}
          className="flex items-center gap-3 group text-left focus:outline-none"
        >
          <div className="relative">
            <div className="absolute -inset-0.5 rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-cyan-400 opacity-70 blur-sm group-hover:opacity-100 transition duration-300" />
            <div className="relative w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 via-indigo-600 to-cyan-500 text-white flex items-center justify-center font-display font-extrabold text-xl shadow-lg">
              Q
            </div>
          </div>

          <div className="flex flex-col">
            <div className="flex items-center gap-2">
              <span className="font-display font-extrabold text-lg sm:text-xl tracking-tight text-white">
                Queue<span className="bg-gradient-to-r from-indigo-400 to-cyan-300 bg-clip-text text-transparent">IQ</span>
              </span>
              <span className="hidden lg:inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wider bg-indigo-500/15 text-indigo-300 border border-indigo-400/25">
                <Sparkles className="w-2.5 h-2.5" />
                Cloud Native
              </span>
            </div>
            <span className="hidden sm:block text-[11px] text-slate-400 leading-none mt-0.5">
              Campus Queue Intelligence
            </span>
          </div>
        </button>

        {/* Segmented Navigation Pill */}
        <nav
          aria-label="Primary Portals"
          className="flex items-center p-1 rounded-2xl bg-white/[0.04] border border-white/[0.07] shadow-inner"
        >
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`relative flex items-center gap-2 px-3 sm:px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all duration-200 ${
                  isActive
                    ? 'bg-gradient-to-r from-indigo-600 to-violet-600 text-white shadow-glow-indigo ring-1 ring-white/20'
                    : 'text-slate-400 hover:text-white hover:bg-white/[0.05]'
                }`}
              >
                <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                <span className="hidden lg:inline">{tab.label}</span>
                <span className="hidden sm:inline lg:hidden">{tab.short}</span>
              </button>
            );
          })}
        </nav>

        {/* Live Telemetry Indicator */}
        <div className="hidden xl:flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-xs font-medium">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-400" />
          </span>
          <span>Live Sync</span>
        </div>
      </div>
    </header>
  );
}
