import { useEffect, useRef, useState } from 'react';
import { ArrowLeft, ChevronDown, LockKeyhole } from 'lucide-react';

export default function Navbar({ activeView }) {
  const [expanded, setExpanded] = useState(false);
  const trigger = useRef(null);
  const menuContainer = useRef(null);

  // Always collapse staff menu when view changes
  useEffect(() => {
    setExpanded(false);
  }, [activeView]);

  // Close dropdown reliably on outside pointerdown or Escape (avoids onBlur race on mobile/Safari)
  useEffect(() => {
    if (!expanded) return;

    function handleOutside(event) {
      if (menuContainer.current && !menuContainer.current.contains(event.target)) {
        setExpanded(false);
      }
    }
    function handleKeyDown(event) {
      if (event.key === 'Escape') {
        setExpanded(false);
        trigger.current?.focus();
      }
    }

    document.addEventListener('pointerdown', handleOutside);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('pointerdown', handleOutside);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [expanded]);

  return (
    <header className="sticky top-0 z-50 border-b border-line bg-canvas/95 backdrop-blur-md">
      <div className="page-frame flex min-h-[76px] items-center justify-between gap-3">
        <a
          href="#public"
          onClick={() => setExpanded(false)}
          aria-label="QueueIQ home"
          className="group inline-flex shrink-0 items-center gap-2.5 rounded-lg text-secondary"
        >
          <svg viewBox="0 0 40 40" className="h-9 w-9 rounded-[10px] bg-secondary sm:h-10 sm:w-10" aria-hidden="true">
            <circle cx="19" cy="18" r="8" fill="none" stroke="white" strokeWidth="1.8" />
            <path
              d="m21 21 7 7"
              fill="none"
              stroke="rgb(var(--color-primary))"
              strokeWidth="1.8"
              strokeLinecap="round"
              className="origin-[21px_21px] transition-transform duration-200 ease-editorial group-hover:-rotate-12 group-focus-visible:-rotate-12"
            />
          </svg>
          <span className="font-display text-2xl font-semibold tracking-[-0.05em]">QueueIQ</span>
        </a>

        {activeView === 'public' ? (
          <div ref={menuContainer} className="relative">
            <button
              ref={trigger}
              type="button"
              aria-expanded={expanded}
              aria-controls="staff-links"
              onClick={() => setExpanded((prev) => !prev)}
              className="pill"
            >
              <LockKeyhole size={14} aria-hidden="true" />
              Staff Access
              <ChevronDown
                size={14}
                aria-hidden="true"
                className={`transition-transform duration-200 ease-editorial ${expanded ? 'rotate-180' : ''}`}
              />
            </button>

            <nav
              id="staff-links"
              aria-label="Staff access"
              aria-hidden={!expanded}
              className={`absolute right-0 top-full mt-2 flex origin-top-right gap-2 rounded-2xl border border-line bg-surface p-2 shadow-md transition-[transform,opacity] duration-200 ease-editorial ${
                expanded
                  ? 'pointer-events-auto visible scale-100 opacity-100'
                  : 'pointer-events-none invisible scale-95 opacity-0'
              }`}
            >
              <div className={expanded ? 'animate-scale-in [animation-delay:50ms]' : ''}>
                <a className="pill" href="#operator" tabIndex={expanded ? 0 : -1} onClick={() => setExpanded(false)}>
                  Operator
                </a>
              </div>
              <div className={expanded ? 'animate-scale-in [animation-delay:100ms]' : ''}>
                <a className="pill" href="#admin" tabIndex={expanded ? 0 : -1} onClick={() => setExpanded(false)}>
                  Admin
                </a>
              </div>
            </nav>
          </div>
        ) : (
          <a className="pill" href="#public">
            <ArrowLeft size={15} aria-hidden="true" /> Back to Queue
          </a>
        )}
      </div>
    </header>
  );
}
