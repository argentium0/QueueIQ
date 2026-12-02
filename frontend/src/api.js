const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/+$/, '');
const TRANSIENT_STATUSES = new Set([502, 503, 504]);

function delay(ms, signal) {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new DOMException('Aborted', 'AbortError'));
      return;
    }
    const timer = window.setTimeout(() => {
      signal?.removeEventListener('abort', onAbort);
      resolve();
    }, ms);
    function onAbort() {
      window.clearTimeout(timer);
      reject(new DOMException('Aborted', 'AbortError'));
    }
    signal?.addEventListener('abort', onAbort, { once: true });
  });
}

export async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const method = (options.method || 'GET').toUpperCase();
  const isIdempotentGet = method === 'GET';
  const maxAttempts = isIdempotentGet ? 3 : 1;

  const headers = {
    Accept: 'application/json',
    ...(options.body == null ? {} : { 'Content-Type': 'application/json' }),
    ...(options.headers || {}),
  };

  let lastError;
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    try {
      const response = await fetch(url, { ...options, headers });
      if (!response.ok) {
        if (isIdempotentGet && TRANSIENT_STATUSES.has(response.status) && attempt < maxAttempts) {
          await delay(500 * attempt, options.signal);
          continue;
        }
        const errorData = await response.json().catch(() => ({ detail: response.statusText }));
        const message = typeof errorData?.detail === 'string' ? errorData.detail : response.statusText;
        throw Object.assign(new Error(message || `Request failed with status ${response.status}`), {
          status: response.status,
        });
      }
      return response.json();
    } catch (error) {
      if (error?.name === 'AbortError' || options.signal?.aborted) throw error;
      lastError = error;
      const isNetworkFailure = error?.status == null;
      if (isIdempotentGet && isNetworkFailure && attempt < maxAttempts) {
        await delay(500 * attempt, options.signal);
        continue;
      }
      throw lastError;
    }
  }
  throw lastError;
}

// Student APIs
export const fetchServices = (signal) => request('/services', { signal });
export const joinQueue = (serviceId) => request('/tickets', {
  method: 'POST',
  body: JSON.stringify({ service_id: serviceId }),
});
export const getTicketStatus = (ref, signal) => request(`/tickets/${encodeURIComponent(ref)}`, { signal });
export const cancelTicket = (ref) => request(`/tickets/${encodeURIComponent(ref)}/cancel`, { method: 'POST' });

// Public Display API
export const getPublicDisplay = (signal) => request('/display', { signal });

// Staff Authentication
export const loginStaff = async (username, password) => {
  return request('/auth/login/json', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  });
};

// Operator & Admin APIs
export const fetchCounters = (signal) => request('/counters', { signal });
export const fetchOperatorCounters = async (token, signal) => {
  try {
    return await request('/counters/workspace', {
      headers: { Authorization: `Bearer ${token}` },
      signal,
    });
  } catch (error) {
    // Graceful fallback if running against an older backend revision without /counters/workspace
    if (error?.status === 404) {
      const counters = await fetchCounters(signal);
      return counters.map((counter) => ({ ...counter, active_ticket: null }));
    }
    throw error;
  }
};
export const updateCounterStatus = (counterId, status, token) => request(`/counters/${counterId}`, {
  method: 'PATCH',
  headers: { Authorization: `Bearer ${token}` },
  body: JSON.stringify({ status }),
});
export const callNextTicket = (counterId, token) => request(`/counters/${counterId}/next`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` },
});
export const completeTicket = (ticketId, token) => request(`/tickets/${ticketId}/complete`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` },
});
export const skipTicket = (ticketId, token) => request(`/tickets/${ticketId}/skip`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` },
});

// Admin Analytics API
export const fetchAnalytics = (token, signal) => request('/analytics', {
  headers: { Authorization: `Bearer ${token}` },
  signal,
});
