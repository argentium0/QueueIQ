import React, { useState, useEffect } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { 
  fetchServices, 
  joinQueue, 
  getTicketStatus, 
  cancelTicket 
} from '../api';
import { 
  Clock, 
  Users, 
  QrCode, 
  AlertCircle, 
  CheckCircle2, 
  Bell, 
  XCircle,
  RefreshCw
} from 'lucide-react';

export default function StudentPortal() {
  const [services, setServices] = useState([]);
  const [selectedService, setSelectedService] = useState('');
  const [ticketRef, setTicketRef] = useState(() => localStorage.getItem('queueiq_student_ref') || '');
  const [ticketData, setTicketData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showQrModal, setShowQrModal] = useState(false);

  // Load available services
  useEffect(() => {
    fetchServices()
      .then(data => {
        setServices(data);
        if (data.length > 0 && !selectedService) {
          setSelectedService(data[0].id.toString());
        }
      })
      .catch(err => setError('Unable to load services: ' + err.message));
  }, []);

  // Poll ticket status if active ticket reference exists
  useEffect(() => {
    if (!ticketRef) return;

    let isMounted = true;
    const fetchStatus = async () => {
      try {
        const data = await getTicketStatus(ticketRef);
        if (isMounted) {
          setTicketData(data);
          setError('');
        }
      } catch (err) {
        if (isMounted) {
          setError('Ticket status error: ' + err.message);
        }
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 2500); // Poll every 2.5s
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [ticketRef]);

  const handleJoinQueue = async (e) => {
    e.preventDefault();
    if (!selectedService) return;

    setLoading(true);
    setError('');
    try {
      const result = await joinQueue(parseInt(selectedService, 10));
      localStorage.setItem('queueiq_student_ref', result.private_reference);
      setTicketRef(result.private_reference);
    } catch (err) {
      setError(err.message || 'Failed to join queue');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    if (!confirm('Are you sure you want to cancel your queue ticket?')) return;
    try {
      await cancelTicket(ticketRef);
      localStorage.removeItem('queueiq_student_ref');
      setTicketRef('');
      setTicketData(null);
    } catch (err) {
      setError('Cancellation failed: ' + err.message);
    }
  };

  const handleLeaveSession = () => {
    localStorage.removeItem('queueiq_student_ref');
    setTicketRef('');
    setTicketData(null);
  };

  return (
    <div className="max-w-xl mx-auto py-8 px-4 sm:px-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Student Virtual Queue</h1>
          <p className="text-sm text-slate-500">Scan QR or join below to receive your digital token</p>
        </div>
        <button
          onClick={() => setShowQrModal(true)}
          className="flex items-center gap-2 px-3 py-2 text-xs font-semibold text-indigo-600 bg-indigo-50 hover:bg-indigo-100 rounded-lg transition"
        >
          <QrCode className="w-4 h-4" />
          Share QR
        </button>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl flex items-center gap-3 text-red-700 text-sm">
          <AlertCircle className="w-5 h-5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Main View: Either Form or Active Ticket Tracking */}
      {!ticketRef ? (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 sm:p-8">
          <h2 className="text-lg font-semibold text-slate-800 mb-4">Select Service Counter</h2>
          <form onSubmit={handleJoinQueue} className="space-y-5">
            <div className="space-y-3">
              {services.map((svc) => (
                <label
                  key={svc.id}
                  className={`flex items-center justify-between p-4 rounded-xl border-2 cursor-pointer transition ${
                    selectedService === svc.id.toString()
                      ? 'border-indigo-600 bg-indigo-50/50 text-indigo-950 font-medium'
                      : 'border-slate-200 hover:border-slate-300 bg-slate-50/50'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <input
                      type="radio"
                      name="service"
                      value={svc.id}
                      checked={selectedService === svc.id.toString()}
                      onChange={(e) => setSelectedService(e.target.value)}
                      className="w-4 h-4 text-indigo-600 focus:ring-indigo-500"
                    />
                    <span>{svc.name}</span>
                  </div>
                  <span className="text-xs px-2.5 py-1 bg-white border border-slate-200 rounded-full text-slate-600">
                    Active
                  </span>
                </label>
              ))}
            </div>

            <button
              type="submit"
              disabled={loading || services.length === 0}
              className="w-full py-3.5 px-4 bg-indigo-600 hover:bg-indigo-700 text-white font-medium rounded-xl shadow-sm transition disabled:opacity-50 text-center flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-5 h-5 animate-spin" />
                  Generating Token...
                </>
              ) : (
                'Get Queue Token'
              )}
            </button>
          </form>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Turn Alert Banner when CALLED */}
          {ticketData?.status === 'CALLED' && (
            <div className="p-6 bg-emerald-600 text-white rounded-2xl shadow-lg animate-pulse-glow flex items-center gap-4">
              <div className="p-3 bg-white/20 rounded-xl">
                <Bell className="w-8 h-8 text-white animate-bounce" />
              </div>
              <div>
                <h3 className="text-xl font-bold">It's Your Turn!</h3>
                <p className="text-emerald-100 text-sm mt-0.5">
                  Please proceed immediately to <span className="font-semibold underline">{ticketData.counter_name || 'Assigned Counter'}</span>.
                </p>
              </div>
            </div>
          )}

          {/* Ticket Card */}
          <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="bg-indigo-600 p-6 text-white text-center">
              <p className="text-xs font-semibold uppercase tracking-wider text-indigo-200">
                {ticketData?.service_name || 'Service Queue'}
              </p>
              <h2 className="text-5xl font-black mt-2 tracking-tight">
                {ticketData?.token_number || '---'}
              </h2>
              <div className="mt-3 inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-white/20">
                <span className="w-2 h-2 rounded-full bg-emerald-300 animate-ping"></span>
                <span>Status: {ticketData?.status || 'LOADING'}</span>
              </div>
            </div>

            <div className="p-6 space-y-6">
              {/* Queue Position and Wait Estimate */}
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-slate-50 border border-slate-100 rounded-xl text-center">
                  <div className="flex items-center justify-center gap-1 text-slate-500 text-xs mb-1">
                    <Users className="w-3.5 h-3.5" />
                    <span>Ahead of You</span>
                  </div>
                  <div className="text-2xl font-bold text-slate-800">
                    {ticketData?.status === 'WAITING' 
                      ? Math.max(0, (ticketData?.position || 1) - 1) 
                      : 0}
                  </div>
                </div>

                <div className="p-4 bg-slate-50 border border-slate-100 rounded-xl text-center">
                  <div className="flex items-center justify-center gap-1 text-slate-500 text-xs mb-1">
                    <Clock className="w-3.5 h-3.5" />
                    <span>Est. Wait Time</span>
                  </div>
                  <div className="text-2xl font-bold text-indigo-600">
                    {ticketData?.status === 'CALLED'
                      ? 'Now'
                      : ticketData?.estimated_wait_minutes !== null && ticketData?.estimated_wait_minutes !== undefined
                      ? `~${ticketData.estimated_wait_minutes}m`
                      : 'Pending'}
                  </div>
                </div>
              </div>

              {/* Status details */}
              <div className="text-xs text-slate-500 space-y-2 border-t border-slate-100 pt-4">
                <div className="flex justify-between">
                  <span>Joined Queue:</span>
                  <span className="font-mono">{ticketData?.joined_at ? new Date(ticketData.joined_at).toLocaleTimeString() : '---'}</span>
                </div>
                {ticketData?.counter_name && (
                  <div className="flex justify-between text-indigo-600 font-medium">
                    <span>Counter:</span>
                    <span>{ticketData.counter_name}</span>
                  </div>
                )}
                <div className="flex justify-between">
                  <span>Private Access Ref:</span>
                  <span className="font-mono text-slate-400 truncate max-w-[150px]">{ticketRef}</span>
                </div>
              </div>

              {/* Actions */}
              <div className="pt-2 flex flex-col sm:flex-row gap-3">
                {ticketData?.status === 'WAITING' && (
                  <button
                    onClick={handleCancel}
                    className="flex-1 py-2.5 px-4 border border-rose-200 text-rose-600 hover:bg-rose-50 rounded-xl text-sm font-medium transition flex items-center justify-center gap-2"
                  >
                    <XCircle className="w-4 h-4" />
                    Cancel Ticket
                  </button>
                )}
                <button
                  onClick={handleLeaveSession}
                  className="flex-1 py-2.5 px-4 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-sm font-medium transition"
                >
                  New Token / Leave
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* QR Code Modal */}
      {showQrModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-sm w-full p-6 text-center shadow-xl space-y-4">
            <h3 className="text-lg font-bold text-slate-900">Scan to Join Virtual Queue</h3>
            <p className="text-xs text-slate-500">Scan this QR code on any mobile phone to access the queue</p>
            <div className="p-4 bg-slate-50 rounded-xl inline-block border border-slate-200">
              <QRCodeSVG value={window.location.href} size={200} />
            </div>
            <p className="text-xs font-mono text-slate-400 break-all">{window.location.href}</p>
            <button
              onClick={() => setShowQrModal(false)}
              className="w-full py-2.5 bg-slate-900 text-white font-medium text-sm rounded-xl hover:bg-slate-800 transition"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
