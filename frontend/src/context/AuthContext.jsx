import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import * as authService from "@/services/authService";
import { clearToken, getToken } from "@/services/axios";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser]       = useState(null);
  const [loading, setLoading] = useState(true);

  // hydrate on mount: if a token is present, try /auth/me
  useEffect(() => {
    let alive = true;
    const hydrate = async () => {
      const token = getToken();
      if (!token) { setLoading(false); return; }
      try {
        const me = await authService.me();
        if (alive) setUser(me?.user || me);
      } catch {
        clearToken();
      } finally {
        if (alive) setLoading(false);
      }
    };
    hydrate();
    return () => { alive = false; };
  }, []);

  // react to 401s from anywhere in the app
  useEffect(() => {
    const onExpired = () => setUser(null);
    window.addEventListener("auth:expired", onExpired);
    return () => window.removeEventListener("auth:expired", onExpired);
  }, []);

  const login = useCallback(async (creds) => {
    const data = await authService.login(creds);
    setUser(data.user || { email: creds.email });
    return data;
  }, []);

  const signup = useCallback(async (creds) => {
    const data = await authService.signup(creds);
    setUser(data.user || { name: creds.name, email: creds.email });
    return data;
  }, []);

  const logout = useCallback(() => {
    authService.logout();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, login, signup, logout, isAuthenticated: !!user }),
    [user, loading, login, signup, logout]
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be inside <AuthProvider>");
  return ctx;
}
