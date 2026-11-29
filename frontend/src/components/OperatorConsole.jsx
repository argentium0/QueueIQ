import React, { useState, useEffect } from 'react';
import { 
  loginStaff, 
  fetchCounters, 
  updateCounterStatus, 
  callNextTicket, 
  completeTicket, 
  skipTicket 
} from '../api';
import { 
  CheckCircle, 
  SkipForward, 
  Power, 
  Play, 
  Clock, 
  User, 
  AlertCircle,
  LogIn,
  LogOut,
  RefreshCw
} from 'lucide-react';

export default function OperatorConsole() {
  const [token, setToken] = useState(() => localStorage.getItem('queueiq_token') || '');
  const [currentUser, setCurrentUser] = useState(() => {
    const saved = localStorage.getItem('queueiq_user');
    return saved ? JSON.parse(saved) : null;
  });

  // Login form state
  const [username, setUsername] = useState('operator1');
  const [password, setPassword] = useState('operator123');
  const [loginError, setLoginError] = useState('');
  const [loading, setLoading] = useState(false);

  // Operator workspace state
  const [counters, setCounters] = useState([]);
  const [selectedCounterId, setSelectedCounterId] = useState('');
  const [activeTicket, setActiveTicket] = useState(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [actionMessage, setActionMessage] = useState('');
  const [opError, setOpError] = useState('');

  // Handle Login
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

  const handleLogout = () => {
    localStorage.removeItem('queueiq_token');
    localStorage.removeItem('queueiq_user');
    setToken('');
    setCurrentUser(null);
    setActiveTicket(null);
  };

  // Load counters
  const refreshCounters = async () => {
    try {
      const list = await fetchCounters();
      setCounters(list);
      if (list.length > 0 && !selectedCounterId) {
        setSelectedCounterId(list[0].id.toString());
      }
    } catch (err) {
      setOpError('Could not fetch counters: ' + err.message);
    }
  };

  useEffect(() => {
    if (token) {
      refreshCounters();
      const interval = setInterval(refreshCounters, 3000);
      return () => clearInterval(interval);
    }
  }, [token]);

  // Elapsed timer when ticket is active
  useEffect(() => {
    let timer;
    if (activeTicket) {
      timer = setInterval(() => {
        setElapsedSeconds(prev => prev + 1);
      }, 1000);
    } else {
      setElapsedSeconds(0);
    }
    return () => clearInterval(timer);
  }, [activeTicket]);

  const selectedCounter = counters.find(c => c.id.toString() === selectedCounterId);

  // Toggle counter status (OPEN / CLOSED)
  const handleToggleCounter = async () => {
    if (!selectedCounter) return;
    const targetStatus = selectedCounter.status === 'OPEN' || selectedCounter.status === 'BUSY' ? 'CLOSED' : 'OPEN';
    setOpError('');
    try {
      await updateCounterStatus(selectedCounter.id, targetStatus, token);
      await refreshCounters();
      if (targetStatus === 'CLOSED') {
        setActiveTicket(null);
      }
    } catch (err) {
      setOpError('Failed to change counter status: ' + err.message);
    }
  };

  // Call Next Ticket
  const handleCallNext = async () => {
    if (!selectedCounter) return;
    setOpError('');
    setActionMessage('');
    try {
      const result = await callNextTicket(selectedCounter.id, token);
      if (result.ticket) {
        setActiveTicket(result.ticket);
        setElapsedSeconds(0);
        setActionMessage(`Called ticket ${result.ticket.token_number}`);
      } else {
        setActionMessage('Queue is empty for this service.');
      }
      await refreshCounters();
    } catch (err) {
      setOpError(err.message || 'Error calling next ticket');
    }
  };

  // Complete ticket
  const handleComplete = async () => {
    if (!activeTicket) return;
    setOpError('');
    try {
      await completeTicket(activeTicket.ticket_id, token);
      setActionMessage(`Ticket ${activeTicket.token_number} completed`);
      setActiveTicket(null);
      await refreshCounters();
    } catch (err) {
      setOpError('Failed to complete: ' + err.message);
    }
  };

  // Skip ticket
  const handleSkip = async () => {
    if (!activeTicket) return;
    setOpError('');
    try {
      await skipTicket(activeTicket.ticket_id, token);
      setActionMessage(`Ticket ${activeTicket.token_number} skipped`);
      setActiveTicket(null);
      await refreshCounters();
    } catch (err) {
      setOpError('Failed to skip: ' + err.message);
    }
  };

  if (!token) {
    return (
      <div className="max-w-md mx-auto py-12 px-4">
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-8 space-y-6">
          <div className="text-center">
            <div className="w-12 h-12 bg-indigo-50 text-indigo-600 rounded-xl mx-auto flex items-center justify-center mb-3">
              <LogIn className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Operator Sign In</h2>
            <p className="text-xs text-slate-500 mt-1">Authenticate to manage service counters</p>
          </div>

          {loginError && (
            <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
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
              {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : 'Sign In'}
            </button>
          </form>

          <p className="text-xs text-center text-slate-400">
            Default credentials: <span className="font-mono text-slate-600">operator1 / operator123</span>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 sm:px-6 space-y-6">
      {/* Top Bar */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-indigo-50 text-indigo-600 rounded-xl flex items-center justify-center">
            <User className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-900">Operator Console</h2>
            <p className="text-xs text-slate-500">Signed in as <span className="font-semibold text-slate-700">{currentUser?.username}</span> ({currentUser?.role})</p>
          </div>
        </div>

        <div className="flex items-center gap-3 w-full sm:w-auto">
          <select
            value={selectedCounterId}
            onChange={(e) => {
              setSelectedCounterId(e.target.value);
              setActiveTicket(null);
            }}
            className="flex-1 sm:flex-none px-3.5 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm font-medium text-slate-700 focus:outline-none"
          >
            {counters.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.status})
              </option>
            ))}
          </select>

          <button
            onClick={handleLogout}
            className="p-2 text-slate-500 hover:text-rose-600 hover:bg-rose-50 rounded-xl transition"
            title="Sign Out"
          >
            <LogOut className="w-5 h-5" />
          </button>
        </div>
      </div>

      {opError && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-xl flex items-center gap-2 text-red-700 text-sm">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{opError}</span>
        </div>
      )}

      {actionMessage && (
        <div className="p-4 bg-indigo-50 border border-indigo-200 rounded-xl text-indigo-800 text-sm font-medium">
          {actionMessage}
        </div>
      )}

      {/* Counter Controls Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Status & Toggle Card */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-4">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Desk Status</span>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold text-slate-900">{selectedCounter?.name}</p>
              <div className="flex items-center gap-2 mt-1">
                <span className={`w-2.5 h-2.5 rounded-full ${
                  selectedCounter?.status === 'OPEN' ? 'bg-emerald-500' :
                  selectedCounter?.status === 'BUSY' ? 'bg-amber-500 animate-ping' : 'bg-rose-500'
                }`} />
                <span className="text-sm font-semibold uppercase">{selectedCounter?.status || 'UNKNOWN'}</span>
              </div>
            </div>
          </div>

          <button
            onClick={handleToggleCounter}
            className={`w-full py-3 px-4 rounded-xl font-medium text-sm flex items-center justify-center gap-2 transition ${
              selectedCounter?.status === 'OPEN' || selectedCounter?.status === 'BUSY'
                ? 'bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200'
                : 'bg-emerald-600 text-white hover:bg-emerald-700 shadow-sm'
            }`}
          >
            <Power className="w-4 h-4" />
            {selectedCounter?.status === 'OPEN' || selectedCounter?.status === 'BUSY' ? 'Close Counter' : 'Open Counter'}
          </button>
        </div>

        {/* Call Next Button Card */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 flex flex-col justify-between space-y-4">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Queue Flow</span>
            <p className="text-sm text-slate-600 mt-1">Call the next waiting student into service (FIFO order).</p>
          </div>

          <button
            onClick={handleCallNext}
            disabled={selectedCounter?.status !== 'OPEN'}
            className="w-full py-4 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl shadow-md transition disabled:opacity-40 flex items-center justify-center gap-2 text-base"
          >
            <Play className="w-5 h-5 fill-white" />
            Call Next Student
          </button>
        </div>

        {/* Service Timer Card */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Elapsed Time</span>
          <div className="flex items-baseline gap-2">
            <Clock className="w-5 h-5 text-indigo-600" />
            <span className="text-4xl font-mono font-bold text-slate-800">
              {String(Math.floor(elapsedSeconds / 60)).padStart(2, '0')}:
              {String(elapsedSeconds % 60).padStart(2, '0')}
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">Service duration tracker for the active token.</p>
        </div>
      </div>

      {/* Currently Serving Ticket Card */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 sm:p-8">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 mb-4">Currently Serving</h3>
        
        {activeTicket ? (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-6 p-6 bg-slate-50 border border-slate-200 rounded-2xl">
            <div>
              <span className="text-xs font-semibold text-indigo-600 uppercase">Active Token</span>
              <p className="text-5xl font-black text-slate-900 mt-1">{activeTicket.token_number}</p>
              <p className="text-xs text-slate-500 mt-2">Called at: {new Date(activeTicket.called_at).toLocaleTimeString()}</p>
            </div>

            <div className="flex items-center gap-3 w-full sm:w-auto">
              <button
                onClick={handleComplete}
                className="flex-1 sm:flex-none py-3 px-6 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl shadow-sm transition flex items-center justify-center gap-2"
              >
                <CheckCircle className="w-5 h-5" />
                Complete Service
              </button>
              <button
                onClick={handleSkip}
                className="flex-1 sm:flex-none py-3 px-5 bg-amber-50 hover:bg-amber-100 text-amber-700 border border-amber-200 font-bold rounded-xl transition flex items-center justify-center gap-2"
              >
                <SkipForward className="w-5 h-5" />
                Skip Student
              </button>
            </div>
          </div>
        ) : (
          <div className="text-center py-12 border-2 border-dashed border-slate-200 rounded-2xl">
            <p className="text-base font-medium text-slate-500">No active student currently being served.</p>
            <p className="text-xs text-slate-400 mt-1">Open your counter and click "Call Next Student" to start.</p>
          </div>
        )}
      </div>
    </div>
  );
}
