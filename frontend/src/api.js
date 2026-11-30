const API_BASE = import.meta.env.VITE_API_BASE_URL !== undefined 
  ? import.meta.env.VITE_API_BASE_URL 
  : '';

export async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {})
  };

  const response = await fetch(url, { ...options, headers });
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(errorData.detail || `Request failed with status ${response.status}`);
  }
  return response.json();
}

// Student APIs
export const fetchServices = () => request('/services');
export const joinQueue = (serviceId) => request('/tickets', {
  method: 'POST',
  body: JSON.stringify({ service_id: serviceId })
});
export const getTicketStatus = (ref) => request(`/tickets/${ref}`);
export const cancelTicket = (ref) => request(`/tickets/${ref}/cancel`, { method: 'POST' });

// Public Display API
export const getPublicDisplay = () => request('/display');

// Staff Authentication
export const loginStaff = async (username, password) => {
  return request('/auth/login/json', {
    method: 'POST',
    body: JSON.stringify({ username, password })
  });
};

// Operator & Admin APIs
export const fetchCounters = () => request('/counters');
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
export const fetchAnalytics = (token) => request('/analytics', {
  headers: { Authorization: `Bearer ${token}` }
});
