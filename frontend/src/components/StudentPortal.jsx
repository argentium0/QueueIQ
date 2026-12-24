import { useState, useEffect, useRef } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import {
  fetchServices,
  joinQueue,
  getTicketStatus,
  cancelTicket,
} from '../api';
import { poll } from '../poll';
import {
  QrCode,
  AlertCircle,
  Bell,
  RefreshCw,
  ArrowRight,
  FileCheck2,
  CreditCard,
  Layers,
  Copy,
  Check,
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
      subtitle: 'Transcripts, records and official documents',
    };
  }
  if (lower.includes('fee') || lower.includes('financ') || lower.includes('challan')) {
    return {
      icon: CreditCard,
      subtitle: 'Payments, records and receipts',
    };
  }
  return {
    icon: Layers,
    subtitle: 'Help with general enquiries',
  };
}

const terminalStatuses = ['COMPLETED', 'CANCELLED', 'SKIPPED'];
const storageKey = 'queueiq_student_ref';

function playTurnChime(ctx) {
  if (ctx?.state !== 'running') return;
  [587.33, 880].forEach((freq, i) => {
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
}

export default function StudentPortal({ waitingSummary }) {
  const [services, setServices] = useState([]);
  const [selectedService, setSelectedService] = useState('');
  const [ticketRef, setTicketRef] = useState(() => localStorage.getItem(storageKey) || '');
  const [ticketData, setTicketData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [servicesLoading, setServicesLoading] = useState(true);
  const [serviceAttempt, setServiceAttempt] = useState(0);
  const [servicesError, setServicesError] = useState(false);
  const [error, setError] = useState('');
  const [ticketError, setTicketError] = useState('');
  const shareDialog = useRef(null);
  const [copiedUrl, setCopiedUrl] = useState(false);
  const [linkCopyFailed, setLinkCopyFailed] = useState(false);
  const [copiedRef, setCopiedRef] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(false);
  const [cancelling, setCancelling] = useState(false);
  const [confirmingCancel, setConfirmingCancel] = useState(false);
  const audio = useRef(null);
  const prevStatusRef = useRef(null);

  // Load available services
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
      .catch(() => {
        if (mounted) setServicesError(true);
      })
      .finally(() => {
        if (mounted) setServicesLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [serviceAttempt]);

  useEffect(() => () => {
    audio.current?.close().catch(() => {});
    audio.current = null;
  }, []);

  // Poll ticket status if active ticket reference exists
  useEffect(() => {
    if (!ticketRef || cancelling) return;
    return poll(async (signal) => {
      try {
        const data = await getTicketStatus(ticketRef, signal);
        if (signal.aborted) return;
        if (data.status === 'CALLED' && prevStatusRef.current !== 'CALLED') {
          playTurnChime(audio.current);
        }
        prevStatusRef.current = data.status;
        setTicketData(data);
        setTicketError('');
        return !terminalStatuses.includes(data.status);
      } catch (error) {
        if (signal.aborted) return;
        if (error.status === 404) {
          clearTicket();
          setError('Your saved ticket could not be found. You can get a new token.');
          return false;
        }
        setTicketError('We could not update your ticket. Retrying automatically.');
      }
    }, 2500);
  }, [ticketRef, cancelling]);

  const handleJoinQueue = async (e) => {
    e.preventDefault();
    if (!selectedService || loading) return;

    setLoading(true);
    setError('');
    try {
      const result = await joinQueue(parseInt(selectedService, 10));
      localStorage.setItem(storageKey, result.private_reference);
      prevStatusRef.current = result.status;
      setTicketData({ ...result, service_name: services.find((service) => String(service.id) === selectedService)?.name });
      setTicketRef(result.private_reference);
    } catch {
      setError('We could not get a token. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    if (cancelling) return;
    setCancelling(true);
    setConfirmingCancel(false);
    setError('');
    try {
      await cancelTicket(ticketRef);
      clearTicket();
    } catch {
      setError('We could not cancel your ticket. Please try again.');
    } finally {
      setCancelling(false);
    }
  };

  function openShareDialog() {
    if (shareDialog.current && !shareDialog.current.open) {
      shareDialog.current.showModal();
    }
  }

  function clearTicket() {
    if (localStorage.getItem(storageKey) === ticketRef) localStorage.removeItem(storageKey);
    setTicketRef('');
    setTicketData(null);
    setTicketError('');
    setError('');
    setConfirmingCancel(false);
    prevStatusRef.current = null;
  }

  async function toggleSound() {
    if (audio.current) {
      const context = audio.current;
      audio.current = null;
      setSoundEnabled(false);
      await context.close().catch(() => {});
      return;
    }

    let context;
    try {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      context = new AudioContext();
      audio.current = context;
      await context.resume();
      if (audio.current === context) setSoundEnabled(true);
    } catch {
      if (audio.current === context) audio.current = null;
      context?.close().catch(() => {});
      setError('The turn chime is unavailable on this device.');
    }
  }

  const copyToClipboard = async (text, type) => {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      if (type === 'url') setLinkCopyFailed(true);
      else setError('Could not copy the ticket reference.');
      return;
    }
    if (type === 'url') {
      setLinkCopyFailed(false);
      setCopiedUrl(true);
      setTimeout(() => setCopiedUrl(false), 2000);
    } else {
      setCopiedRef(true);
      setTimeout(() => setCopiedRef(false), 2000);
    }
  };

  const status = ticketData?.status;
  const isCalled = status === 'CALLED';
  const isTerminal = terminalStatuses.includes(status);
  const currentStep = isCalled || status === 'COMPLETED' ? 2 : status === 'WAITING' ? 1 : 0;
  const statusLabel = {
    WAITING: 'Waiting', CALLED: 'Your turn', COMPLETED: 'Complete', CANCELLED: 'Cancelled', SKIPPED: 'Skipped',
  }[status] ?? 'Checking ticket';
  const ahead = isCalled ? 0 : status === 'WAITING' && ticketData.position != null
    ? Math.max(0, ticketData.position - 1)
    : '\u2014';
  const wait = isCalled ? 'Now' : status === 'WAITING' && ticketData.estimated_wait_minutes != null
    ? `~${ticketData.estimated_wait_minutes} min`
    : '\u2014';
  const publicUrl = new URL('#public', window.location.href).href;

  return (
    <section className="min-w-0 lg:col-span-5" aria-labelledby="portal-heading">
      <div className="mb-6 sm:mb-8">
        <p className="eyebrow flex items-center gap-2.5 text-secondary">
          <span className="h-1.5 w-5 rounded-full bg-primary" aria-hidden="true" />
          Student Check-In System
        </p>
        <h1 id="portal-heading" className="mt-3 font-display text-[clamp(2.65rem,5vw,4.25rem)] font-medium leading-[1.02] tracking-[-0.055em] text-secondary">
          {ticketRef ? 'Digital Concierge Pass' : 'Skip the physical line.'}
        </h1>
        {!ticketRef && <p className="mt-3 text-base text-muted">Take a digital token and come to the counter when called.</p>}
      </div>

      {(error || ticketError) && (
        <p role="alert" className="mb-4 flex items-start gap-2 rounded-xl border border-line bg-primary/[0.12] p-4 text-sm text-ink">
          <AlertCircle size={17} aria-hidden="true" className="shrink-0" />{error || ticketError}
        </p>
      )}

      {!ticketRef ? (
        <div key="check-in" className="panel animate-reveal rounded-[1.5rem] p-6 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 id="service-heading" className="font-display text-2xl font-medium text-secondary">Choose a service</h2>
            <button type="button" className="pill" onClick={openShareDialog}>
              <QrCode size={15} aria-hidden="true" /> Share QR
            </button>
          </div>
          <form onSubmit={handleJoinQueue} className="mt-5 space-y-5">
            <fieldset aria-labelledby="service-heading" disabled={loading} className="min-w-0 space-y-2.5">
              {servicesLoading && <p role="status" className="py-3 text-sm text-muted">Loading services&hellip;</p>}
              {!servicesLoading && !servicesError && !services.length && (
                <p className="py-3 text-sm text-muted">There are no services available right now.</p>
              )}
              {services.map((service, index) => {
                const selected = selectedService === String(service.id);
                const { icon: Icon, subtitle } = getServiceMeta(service.name);
                return (
                  <div key={service.id} className="animate-reveal" style={{ animationDelay: `${Math.min(index + 1, 4) * 60}ms` }}>
                    <label className={`service-card relative flex cursor-pointer items-center gap-2.5 rounded-xl border px-3 py-4 transition-transform duration-200 ease-editorial hover:-translate-y-0.5 focus-within:ring-2 focus-within:ring-secondary sm:gap-3 sm:px-4 ${selected ? 'border-secondary bg-primary/[0.12]' : 'border-line bg-surface hover:bg-canvas'}`}>
                      <input
                        type="radio"
                        name="service"
                        value={service.id}
                        checked={selected}
                        onChange={(event) => setSelectedService(event.target.value)}
                        className="sr-only"
                        aria-label={service.name}
                      />
                      <Icon size={19} strokeWidth={1.6} className="hidden shrink-0 text-secondary sm:block" aria-hidden="true" />
                      <span className="min-w-0 flex-1">
                        <span className="block break-words font-bold leading-tight text-ink">{service.name}</span>
                        <span className="mt-1 block text-xs text-muted">{subtitle}</span>
                      </span>
                      <span className="shrink-0 text-right text-xs text-muted">
                        <span className="block font-mono text-sm font-semibold text-secondary">
                          {waitingSummary == null ? '\u2014' : waitingSummary[service.name] ?? 0}
                        </span>
                        waiting
                      </span>
                      <span aria-hidden="true" className={`grid size-5 shrink-0 place-items-center rounded-full border ${selected ? 'border-secondary bg-secondary text-white' : 'border-secondary/40'}`}>
                        {selected && <Check size={12} strokeWidth={3} className="animate-check-in" />}
                      </span>
                    </label>
                  </div>
                );
              })}
            </fieldset>
            {servicesError && (
              <div className="flex flex-wrap items-center gap-3">
                <p role="alert" className="text-sm text-muted">Services could not be loaded.</p>
                <button type="button" className="pill" onClick={() => {
                  setServicesLoading(true);
                  setServicesError(false);
                  setServiceAttempt((attempt) => attempt + 1);
                }}>Retry</button>
              </div>
            )}
            <button type="submit" disabled={loading || !services.length} className="group action flex min-h-12 w-full items-center justify-center gap-2 rounded-full px-5">
              {loading ? <RefreshCw size={17} className="animate-spin" aria-hidden="true" /> : <Ticket size={17} aria-hidden="true" />}
              {loading ? 'Getting your token\u2026' : 'Get Digital Token'}
              {!loading && <ArrowRight size={16} className="text-accent transition-transform duration-200 ease-editorial group-enabled:group-hover:translate-x-0.5 group-hover:text-primary" aria-hidden="true" />}
            </button>
          </form>
        </div>
      ) : (
        <div key={ticketRef} className="animate-reveal space-y-4">
          {isCalled && (
            <div role="alert" className="animate-reveal animate-turn-halo flex items-start gap-3 rounded-2xl border border-secondary/30 bg-accent p-6 text-secondary">
              <Bell size={21} aria-hidden="true" className="mt-0.5 shrink-0" />
              <div>
                <p className="font-display text-xl font-semibold">It&apos;s Your Turn &mdash; Proceed Now</p>
                <p className="mt-1 text-sm">Head to <strong>{ticketData.counter_name || 'your assigned counter'}</strong>.</p>
              </div>
            </div>
          )}

          <div className="panel overflow-hidden rounded-[1.5rem]">
            <div className="bg-secondary p-6 text-white sm:p-8">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <p className="min-w-0 break-words text-xl font-bold text-primary">{ticketData?.service_name || 'Service queue'}</p>
                <p role="status" className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-bold ${isCalled ? 'bg-accent text-secondary' : 'bg-white/15 text-white'}`}>
                  <span aria-hidden="true" className={`size-1.5 rounded-full ${isCalled ? 'animate-live-ring bg-secondary' : 'bg-primary'}`} />
                  {statusLabel}
                </p>
              </div>
              <p aria-label="Token number" className="mt-4 break-all font-mono text-[clamp(2.5rem,7vw,4.75rem)] font-bold leading-none tracking-tight">
                {ticketData?.token_number ? (
                  <span key={`${ticketData.token_number}-${isCalled}`} className={`block ${isTerminal ? '' : 'animate-token-in'}`}>{ticketData.token_number}</span>
                ) : '\u2014'}
              </p>
            </div>

            <div className="space-y-5 p-6 sm:p-8">
              {isTerminal && (
                <p className="text-sm text-muted">
                  {status === 'COMPLETED' ? 'Your visit is complete. Thank you for stopping by.' : 'This ticket is closed. You can get a new token below.'}
                </p>
              )}

              <ol aria-label="Queue progress" className="grid grid-cols-3 gap-2">
                {['Checked In', 'Waiting', 'Your Turn'].map((label, index) => (
                  <li
                    key={label}
                    aria-current={!isTerminal && index === currentStep ? 'step' : undefined}
                    className={`text-xs font-semibold ${index <= currentStep ? 'text-secondary' : 'text-muted'}`}
                  >
                    <span aria-hidden="true" className="mb-2 block h-0.5 bg-line">
                      <span className={`motion-fill block h-full ${index === currentStep ? 'bg-primary' : 'bg-secondary'}`} style={{ '--fill': index <= currentStep ? 1 : 0 }} />
                    </span>
                    {label}
                  </li>
                ))}
              </ol>

              <dl className="grid grid-cols-2 divide-x divide-line border-y border-line py-4">
                <div className="pr-3">
                  <dt className="text-sm text-muted">Ahead of You</dt>
                  <dd className="mt-1 font-mono text-2xl font-semibold text-secondary">{ahead}</dd>
                </div>
                <div className="pl-4">
                  <dt className="text-sm text-muted">Est. Wait Time</dt>
                  <dd className="mt-1 font-mono text-2xl font-semibold text-secondary">{wait}</dd>
                </div>
              </dl>

              <dl className="space-y-2 text-sm">
                <div className="flex justify-between gap-3">
                  <dt className="text-muted">Issued at</dt>
                  <dd className="font-mono text-xs text-ink">
                    {ticketData?.joined_at ? new Date(ticketData.joined_at).toLocaleTimeString() : '\u2014'}
                  </dd>
                </div>
                {ticketData?.counter_name && (
                  <div className="flex justify-between gap-3">
                    <dt className="text-muted">Assigned desk</dt>
                    <dd className="font-semibold text-secondary">{ticketData.counter_name}</dd>
                  </div>
                )}
                <div className="flex items-center justify-between gap-3">
                  <dt className="shrink-0 text-muted">Ticket reference</dt>
                  <dd className="min-w-0">
                    <button
                      type="button"
                      onClick={() => copyToClipboard(ticketRef, 'ref')}
                      className="inline-flex max-w-full items-center gap-1.5 rounded-sm font-mono text-xs text-secondary hover:underline"
                      aria-label={copiedRef ? 'Ticket reference copied' : 'Copy ticket reference'}
                    >
                      <span className="truncate">{ticketRef}</span>
                      {copiedRef ? <Check size={14} aria-hidden="true" className="shrink-0" /> : <Copy size={14} aria-hidden="true" className="shrink-0" />}
                    </button>
                  </dd>
                </div>
              </dl>

              <div className="flex flex-wrap items-center gap-2">
                {status === 'WAITING' && !confirmingCancel && (
                  <button
                    type="button"
                    disabled={cancelling}
                    onClick={() => setConfirmingCancel(true)}
                    className="pill hover:text-rose-800 disabled:opacity-50"
                  >
                    {cancelling ? 'Cancelling…' : 'Cancel Ticket'}
                  </button>
                )}
                {status === 'WAITING' && confirmingCancel && (
                  <>
                    <button
                      type="button"
                      disabled={cancelling}
                      onClick={handleCancel}
                      className="pill border-rose-700/30 bg-primary/30 text-rose-900 hover:bg-primary/50 disabled:opacity-50"
                    >
                      {cancelling ? 'Cancelling…' : 'Confirm Cancel'}
                    </button>
                    <button
                      type="button"
                      disabled={cancelling}
                      onClick={() => setConfirmingCancel(false)}
                      className="pill"
                    >
                      Keep Ticket
                    </button>
                  </>
                )}
                {isTerminal && <button type="button" onClick={clearTicket} className="pill">New Token</button>}
              </div>

              <div className="flex flex-wrap gap-x-5 gap-y-2 border-t border-line pt-4">
                {!isTerminal && <button type="button" className="inline-flex items-center gap-1.5 rounded-sm text-sm font-semibold text-muted hover:text-secondary" aria-pressed={soundEnabled} onClick={toggleSound}>
                  {soundEnabled ? <Volume2 size={15} aria-hidden="true" /> : <VolumeX size={15} aria-hidden="true" />}
                  Turn chime
                </button>}
                <button type="button" className="inline-flex items-center gap-1.5 rounded-sm text-sm font-semibold text-muted hover:text-secondary" onClick={openShareDialog}>
                  <QrCode size={15} aria-hidden="true" /> Share QR
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      <dialog
        ref={shareDialog}
        aria-labelledby="share-heading"
        onClose={() => setLinkCopyFailed(false)}
        onClick={(event) => {
          if (event.target === shareDialog.current) shareDialog.current.close();
        }}
        className="share-dialog panel m-auto w-[calc(100%-2rem)] max-w-sm space-y-5 rounded-3xl p-6 text-center text-ink backdrop:bg-ink/60 sm:p-8"
      >
        <form method="dialog">
          <button type="submit" aria-label="Close share dialog" className="absolute right-4 top-4 rounded-full p-2 text-muted hover:bg-canvas hover:text-ink">
            <X size={17} aria-hidden="true" />
          </button>
        </form>
        <div>
          <h2 id="share-heading" className="font-display text-xl font-semibold text-secondary">Scan to join the queue</h2>
          <p className="mt-1 text-sm text-muted">Open the queue on another device.</p>
        </div>
        <QRCodeSVG value={publicUrl} size={180} className="mx-auto max-w-full" title="Queue check-in link" />
        <button type="button" className="pill mx-auto" onClick={() => copyToClipboard(publicUrl, 'url')}>
          {copiedUrl ? <Check size={15} aria-hidden="true" /> : <Copy size={15} aria-hidden="true" />}
          {copiedUrl ? 'Link copied' : 'Copy link'}
        </button>
        {linkCopyFailed && <p role="status" className="break-all text-xs text-muted">Copy this link manually. {publicUrl}</p>}
      </dialog>
    </section>
  );
}
