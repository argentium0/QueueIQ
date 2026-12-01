const counterColors = {
  OPEN: 'bg-secondary text-white',
  BUSY: 'bg-accent text-secondary',
  CLOSED: 'bg-primary/25 text-secondary',
};

export default function CounterStatus({ status }) {
  return (
    <span className={`inline-flex w-fit shrink-0 rounded-full px-3 py-1 text-[10px] font-bold uppercase tracking-widest ${counterColors[status] ?? 'bg-canvas text-muted'}`}>
      {status ?? 'No desk selected'}
    </span>
  );
}
