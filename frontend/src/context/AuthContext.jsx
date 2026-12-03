import React, { createContext, useContext, useEffect, useState } from "react";
import api from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchMe = async () => {
    const token = localStorage.getItem("aquasense_access");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get("/auth/me/");
      setUser(res.data);
    } catch {
      localStorage.removeItem("aquasense_access");
      localStorage.removeItem("aquasense_refresh");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMe();
  }, []);

  const login = async (email, password) => {
    const res = await api.post("/auth/login/", { email, password });
    localStorage.setItem("aquasense_access", res.data.access);
    localStorage.setItem("aquasense_refresh", res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const registerResident = async (payload) => {
    const res = await api.post("/auth/register/", payload);
    localStorage.setItem("aquasense_access", res.data.access);
    localStorage.setItem("aquasense_refresh", res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = async () => {
    const refresh = localStorage.getItem("aquasense_refresh");
    try {
      await api.post("/auth/logout/", { refresh });
    } catch {
      // Ignore logout network failures
    }
    localStorage.removeItem("aquasense_access");
    localStorage.removeItem("aquasense_refresh");
    setUser(null);
  };

  const hasPermission = (permCode) => {
    if (!user) return false;
    if (user.role_code === "super_admin") return true;
    return (user.permissions || []).includes(permCode);
  };

  const hasRole = (...roles) => {
    if (!user) return false;
    return roles.includes(user.role_code);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, registerResident, logout, hasPermission, hasRole, refreshUser: fetchMe }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
