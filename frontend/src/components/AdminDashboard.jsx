import React, { useState, useEffect } from 'react';
import { loginStaff, fetchAnalytics, fetchCounters } from '../api';
import { 
  BarChart3, 
  Users, 
  Clock, 
  CheckCircle2, 
  AlertTriangle, 
  TrendingUp, 
  ShieldAlert, 
  RefreshCw,
  LogIn,
  Sliders,
  XCircle,
  HelpCircle
} from 'lucide-react';

export default function AdminDashboard() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin123');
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
        fetchCounters()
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
      const interval = setInterval(loadData, 2500); // 2.5s polling
      return () => clearInterval(interval);
    }
  }, [token]);

  if (!token) {
    return (
      <div className="max-w-md mx-auto py-12 px-4">
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-8 space-y-6">
          <div className="text-center">
            <div className="w-12 h-12 bg-indigo-50 text-indigo-600 rounded-xl mx-auto flex items-center justify-center mb-3">
              <LogIn className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Admin Sign In</h2>
            <p className="text-xs text-slate-500 mt-1">Access QueueIQ analytics & capacity recommendations</p>
          </div>

          {loginError && (
            <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{loginError}</span>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Username</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-indigo-600 hover:bg-indigo-700 text-white font-medium text-sm rounded-xl transition flex items-center justify-center gap-2"
            >
              {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : 'Sign In as Administrator'}
            </button>
          </form>

          <p className="text-xs text-center text-slate-400">
            Default credentials: <span className="font-mono text-slate-600">admin / admin123</span>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 sm:px-6 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Business Analytics & Capacity Planning</h1>
          <p className="text-sm text-slate-500">Live service duration, clearance estimates, and counter recommendations</p>
        </div>
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-xl text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            Live Polling (2.5s)
          </span>
          <button
            onClick={() => {
              localStorage.removeItem('queueiq_token');
              localStorage.removeItem('queueiq_user');
              setToken('');
            }}
            className="px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-100 rounded-xl transition"
          >
            Logout
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-xl flex items-center gap-2 text-red-700 text-sm">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Adaptive Capacity Recommendation Banner */}
      {analytics?.recommend_additional_counter ? (
        <div className="p-6 bg-amber-500/10 border-2 border-amber-500 rounded-2xl flex items-start gap-4">
          <div className="p-3 bg-amber-500 text-white rounded-xl shadow-md shrink-0">
            <ShieldAlert className="w-7 h-7" />
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 bg-amber-500 text-white text-xs font-bold uppercase rounded-full">
                Congestion Alert
              </span>
              <h3 className="text-lg font-bold text-amber-950">
                Additional Counter Recommended
              </h3>
            </div>
            <p className="text-sm text-amber-900 mt-1">
              Estimated queue clearance time is{' '}
              <span className="font-bold underline">
                {analytics.estimated_clearance_minutes !== null ? `${analytics.estimated_clearance_minutes} minutes` : 'Unavailable (0 active counters)'}
              </span>
              , exceeding the configured threshold of {analytics.congestion_threshold_minutes} minutes.
            </p>
            <p className="text-xs text-amber-800 font-medium mt-2">
              Action item: Instruct a staff operator to open Counter 2 or Counter 3 to balance the student load.
            </p>
          </div>
        </div>
      ) : (
        <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-2xl flex items-center gap-3 text-emerald-800 text-sm">
          <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
          <div>
            <span className="font-semibold">Capacity Balanced:</span> Current clearance time ({analytics?.estimated_clearance_minutes || 0}m) is well within the acceptable {analytics?.congestion_threshold_minutes}m threshold.
          </div>
        </div>
      )}

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 sm:gap-6">
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs mb-2">
            <span>Total Tickets</span>
            <Users className="w-4 h-4 text-indigo-600" />
          </div>
          <p className="text-3xl font-black text-slate-900">{analytics?.total_tickets ?? '---'}</p>
          <div className="mt-2 text-xs text-slate-400">Total joined today</div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs mb-2">
            <span>Completed (Throughput)</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          </div>
          <p className="text-3xl font-black text-emerald-600">{analytics?.completed_tickets ?? '---'}</p>
          <div className="mt-2 text-xs text-slate-400">Served students</div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs mb-2">
            <span>Waiting in Queue</span>
            <Clock className="w-4 h-4 text-amber-600" />
          </div>
          <p className="text-3xl font-black text-amber-600">{analytics?.waiting_tickets ?? '---'}</p>
          <div className="mt-2 text-xs text-slate-400">Active students in line</div>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <div className="flex items-center justify-between text-slate-500 text-xs mb-2">
            <span>Active Desks</span>
            <Sliders className="w-4 h-4 text-blue-600" />
          </div>
          <p className="text-3xl font-black text-blue-600">{analytics?.active_counters ?? '---'}</p>
          <div className="mt-2 text-xs text-slate-400">OPEN or BUSY counters</div>
        </div>
      </div>

      {/* Secondary Metrics: Durations and Loss Rates */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Service Timings</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center pb-3 border-b border-slate-100">
              <span className="text-sm text-slate-600">Average Student Waiting Time</span>
              <span className="text-lg font-bold text-slate-900">{analytics?.average_wait_minutes ?? 0} mins</span>
            </div>
            <div className="flex justify-between items-center pb-3 border-b border-slate-100">
              <span className="text-sm text-slate-600">Average Service Duration</span>
              <span className="text-lg font-bold text-slate-900">{analytics?.average_service_duration_minutes ?? 0} mins</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-slate-600">Estimated Clearance Time</span>
              <span className="text-lg font-bold text-indigo-600">
                {analytics?.estimated_clearance_minutes !== null && analytics?.estimated_clearance_minutes !== undefined
                  ? `${analytics.estimated_clearance_minutes} mins`
                  : 'Unavailable'}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Loss & Dropoff Rates</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <XCircle className="w-4 h-4 text-rose-500" />
                <span className="text-sm text-slate-600">Cancellation Rate</span>
              </div>
              <span className="text-lg font-bold text-rose-600">{analytics?.cancellation_rate_percent ?? 0}%</span>
            </div>
            <div className="flex justify-between items-center pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <HelpCircle className="w-4 h-4 text-amber-500" />
                <span className="text-sm text-slate-600">Skip Rate</span>
              </div>
              <span className="text-lg font-bold text-amber-600">{analytics?.skip_rate_percent ?? 0}%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-slate-600">Recent Service Duration Baseline</span>
              <span className="text-lg font-bold text-slate-800">{analytics?.recent_service_duration_minutes ?? 5} mins</span>
            </div>
          </div>
        </div>
      </div>

      {/* Counters & Peak Hours Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Live Counters State */}
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Live Counters State</h3>
          <div className="divide-y divide-slate-100">
            {counters.map((c) => (
              <div key={c.id} className="py-3 flex items-center justify-between">
                <div>
                  <p className="text-sm font-semibold text-slate-800">{c.name}</p>
                  <p className="text-xs text-slate-400">ID #{c.id}</p>
                </div>
                <span className={`px-2.5 py-1 text-xs font-bold uppercase rounded-full ${
                  c.status === 'OPEN' ? 'bg-emerald-100 text-emerald-800' :
                  c.status === 'BUSY' ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-600'
                }`}>
                  {c.status}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Peak Hours Breakdown */}
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Arrivals by Hour (Peak Hours)</h3>
          {analytics?.peak_hours && Object.keys(analytics.peak_hours).length > 0 ? (
            <div className="space-y-2">
              {Object.entries(analytics.peak_hours).map(([hour, count]) => (
                <div key={hour} className="flex items-center gap-3">
                  <span className="w-14 text-xs font-mono text-slate-500">{hour}</span>
                  <div className="flex-1 bg-slate-100 h-4 rounded-full overflow-hidden">
                    <div 
                      className="bg-indigo-600 h-full rounded-full transition-all duration-500"
                      style={{ width: `${Math.min(100, (count / (analytics.total_tickets || 1)) * 100)}%` }}
                    />
                  </div>
                  <span className="text-xs font-semibold text-slate-700 w-8 text-right">{count}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-slate-400 text-sm">
              No ticket arrival history yet.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
