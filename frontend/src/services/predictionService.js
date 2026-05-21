import { api } from "./axios";

export async function predict(payload) {
  const { data } = await api.post("/predict", payload);
  return data;
}

export async function getHistory({ from, to } = {}) {
  const { data } = await api.get("/history", { params: { from, to } });
  return Array.isArray(data) ? data : data?.items || [];
}

export async function getHistoryById(id) {
  const { data } = await api.get(`/history/${id}`);
  return data;
}
