import React, { createContext, useContext, useEffect, useState } from 'react';
import { api, setTokens, clearTokens, getTokens } from '../api/client';
import type { User } from '../types';

type AuthCtx = {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const Ctx = createContext<AuthCtx>(null as any);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const { access } = getTokens();
    if (!access) { setLoading(false); return; }
    api.get('/auth/me').then(setUser).catch(() => { clearTokens(); }).finally(() => setLoading(false));
  }, []);

  const login = async (email: string, password: string) => {
    const data = await api.post('/auth/login', { email, password });
    setTokens(data.access_token, data.refresh_token);
    const me = await api.get('/auth/me');
    setUser(me);
  };

  const logout = async () => {
    const { refresh } = getTokens();
    try { if (refresh) await api.post('/auth/logout', { refresh_token: refresh }); } catch {}
    clearTokens();
    setUser(null);
  };

  return <Ctx.Provider value={{ user, loading, login, logout }}>{children}</Ctx.Provider>;
}

export function useAuth() { return useContext(Ctx); }
