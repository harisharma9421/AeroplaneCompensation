import { api } from "./axios";

/**
 * Sends a turn to the AI assistant. Spring Boot forwards to the Python
 * /explain endpoint and returns the grounded answer plus decision data.
 *
 *   payload = { flight: {...}, question: "Why no compensation?" }
 *
 * Response shape:
 *   { explanation: string, prediction?: object }
 */
export async function askAssistant(payload) {
  const { data } = await api.post("/chat", payload);
  return data;
}
