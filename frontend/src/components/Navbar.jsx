import { useRef, useState } from 'react';
import { ArrowLeft, ChevronDown, LockKeyhole } from 'lucide-react';

export default function Navbar({ activeView }) {
  const [expanded, setExpanded] = useState(false);
  const trigger = useRef(null);

  return (
    <header className="relative z-20 border-b border-line bg-canvas">
      <div className="page-frame flex min-h-[76px] items-center justify-between gap-3">
        <a href="#public" aria-label="QueueIQ home" className="group inline-flex shrink-0 items-center gap-2.5 rounded-lg text-secondary">
          <svg viewBox="0 0 40 40" className="h-9 w-9 rounded-[10px] bg-secondary sm:h-10 sm:w-10" aria-hidden="true">
            <circle cx="19" cy="18" r="8" fill="none" stroke="white" strokeWidth="1.8" />
            <path d="m21 21 7 7" fill="none" stroke="rgb(var(--color-primary))" strokeWidth="1.8" strokeLinecap="round" className="origin-[21px_21px] transition-transform duration-200 ease-editorial group-hover:-rotate-12 group-focus-visible:-rotate-12" />
          </svg>
          <span className="font-display text-2xl font-semibold tracking-[-0.05em]">QueueIQ</span>
        </a>

        {activeView === 'public' ? (
          <div
            className="relative"
            onBlur={(event) => {
              if (!event.currentTarget.contains(event.relatedTarget)) setExpanded(false);
            }}
            onKeyDown={(event) => {
              if (event.key === 'Escape' && expanded) {
                setExpanded(false);
                trigger.current?.focus();
              }
            }}
          >
            <button
              ref={trigger}
              type="button"
              aria-expanded={expanded}
              aria-controls="staff-links"
              onClick={() => setExpanded(!expanded)}
              className="pill"
            >
              <LockKeyhole size={14} aria-hidden="true" />
              Staff Access
              <ChevronDown size={14} aria-hidden="true" className={`transition-transform duration-200 ease-editorial ${expanded ? 'rotate-180' : ''}`} />
            </button>
            <nav
              id="staff-links"
              aria-label="Staff access"
              className={`absolute right-0 top-full mt-2 flex origin-top-right gap-2 rounded-2xl border border-line bg-surface p-2 shadow-sm transition-[transform,opacity] duration-200 ease-editorial ${expanded ? 'visible scale-100 opacity-100' : 'invisible scale-95 opacity-0'}`}
            >
              <div className={expanded ? 'animate-scale-in [animation-delay:60ms]' : ''}>
                <a className="pill" href="#operator">Operator</a>
              </div>
              <div className={expanded ? 'animate-scale-in [animation-delay:120ms]' : ''}>
                <a className="pill" href="#admin">Admin</a>
              </div>
            </nav>
          </div>
        ) : (
          <a className="pill" href="#public"><ArrowLeft size={15} aria-hidden="true" /> Back to Queue</a>
        )}
      </div>
    </header>
  );
}
