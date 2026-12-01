import React, { useState, useEffect } from 'react';
import { loginStaff, fetchAnalytics, fetchCounters } from '../api';
import {
  BarChart3,
  Users,
  Clock,
  CheckCircle2,
  AlertTriangle,
  ShieldAlert,
  RefreshCw,
  LogIn,
  LogOut,
  Sliders,
  XCircle,
  HelpCircle,
  Activity,
  ExternalLink,
  Eye,
  EyeOff,
  Gauge,
  Flame,
} from 'lucide-react';

export default function AdminDashboard() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin123');
  const [showPass, setShowPass] = useState(false);
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  const [analytics, setAnalytics] = useState(null);
  const [counters, setCounters] = useState([]);
  const [error, setError] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    setLoading(true);
    try {
      const data = await loginStaff(username, password);
      localStorage.setItem('queueiq_token', data.access_token);
      localStorage.setItem('queueiq_user', JSON.stringify(data));
      setToken(data.access_token);
      setCurrentUser(data);
    } catch (err) {
      setLoginError(err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const loadData = async () => {
    if (!token) return;
    try {
      const [analyticsData, countersList] = await Promise.all([
        fetchAnalytics(token),
        fetchCounters(),
      ]);
      setAnalytics(analyticsData);
      setCounters(countersList);
      setError('');
    } catch (err) {
      setError('Could not load analytics: ' + err.message);
    }
  };

  useEffect(() => {
    if (token) {
      loadData();
      const interval = setInterval(loadData, 2500);
      return () => clearInterval(interval);
    }
  }, [token]);

  if (!token) {
    return (
      <div className="max-w-md mx-auto py-8 sm:py-14">
        <div className="glass-panel rounded-3xl p-8 space-y-6 relative overflow-hidden">
          <div className="absolute -top-24 -left-24 w-48 h-48 rounded-full bg-cyan-500/20 blur-3xl pointer-events-none" />

          <div className="text-center relative">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500/20 to-cyan-500/20 border border-cyan-400/30 text-cyan-300 mx-auto flex items-center justify-center mb-4 shadow-glow-indigo">
              <BarChart3 className="w-7 h-7" />
            </div>
            <h2 className="font-display text-2xl font-extrabold text-white tracking-tight">
              Admin Intelligence Sign In
            </h2>
            <p className="text-xs text-slate-400 mt-1.5">
              Access QueueIQ SLA analytics &amp; adaptive capacity planning
            </p>
          </div>

          {loginError && (
            <div className="p-3.5 bg-rose-500/10 border border-rose-500/30 text-rose-200 text-xs rounded-xl flex items-center gap-2.5">
              <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{loginError}</span>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Administrator Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-4 py-3 bg-white/[0.04] border border-white/[0.1] rounded-xl text-sm text-white focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/30 transition"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Password
              </label>
              <div className="relative">
                <input
                  type={showPass ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-4 py-3 pr-11 bg-white/[0.04] border border-white/[0.1] rounded-xl text-sm text-white focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/30 transition"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPass((v) => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white transition"
                >
                  {showPass ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3.5 bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 text-white font-display font-bold text-sm rounded-xl shadow-glow-indigo transition flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <>
                  <LogIn className="w-4 h-4" />
                  Sign In as Administrator
                </>
              )}
            </button>
          </form>

          <div className="pt-2 border-t border-white/[0.06] text-center">
            <span className="inline-flex items-center gap-1.5 text-xs text-slate-400">
              Demo credentials:
              <code className="px-2 py-0.5 rounded-md bg-white/[0.06] text-cyan-300 font-mono text-[11px]">
                admin / admin123
              </code>
            </span>
          </div>
        </div>
      </div>
    );
  }

  const completionPct =
    analytics?.total_tickets > 0
      ? Math.round((analytics.completed_tickets / analytics.total_tickets) * 100)
      : 0;

  const threshold = analytics?.congestion_threshold_minutes || 30;
  const clearance = analytics?.estimated_clearance_minutes ?? 0;
  const slaUtilizationPct = Math.min(100, Math.round((clearance / threshold) * 100));

  const peakEntries = analytics?.peak_hours ? Object.entries(analytics.peak_hours) : [];
  const maxPeakCount = Math.max(1, ...peakEntries.map(([, c]) => Number(c) || 0));

  return (
    <div className="space-y-6">
      {/* Executive Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-400/20 text-cyan-300 text-xs font-semibold mb-2.5">
            <Gauge className="w-3.5 h-3.5" />
            Real-Time Operations Telemetry
          </div>
          <h1 className="font-display text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Analytics &amp; Capacity Intelligence
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Live service throughput, SLA clearance forecasting, and automated desk scaling advice
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <span className="inline-flex items-center gap-2 px-3 py-2 rounded-xl bg-emerald-500/10 text-emerald-300 border border-emerald-500/25 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
            Live Sync (2.5s)
          </span>

          <a
            href="/grafana/d/queueiq-live-ops"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-indigo-500/15 hover:bg-indigo-500/25 text-indigo-200 border border-indigo-400/30 text-xs font-semibold transition"
          >
            <Activity className="w-3.5 h-3.5 text-cyan-300" />
            Open Grafana
            <ExternalLink className="w-3 h-3" />
          </a>

          <button
            type="button"
            onClick={() => {
              localStorage.removeItem('queueiq_token');
              localStorage.removeItem('queueiq_user');
              setToken('');
              setCurrentUser(null);
            }}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white/[0.04] hover:bg-rose-500/15 text-slate-300 hover:text-rose-300 border border-white/[0.08] hover:border-rose-500/30 text-xs font-semibold transition"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out {currentUser?.username ? `(${currentUser.username})` : ''}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-2xl flex items-center gap-3 text-rose-200 text-sm">
          <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Adaptive Capacity Recommendation Banner */}
      {analytics?.recommend_additional_counter ? (
        <div className="rounded-3xl p-6 bg-gradient-to-r from-amber-500/15 via-orange-500/10 to-rose-500/10 border border-amber-400/40 shadow-glow-amber flex flex-col sm:flex-row items-start gap-5">
          <div className="p-3.5 rounded-2xl bg-amber-500/20 border border-amber-400/40 text-amber-300 shrink-0">
            <ShieldAlert className="w-7 h-7" />
          </div>
          <div className="flex-1 space-y-2">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="px-2.5 py-0.5 rounded-full bg-amber-500 text-slate-950 text-[11px] font-extrabold uppercase tracking-wider">
                Congestion Alert
              </span>
              <h3 className="font-display text-lg font-bold text-amber-200">
                Additional Service Counter Recommended
              </h3>
            </div>
            <p className="text-sm text-amber-100/90 leading-relaxed">
              Estimated queue clearance time is{' '}
              <span className="font-mono font-bold text-white underline decoration-amber-400">
                {analytics.estimated_clearance_minutes !== null
                  ? `${analytics.estimated_clearance_minutes} minutes`
                  : 'Unavailable (0 active counters)'}
              </span>
              , exceeding the SLA threshold of{' '}
              <span className="font-mono font-bold text-amber-200">{threshold} minutes</span>.
            </p>
            <p className="text-xs text-amber-200/80 font-medium">
              Recommended action: Instruct an operator to open an idle desk in the Operator Console to restore SLA compliance.
            </p>
          </div>
        </div>
      ) : (
        <div className="glass-panel rounded-3xl p-5 border-emerald-500/25 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <div className="p-2.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 shrink-0">
              <CheckCircle2 className="w-5 h-5" />
            </div>
            <div>
              <span className="font-display font-bold text-sm text-emerald-300">
                SLA Capacity Balanced
              </span>
              <p className="text-xs text-slate-400 mt-0.5">
                Estimated clearance ({clearance}m) is comfortably within your {threshold}m target threshold.
              </p>
            </div>
          </div>

          <div className="w-full sm:w-48 space-y-1.5">
            <div className="flex justify-between text-[11px] font-mono text-slate-400">
              <span>SLA Load</span>
              <span className="text-emerald-300 font-bold">{slaUtilizationPct}%</span>
            </div>
            <div className="h-2 rounded-full bg-white/[0.06] overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-cyan-400 transition-all duration-500"
                style={{ width: `${Math.max(4, slaUtilizationPct)}%` }}
              />
            </div>
          </div>
        </div>
      )}

      {/* 4 Primary KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">
        <div className="glass-panel glass-panel-hover rounded-3xl p-5 sm:p-6 relative overflow-hidden">
          <div className="absolute top-0 inset-x-0 h-0.5 bg-gradient-to-r from-indigo-500 to-violet-500" />
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold text-slate-400">Total Tickets</span>
            <div className="p-2 rounded-xl bg-indigo-500/15 text-indigo-300">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <p className="font-mono text-4xl font-extrabold text-white tabular-nums">
            {analytics?.total_tickets ?? '---'}
          </p>
          <p className="mt-2 text-xs text-slate-500">Issued across campus today</p>
        </div>

        <div className="glass-panel glass-panel-hover rounded-3xl p-5 sm:p-6 relative overflow-hidden">
          <div className="absolute top-0 inset-x-0 h-0.5 bg-gradient-to-r from-emerald-500 to-teal-400" />
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold text-slate-400">Completed</span>
            <div className="p-2 rounded-xl bg-emerald-500/15 text-emerald-300">
              <CheckCircle2 className="w-4 h-4" />
            </div>
          </div>
          <div className="flex items-baseline gap-2.5">
            <p className="font-mono text-4xl font-extrabold text-emerald-400 tabular-nums">
              {analytics?.completed_tickets ?? '---'}
            </p>
            <span className="text-xs font-mono font-semibold text-emerald-300/80">
              {completionPct}%
            </span>
          </div>
          <p className="mt-2 text-xs text-slate-500">Served throughput rate</p>
        </div>

        <div className="glass-panel glass-panel-hover rounded-3xl p-5 sm:p-6 relative overflow-hidden">
          <div className="absolute top-0 inset-x-0 h-0.5 bg-gradient-to-r from-amber-500 to-orange-400" />
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold text-slate-400">Waiting Now</span>
            <div className="p-2 rounded-xl bg-amber-500/15 text-amber-300">
              <Clock className="w-4 h-4" />
            </div>
          </div>
          <p className="font-mono text-4xl font-extrabold text-amber-400 tabular-nums">
            {analytics?.waiting_tickets ?? '---'}
          </p>
          <p className="mt-2 text-xs text-slate-500">Active students in line</p>
        </div>

        <div className="glass-panel glass-panel-hover rounded-3xl p-5 sm:p-6 relative overflow-hidden">
          <div className="absolute top-0 inset-x-0 h-0.5 bg-gradient-to-r from-cyan-500 to-sky-400" />
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold text-slate-400">Active Desks</span>
            <div className="p-2 rounded-xl bg-cyan-500/15 text-cyan-300">
              <Sliders className="w-4 h-4" />
            </div>
          </div>
          <p className="font-mono text-4xl font-extrabold text-cyan-300 tabular-nums">
            {analytics?.active_counters ?? '---'}
          </p>
          <p className="mt-2 text-xs text-slate-500">OPEN or BUSY counters</p>
        </div>
      </div>

      {/* Timing Telemetry & Dropoff Analysis */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-3xl p-6 space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
              Service Timing Telemetry
            </h3>
            <Clock className="w-4 h-4 text-indigo-400" />
          </div>

          <div className="space-y-4">
            <div className="flex justify-between items-center p-4 rounded-2xl bg-white/[0.025] border border-white/[0.06]">
              <div>
                <p className="text-sm font-semibold text-slate-200">Average Student Wait Time</p>
                <p className="text-xs text-slate-500">From check-in to counter call</p>
              </div>
              <span className="font-mono text-xl font-extrabold text-white tabular-nums">
                {analytics?.average_wait_minutes ?? 0}m
              </span>
            </div>

            <div className="flex justify-between items-center p-4 rounded-2xl bg-white/[0.025] border border-white/[0.06]">
              <div>
                <p className="text-sm font-semibold text-slate-200">Average Service Duration</p>
                <p className="text-xs text-slate-500">Active desk handling time</p>
              </div>
              <span className="font-mono text-xl font-extrabold text-white tabular-nums">
                {analytics?.average_service_duration_minutes ?? 0}m
              </span>
            </div>

            <div className="flex justify-between items-center p-4 rounded-2xl bg-indigo-500/10 border border-indigo-400/25">
              <div>
                <p className="text-sm font-semibold text-indigo-200">Estimated Queue Clearance</p>
                <p className="text-xs text-indigo-300/70">Dynamic forecast based on active desks</p>
              </div>
              <span className="font-mono text-xl font-extrabold text-cyan-300 tabular-nums">
                {analytics?.estimated_clearance_minutes !== null &&
                analytics?.estimated_clearance_minutes !== undefined
                  ? `${analytics.estimated_clearance_minutes}m`
                  : 'N/A'}
              </span>
            </div>
          </div>
        </div>

        <div className="glass-panel rounded-3xl p-6 space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
              Retention &amp; Dropoff Rates
            </h3>
            <Activity className="w-4 h-4 text-rose-400" />
          </div>

          <div className="space-y-5">
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">
                  <XCircle className="w-4 h-4 text-rose-400" />
                  <span>Cancellation Rate</span>
                </div>
                <span className="font-mono text-lg font-extrabold text-rose-400 tabular-nums">
                  {analytics?.cancellation_rate_percent ?? 0}%
                </span>
              </div>
              <div className="h-2 rounded-full bg-white/[0.06] overflow-hidden">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-rose-600 to-rose-400 transition-all duration-500"
                  style={{ width: `${Math.min(100, analytics?.cancellation_rate_percent ?? 0)}%` }}
                />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">
                  <HelpCircle className="w-4 h-4 text-amber-400" />
                  <span>No-Show / Skip Rate</span>
                </div>
                <span className="font-mono text-lg font-extrabold text-amber-400 tabular-nums">
                  {analytics?.skip_rate_percent ?? 0}%
                </span>
              </div>
              <div className="h-2 rounded-full bg-white/[0.06] overflow-hidden">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-amber-600 to-amber-400 transition-all duration-500"
                  style={{ width: `${Math.min(100, analytics?.skip_rate_percent ?? 0)}%` }}
                />
              </div>
            </div>

            <div className="flex justify-between items-center p-4 rounded-2xl bg-white/[0.025] border border-white/[0.06]">
              <div>
                <p className="text-sm font-semibold text-slate-200">Rolling Duration Baseline</p>
                <p className="text-xs text-slate-500">Used to calibrate student wait ETAs</p>
              </div>
              <span className="font-mono text-xl font-extrabold text-slate-200 tabular-nums">
                {analytics?.recent_service_duration_minutes ?? 5}m
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Live Counter Fleet & Peak Arrival Hours */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-3xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
              Live Counter Fleet
            </h3>
            <span className="text-xs font-mono text-slate-500">{counters.length} total desks</span>
          </div>

          <div className="space-y-2.5">
            {counters.map((c) => (
              <div
                key={c.id}
                className="p-4 rounded-2xl bg-white/[0.025] border border-white/[0.06] flex items-center justify-between gap-3"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className={`w-2.5 h-2.5 rounded-full shrink-0 ${
                      c.status === 'OPEN'
                        ? 'bg-emerald-400 shadow-[0_0_10px_#34d399]'
                        : c.status === 'BUSY'
                        ? 'bg-amber-400 animate-pulse'
                        : 'bg-slate-600'
                    }`}
                  />
                  <div className="min-w-0">
                    <p className="text-sm font-bold text-white truncate">{c.name}</p>
                    <p className="text-[11px] font-mono text-slate-500">Desk ID #{c.id}</p>
                  </div>
                </div>

                <span
                  className={`px-3 py-1 rounded-full text-[11px] font-bold uppercase tracking-wider border shrink-0 ${
                    c.status === 'OPEN'
                      ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                      : c.status === 'BUSY'
                      ? 'bg-amber-500/15 text-amber-300 border-amber-500/30'
                      : 'bg-white/[0.04] text-slate-400 border-white/[0.08]'
                  }`}
                >
                  {c.status}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-panel rounded-3xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
              Hourly Arrivals (Peak Traffic)
            </h3>
            <Flame className="w-4 h-4 text-amber-400" />
          </div>

          {peakEntries.length > 0 ? (
            <div className="space-y-3 pt-1">
              {peakEntries.map(([hour, count]) => {
                const num = Number(count) || 0;
                const pct = Math.max(6, Math.round((num / maxPeakCount) * 100));
                const isPeak = num === maxPeakCount && num > 0;
                return (
                  <div key={hour} className="flex items-center gap-3">
                    <span className="w-14 text-xs font-mono text-slate-400 tabular-nums shrink-0">
                      {hour}
                    </span>
                    <div className="flex-1 h-5 rounded-full bg-white/[0.05] overflow-hidden p-0.5">
                      <div
                        className={`h-full rounded-full transition-all duration-700 ${
                          isPeak
                            ? 'bg-gradient-to-r from-indigo-500 via-violet-500 to-cyan-400'
                            : 'bg-indigo-500/60'
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span
                      className={`w-10 text-right font-mono text-xs font-bold tabular-nums ${
                        isPeak ? 'text-cyan-300' : 'text-slate-300'
                      }`}
                    >
                      {num}
                    </span>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="h-44 rounded-2xl border border-dashed border-white/[0.08] flex flex-col items-center justify-center text-slate-500 text-sm">
              <BarChart3 className="w-8 h-8 mb-2 stroke-1" />
              No ticket arrival history recorded yet.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
