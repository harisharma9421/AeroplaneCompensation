import { api, setToken, clearToken } from "./axios";

/**
 * Spring Boot auth endpoints.
 * Expected response shape for /auth/login and /auth/signup:
 *   { token: string, user: { id, name, email, role } }
 * The token is set as a cookie; the user object is returned to the caller
 * for AuthContext to hydrate.
 */

export async function login({ email, password }) {
  const { data } = await api.post("/auth/login", { email, password });
  if (data?.token) setToken(data.token);
  return data;
}

export async function signup({ name, email, password }) {
  const { data } = await api.post("/auth/signup", { name, email, password });
  if (data?.token) setToken(data.token);
  return data;
}

export async function me() {
  const { data } = await api.get("/auth/me");
  return data;
}

export function logout() {
  clearToken();
}
