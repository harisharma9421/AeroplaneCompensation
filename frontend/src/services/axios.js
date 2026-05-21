import axios from "axios";
import Cookies from "js-cookie";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
export const TOKEN_COOKIE = "skyclaim_jwt";

export const api = axios.create({
  baseURL: BASE,
  timeout: 15_000,
  withCredentials: false,
});

// Attach JWT to every request if present.
api.interceptors.request.use((config) => {
  const token = Cookies.get(TOKEN_COOKIE);
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Bubble a friendlier error shape to callers; hard-log 401 for global handling.
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const normalised = new Error(
      err.response?.data?.message ||
      err.response?.data?.error   ||
      err.message ||
      "Network error"
    );
    normalised.status = err.response?.status;
    normalised.data   = err.response?.data;
    if (err.response?.status === 401) {
      Cookies.remove(TOKEN_COOKIE);
      // Let listeners react (AuthContext watches this):
      window.dispatchEvent(new CustomEvent("auth:expired"));
    }
    return Promise.reject(normalised);
  }
);

export function setToken(token, { days = 7 } = {}) {
  Cookies.set(TOKEN_COOKIE, token, { expires: days, sameSite: "lax" });
}
export function clearToken() { Cookies.remove(TOKEN_COOKIE); }
export function getToken()   { return Cookies.get(TOKEN_COOKIE); }
