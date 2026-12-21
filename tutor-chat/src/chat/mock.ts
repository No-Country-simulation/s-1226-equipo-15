import type { Stream } from "./api";

export const mockStream: Stream = async (_req, onEvent, signal) => {
  for (const word of "Antes de responder, una pista: ¿qué dice el material sobre la definición?".split(" ")) {
    await new Promise((r) => setTimeout(r, 90));
    if (signal.aborted) throw new DOMException("Cancelado", "AbortError");
    onEvent({ type: "token", text: word + " " });
  }
  onEvent({ type: "citation", citation: { id: "1", title: "Fuente de ejemplo", snippet: "Fragmento simulado." } });
};
