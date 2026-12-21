// CONTRATO PROPUESTO: confirmar con quien implemente el endpoint.
// POST /api/chat  { courseId, messages: [{ role, content }] }
// Respuesta SSE:  event: token    data: {"text": "..."}
//                 event: citation data: {"id","title","snippet"}
//                 event: done     data: {}
//                 event: error    data: {"message": "..."}
export type Course = { id: string; name: string };
export type Citation = { id: string; title: string; snippet: string };
export type ChatRequest = { courseId: string; messages: { role: "user" | "assistant"; content: string }[] };
export type StreamEvent = { type: "token"; text: string } | { type: "citation"; citation: Citation };
export type Stream = (req: ChatRequest, onEvent: (e: StreamEvent) => void, signal: AbortSignal) => Promise<void>;

export const streamChat: Stream = async (req, onEvent, signal) => {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    body: JSON.stringify(req),
    signal,
  });
  if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`);
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split(/\r?\n\r?\n/);
      buffer = blocks.pop()!;
      for (const block of blocks) {
        let name = "message";
        const data: string[] = [];
        for (const line of block.split(/\r?\n/)) {
          if (line.startsWith("event:")) name = line.slice(6).trim();
          if (line.startsWith("data:")) data.push(line.slice(5).trimStart());
        }
        if (name === "done") return;
        if (!data.length) continue;
        const payload = JSON.parse(data.join("\n"));
        if (name === "error") throw new Error(payload.message);
        if (name === "token") onEvent({ type: "token", text: payload.text });
        if (name === "citation") onEvent({ type: "citation", citation: payload });
      }
    }
    throw new Error("La respuesta se cortó antes de terminar");
  } finally {
    reader.cancel().catch(() => {});
  }
};
