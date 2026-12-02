import React, { useState, useEffect } from 'react';
import { loginStaff, fetchAnalytics, fetchCounters } from '../api';
import { LogOut } from 'lucide-react';
import CounterStatus from './CounterStatus';
import StaffSignIn from './StaffSignIn';

const demo = { username: 'admin', password: 'admin123' };

export default function AdminDashboard() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  const [username, setUsername] = useState(demo.username);
  const [password, setPassword] = useState(demo.password);
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  const [analytics, setAnalytics] = useState(null);
  const [counters, setCounters] = useState([]);
  const [error, setError] = useState('');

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

  const loadData = async () => {
    if (!token) return;
    try {
      const [analyticsData, countersList] = await Promise.all([
        fetchAnalytics(token),
        fetchCounters(),
      ]);
      setAnalytics(analyticsData);
      setCounters(countersList);
      setError('');
    } catch (err) {
      setError('Could not load analytics: ' + err.message);
    }
  };

  useEffect(() => {
    if (token) {
      loadData();
      const interval = setInterval(loadData, 2500);
      return () => clearInterval(interval);
    }
  }, [token]);

  if (!token) {
    return (
      <StaffSignIn
        type="admin"
        title="Executive Admin Sign In"
        description="Review service performance and plan desk coverage."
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

  const number = (value, unit = '') => value == null ? '\u2014' : `${value}${unit}`;
  const completionRate = analytics?.total_tickets
    ? Math.round((analytics.completed_tickets / analytics.total_tickets) * 100)
    : 0;
  const threshold = analytics?.congestion_threshold_minutes ?? 30;
  const clearance = analytics?.estimated_clearance_minutes;
  const utilization = clearance != null && threshold > 0 ? Math.round(clearance / threshold * 100) : null;
  const peakEntries = Object.entries(analytics?.peak_hours ?? {}).sort(([a], [b]) => a.localeCompare(b));
  const peakCount = Math.max(0, ...peakEntries.map(([, count]) => count));
  const kpis = [
    ['Total Visitors', analytics?.total_tickets],
    ['Completed', analytics?.completed_tickets],
    ['Currently Waiting', analytics?.waiting_tickets],
    ['Active Desks', analytics?.active_counters],
  ];
  const timings = [
    ['Avg Wait', analytics?.average_wait_minutes],
    ['Avg Handling Time', analytics?.average_service_duration_minutes],
    ['Est. Clearance', clearance],
  ];
  const rates = [
    ['Cancellation Rate', analytics?.cancellation_rate_percent, 'bg-primary'],
    ['Skip Rate', analytics?.skip_rate_percent, 'bg-secondary'],
  ];

  function handleLogout() {
    localStorage.removeItem('queueiq_token');
    localStorage.removeItem('queueiq_user');
    setToken('');
    setCurrentUser(null);
    setAnalytics(null);
    setCounters([]);
    setError('');
  }

  return (
    <div className="mx-auto max-w-6xl space-y-7 sm:space-y-9">
      <header className="flex animate-reveal flex-wrap items-start justify-between gap-4 border-b border-line pb-6">
        <div>
          <p className="eyebrow text-secondary">Executive Admin</p>
          <h1 className="mt-2 font-display text-4xl font-medium leading-tight tracking-tight text-secondary sm:text-5xl">
            Operations &amp; Capacity Overview
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <p role="status" className="inline-flex items-center gap-2 text-sm font-semibold text-muted">
            <span className={`size-1.5 rounded-full ${analytics && !error ? 'animate-live-ring bg-secondary' : 'bg-primary'}`} aria-hidden="true" />
            {error ? 'Updates unavailable' : analytics ? 'Live updates' : 'Loading overview'}
          </p>
          <button type="button" onClick={handleLogout} className="pill" title={currentUser?.username ? `Signed in as ${currentUser.username}` : undefined}>
            <LogOut size={15} aria-hidden="true" /> Sign Out
          </button>
        </div>
      </header>

      {error && <p role="alert" className="rounded-xl border border-line bg-primary/[0.12] p-4 text-sm text-ink">{error}</p>}

      {analytics?.recommend_additional_counter ? (
        <section aria-labelledby="capacity-heading" className="animate-reveal rounded-2xl border border-line bg-accent p-6 text-secondary [animation-delay:60ms] sm:p-8">
          <p className="eyebrow inline-flex rounded-full bg-primary px-3 py-1 text-ink">Staffing alert</p>
          <h2 id="capacity-heading" className="mt-3 font-display text-2xl font-semibold">Open another desk</h2>
          <p className="mt-2 text-sm">
            Estimated clearance <strong className="font-mono">{clearance == null ? 'unavailable' : `${clearance} min`}</strong>
            <span aria-hidden="true"> &middot; </span> Target <strong className="font-mono">{threshold} min</strong>
          </p>
          <p className="mt-2 text-sm">{clearance == null ? 'Visitors are waiting and no desks are active. Assign an operator to open a desk.' : 'Assign an available operator to help bring the queue back within target.'}</p>
        </section>
      ) : (
        <section aria-labelledby="capacity-heading" className="panel flex animate-reveal flex-wrap items-center justify-between gap-x-8 gap-y-4 rounded-2xl border-l-4 border-l-secondary p-6 [animation-delay:60ms] sm:p-8">
          <div>
            <h2 id="capacity-heading" className="font-display text-2xl font-semibold text-secondary">
              {analytics ? 'Capacity on track' : 'Capacity overview'}
            </h2>
            <p className="mt-1 text-sm text-muted">
              {!analytics ? 'Staffing guidance will appear when service data is available.' : clearance == null ? 'There are no active desks or visitors waiting.' : `Estimated clearance is ${clearance} min against a ${threshold} min target.`}
            </p>
          </div>
          {utilization != null && (
            <div className="w-full sm:max-w-64">
              <div className="mb-2 flex justify-between gap-2 text-sm text-muted">
                <span>SLA utilization</span><span className="font-mono font-semibold text-secondary">{utilization}%</span>
              </div>
              <div className="h-1.5 rounded-full bg-secondary/10" aria-hidden="true">
                <div className="motion-fill h-full rounded-full bg-secondary" style={{ '--fill': Math.min(100, utilization) / 100 }} />
              </div>
            </div>
          )}
        </section>
      )}

      <dl className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4">
        {kpis.map(([label, value], index) => (
          <div
            key={label}
            className={`panel min-w-0 animate-reveal overflow-hidden rounded-2xl border-t-2 p-4 transition-transform duration-200 ease-editorial hover:-translate-y-0.5 sm:p-6 ${index % 2 === 0 ? 'border-t-secondary' : 'border-t-primary'}`}
            style={{ animationDelay: `${120 + index * 30}ms` }}
          >
            <dt className="text-sm font-semibold text-muted">{label}</dt>
            <dd className="mt-2 break-all font-mono text-3xl font-semibold tracking-tight text-secondary sm:text-4xl">{number(value)}</dd>
            {label === 'Completed' && analytics && <dd className="mt-1.5 text-xs text-muted"><span className="font-mono font-semibold text-secondary">{completionRate}%</span> completion rate</dd>}
          </div>
        ))}
      </dl>

      <div className="grid items-start gap-5 lg:grid-cols-2 lg:gap-6">
        <div className="space-y-5 lg:space-y-6">
          <section className="panel animate-reveal rounded-2xl p-6 [animation-delay:180ms] sm:p-8">
            <h2 className="font-display text-2xl font-semibold text-secondary">Service Timings</h2>
            <dl className="mt-3 divide-y divide-line">
              {timings.map(([label, value]) => (
                <div key={label} className="flex items-baseline justify-between gap-4 py-3">
                  <dt className="text-sm text-muted">{label}</dt>
                  <dd className="shrink-0 font-mono text-lg font-semibold text-secondary">{number(value, ' min')}</dd>
                </div>
              ))}
            </dl>
            {analytics?.recent_service_duration_minutes != null && (
              <p className="mt-2 border-t border-line pt-3 text-xs text-muted">
                Recent handling time <span className="font-mono">{analytics.recent_service_duration_minutes} min</span>
              </p>
            )}
          </section>

          <section className="panel animate-reveal rounded-2xl p-6 [animation-delay:240ms] sm:p-8">
            <h2 className="font-display text-2xl font-semibold text-secondary">Queue Outcomes</h2>
            <dl className="mt-5 space-y-4">
              {rates.map(([label, value, color]) => (
                <div key={label} className="relative flex justify-between gap-4 pb-3">
                  <dt className="text-sm font-semibold text-muted">{label}</dt>
                  <dd className="font-mono text-sm font-semibold text-secondary">
                    {number(value, '%')}
                    <span aria-hidden="true" className="absolute inset-x-0 bottom-0 h-1.5 rounded-full bg-secondary/[0.08]">
                      <span className={`motion-fill block h-full rounded-full ${color}`} style={{ '--fill': Math.min(100, value ?? 0) / 100 }} />
                    </span>
                  </dd>
                </div>
              ))}
            </dl>
          </section>
        </div>

        <div className="space-y-5 lg:space-y-6">
          <section className="panel animate-reveal rounded-2xl p-6 [animation-delay:210ms] sm:p-8">
            <h2 className="font-display text-2xl font-semibold text-secondary">Live Counter Fleet</h2>
            {counters.length > 0 ? (
              <ul className="mt-3 divide-y divide-line">
                {counters.map((counter, index) => (
                  <li key={counter.id} className="flex animate-reveal items-center justify-between gap-3 py-3" style={{ animationDelay: `${Math.min(index, 5) * 60}ms` }}>
                    <span className="min-w-0 break-words text-sm font-semibold text-ink">{counter.name}</span>
                    <CounterStatus status={counter.status} />
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-3 text-sm text-muted">{analytics ? 'No desks are listed.' : 'Desk status is not available yet.'}</p>
            )}
          </section>

          <section className="panel animate-reveal rounded-2xl p-6 [animation-delay:270ms] sm:p-8">
            <h2 className="font-display text-2xl font-semibold text-secondary">Hourly Arrivals</h2>
            {peakEntries.length > 0 ? (
              <>
                <p className="mt-1 text-sm text-muted">Peak traffic is shown in emerald. Hours are in UTC.</p>
                <ul aria-label="Visitor arrivals by hour" className="mt-5 space-y-3">
                  {peakEntries.map(([hour, count]) => {
                    const isPeak = count === peakCount && peakCount > 0;
                    return (
                      <li key={hour} className="grid grid-cols-[3.25rem_minmax(0,1fr)_auto] items-center gap-3">
                        <span className="font-mono text-xs text-muted">{hour}</span>
                        <span aria-hidden="true" className="h-2 rounded-full bg-secondary/[0.08]">
                          <span className={`motion-fill block h-full rounded-full ${isPeak ? 'bg-secondary' : 'bg-primary/60'}`} style={{ '--fill': peakCount ? count / peakCount : 0 }} />
                        </span>
                        <span className="min-w-6 text-right font-mono text-xs font-semibold text-secondary">{count}{isPeak && <span className="sr-only">, peak</span>}</span>
                      </li>
                    );
                  })}
                </ul>
              </>
            ) : (
              <p className="mt-3 text-sm text-muted">{analytics ? 'No arrivals recorded yet.' : 'Arrival history is not available yet.'}</p>
            )}
          </section>
        </div>
      </div>
    </div>
  );
}
