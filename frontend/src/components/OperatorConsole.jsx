import { useCallback, useEffect, useState } from 'react';
import {
  fetchOperatorCounters,
  updateCounterStatus,
  callNextTicket,
  completeTicket,
  skipTicket,
  getPublicDisplay,
} from '../api';
import { ArrowUpRight, Check, LogOut, Power, SkipForward } from 'lucide-react';
import { poll } from '../poll';
import useStaffSession from '../useStaffSession';
import CounterStatus from './CounterStatus';
import StaffSignIn from './StaffSignIn';

const demo = { username: 'operator1', password: 'operator123' };
const allowedRoles = ['operator', 'admin'];
const expiredSession = 'Your session expired. Sign in again.';

export default function OperatorConsole() {
  const { session, signOut, signInProps } = useStaffSession(demo, allowedRoles);

  return session
    ? <OperatorWorkspace session={session} signOut={signOut} />
    : <StaffSignIn {...signInProps} type="operator" title="Operator Desk Sign In" description="Manage your desk and welcome the next visitor." />;
}

function OperatorWorkspace({ session, signOut }) {
  const { token, username } = session;
  const [counters, setCounters] = useState([]);
  const [selectedCounterId, setSelectedCounterId] = useState('');
  const [localActiveTicket, setLocalActiveTicket] = useState(null);
  const [now, setNow] = useState(Date.now);
  const [servedThisSession, setServedThisSession] = useState(0);
  const [totalWaiting, setTotalWaiting] = useState(null);
  const [actionMessage, setActionMessage] = useState('');
  const [actionError, setActionError] = useState('');
  const [workspaceError, setWorkspaceError] = useState('');
  const [workspaceReady, setWorkspaceReady] = useState(false);
  const [busyAction, setBusyAction] = useState(false);

  const syncCounters = useCallback(async (signal) => {
    const list = await fetchOperatorCounters(token, signal);
    if (signal?.aborted) return;
    setCounters(list);
    setSelectedCounterId((current) => (
      list.some((counter) => String(counter.id) === current)
        ? current
        : String(list[0]?.id ?? '')
    ));
    setNow(Date.now());
    setWorkspaceError('');
    setWorkspaceReady(true);
  }, [token]);

  useEffect(() => {
    return poll(async (signal) => {
      try {
        await syncCounters(signal);
      } catch (error) {
        if (signal.aborted) return;
        if (error.status === 401 || error.status === 403) {
          signOut(expiredSession);
          return false;
        }
        setWorkspaceError('Connection interrupted — retrying automatically.');
      }
    }, 3000);
  }, [syncCounters, signOut]);

  useEffect(() => poll(async (signal) => {
    try {
      const display = await getPublicDisplay(signal);
      if (!signal.aborted) {
        setTotalWaiting(Object.values(display.waiting_summary || {}).reduce((total, count) => total + count, 0));
      }
    } catch {
      // Keep last known waiting count on transient hiccup
    }
  }, 3000), []);

  const selectedCounter = counters.find((counter) => String(counter.id) === selectedCounterId);
  const activeTicket = selectedCounter?.active_ticket ?? (
    localActiveTicket && String(localActiveTicket.counter_id) === selectedCounterId
      ? localActiveTicket
      : null
  );
  const calledAt = activeTicket?.called_at;
  const isCounterActive = selectedCounter?.status === 'OPEN' || selectedCounter?.status === 'BUSY';
  const controlsDisabled = busyAction || !workspaceReady;

  useEffect(() => {
    if (!calledAt) return;
    setNow(Date.now());
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, [calledAt]);

  async function runAction(action) {
    if (controlsDisabled) return;
    setActionError('');
    setActionMessage('');
    setBusyAction(true);
    try {
      const msg = await action();
      setActionMessage(msg);
      await syncCounters().catch(() => {});
    } catch (error) {
      if (error.status === 401 || error.status === 403) signOut(expiredSession);
      else setActionError(error.message || 'Action failed. Please try again.');
    } finally {
      setBusyAction(false);
    }
  }

  function handleToggleCounter() {
    if (!selectedCounter || activeTicket) return;
    const targetStatus = isCounterActive ? 'CLOSED' : 'OPEN';
    runAction(async () => {
      await updateCounterStatus(selectedCounter.id, targetStatus, token);
      if (targetStatus === 'CLOSED') setLocalActiveTicket(null);
      return `${selectedCounter.name} is now ${targetStatus}.`;
    });
  }

  function handleCallNext() {
    if (selectedCounter?.status !== 'OPEN' || activeTicket) return;
    runAction(async () => {
      const result = await callNextTicket(selectedCounter.id, token);
      if (result.ticket) {
        setLocalActiveTicket({ ...result.ticket, counter_id: selectedCounter.id });
        return `Called token ${result.ticket.token_number} to ${selectedCounter.name}.`;
      }
      return 'No visitors are waiting for this service.';
    });
  }

  function handleComplete() {
    if (!activeTicket) return;
    runAction(async () => {
      await completeTicket(activeTicket.ticket_id, token);
      setLocalActiveTicket(null);
      setServedThisSession((count) => count + 1);
      return `Ticket ${activeTicket.token_number} completed.`;
    });
  }

  function handleSkip() {
    if (!activeTicket) return;
    runAction(async () => {
      await skipTicket(activeTicket.ticket_id, token);
      setLocalActiveTicket(null);
      return `Ticket ${activeTicket.token_number} marked as skipped.`;
    });
  }

  const elapsedSeconds = calledAt ? Math.max(0, Math.floor((now - Date.parse(calledAt)) / 1000)) : 0;
  const elapsed = `${String(Math.floor(elapsedSeconds / 60)).padStart(2, '0')}:${String(elapsedSeconds % 60).padStart(2, '0')}`;

  const nextVisitorHint = !selectedCounter
    ? 'Select a service desk to manage queue flow.'
    : activeTicket || selectedCounter.status === 'BUSY'
    ? 'Complete or skip the current visitor before calling next.'
    : selectedCounter.status === 'OPEN'
    ? 'Desk is open and ready to summon the next visitor.'
    : 'Open your desk to begin calling waiting visitors.';

  return (
    <div className="mx-auto max-w-5xl space-y-7 sm:space-y-9">
      <header className="animate-reveal border-b border-line pb-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="font-display text-4xl font-medium tracking-tight text-secondary sm:text-5xl">Operator Desk</h1>
            <p className="mt-2 text-sm text-muted">Signed in as <strong className="text-ink">{username}</strong></p>
          </div>
          <button type="button" onClick={() => signOut()} className="pill"><LogOut size={15} aria-hidden="true" /> Sign Out</button>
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
                setActionError('');
                setActionMessage('');
              }}
              className="min-h-10 min-w-0 max-w-[16rem] rounded-xl border border-line bg-surface px-3 py-2 text-sm font-semibold text-ink"
            >
              {counters.length === 0 && <option value="">{workspaceReady ? 'No desks available' : 'Loading desks…'}</option>}
              {counters.map((counter) => <option key={counter.id} value={counter.id}>{counter.name}</option>)}
            </select>
          </div>
          <p className="inline-flex min-h-9 items-center gap-2 rounded-full border border-line bg-surface px-3 text-xs text-muted">
            <span className="size-1.5 rounded-full bg-secondary" aria-hidden="true" />
            Campus waiting <strong className="font-mono text-secondary">{totalWaiting ?? '\u2014'}</strong>
          </p>
          <p className="inline-flex min-h-9 items-center gap-2 rounded-full border border-line bg-surface px-3 text-xs text-muted">
            Served this session <strong className="font-mono text-secondary">{servedThisSession}</strong>
          </p>
        </div>
      </header>

      {(workspaceError || actionError) && (
        <p role="alert" className="rounded-xl border border-line bg-primary/[0.12] p-4 text-sm text-ink">
          {actionError || workspaceError}
        </p>
      )}
      {actionMessage && (
        <p role="status" className="border-l-2 border-secondary pl-3 text-sm text-secondary">
          {actionMessage}
        </p>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        <section className="panel flex animate-reveal flex-col rounded-2xl p-6 [animation-delay:60ms]">
          <h2 className="font-display text-xl font-semibold text-secondary">Desk Status</h2>
          <div className="my-4"><CounterStatus status={selectedCounter?.status} showLiveRing /></div>
          <button
            type="button"
            disabled={controlsDisabled || !selectedCounter || Boolean(activeTicket)}
            onClick={handleToggleCounter}
            className="pill mt-auto self-start disabled:opacity-50"
          >
            <Power size={15} aria-hidden="true" />{isCounterActive ? 'Close Desk' : 'Open Desk'}
          </button>
        </section>

        <section className="panel flex animate-reveal flex-col rounded-2xl p-6 [animation-delay:120ms]">
          <h2 className="font-display text-xl font-semibold text-secondary">Next Visitor</h2>
          <p className="mb-4 mt-2 text-sm text-muted">{nextVisitorHint}</p>
          <button
            type="button"
            disabled={controlsDisabled || Boolean(activeTicket) || selectedCounter?.status !== 'OPEN'}
            onClick={handleCallNext}
            className="action mt-auto inline-flex min-h-11 items-center justify-center gap-2 rounded-full px-4 text-sm"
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

      <section
        key={activeTicket?.ticket_id ?? 'idle'}
        aria-labelledby="active-session"
        className={`rounded-[1.5rem] p-6 sm:p-8 ${activeTicket ? 'animate-token-in bg-secondary text-white' : 'panel text-secondary'}`}
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 id="active-session" className="font-display text-2xl font-medium">Active Session</h2>
          {activeTicket && (
            <span className="rounded-full bg-accent px-3 py-1.5 text-xs font-bold uppercase tracking-widest text-secondary">
              In Service
            </span>
          )}
        </div>
        {activeTicket ? (
          <div className="mt-5 flex flex-wrap items-end justify-between gap-6">
            <p className="min-w-0 break-all font-mono text-[clamp(2.75rem,8vw,5.5rem)] font-bold leading-none tracking-tight">
              {activeTicket.token_number}
            </p>
            <div className="flex flex-wrap gap-2.5">
              <button
                type="button"
                disabled={controlsDisabled}
                onClick={handleComplete}
                className="tactile inline-flex min-h-11 items-center gap-2 rounded-full bg-accent px-5 text-sm font-bold text-secondary hover:bg-white disabled:opacity-50"
              >
                <Check size={16} aria-hidden="true" /> Complete Service
              </button>
              <button
                type="button"
                disabled={controlsDisabled}
                onClick={handleSkip}
                className="tactile inline-flex min-h-11 items-center gap-2 rounded-full border border-primary/60 px-5 text-sm font-bold text-primary hover:bg-primary/15 disabled:opacity-50"
              >
                <SkipForward size={16} aria-hidden="true" /> Skip Visitor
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
