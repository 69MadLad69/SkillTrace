"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { authApi } from "@/features/auth/api";
import { tokenStore } from "@/lib/auth/token-store";
import type { User } from "@/features/auth/types";
import type { LoginInput, RegisterInput } from "@/features/auth/schemas";

type Status = "loading" | "authenticated" | "unauthenticated";

interface AuthContextValue {
  user: User | null;
  status: Status;
  login: (input: LoginInput) => Promise<User>;
  register: (input: Omit<RegisterInput, "confirmPassword">) => Promise<User>;
  logout: () => Promise<void>;
  updateUser: (patch: Partial<User>) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<Status>("loading");

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const { accessToken } = await authApi.refresh();
        tokenStore.set(accessToken);
        const me = await authApi.me();
        if (!active) return;
        setUser(me);
        setStatus("authenticated");
      } catch {
        if (!active) return;
        tokenStore.clear();
        setUser(null);
        setStatus("unauthenticated");
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (input: LoginInput) => {
    const { accessToken, user: u } = await authApi.login(input);
    tokenStore.set(accessToken);
    setUser(u);
    setStatus("authenticated");
    return u;
  }, []);

  const register = useCallback(
    async (input: Omit<RegisterInput, "confirmPassword">) => {
      const { accessToken, user: u } = await authApi.register(input);
      tokenStore.set(accessToken);
      setUser(u);
      setStatus("authenticated");
      return u;
    },
    [],
  );

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } finally {
      tokenStore.clear();
      setUser(null);
      setStatus("unauthenticated");
    }
  }, []);

  const updateUser = useCallback((patch: Partial<User>) => {
    setUser((prev) => (prev ? { ...prev, ...patch } : prev));
  }, []);

  const value = useMemo(
    () => ({ user, status, login, register, logout, updateUser }),
    [user, status, login, register, logout, updateUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within <AuthProvider>");
  return ctx;
}
