import axios from "axios";
import Cookies from "js-cookie";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = Cookies.get("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Auto-logout on 401
api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      Cookies.remove("token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ─── Auth ────────────────────────────────────────────────────────────────────
export const authApi = {
  register: (name: string, email: string, password: string) =>
    api.post("/api/auth/register", { name, email, password }),

  login: (email: string, password: string) => {
    const form = new URLSearchParams();
    form.append("username", email);
    form.append("password", password);
    return api.post("/api/auth/login", form, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  },

  me: () => api.get("/api/auth/me"),
};

// ─── Agent ───────────────────────────────────────────────────────────────────
export const agentApi = {
  getProfile: () => api.get("/api/agent/profile"),
  saveProfile: (data: object) => api.put("/api/agent/profile", data),
  toggle: (active: boolean) =>
    api.post(`/api/agent/toggle?active=${active}`),
};

// ─── X Integration ───────────────────────────────────────────────────────────
export const xApi = {
  getAuthUrl: () => api.get("/api/x/authorize"),
  getStatus: () => api.get("/api/x/status"),
  disconnect: () => api.delete("/api/x/disconnect"),
};

// ─── Topics ──────────────────────────────────────────────────────────────────
export const topicsApi = {
  list: () => api.get("/api/topics/"),
  refresh: () => api.post("/api/topics/refresh"),
};

// ─── Drafts ──────────────────────────────────────────────────────────────────
export const draftsApi = {
  list: (status = "draft") => api.get(`/api/drafts/?status=${status}`),
  generate: () => api.post("/api/drafts/generate"),
  approve: (id: number) => api.post(`/api/drafts/${id}/approve`),
  reject: (id: number) => api.post(`/api/drafts/${id}/reject`),
};

// ─── Logs ────────────────────────────────────────────────────────────────────
export const logsApi = {
  list: () => api.get("/api/logs/"),
};
