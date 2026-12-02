import { useEffect, useRef, useState } from 'react';
import { ArrowUpRight, Maximize2, Minimize2 } from 'lucide-react';

const BUSY_QUEUE_SIZE = 8;

const connectionLabels = {
  live: 'Live now',
  loading: 'Checking for updates',
  unavailable: 'Updates unavailable',
};

export default function PublicDisplay({ display, connection }) {
  const [now, setNow] = useState(() => new Date());
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [fullscreenError, setFullscreenError] = useState(false);
  const board = useRef(null);

  useEffect(() => {
    const timer = window.setInterval(() => setNow(new Date()), 1000);
    const handleFullscreen = () => setIsFullscreen(document.fullscreenElement === board.current);
    document.addEventListener('fullscreenchange', handleFullscreen);
    return () => {
      window.clearInterval(timer);
      document.removeEventListener('fullscreenchange', handleFullscreen);
    };
  }, []);

  async function toggleFullscreen() {
    setFullscreenError(false);
    try {
      if (document.fullscreenElement === board.current) await document.exitFullscreen();
      else await board.current.requestFullscreen();
    } catch {
      setFullscreenError(true);
    }
  }

  const calls = display?.active_calls ?? [];
  const waiting = Object.entries(display?.waiting_summary ?? {});
  // The public summary includes every active service, even when its queue is empty.
  const totalWaiting = waiting.reduce((total, [, count]) => total + count, 0);
  const barScale = Math.max(BUSY_QUEUE_SIZE, ...waiting.map(([, count]) => count));
  const stats = [
    ['Active Calls', connection === 'live' ? calls.length : '\u2014'],
    ['Total Waiting', totalWaiting],
    ['Services Online', waiting.length],
  ];
  const fullscreenLabel = isFullscreen ? 'Exit TV Display' : 'Expand TV Display';
  const showCalls = connection === 'live' && calls.length > 0;

  return (
    <section
      ref={board}
      aria-labelledby="board-heading"
      className="calling-board panel min-w-0 rounded-[1.5rem] p-6 sm:p-8 lg:col-span-7 fullscreen:border-0 fullscreen:bg-canvas"
    >
      <div className="mx-auto max-w-6xl">
        <header className="flex flex-wrap items-start justify-between gap-x-5 gap-y-4 border-b border-line pb-6">
          <div className="min-w-0">
            <p role="status" className="eyebrow flex items-center gap-2 text-secondary">
              <span aria-hidden="true" className={`size-2 rounded-full ${connection === 'live' ? 'animate-live-ring bg-secondary' : 'bg-primary'}`} />
              {connectionLabels[connection]}
            </p>
            <h2 id="board-heading" className="mt-2 font-display text-3xl font-medium leading-tight tracking-tight text-secondary sm:text-4xl">
              Live Queue &amp; Calling Board
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
            <time aria-label="Local time" className="font-mono text-sm font-medium text-muted" dateTime={now.toTimeString().slice(0, 8)}>
              {now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
            </time>
            {document.fullscreenEnabled && (
              <button type="button" onClick={toggleFullscreen} className="pill">
                {isFullscreen ? <Minimize2 size={15} aria-hidden="true" /> : <Maximize2 size={15} aria-hidden="true" />}
                {fullscreenLabel}
              </button>
            )}
          </div>
          {fullscreenError && <p role="status" className="w-full text-sm text-muted">Could not change fullscreen mode.</p>}
        </header>

        <section aria-labelledby="now-calling" className="py-6 sm:py-8">
          <h3 id="now-calling" className="eyebrow text-secondary">Now Calling</h3>
          <div className="mt-4" aria-live="polite">
            {showCalls ? (
              <ul className={`grid gap-3 ${isFullscreen ? 'sm:grid-cols-2 lg:grid-cols-3' : ''}`}>
                {calls.map((call) => (
                  <li key={`${call.token_number}-${call.counter_name}-${call.called_at}`} className="min-w-0 animate-token-in rounded-2xl bg-secondary p-6 text-white sm:p-8">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <p className="min-w-0 break-words text-xl font-bold text-primary">{call.service_name}</p>
                      <span className="rounded-full bg-accent px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest text-secondary">Proceed Now</span>
                    </div>
                    <div className="mt-4 flex flex-wrap items-baseline justify-between gap-x-5 gap-y-3">
                      <p className="break-all font-mono text-4xl font-bold leading-none tracking-tight sm:text-5xl">{call.token_number}</p>
                      <p className="inline-flex min-w-0 items-center gap-2 border-b border-white/40 pb-1 text-base font-bold">
                        <span className="min-w-0 break-words">{call.counter_name}</span>
                        <ArrowUpRight size={16} aria-hidden="true" className="shrink-0" />
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <div className="border-l-2 border-primary py-3 pl-5">
                <p className="font-display text-2xl font-medium text-secondary">
                  {connection === 'live' ? 'No calls right now' : connection === 'loading' ? 'Checking for calls' : 'Calls are temporarily unavailable'}
                </p>
                {connection === 'live' && <p className="mt-1 text-sm text-muted">When your token appears, head to the counter shown.</p>}
              </div>
            )}
          </div>
        </section>

        <section aria-labelledby="queue-overview" className="border-t border-line pt-6 sm:pt-8">
          <h3 id="queue-overview" className="font-display text-2xl font-medium text-secondary">Public Queue Overview</h3>
          <dl className="mt-4 grid grid-cols-3 divide-x divide-line border-y border-line py-4">
            {stats.map(([label, value]) => (
              <div key={label} className="min-w-0 px-2 first:pl-0 sm:px-4">
                <dt className="text-xs font-semibold leading-tight text-muted sm:text-sm">{label}</dt>
                <dd className="mt-1 font-mono text-2xl font-semibold text-secondary">{display ? value : '\u2014'}</dd>
              </div>
            ))}
          </dl>
          {waiting.length > 0 ? (
            <ul className={`mt-5 grid gap-x-10 gap-y-4 ${isFullscreen ? 'sm:grid-cols-2' : ''}`}>
              {waiting.map(([name, count]) => (
                <li key={name} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2">
                  <span className="break-words text-sm font-semibold text-ink">{name}</span>
                  <span className="text-xs text-muted"><span className="font-mono font-semibold text-secondary">{count}</span> waiting</span>
                  <div aria-hidden="true" className="col-span-2 h-1 rounded-full bg-secondary/[0.08]">
                    <div
                      className={`motion-fill h-full rounded-full ${count >= BUSY_QUEUE_SIZE ? 'bg-primary' : 'bg-secondary'}`}
                      style={{ '--fill': count / barScale }}
                    />
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-4 text-sm text-muted">
              {connection === 'live' ? 'No services are online.' : connection === 'loading' ? 'Checking service queues.' : 'Waiting counts are temporarily unavailable.'}
            </p>
          )}
          {display && connection === 'unavailable' && <p className="mt-4 text-sm text-muted">Showing the last available queue counts.</p>}
        </section>
      </div>
    </section>
  );
}
