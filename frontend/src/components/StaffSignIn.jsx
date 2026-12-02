import { useState } from 'react';
import { ChevronDown, Eye, EyeOff, LockKeyhole } from 'lucide-react';

export default function StaffSignIn({ type, title, description, credentials, onUsername, onPassword, onSubmit, busy, error, demo }) {
  const [showPassword, setShowPassword] = useState(false);
  const inputClass = 'mt-1.5 min-h-12 w-full rounded-xl border border-line bg-canvas px-3.5 text-ink focus:border-secondary focus:ring-1 focus:ring-secondary';

  return (
    <section aria-labelledby="staff-sign-in-heading" className="mx-auto max-w-md py-3 sm:py-8">
      <div className="animate-reveal overflow-hidden rounded-[1.5rem] border border-secondary/15 bg-surface [animation-delay:60ms]">
        <div className={`h-1 ${type === 'operator' ? 'bg-primary' : 'bg-secondary'}`} aria-hidden="true" />
        <div className="p-6 sm:p-8">
          <div className="flex items-center gap-2 text-secondary">
            <LockKeyhole size={15} aria-hidden="true" />
            <p className="eyebrow">Staff Access</p>
          </div>
          <h1 id="staff-sign-in-heading" className="mt-3 font-display text-3xl font-medium tracking-tight text-secondary sm:text-4xl">{title}</h1>
          <p className="mt-2 text-sm text-muted">{description}</p>

          {error && <p role="alert" className="mt-5 rounded-lg bg-primary/[0.12] px-3 py-2 text-sm text-ink">{error}</p>}

          <form onSubmit={onSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="staff-username" className="text-sm font-semibold text-ink">Username</label>
              <input id="staff-username" name="username" autoComplete="username" required value={credentials.username} onChange={(event) => onUsername(event.target.value)} className={inputClass} />
            </div>
            <div>
              <label htmlFor="staff-password" className="text-sm font-semibold text-ink">Password</label>
              <div className="relative">
                <input id="staff-password" name="password" required autoComplete="current-password" type={showPassword ? 'text' : 'password'} value={credentials.password} onChange={(event) => onPassword(event.target.value)} className={`${inputClass} pr-12`} />
                <button
                  type="button"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  aria-controls="staff-password"
                  onClick={() => setShowPassword(!showPassword)}
                  className="tactile absolute bottom-1.5 right-1.5 grid size-9 place-items-center rounded-lg text-muted hover:bg-primary/[0.12] hover:text-secondary"
                >
                  {showPassword ? <EyeOff size={17} aria-hidden="true" /> : <Eye size={17} aria-hidden="true" />}
                </button>
              </div>
            </div>
            <button type="submit" disabled={busy} className="action min-h-12 w-full rounded-full px-4">
              {busy ? 'Signing in\u2026' : 'Sign In'}
            </button>
          </form>

          <details className="group mt-6 border-t border-line pt-3 text-xs text-muted">
            <summary className="flex w-fit cursor-pointer list-none items-center gap-1 rounded-sm py-1 font-semibold hover:text-secondary [&::-webkit-details-marker]:hidden">
              <ChevronDown size={13} aria-hidden="true" className="transition-transform duration-200 ease-editorial group-open:rotate-180" /> Demo sign-in
            </summary>
            <p className="mt-1.5">The form comes filled with <span className="font-mono">{demo.username}</span> / <span className="font-mono">{demo.password}</span> for the demo workspace.</p>
          </details>
        </div>
      </div>
    </section>
  );
}
