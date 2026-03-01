'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api, type User, type TokenResponse } from '@/lib/api';

type AuthContextType = {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string, fullName?: string) => Promise<void>;
  logout: () => void;
  isLoading: boolean;
};

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const t = typeof window !== 'undefined' ? localStorage.getItem('covenantai_token') : null;
    const u = typeof window !== 'undefined' ? localStorage.getItem('covenantai_user') : null;
    if (t && u) {
      setToken(t);
      try {
        setUser(JSON.parse(u));
      } catch {
        setUser(null);
        setToken(null);
        localStorage.removeItem('covenantai_token');
        localStorage.removeItem('covenantai_user');
      }
    }
    setIsLoading(false);
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const data = await api.post<TokenResponse>('/auth/login', { email, password });
    localStorage.setItem('covenantai_token', data.access_token);
    localStorage.setItem('covenantai_user', JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
  }, []);

  const signup = useCallback(async (email: string, password: string, fullName?: string) => {
    const data = await api.post<TokenResponse>('/auth/signup', { email, password, full_name: fullName });
    localStorage.setItem('covenantai_token', data.access_token);
    localStorage.setItem('covenantai_user', JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('covenantai_token');
    localStorage.removeItem('covenantai_user');
    setToken(null);
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, token, login, signup, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
