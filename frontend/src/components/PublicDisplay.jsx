import React, { useState, useEffect } from 'react';
import { getPublicDisplay } from '../api';
import { Monitor, Volume2, Users, Clock } from 'lucide-react';

export default function PublicDisplay() {
  const [displayData, setDisplayData] = useState({
    active_calls: [],
    waiting_summary: {},
    timestamp: ''
  });
  const [currentTime, setCurrentTime] = useState(new Date().toLocaleTimeString());

  // Clock timer
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date().toLocaleTimeString());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // Poll display board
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

  return (
    <div className="min-h-[85vh] bg-slate-950 text-white rounded-3xl p-6 sm:p-10 shadow-2xl flex flex-col justify-between border border-slate-800">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-800 pb-6">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-indigo-600 rounded-2xl shadow-lg">
            <Monitor className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-black tracking-tight text-white">QueueIQ Public Calling Board</h1>
            <p className="text-sm text-slate-400">Campus Virtual Service Counters</p>
          </div>
        </div>

        <div className="text-right">
          <span className="text-3xl font-mono font-bold text-indigo-400">{currentTime}</span>
          <p className="text-xs text-slate-500 uppercase tracking-widest mt-1">Live Updates Active</p>
        </div>
      </div>

      {/* Main Calling Grid */}
      <div className="my-8 flex-1">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400 mb-6 flex items-center gap-2">
          <Volume2 className="w-4 h-4 text-emerald-400" />
          Now Calling / Proceed To Counter
        </h2>

        {displayData.active_calls.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {displayData.active_calls.map((call, idx) => (
              <div
                key={idx}
                className="bg-slate-900 border-2 border-indigo-500/40 rounded-2xl p-6 shadow-xl relative overflow-hidden flex flex-col justify-between"
              >
                <div className="absolute top-0 right-0 px-3 py-1 bg-emerald-500 text-slate-950 text-xs font-bold uppercase rounded-bl-xl tracking-wider">
                  Proceed Now
                </div>

                <div>
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                    {call.service_name}
                  </span>
                  <div className="text-6xl font-black text-white tracking-tight my-2">
                    {call.token_number}
                  </div>
                </div>

                <div className="mt-4 pt-4 border-t border-slate-800/80 flex items-center justify-between">
                  <span className="text-sm font-medium text-slate-400">Go to:</span>
                  <span className="text-xl font-bold text-emerald-400">{call.counter_name}</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="h-64 border-2 border-dashed border-slate-800 rounded-3xl flex flex-col items-center justify-center text-slate-600">
            <Users className="w-12 h-12 mb-3 stroke-1" />
            <p className="text-lg font-semibold">No tokens currently being called.</p>
            <p className="text-xs text-slate-500 mt-1">Tokens will appear here immediately when summoned by a counter operator.</p>
          </div>
        )}
      </div>

      {/* Bottom Service Waiting Summary */}
      <div className="border-t border-slate-800 pt-6">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
          Current Service Waiting Summary
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {Object.entries(displayData.waiting_summary).map(([serviceName, count]) => (
            <div key={serviceName} className="bg-slate-900/80 border border-slate-800 rounded-xl p-4">
              <p className="text-xs text-slate-400 truncate">{serviceName}</p>
              <div className="flex items-baseline gap-2 mt-1">
                <span className="text-2xl font-bold text-white">{count}</span>
                <span className="text-xs text-slate-500">waiting</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
