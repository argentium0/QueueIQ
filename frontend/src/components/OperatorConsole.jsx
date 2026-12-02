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
import { ArrowUpRight, Check, LogOut, Power, SkipForward } from 'lucide-react';
import CounterStatus from './CounterStatus';
import StaffSignIn from './StaffSignIn';

const demo = { username: 'operator1', password: 'operator123' };

export default function OperatorConsole() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  // Login form state
  const [username, setUsername] = useState(demo.username);
  const [password, setPassword] = useState(demo.password);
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
      setSelectedCounterId((current) => list.some((counter) => String(counter.id) === current)
        ? current
        : String(list[0]?.id ?? ''));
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
        setActionMessage(`Called token ${result.ticket.token_number} to ${selectedCounter.name}`);
      } else {
        setActionMessage('No visitors are waiting for this service.');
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
      setActionMessage(`Ticket ${activeTicket.token_number} completed.`);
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
      <StaffSignIn
        type="operator"
        title="Operator Desk Sign In"
        description="Manage your desk and welcome the next visitor."
        credentials={{ username, password }}
        onUsername={setUsername}
        onPassword={setPassword}
        onSubmit={handleLogin}
        busy={loading}
        error={loginError}
        demo={demo}
      />
    );
  }

  const elapsed = `${String(Math.floor(elapsedSeconds / 60)).padStart(2, '0')}:${String(elapsedSeconds % 60).padStart(2, '0')}`;

  return (
    <div className="mx-auto max-w-5xl space-y-7 sm:space-y-9">
      <header className="animate-reveal border-b border-line pb-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="font-display text-4xl font-medium tracking-tight text-secondary sm:text-5xl">Operator Desk</h1>
            <p className="mt-2 text-sm text-muted">Signed in as <strong className="text-ink">{currentUser?.username || 'Operator'}</strong></p>
          </div>
          <button type="button" onClick={handleLogout} className="pill"><LogOut size={15} aria-hidden="true" /> Sign Out</button>
        </div>
        <div className="mt-5 flex flex-wrap items-center gap-3">
          <div className="flex min-w-0 items-center gap-2">
            <label htmlFor="operator-desk" className="text-sm font-semibold text-muted">Desk</label>
            <select
              id="operator-desk"
              value={selectedCounterId}
              disabled={busyAction || counters.length === 0}
              onChange={(event) => {
                setSelectedCounterId(event.target.value);
                setActiveTicket(null);
              }}
              className="min-h-10 min-w-0 max-w-[15rem] rounded-xl border border-line bg-surface px-3 py-2 text-sm font-semibold text-ink"
            >
              {counters.length === 0 && <option value="">No desks available</option>}
              {counters.map((counter) => <option key={counter.id} value={counter.id}>{counter.name}</option>)}
            </select>
          </div>
          <p className="inline-flex min-h-9 items-center gap-2 rounded-full border border-line bg-surface px-3 text-xs text-muted">
            <span className="size-1.5 rounded-full bg-secondary" aria-hidden="true" />
            Campus waiting <strong className="font-mono text-secondary">{totalWaiting}</strong>
          </p>
          <p className="inline-flex min-h-9 items-center gap-2 rounded-full border border-line bg-surface px-3 text-xs text-muted">
            Served this session <strong className="font-mono text-secondary">{servedThisSession}</strong>
          </p>
        </div>
      </header>

      {opError && <p role="alert" className="rounded-xl border border-line bg-primary/[0.12] p-4 text-sm text-ink">{opError}</p>}
      {actionMessage && <p role="status" className="border-l-2 border-secondary pl-3 text-sm text-secondary">{actionMessage}</p>}

      <div className="grid gap-4 md:grid-cols-3">
        <section className="panel flex animate-reveal flex-col rounded-2xl p-6 [animation-delay:60ms]">
          <h2 className="font-display text-xl font-semibold text-secondary">Desk Status</h2>
          <div className="my-4"><CounterStatus status={selectedCounter?.status} showLiveRing /></div>
          <button type="button" disabled={busyAction || !selectedCounter} onClick={handleToggleCounter} className="pill mt-auto self-start disabled:opacity-50">
            <Power size={15} aria-hidden="true" />{isCounterActive ? 'Close Desk' : 'Open Desk'}
          </button>
        </section>

        <section className="panel flex animate-reveal flex-col rounded-2xl p-6 [animation-delay:120ms]">
          <h2 className="font-display text-xl font-semibold text-secondary">Next Visitor</h2>
          <p className="mb-4 mt-2 text-sm text-muted">Open your desk to call the next visitor.</p>
          <button
            type="button"
            disabled={busyAction || selectedCounter?.status !== 'OPEN'}
            onClick={handleCallNext}
            className="tactile mt-auto inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-secondary px-4 text-sm font-bold text-white hover:bg-[#084c2d] disabled:opacity-50"
          >
            <ArrowUpRight size={17} className="text-primary" aria-hidden="true" /> Call Next Visitor
          </button>
        </section>

        <section className="panel animate-reveal rounded-2xl p-6 [animation-delay:180ms]">
          <h2 className="font-display text-xl font-semibold text-secondary">Service Timer</h2>
          <p className="mt-3 font-mono text-4xl font-semibold tabular-nums tracking-tight text-secondary">{elapsed}</p>
          <p className="mt-2 flex items-center gap-2 text-sm text-muted">
            {activeTicket && <span aria-hidden="true" className="animate-live-ring size-1.5 shrink-0 rounded-full bg-secondary [--live-ring-delay:350ms]" />}
            {activeTicket ? 'Service in progress' : 'Starts when you call a visitor'}
          </p>
        </section>
      </div>

      <section key={activeTicket?.token_number ?? 'idle'} aria-labelledby="active-session" className={`rounded-[1.5rem] p-6 sm:p-8 ${activeTicket ? 'animate-token-in bg-secondary text-white' : 'panel text-secondary'}`}>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 id="active-session" className="font-display text-2xl font-medium">Active Session</h2>
          {activeTicket && <span className="rounded-full bg-accent px-3 py-1.5 text-xs font-bold uppercase tracking-widest text-secondary">In Service</span>}
        </div>
        {activeTicket ? (
          <div className="mt-5 flex flex-wrap items-end justify-between gap-6">
            <p className="min-w-0 break-all font-mono text-[clamp(2.75rem,8vw,5.5rem)] font-bold leading-none tracking-tight">{activeTicket.token_number}</p>
            <div className="flex flex-wrap gap-2.5">
              <button type="button" disabled={busyAction} onClick={handleComplete} className="tactile inline-flex min-h-11 items-center gap-2 rounded-full bg-accent px-4 text-sm font-bold text-secondary hover:bg-white disabled:opacity-50">
                <Check size={17} aria-hidden="true" /> Complete Service
              </button>
              <button type="button" disabled={busyAction} onClick={handleSkip} className="tactile inline-flex min-h-11 items-center gap-2 rounded-full border border-primary/50 px-4 text-xl font-bold text-primary hover:bg-primary/15 disabled:opacity-50">
                <SkipForward size={16} aria-hidden="true" /> Skip
              </button>
            </div>
          </div>
        ) : (
          <p className="mt-2 text-sm text-muted">No visitor in service. The next token you call will appear here.</p>
        )}
      </section>
    </div>
  );
}
