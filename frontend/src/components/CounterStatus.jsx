const counterColors = {
  OPEN: 'bg-secondary text-white',
  BUSY: 'bg-accent text-secondary',
  CLOSED: 'bg-primary/25 text-secondary',
};

export default function CounterStatus({ status, showLiveRing = false }) {
  const isLive = showLiveRing && (status === 'OPEN' || status === 'BUSY');

  return (
    <span className={`inline-flex w-fit shrink-0 items-center gap-1.5 rounded-full px-3 py-1 text-[10px] font-bold uppercase tracking-widest ${counterColors[status] ?? 'bg-canvas text-muted'}`}>
      {isLive && (
        <span aria-hidden="true" className={`animate-live-ring size-1.5 rounded-full ${status === 'OPEN' ? 'bg-accent [--live-ring-color:var(--color-accent)]' : 'bg-secondary'}`} />
      )}
      {status ?? 'No desk selected'}
    </span>
  );
}
