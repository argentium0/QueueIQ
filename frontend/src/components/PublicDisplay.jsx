import React, { useState, useEffect, useRef } from 'react';
import { getPublicDisplay } from '../api';
import {
  Monitor,
  Volume2,
  Users,
  ShieldCheck,
  Maximize2,
  Minimize2,
  ArrowUpRight,
  Radio,
} from 'lucide-react';

export default function PublicDisplay() {
  const [displayData, setDisplayData] = useState({
    active_calls: [],
    waiting_summary: {},
    timestamp: '',
  });
  const [now, setNow] = useState(() => new Date());
  const [isFullscreen, setIsFullscreen] = useState(false);
  const boardRef = useRef(null);

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    let isMounted = true;
    const load = async () => {
      try {
        const data = await getPublicDisplay();
        if (isMounted) setDisplayData(data);
      } catch (err) {
        console.error('Display poll error:', err);
      }
    };

    load();
    const interval = setInterval(load, 2500);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    const handleFsChange = () => setIsFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener('fullscreenchange', handleFsChange);
    return () => document.removeEventListener('fullscreenchange', handleFsChange);
  }, []);

  const toggleFullscreen = async () => {
    try {
      if (!document.fullscreenElement && boardRef.current) {
        await boardRef.current.requestFullscreen();
      } else if (document.fullscreenElement) {
        await document.exitFullscreen();
      }
    } catch {
      // Ignore fullscreen denial
    }
  };

  const waitingEntries = Object.entries(displayData.waiting_summary || {});
  const maxWaiting = Math.max(1, ...waitingEntries.map(([, c]) => Number(c) || 0));

  return (
    <div
      ref={boardRef}
      className="min-h-[82vh] rounded-[2rem] bg-[#060912] border border-white/[0.09] shadow-2xl p-6 sm:p-10 flex flex-col justify-between relative overflow-hidden"
    >
      {/* Ambient Lounge Glows */}
      <div className="absolute -top-32 -left-32 w-96 h-96 rounded-full bg-indigo-600/15 blur-3xl pointer-events-none" />
      <div className="absolute -bottom-32 -right-32 w-96 h-96 rounded-full bg-emerald-500/10 blur-3xl pointer-events-none" />

      {/* Top Board Header */}
      <div className="relative flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/[0.08] pb-6">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500 via-violet-600 to-cyan-500 flex items-center justify-center shadow-glow-indigo shrink-0">
            <Monitor className="w-7 h-7 text-white" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2.5">
              <h1 className="font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                QueueIQ Calling Board
              </h1>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/25">
                <ShieldCheck className="w-3.5 h-3.5" />
                Zero-PII Lobby Display
              </span>
            </div>
            <p className="text-xs sm:text-sm text-slate-400 mt-0.5">
              Watch for your token number and proceed immediately to the assigned counter
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4 self-end sm:self-center">
          <div className="text-right">
            <div className="font-mono text-3xl sm:text-4xl font-extrabold text-transparent bg-gradient-to-r from-indigo-300 to-cyan-300 bg-clip-text tabular-nums leading-none">
              {now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
            </div>
            <div className="flex items-center justify-end gap-2 mt-1.5 text-[11px] uppercase tracking-widest text-slate-500">
              <Radio className="w-3 h-3 text-emerald-400 animate-pulse" />
              <span>{now.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' })}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={toggleFullscreen}
            title={isFullscreen ? 'Exit Fullscreen' : 'Enter TV Fullscreen Mode'}
            className="p-3 rounded-xl bg-white/[0.04] hover:bg-white/[0.1] border border-white/[0.08] text-slate-300 hover:text-white transition"
          >
            {isFullscreen ? <Minimize2 className="w-5 h-5" /> : <Maximize2 className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {/* Main Active Calling Arena */}
      <div className="relative my-8 flex-1 flex flex-col">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xs font-bold uppercase tracking-[0.2em] text-slate-400 flex items-center gap-2.5">
            <span className="p-1.5 rounded-lg bg-emerald-500/15 border border-emerald-500/30">
              <Volume2 className="w-4 h-4 text-emerald-400" />
            </span>
            Now Calling — Proceed To Counter
          </h2>
          <span className="text-xs font-mono text-slate-500">
            {displayData.active_calls.length} active call{displayData.active_calls.length === 1 ? '' : 's'}
          </span>
        </div>

        {displayData.active_calls.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {displayData.active_calls.map((call, idx) => (
              <div
                key={`${call.token_number}-${idx}`}
                className="group relative rounded-3xl p-7 bg-gradient-to-b from-[#11192E] to-[#0B101D] border border-emerald-400/35 shadow-glow-emerald overflow-hidden flex flex-col justify-between transition-transform duration-300 hover:-translate-y-1"
              >
                <div className="absolute top-0 inset-x-0 h-1 bg-gradient-to-r from-indigo-500 via-cyan-400 to-emerald-400" />

                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-400 truncate">
                    {call.service_name}
                  </span>
                  <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/20 border border-emerald-400/40 text-emerald-300 text-[10px] font-extrabold uppercase tracking-wider shrink-0">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
                    Proceed Now
                  </span>
                </div>

                <div className="my-5">
                  <div className="font-mono text-6xl sm:text-7xl font-extrabold text-white tracking-tight tabular-nums leading-none">
                    {call.token_number}
                  </div>
                </div>

                <div className="pt-4 border-t border-white/[0.08] flex items-center justify-between gap-3">
                  <span className="text-xs uppercase tracking-wider font-semibold text-slate-500">
                    Destination
                  </span>
                  <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-emerald-500/15 border border-emerald-400/30 text-emerald-300 font-display font-bold text-base sm:text-lg">
                    {call.counter_name}
                    <ArrowUpRight className="w-4 h-4" />
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex-1 min-h-[260px] rounded-3xl border border-dashed border-white/[0.1] bg-white/[0.015] flex flex-col items-center justify-center text-center p-8">
            <div className="w-16 h-16 rounded-2xl bg-white/[0.04] border border-white/[0.08] flex items-center justify-center text-slate-500 mb-4">
              <Users className="w-8 h-8 stroke-[1.5]" />
            </div>
            <p className="font-display text-xl font-bold text-slate-300">
              Standing By For Next Call
            </p>
            <p className="text-sm text-slate-500 mt-1.5 max-w-md">
              Called token numbers will flash here instantly as soon as an operator summons the next student.
            </p>
          </div>
        )}
      </div>

      {/* Bottom Service Waiting Queue Summary */}
      <div className="relative border-t border-white/[0.08] pt-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xs font-bold uppercase tracking-[0.2em] text-slate-400">
            Live Queue Depth By Service
          </h3>
          <span className="text-[11px] font-mono text-slate-500">Auto-refreshes every 2.5s</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {waitingEntries.length > 0 ? (
            waitingEntries.map(([serviceName, count]) => {
              const num = Number(count) || 0;
              const pct = num === 0 ? 6 : Math.min(100, Math.round((num / maxWaiting) * 100));
              return (
                <div
                  key={serviceName}
                  className="rounded-2xl p-4 bg-white/[0.03] border border-white/[0.07] space-y-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-xs font-semibold text-slate-300 truncate">{serviceName}</p>
                    <span className="font-mono text-2xl font-extrabold text-white tabular-nums">
                      {num}
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        num > 8
                          ? 'bg-gradient-to-r from-amber-500 to-rose-500'
                          : 'bg-gradient-to-r from-indigo-500 to-cyan-400'
                      }`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })
          ) : (
            <div className="col-span-full text-xs text-slate-500">
              Connecting to live queue telemetry...
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
