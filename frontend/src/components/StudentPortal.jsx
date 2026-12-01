import React, { useState, useEffect, useRef } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import {
  fetchServices,
  joinQueue,
  getTicketStatus,
  cancelTicket,
  getPublicDisplay,
} from '../api';
import {
  Clock,
  Users,
  QrCode,
  AlertCircle,
  CheckCircle2,
  Bell,
  XCircle,
  RefreshCw,
  ArrowRight,
  Sparkles,
  FileCheck2,
  CreditCard,
  Layers,
  Copy,
  Check,
  ShieldCheck,
  Ticket,
  Volume2,
  VolumeX,
  X,
} from 'lucide-react';

function getServiceMeta(name = '') {
  const lower = name.toLowerCase();
  if (lower.includes('document') || lower.includes('verif')) {
    return {
      icon: FileCheck2,
      subtitle: 'Transcripts, degrees, clearance & official stamps',
      accent: 'from-indigo-500/20 to-violet-500/20 text-indigo-300 border-indigo-400/25',
    };
  }
  if (lower.includes('fee') || lower.includes('financ') || lower.includes('challan')) {
    return {
      icon: CreditCard,
      subtitle: 'Tuition vouchers, installment plans & receipts',
      accent: 'from-cyan-500/20 to-sky-500/20 text-cyan-300 border-cyan-400/25',
    };
  }
  return {
    icon: Layers,
    subtitle: 'General student services & academic desk support',
    accent: 'from-emerald-500/20 to-teal-500/20 text-emerald-300 border-emerald-400/25',
  };
}

function playTurnChime() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const notes = [587.33, 880]; // D5 -> A5 gentle chime
    notes.forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, ctx.currentTime + i * 0.18);
      gain.gain.setValueAtTime(0.001, ctx.currentTime + i * 0.18);
      gain.gain.exponentialRampToValueAtTime(0.12, ctx.currentTime + i * 0.18 + 0.04);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + i * 0.18 + 0.45);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime + i * 0.18);
      osc.stop(ctx.currentTime + i * 0.18 + 0.5);
    });
  } catch {
    // Ignore autoplay blocks
  }
}

export default function StudentPortal() {
  const [services, setServices] = useState([]);
  const [waitingSummary, setWaitingSummary] = useState({});
  const [activeCallsCount, setActiveCallsCount] = useState(0);
  const [selectedService, setSelectedService] = useState('');
  const [ticketRef, setTicketRef] = useState(() => localStorage.getItem('queueiq_student_ref') || '');
  const [ticketData, setTicketData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [servicesLoading, setServicesLoading] = useState(true);
  const [error, setError] = useState('');
  const [showQrModal, setShowQrModal] = useState(false);
  const [copiedUrl, setCopiedUrl] = useState(false);
  const [copiedRef, setCopiedRef] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(true);
  const prevStatusRef = useRef(null);

  // Load available services + live summary
  useEffect(() => {
    let mounted = true;
    fetchServices()
      .then((data) => {
        if (!mounted) return;
        setServices(data);
        if (data.length > 0) {
          setSelectedService((prev) => prev || data[0].id.toString());
        }
      })
      .catch((err) => {
        if (mounted) setError('Unable to load services: ' + err.message);
      })
      .finally(() => {
        if (mounted) setServicesLoading(false);
      });

    const loadSummary = async () => {
      try {
        const display = await getPublicDisplay();
        if (mounted) {
          setWaitingSummary(display.waiting_summary || {});
          setActiveCallsCount((display.active_calls || []).length);
        }
      } catch {
        // Non-blocking telemetry
      }
    };
    loadSummary();
    const sumInterval = setInterval(loadSummary, 5000);
    return () => {
      mounted = false;
      clearInterval(sumInterval);
    };
  }, []);

  // Poll ticket status if active ticket reference exists
  useEffect(() => {
    if (!ticketRef) return;

    let isMounted = true;
    const fetchStatus = async () => {
      try {
        const data = await getTicketStatus(ticketRef);
        if (isMounted) {
          if (data.status === 'CALLED' && prevStatusRef.current !== 'CALLED' && soundEnabled) {
            playTurnChime();
          }
          prevStatusRef.current = data.status;
          setTicketData(data);
          setError('');
        }
      } catch (err) {
        if (isMounted) {
          setError('Ticket status error: ' + err.message);
        }
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2500);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [ticketRef, soundEnabled]);

  const handleJoinQueue = async (e) => {
    e.preventDefault();
    if (!selectedService) return;

    setLoading(true);
    setError('');
    try {
      const result = await joinQueue(parseInt(selectedService, 10));
      localStorage.setItem('queueiq_student_ref', result.private_reference);
      prevStatusRef.current = result.status;
      setTicketData(result);
      setTicketRef(result.private_reference);
    } catch (err) {
      setError(err.message || 'Failed to join queue');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    if (!window.confirm('Are you sure you want to cancel your queue ticket?')) return;
    try {
      await cancelTicket(ticketRef);
      localStorage.removeItem('queueiq_student_ref');
      setTicketRef('');
      setTicketData(null);
      prevStatusRef.current = null;
    } catch (err) {
      setError('Cancellation failed: ' + err.message);
    }
  };

  const handleLeaveSession = () => {
    localStorage.removeItem('queueiq_student_ref');
    setTicketRef('');
    setTicketData(null);
    prevStatusRef.current = null;
  };

  const copyToClipboard = (text, type) => {
    navigator.clipboard?.writeText(text);
    if (type === 'url') {
      setCopiedUrl(true);
      setTimeout(() => setCopiedUrl(false), 2000);
    } else {
      setCopiedRef(true);
      setTimeout(() => setCopiedRef(false), 2000);
    }
  };

  const totalWaiting = Object.values(waitingSummary).reduce((acc, v) => acc + (Number(v) || 0), 0);

  const statusStep = (() => {
    const s = ticketData?.status;
    if (s === 'CALLED' || s === 'COMPLETED') return 3;
    if (s === 'WAITING') return 2;
    return 1;
  })();

  const isTerminal = ['COMPLETED', 'CANCELLED', 'SKIPPED'].includes(ticketData?.status);

  return (
    <div className="max-w-2xl mx-auto">
      {/* Hero Header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-400/20 text-indigo-300 text-xs font-semibold mb-3">
            <Sparkles className="w-3.5 h-3.5" />
            Zero-Wait Campus Check-In
          </div>
          <h1 className="font-display text-3xl sm:text-4xl font-extrabold tracking-tight text-white">
            Student Virtual{' '}
            <span className="bg-gradient-to-r from-indigo-400 via-violet-300 to-cyan-300 bg-clip-text text-transparent">
              Queue
            </span>
          </h1>
          <p className="text-sm text-slate-400 mt-1.5">
            Reserve your digital token remotely and track real-time counter calls.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-end">
          {ticketRef && (
            <button
              type="button"
              onClick={() => setSoundEnabled((v) => !v)}
              title={soundEnabled ? 'Mute turn chime' : 'Enable turn chime'}
              className={`p-2.5 rounded-xl border text-xs font-semibold transition ${
                soundEnabled
                  ? 'bg-white/[0.04] border-white/[0.08] text-slate-300 hover:text-white hover:border-white/20'
                  : 'bg-rose-500/10 border-rose-500/25 text-rose-300'
              }`}
            >
              {soundEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
            </button>
          )}
          <button
            type="button"
            onClick={() => setShowQrModal(true)}
            className="flex items-center gap-2 px-3.5 py-2.5 text-xs font-semibold text-indigo-200 bg-indigo-500/15 hover:bg-indigo-500/25 border border-indigo-400/30 rounded-xl transition shadow-sm"
          >
            <QrCode className="w-4 h-4 text-indigo-300" />
            Share Kiosk QR
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-rose-500/10 border border-rose-500/30 rounded-2xl flex items-center gap-3 text-rose-200 text-sm backdrop-blur-md">
          <AlertCircle className="w-5 h-5 text-rose-400 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Main View: Join Queue Form OR Digital Boarding Pass */}
      {!ticketRef ? (
        <div className="space-y-6">
          {/* Live Campus Pulse Strip */}
          <div className="grid grid-cols-3 gap-3">
            <div className="glass-panel rounded-2xl p-4 flex flex-col justify-between">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Available Services
              </span>
              <div className="flex items-baseline gap-2 mt-1.5">
                <span className="font-mono text-2xl font-bold text-white tabular-nums">
                  {services.length}
                </span>
                <span className="text-xs text-emerald-400 font-medium">online</span>
              </div>
            </div>
            <div className="glass-panel rounded-2xl p-4 flex flex-col justify-between">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                In Queue Now
              </span>
              <div className="flex items-baseline gap-2 mt-1.5">
                <span className="font-mono text-2xl font-bold text-indigo-300 tabular-nums">
                  {totalWaiting}
                </span>
                <span className="text-xs text-slate-400">students</span>
              </div>
            </div>
            <div className="glass-panel rounded-2xl p-4 flex flex-col justify-between">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Serving Now
              </span>
              <div className="flex items-baseline gap-2 mt-1.5">
                <span className="font-mono text-2xl font-bold text-cyan-300 tabular-nums">
                  {activeCallsCount}
                </span>
                <span className="text-xs text-slate-400">desks</span>
              </div>
            </div>
          </div>

          {/* Service Selection Panel */}
          <div className="glass-panel rounded-3xl p-6 sm:p-8">
            <div className="flex items-center justify-between mb-5">
              <div>
                <h2 className="font-display text-lg font-bold text-white">Select Service Counter</h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Choose the department desk you need assistance from
                </p>
              </div>
              <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-emerald-300 bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-1 rounded-full">
                <ShieldCheck className="w-3.5 h-3.5" />
                Zero PII
              </span>
            </div>

            <form onSubmit={handleJoinQueue} className="space-y-6">
              {servicesLoading ? (
                <div className="space-y-3">
                  {[1, 2].map((i) => (
                    <div
                      key={i}
                      className="h-20 rounded-2xl bg-white/[0.04] border border-white/[0.06] animate-pulse"
                    />
                  ))}
                </div>
              ) : (
                <div className="space-y-3">
                  {services.map((svc) => {
                    const isSelected = selectedService === svc.id.toString();
                    const meta = getServiceMeta(svc.name);
                    const SvcIcon = meta.icon;
                    const waitingCount = waitingSummary[svc.name] ?? 0;

                    return (
                      <label
                        key={svc.id}
                        className={`group relative flex items-center justify-between gap-4 p-4 sm:p-5 rounded-2xl border cursor-pointer transition-all duration-200 ${
                          isSelected
                            ? 'border-indigo-400/70 bg-indigo-500/15 shadow-glow-indigo ring-1 ring-indigo-400/30'
                            : 'border-white/[0.08] bg-white/[0.02] hover:bg-white/[0.05] hover:border-white/20'
                        }`}
                      >
                        <input
                          type="radio"
                          name="service"
                          value={svc.id}
                          checked={isSelected}
                          onChange={(e) => setSelectedService(e.target.value)}
                          className="sr-only"
                        />

                        <div className="flex items-center gap-4 min-w-0">
                          <div
                            className={`w-12 h-12 rounded-2xl bg-gradient-to-br border flex items-center justify-center shrink-0 transition-transform duration-200 group-hover:scale-105 ${meta.accent}`}
                          >
                            <SvcIcon className="w-6 h-6" />
                          </div>
                          <div className="min-w-0">
                            <div className="flex items-center gap-2">
                              <span className="font-display font-bold text-base text-white truncate">
                                {svc.name}
                              </span>
                            </div>
                            <p className="text-xs text-slate-400 mt-0.5 truncate">{meta.subtitle}</p>
                          </div>
                        </div>

                        <div className="flex items-center gap-3 shrink-0">
                          <div className="text-right">
                            <span className="block font-mono text-sm font-bold text-slate-200 tabular-nums">
                              {waitingCount}
                            </span>
                            <span className="block text-[10px] uppercase tracking-wider text-slate-500">
                              waiting
                            </span>
                          </div>
                          <div
                            className={`w-5 h-5 rounded-full border-2 flex items-center justify-center transition ${
                              isSelected
                                ? 'border-indigo-400 bg-indigo-500'
                                : 'border-slate-600 bg-transparent'
                            }`}
                          >
                            {isSelected && <Check className="w-3 h-3 text-white stroke-[3]" />}
                          </div>
                        </div>
                      </label>
                    );
                  })}
                </div>
              )}

              <button
                type="submit"
                disabled={loading || services.length === 0}
                className="group relative w-full py-4 px-6 rounded-2xl font-display font-bold text-base text-white bg-gradient-to-r from-indigo-600 via-violet-600 to-indigo-600 hover:from-indigo-500 hover:via-violet-500 hover:to-cyan-500 shadow-glow-indigo transition-all duration-300 disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2.5 overflow-hidden"
              >
                {loading ? (
                  <>
                    <RefreshCw className="w-5 h-5 animate-spin" />
                    Issuing Digital Token...
                  </>
                ) : (
                  <>
                    <Ticket className="w-5 h-5" />
                    <span>Get Queue Token</span>
                    <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
                  </>
                )}
              </button>
            </form>
          </div>
        </div>
      ) : (
        <div className="space-y-6 animate-fade-in-up">
          {/* Turn Alert Banner when CALLED */}
          {ticketData?.status === 'CALLED' && (
            <div className="p-6 rounded-3xl bg-gradient-to-r from-emerald-600 via-emerald-500 to-teal-500 text-white shadow-glow-emerald animate-pulse-glow flex items-center gap-5 border border-emerald-300/40">
              <div className="p-3.5 bg-white/20 backdrop-blur-md rounded-2xl shrink-0">
                <Bell className="w-8 h-8 text-white animate-bounce" />
              </div>
              <div className="min-w-0">
                <span className="inline-block text-[11px] font-bold uppercase tracking-widest text-emerald-100">
                  Now Calling Your Token
                </span>
                <h3 className="font-display text-2xl font-extrabold tracking-tight mt-0.5">
                  It&apos;s Your Turn!
                </h3>
                <p className="text-emerald-50 text-sm mt-1">
                  Please proceed immediately to{' '}
                  <span className="font-bold bg-black/20 px-2.5 py-0.5 rounded-lg">
                    {ticketData.counter_name || 'Assigned Counter'}
                  </span>
                </p>
              </div>
            </div>
          )}

          {/* Terminal Status Banner */}
          {isTerminal && (
            <div
              className={`p-5 rounded-2xl border flex items-center gap-4 ${
                ticketData?.status === 'COMPLETED'
                  ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-200'
                  : 'bg-amber-500/10 border-amber-500/30 text-amber-200'
              }`}
            >
              {ticketData?.status === 'COMPLETED' ? (
                <CheckCircle2 className="w-6 h-6 text-emerald-400 shrink-0" />
              ) : (
                <AlertCircle className="w-6 h-6 text-amber-400 shrink-0" />
              )}
              <div className="text-sm">
                <span className="font-bold">Ticket {ticketData?.status}: </span>
                {ticketData?.status === 'COMPLETED'
                  ? 'Thank you for visiting! Your service session is complete.'
                  : 'This token is no longer active. You can generate a new token anytime.'}
              </div>
            </div>
          )}

          {/* Digital Boarding Pass Card */}
          <div className="glass-panel rounded-3xl overflow-hidden shadow-2xl">
            {/* Pass Top Gradient Section */}
            <div
              className={`relative p-8 text-center overflow-hidden ${
                ticketData?.status === 'CALLED'
                  ? 'bg-gradient-to-br from-emerald-600 via-teal-600 to-cyan-700'
                  : isTerminal
                  ? 'bg-gradient-to-br from-slate-800 via-slate-900 to-slate-950'
                  : 'bg-gradient-to-br from-indigo-600 via-violet-600 to-indigo-800'
              }`}
            >
              <div className="absolute inset-0 opacity-20 bg-[radial-gradient(circle_at_top_right,white,transparent_60%)]" />

              <div className="relative">
                <span className="inline-block text-xs font-bold uppercase tracking-[0.2em] text-white/75">
                  {ticketData?.service_name || 'Campus Service Queue'}
                </span>

                <div className="font-mono text-6xl sm:text-7xl font-extrabold text-white tracking-tight mt-3 drop-shadow-md tabular-nums">
                  {ticketData?.token_number || '---'}
                </div>

                <div className="mt-4 inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-bold uppercase tracking-wider bg-black/25 backdrop-blur-md text-white border border-white/15">
                  <span
                    className={`w-2 h-2 rounded-full ${
                      ticketData?.status === 'CALLED'
                        ? 'bg-emerald-300 animate-ping'
                        : ticketData?.status === 'WAITING'
                        ? 'bg-cyan-300 animate-pulse'
                        : 'bg-slate-400'
                    }`}
                  />
                  <span>{ticketData?.status || 'SYNCING'}</span>
                </div>
              </div>
            </div>

            {/* Perforated Boarding Pass Divider */}
            <div className="relative flex items-center bg-[#0B101C]">
              <div className="w-5 h-10 -ml-2.5 rounded-r-full bg-[#07090F] border-r border-y border-white/[0.08]" />
              <div className="flex-1 border-t-2 border-dashed border-white/[0.12] mx-2" />
              <div className="w-5 h-10 -mr-2.5 rounded-l-full bg-[#07090F] border-l border-y border-white/[0.08]" />
            </div>

            {/* Pass Body */}
            <div className="p-6 sm:p-8 space-y-6">
              {/* 3-Step Live Journey Tracker */}
              <div>
                <div className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-wider mb-2.5">
                  <span className={statusStep >= 1 ? 'text-indigo-300' : 'text-slate-500'}>
                    1. Checked In
                  </span>
                  <span className={statusStep >= 2 ? 'text-cyan-300' : 'text-slate-500'}>
                    2. In Queue
                  </span>
                  <span className={statusStep >= 3 ? 'text-emerald-300' : 'text-slate-500'}>
                    3. Called
                  </span>
                </div>
                <div className="h-2 rounded-full bg-white/[0.06] overflow-hidden p-0.5">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ${
                      ticketData?.status === 'CALLED' || ticketData?.status === 'COMPLETED'
                        ? 'bg-gradient-to-r from-indigo-500 via-cyan-400 to-emerald-400 w-full'
                        : 'bg-gradient-to-r from-indigo-500 to-cyan-400 w-2/3'
                    }`}
                  />
                </div>
              </div>

              {/* Queue Position & Estimated Wait */}
              <div className="grid grid-cols-2 gap-4">
                <div className="p-5 rounded-2xl bg-white/[0.03] border border-white/[0.07] text-center">
                  <div className="flex items-center justify-center gap-1.5 text-slate-400 text-xs font-medium mb-1.5">
                    <Users className="w-3.5 h-3.5 text-indigo-400" />
                    <span>Ahead of You</span>
                  </div>
                  <div className="font-mono text-3xl font-extrabold text-white tabular-nums">
                    {ticketData?.status === 'WAITING'
                      ? Math.max(0, (ticketData?.position || 1) - 1)
                      : 0}
                  </div>
                </div>

                <div className="p-5 rounded-2xl bg-white/[0.03] border border-white/[0.07] text-center">
                  <div className="flex items-center justify-center gap-1.5 text-slate-400 text-xs font-medium mb-1.5">
                    <Clock className="w-3.5 h-3.5 text-cyan-400" />
                    <span>Est. Wait Time</span>
                  </div>
                  <div className="font-mono text-3xl font-extrabold bg-gradient-to-r from-indigo-300 to-cyan-300 bg-clip-text text-transparent tabular-nums">
                    {ticketData?.status === 'CALLED'
                      ? 'NOW'
                      : ticketData?.estimated_wait_minutes !== null &&
                        ticketData?.estimated_wait_minutes !== undefined
                      ? `~${ticketData.estimated_wait_minutes}m`
                      : 'Pending'}
                  </div>
                </div>
              </div>

              {/* Metadata Rows */}
              <div className="rounded-2xl bg-black/25 border border-white/[0.06] divide-y divide-white/[0.06] text-xs">
                <div className="flex justify-between items-center px-4 py-3">
                  <span className="text-slate-400">Issued At</span>
                  <span className="font-mono text-slate-200 tabular-nums">
                    {ticketData?.joined_at
                      ? new Date(ticketData.joined_at).toLocaleTimeString()
                      : '---'}
                  </span>
                </div>

                {ticketData?.counter_name && (
                  <div className="flex justify-between items-center px-4 py-3">
                    <span className="text-slate-400">Assigned Counter</span>
                    <span className="font-semibold text-emerald-300">{ticketData.counter_name}</span>
                  </div>
                )}

                <div className="flex justify-between items-center px-4 py-3 gap-3">
                  <span className="text-slate-400 shrink-0">Private Token Ref</span>
                  <button
                    type="button"
                    onClick={() => copyToClipboard(ticketRef, 'ref')}
                    className="inline-flex items-center gap-1.5 font-mono text-slate-300 hover:text-white transition truncate"
                    title="Copy private reference"
                  >
                    <span className="truncate max-w-[160px]">{ticketRef}</span>
                    {copiedRef ? (
                      <Check className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                    ) : (
                      <Copy className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                    )}
                  </button>
                </div>
              </div>

              {/* Actions */}
              <div className="flex flex-col sm:flex-row gap-3 pt-1">
                {ticketData?.status === 'WAITING' && (
                  <button
                    type="button"
                    onClick={handleCancel}
                    className="flex-1 py-3 px-4 rounded-xl border border-rose-500/30 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 text-sm font-semibold transition flex items-center justify-center gap-2"
                  >
                    <XCircle className="w-4 h-4" />
                    Cancel Ticket
                  </button>
                )}
                <button
                  type="button"
                  onClick={handleLeaveSession}
                  className="flex-1 py-3 px-4 rounded-xl bg-white/[0.06] hover:bg-white/[0.11] border border-white/[0.08] text-slate-200 text-sm font-semibold transition"
                >
                  New Token / Leave
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* QR Share Modal */}
      {showQrModal && (
        <div
          className="fixed inset-0 bg-black/75 backdrop-blur-md z-50 flex items-center justify-center p-4"
          onClick={() => setShowQrModal(false)}
        >
          <div
            className="glass-panel rounded-3xl max-w-sm w-full p-7 text-center space-y-5 relative animate-fade-in-up"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              type="button"
              onClick={() => setShowQrModal(false)}
              className="absolute top-4 right-4 p-2 rounded-xl text-slate-400 hover:text-white hover:bg-white/[0.06] transition"
            >
              <X className="w-4 h-4" />
            </button>

            <div>
              <h3 className="font-display text-xl font-bold text-white">Scan to Join Queue</h3>
              <p className="text-xs text-slate-400 mt-1">
                Point any smartphone camera to open QueueIQ instantly
              </p>
            </div>

            <div className="p-4 bg-white rounded-2xl inline-block shadow-xl">
              <QRCodeSVG value={window.location.href} size={200} />
            </div>

            <div className="flex items-center gap-2 p-2.5 rounded-xl bg-black/30 border border-white/[0.08]">
              <span className="text-[11px] font-mono text-slate-400 truncate flex-1 text-left px-1">
                {window.location.href}
              </span>
              <button
                type="button"
                onClick={() => copyToClipboard(window.location.href, 'url')}
                className="px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition inline-flex items-center gap-1.5 shrink-0"
              >
                {copiedUrl ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedUrl ? 'Copied' : 'Copy'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
