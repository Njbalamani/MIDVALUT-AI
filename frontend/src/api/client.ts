const API_BASE = import.meta.env.VITE_API_BASE || '/api/v1';

export function getTokens() {
  return {
    access: localStorage.getItem('mv_access'),
    refresh: localStorage.getItem('mv_refresh'),
  };
}
export function setTokens(access: string, refresh: string) {
  localStorage.setItem('mv_access', access);
  localStorage.setItem('mv_refresh', refresh);
}
export function clearTokens() {
  localStorage.removeItem('mv_access');
  localStorage.removeItem('mv_refresh');
}

async function refreshAccessToken(): Promise<string | null> {
  const { refresh } = getTokens();
  if (!refresh) return null;
  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refresh })
  });
  if (!res.ok) { clearTokens(); return null; }
  const data = await res.json();
  setTokens(data.access_token, data.refresh_token);
  return data.access_token;
}

export async function apiFetch(path: string, options: RequestInit = {}, retry = true): Promise<any> {
  const { access } = getTokens();
  const headers: Record<string, string> = { ...(options.headers as any || {}) };
  if (!(options.body instanceof FormData)) headers['Content-Type'] = headers['Content-Type'] || 'application/json';
  if (access) headers['Authorization'] = `Bearer ${access}`;
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (res.status === 401 && retry) {
    const newAccess = await refreshAccessToken();
    if (newAccess) return apiFetch(path, options, false);
    throw new Error('Session expired. Please sign in again.');
  }
  if (res.status === 204) return null;
  const text = await res.text();
  let data: any = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }
  if (!res.ok) {
    const msg = data?.detail || (typeof data === 'string' ? data : 'Request failed');
    throw new Error(msg);
  }
  return data;
}

export const api = {
  get: (p: string) => apiFetch(p),
  post: (p: string, body?: any) => apiFetch(p, { method: 'POST', body: body instanceof FormData ? body : JSON.stringify(body) }),
  patch: (p: string, body?: any) => apiFetch(p, { method: 'PATCH', body: JSON.stringify(body) }),
  del: (p: string) => apiFetch(p, { method: 'DELETE' }),
};
