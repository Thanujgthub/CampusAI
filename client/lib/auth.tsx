"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  UserProfile,
  getAuthToken,
  setAuthToken,
  removeAuthToken,
  apiRequest,
} from "./api";

interface AuthContextType {
  user: UserProfile | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<UserProfile>;
  register: (name: string, email: string, password: string, role?: string) => Promise<UserProfile>;
  logout: () => void;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const router = useRouter();

  useEffect(() => {
    async function loadUser() {
      const token = getAuthToken();
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const profile = await apiRequest<UserProfile>("/api/auth/me");
        setUser(profile);
        localStorage.setItem("campusai_user", JSON.stringify(profile));
      } catch (err) {
        console.warn("Failed to load user profile:", err);
        removeAuthToken();
        setUser(null);
      } finally {
        setLoading(false);
      }
    }

    loadUser();
  }, []);

  const login = async (email: string, password: string): Promise<UserProfile> => {
    const res = await apiRequest<{ access_token: string; user: UserProfile }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });

    setAuthToken(res.access_token);
    setUser(res.user);
    localStorage.setItem("campusai_user", JSON.stringify(res.user));
    return res.user;
  };

  const register = async (name: string, email: string, password: string, role: string = "student"): Promise<UserProfile> => {
    const res = await apiRequest<{ access_token: string; user: UserProfile }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password, role }),
    });

    setAuthToken(res.access_token);
    setUser(res.user);
    localStorage.setItem("campusai_user", JSON.stringify(res.user));
    return res.user;
  };

  const logout = () => {
    try {
      apiRequest("/api/auth/logout", { method: "POST" }).catch(() => {});
    } finally {
      removeAuthToken();
      setUser(null);
      router.push("/login");
    }
  };

  const isAdmin = user?.role === "admin";

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, isAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
