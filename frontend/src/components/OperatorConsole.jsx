import React, { useState, useEffect } from 'react';
import {
  loginStaff,
  fetchCounters,
  updateCounterStatus,
  callNextTicket,
  completeTicket,
  skipTicket,
  getPublicDisplay,
} from '../api';
import {
  CheckCircle,
  SkipForward,
  Power,
  Play,
  Clock,
  User,
  AlertCircle,
  LogIn,
  LogOut,
  RefreshCw,
  Shield,
  Sparkles,
  CheckCircle2,
  Users,
  Eye,
  EyeOff,
  Radio,
} from 'lucide-react';

export default function OperatorConsole() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  // Login form state
  const [username, setUsername] = useState('operator1');
  const [password, setPassword] = useState('operator123');
  const [showPass, setShowPass] = useState(false);
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  // Operator workspace state
  const [counters, setCounters] = useState([]);
  const [selectedCounterId, setSelectedCounterId] = useState('');
  const [activeTicket, setActiveTicket] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [servedThisSession, setServedThisSession] = useState(0);
  const [totalWaiting, setTotalWaiting] = useState(0);
  const [actionMessage, setActionMessage] = useState('');
  const [opError, setOpError] = useState('');
  const [busyAction, setBusyAction] = useState(false);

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

  const handleLogout = () => {
    localStorage.removeItem('queueiq_token');
    localStorage.removeItem('queueiq_user');
    setToken('');
    setCurrentUser(null);
    setActiveTicket(null);
  };

  const refreshCounters = async () => {
    try {
      const [list, display] = await Promise.all([
        fetchCounters(),
        getPublicDisplay().catch(() => ({ waiting_summary: {} })),
      ]);
      setCounters(list);
      const waitingSum = Object.values(display.waiting_summary || {}).reduce(
        (acc, v) => acc + (Number(v) || 0),
        0
      );
      setTotalWaiting(waitingSum);
      if (list.length > 0 && !selectedCounterId) {
        setSelectedCounterId(list[0].id.toString());
      }
    } catch (err) {
      setOpError('Could not fetch counters: ' + err.message);
    }
  };

  useEffect(() => {
    if (token) {
      refreshCounters();
      const interval = setInterval(refreshCounters, 3000);
      return () => clearInterval(interval);
    }
  }, [token]);

  useEffect(() => {
    let timer;
    if (activeTicket) {
      timer = setInterval(() => {
        setElapsedSeconds((prev) => prev + 1);
      }, 1000);
    } else {
      setElapsedSeconds(0);
    }
    return () => clearInterval(timer);
  }, [activeTicket]);

  const selectedCounter = counters.find((c) => c.id.toString() === selectedCounterId);
  const isCounterActive = selectedCounter?.status === 'OPEN' || selectedCounter?.status === 'BUSY';

  const handleToggleCounter = async () => {
    if (!selectedCounter) return;
    const targetStatus = isCounterActive ? 'CLOSED' : 'OPEN';
    setOpError('');
    setBusyAction(true);
    try {
      await updateCounterStatus(selectedCounter.id, targetStatus, token);
      await refreshCounters();
      if (targetStatus === 'CLOSED') {
        setActiveTicket(null);
      }
      setActionMessage(`${selectedCounter.name} is now ${targetStatus}.`);
    } catch (err) {
      setOpError('Failed to change counter status: ' + err.message);
    } finally {
      setBusyAction(false);
    }
  };

  const handleCallNext = async () => {
    if (!selectedCounter) return;
    setOpError('');
    setActionMessage('');
    setBusyAction(true);
    try {
      const result = await callNextTicket(selectedCounter.id, token);
      if (result.ticket) {
        setActiveTicket(result.ticket);
        setElapsedSeconds(0);
        setActionMessage(`Summoned ticket ${result.ticket.token_number} to ${selectedCounter.name}`);
      } else {
        setActionMessage('Queue is currently empty for this service.');
      }
      await refreshCounters();
    } catch (err) {
      setOpError(err.message || 'Error calling next ticket');
    } finally {
      setBusyAction(false);
    }
  };

  const handleComplete = async () => {
    if (!activeTicket) return;
    setOpError('');
    setBusyAction(true);
    try {
      await completeTicket(activeTicket.ticket_id, token);
      setActionMessage(`Ticket ${activeTicket.token_number} marked completed.`);
      setServedThisSession((n) => n + 1);
      setActiveTicket(null);
      await refreshCounters();
    } catch (err) {
      setOpError('Failed to complete: ' + err.message);
    } finally {
      setBusyAction(false);
    }
  };

  const handleSkip = async () => {
    if (!activeTicket) return;
    setOpError('');
    setBusyAction(true);
    try {
      await skipTicket(activeTicket.ticket_id, token);
      setActionMessage(`Ticket ${activeTicket.token_number} marked as skipped.`);
      setActiveTicket(null);
      await refreshCounters();
    } catch (err) {
      setOpError('Failed to skip: ' + err.message);
    } finally {
      setBusyAction(false);
    }
  };

  if (!token) {
    return (
      <div className="max-w-md mx-auto py-8 sm:py-14">
        <div className="glass-panel rounded-3xl p-8 space-y-6 relative overflow-hidden">
          <div className="absolute -top-24 -right-24 w-48 h-48 rounded-full bg-indigo-500/20 blur-3xl pointer-events-none" />

          <div className="text-center relative">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-indigo-500/20 to-cyan-500/20 border border-indigo-400/30 text-indigo-300 mx-auto flex items-center justify-center mb-4 shadow-glow-indigo">
              <Shield className="w-7 h-7" />
            </div>
            <h2 className="font-display text-2xl font-extrabold text-white tracking-tight">
              Operator Command Sign In
            </h2>
            <p className="text-xs text-slate-400 mt-1.5">
              Authenticate with staff credentials to operate service counters
            </p>
          </div>

          {loginError && (
            <div className="p-3.5 bg-rose-500/10 border border-rose-500/30 text-rose-200 text-xs rounded-xl flex items-center gap-2.5">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{loginError}</span>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-4 py-3 bg-white/[0.04] border border-white/[0.1] rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/30 transition"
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
                  className="w-full px-4 py-3 pr-11 bg-white/[0.04] border border-white/[0.1] rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/30 transition"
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
              className="w-full py-3.5 bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-cyan-500 text-white font-display font-bold text-sm rounded-xl shadow-glow-indigo transition flex items-center justify-center gap-2 disabled:opacity-50"
            >
              {loading ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <>
                  <LogIn className="w-4 h-4" />
                  Sign In to Console
                </>
              )}
            </button>
          </form>

          <div className="pt-2 border-t border-white/[0.06] text-center">
            <span className="inline-flex items-center gap-1.5 text-xs text-slate-400">
              Demo credentials:
              <code className="px-2 py-0.5 rounded-md bg-white/[0.06] text-indigo-300 font-mono text-[11px]">
                operator1 / operator123
              </code>
            </span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Command Header Bar */}
      <div className="glass-panel rounded-3xl p-5 sm:p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-indigo-500/20 to-violet-500/20 border border-indigo-400/30 text-indigo-300 flex items-center justify-center shrink-0">
            <User className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="font-display text-xl font-extrabold text-white tracking-tight">
                Operator Mission Control
              </h1>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-indigo-500/15 text-indigo-300 border border-indigo-400/25">
                {currentUser?.role || 'staff'}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Signed in as <span className="font-semibold text-slate-200">{currentUser?.username}</span> • FIFO atomic queue dispatch
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-white/[0.03] border border-white/[0.07] text-xs">
            <Users className="w-3.5 h-3.5 text-cyan-400" />
            <span className="text-slate-400">Campus Waiting:</span>
            <span className="font-mono font-bold text-white tabular-nums">{totalWaiting}</span>
          </div>

          <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-white/[0.03] border border-white/[0.07] text-xs">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span className="text-slate-400">Served:</span>
            <span className="font-mono font-bold text-emerald-300 tabular-nums">{servedThisSession}</span>
          </div>

          <select
            value={selectedCounterId}
            onChange={(e) => {
              setSelectedCounterId(e.target.value);
              setActiveTicket(null);
            }}
            className="px-3.5 py-2 bg-[#0D121F] border border-white/[0.12] rounded-xl text-xs sm:text-sm font-semibold text-white focus:outline-none focus:border-indigo-400 transition"
          >
            {counters.map((c) => (
              <option key={c.id} value={c.id} className="bg-[#0D121F] text-white">
                {c.name} ({c.status})
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={handleLogout}
            className="p-2.5 text-slate-400 hover:text-rose-300 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/25 rounded-xl transition"
            title="Sign Out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Notifications */}
      {opError && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-2xl flex items-center gap-3 text-rose-200 text-sm">
          <AlertCircle className="w-5 h-5 text-rose-400 shrink-0" />
          <span>{opError}</span>
        </div>
      )}

      {actionMessage && (
        <div className="p-4 bg-indigo-500/15 border border-indigo-400/30 rounded-2xl flex items-center gap-3 text-indigo-200 text-sm font-medium">
          <Sparkles className="w-4 h-4 text-indigo-300 shrink-0" />
          <span>{actionMessage}</span>
        </div>
      )}

      {/* 3-Column Desk Controls */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Desk Power & Status Card */}
        <div className="glass-panel rounded-3xl p-6 flex flex-col justify-between gap-5">
          <div>
            <span className="text-[11px] font-bold uppercase tracking-widest text-slate-500">
              Desk Telemetry
            </span>
            <h2 className="font-display text-xl font-bold text-white mt-2 truncate">
              {selectedCounter?.name || 'Select Counter'}
            </h2>
            <div className="inline-flex items-center gap-2 mt-2.5 px-3 py-1 rounded-full bg-white/[0.04] border border-white/[0.08]">
              <span
                className={`w-2.5 h-2.5 rounded-full ${
                  selectedCounter?.status === 'OPEN'
                    ? 'bg-emerald-400 shadow-[0_0_10px_#34d399]'
                    : selectedCounter?.status === 'BUSY'
                    ? 'bg-amber-400 animate-ping'
                    : 'bg-rose-500'
                }`}
              />
              <span
                className={`text-xs font-bold uppercase tracking-wider ${
                  selectedCounter?.status === 'OPEN'
                    ? 'text-emerald-300'
                    : selectedCounter?.status === 'BUSY'
                    ? 'text-amber-300'
                    : 'text-rose-300'
                }`}
              >
                {selectedCounter?.status || 'OFFLINE'}
              </span>
            </div>
          </div>

          <button
            type="button"
            disabled={busyAction || !selectedCounter}
            onClick={handleToggleCounter}
            className={`w-full py-3.5 px-4 rounded-2xl font-semibold text-sm flex items-center justify-center gap-2 transition disabled:opacity-50 ${
              isCounterActive
                ? 'bg-rose-500/15 text-rose-300 hover:bg-rose-500/25 border border-rose-500/30'
                : 'bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white shadow-glow-emerald'
            }`}
          >
            <Power className="w-4 h-4" />
            {isCounterActive ? 'Close Counter' : 'Open Counter'}
          </button>
        </div>

        {/* Call Next Student Card */}
        <div className="glass-panel rounded-3xl p-6 flex flex-col justify-between gap-5 relative overflow-hidden">
          <div className="absolute -bottom-16 -right-16 w-40 h-40 rounded-full bg-indigo-500/15 blur-2xl pointer-events-none" />
          <div className="relative">
            <span className="text-[11px] font-bold uppercase tracking-widest text-slate-500">
              Queue Dispatch
            </span>
            <p className="text-sm text-slate-300 mt-2 leading-relaxed">
              Summon the next waiting student in strict atomic FIFO order.
            </p>
          </div>

          <button
            type="button"
            onClick={handleCallNext}
            disabled={busyAction || selectedCounter?.status !== 'OPEN'}
            className="relative w-full py-4 px-5 rounded-2xl bg-gradient-to-r from-indigo-600 via-violet-600 to-indigo-600 hover:from-indigo-500 hover:via-violet-500 hover:to-cyan-500 text-white font-display font-bold text-base shadow-glow-indigo transition disabled:opacity-35 disabled:cursor-not-allowed flex items-center justify-center gap-2.5"
          >
            <Play className="w-5 h-5 fill-white" />
            Call Next Student
          </button>
        </div>

        {/* Precision Chronometer Card */}
        <div className="glass-panel rounded-3xl p-6 flex flex-col justify-between gap-4">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold uppercase tracking-widest text-slate-500">
              Service Chronometer
            </span>
            {activeTicket && (
              <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase text-cyan-300">
                <Radio className="w-3 h-3 animate-pulse" />
                Recording
              </span>
            )}
          </div>

          <div className="flex items-baseline gap-3">
            <Clock className={`w-6 h-6 ${activeTicket ? 'text-cyan-400' : 'text-slate-600'}`} />
            <span
              className={`font-mono text-5xl font-extrabold tracking-tight tabular-nums ${
                activeTicket ? 'text-white' : 'text-slate-600'
              }`}
            >
              {String(Math.floor(elapsedSeconds / 60)).padStart(2, '0')}:
              {String(elapsedSeconds % 60).padStart(2, '0')}
            </span>
          </div>

          <p className="text-xs text-slate-500">
            Feeds real-time service duration into QueueIQ adaptive wait predictions.
          </p>
        </div>
      </div>

      {/* Currently Serving Spotlight Stage */}
      <div className="glass-panel rounded-3xl p-6 sm:p-8">
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400">
            Currently Serving Spotlight
          </h3>
          {activeTicket && (
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/25">
              In Progress
            </span>
          )}
        </div>

        {activeTicket ? (
          <div className="relative overflow-hidden rounded-2xl p-6 sm:p-8 bg-gradient-to-br from-indigo-950/80 via-[#0F172A] to-slate-900 border border-indigo-400/30 shadow-glow-indigo flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div>
              <span className="text-xs font-bold uppercase tracking-widest text-indigo-300">
                Active Token
              </span>
              <div className="font-mono text-6xl sm:text-7xl font-extrabold text-white tracking-tight mt-1 tabular-nums">
                {activeTicket.token_number}
              </div>
              <p className="text-xs text-slate-400 mt-2 font-mono">
                Summoned at {new Date(activeTicket.called_at).toLocaleTimeString()}
              </p>
            </div>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 w-full md:w-auto">
              <button
                type="button"
                disabled={busyAction}
                onClick={handleComplete}
                className="py-3.5 px-7 rounded-2xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-display font-bold text-sm shadow-glow-emerald transition flex items-center justify-center gap-2 disabled:opacity-50"
              >
                <CheckCircle className="w-5 h-5" />
                Complete Service
              </button>
              <button
                type="button"
                disabled={busyAction}
                onClick={handleSkip}
                className="py-3.5 px-6 rounded-2xl bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 border border-amber-500/30 font-display font-bold text-sm transition flex items-center justify-center gap-2 disabled:opacity-50"
              >
                <SkipForward className="w-5 h-5" />
                Skip No-Show
              </button>
            </div>
          </div>
        ) : (
          <div className="text-center py-14 rounded-2xl border border-dashed border-white/[0.12] bg-white/[0.015]">
            <div className="w-12 h-12 rounded-2xl bg-white/[0.04] border border-white/[0.07] text-slate-500 flex items-center justify-center mx-auto mb-3">
              <Users className="w-6 h-6" />
            </div>
            <p className="font-display text-base font-bold text-slate-300">
              Desk Idle — Ready for Next Student
            </p>
            <p className="text-xs text-slate-500 mt-1">
              Ensure your counter is <span className="text-emerald-400 font-semibold">OPEN</span> and click{' '}
              <span className="text-indigo-300 font-semibold">Call Next Student</span> to begin serving.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
