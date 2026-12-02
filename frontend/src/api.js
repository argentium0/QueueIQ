const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/+$/, '');

export async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const headers = {
    Accept: 'application/json',
    ...(options.body == null ? {} : { 'Content-Type': 'application/json' }),
    ...(options.headers || {})
  };

  const response = await fetch(url, { ...options, headers });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: response.statusText }));
    const message = typeof errorData?.detail === 'string' ? errorData.detail : response.statusText;
    throw Object.assign(new Error(message || `Request failed with status ${response.status}`), {
      status: response.status,
    });
  }
  return response.json();
}

// Student APIs
export const fetchServices = () => request('/services');
export const joinQueue = (serviceId) => request('/tickets', {
  method: 'POST',
  body: JSON.stringify({ service_id: serviceId })
});
export const getTicketStatus = (ref, signal) => request(`/tickets/${encodeURIComponent(ref)}`, { signal });
export const cancelTicket = (ref) => request(`/tickets/${encodeURIComponent(ref)}/cancel`, { method: 'POST' });

// Public Display API
export const getPublicDisplay = (signal) => request('/display', { signal });

// Staff Authentication
export const loginStaff = async (username, password) => {
  return request('/auth/login/json', {
    method: 'POST',
    body: JSON.stringify({ username, password })
  });
};

// Operator & Admin APIs
export const fetchCounters = (signal) => request('/counters', { signal });
export const fetchOperatorCounters = (token, signal) => request('/counters/workspace', {
  headers: { Authorization: `Bearer ${token}` },
  signal,
});
export const updateCounterStatus = (counterId, status, token) => request(`/counters/${counterId}`, {
  method: 'PATCH',
  headers: { Authorization: `Bearer ${token}` },
  body: JSON.stringify({ status })
});
export const callNextTicket = (counterId, token) => request(`/counters/${counterId}/next`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` }
});
export const completeTicket = (ticketId, token) => request(`/tickets/${ticketId}/complete`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` }
});
export const skipTicket = (ticketId, token) => request(`/tickets/${ticketId}/skip`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` }
});

// Admin Analytics API
export const fetchAnalytics = (token, signal) => request('/analytics', {
  headers: { Authorization: `Bearer ${token}` },
  signal,
});
