import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { ChatProvider } from "./ChatContext";
import { ChatView } from "./ChatView";
import { streamChat, type Stream, type StreamEvent } from "./api";

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

function open(stream: Stream) {
  render(<ChatProvider stream={stream}><ChatView courses={[{ id: "a", name: "Álgebra" }]} /></ChatProvider>);
  fireEvent.click(screen.getByRole("button", { name: "Álgebra" }));
}
function ask(text = "Hola") {
  const box = screen.getByLabelText("Tu pregunta");
  fireEvent.change(box, { target: { value: text } });
  fireEvent.keyDown(box, { key: "Enter" });
}

test("vacío, cargando, streaming y citas", async () => {
  let emit!: (e: StreamEvent) => void;
  let finish!: () => void;
  open((_r, onEvent) => new Promise<void>((resolve) => { emit = onEvent; finish = resolve; }));
  screen.getByText(/primera duda/);
  ask();
  screen.getByText(/pensando/);
  act(() => emit({ type: "token", text: "Una " }));
  act(() => emit({ type: "token", text: "pista" }));
  screen.getByText("Una pista");
  await act(async () => {
    emit({ type: "citation", citation: { id: "1", title: "Unidad 1", snippet: "Texto fuente" } });
    finish();
  });
  const details = screen.getByText("Unidad 1").closest("details")!;
  expect(details.open).toBe(false);
  fireEvent.click(screen.getByText("Unidad 1"));
  expect(details.open).toBe(true);
});

test("error y reintento sin duplicar la pregunta", async () => {
  const stream = vi.fn<Stream>()
    .mockRejectedValueOnce(new Error("x"))
    .mockImplementationOnce(async (_r, on) => on({ type: "token", text: "Ya está" }));
  open(stream);
  ask();
  fireEvent.click(await screen.findByRole("button", { name: "Reintentar" }));
  await screen.findByText("Ya está");
  expect(stream.mock.calls[1][0].messages).toEqual([{ role: "user", content: "Hola" }]);
});

test("sin conexión bloquea el envío y se recupera", () => {
  const online = vi.spyOn(navigator, "onLine", "get").mockReturnValue(false);
  const stream = vi.fn<Stream>(async () => {});
  open(stream);
  screen.getByText(/Sin conexión/);
  ask();
  expect(stream).not.toHaveBeenCalled();
  online.mockReturnValue(true);
  act(() => { window.dispatchEvent(new Event("online")); });
  expect(screen.queryByText(/Sin conexión/)).toBeNull();
});

test("Shift+Enter no envía y Detener cancela", async () => {
  const stream = vi.fn<Stream>((_r, _e, signal) =>
    new Promise<void>((_res, reject) => signal.addEventListener("abort", () => reject(new Error()))));
  open(stream);
  const box = screen.getByLabelText("Tu pregunta");
  fireEvent.change(box, { target: { value: "a" } });
  fireEvent.keyDown(box, { key: "Enter", shiftKey: true });
  expect(stream).not.toHaveBeenCalled();
  ask();
  await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Detener" })); });
  screen.getByText("Respuesta detenida.");
});

function sse(...chunks: string[]) {
  const body = new ReadableStream({
    start(c) { chunks.forEach((x) => c.enqueue(new TextEncoder().encode(x))); c.close(); },
  });
  vi.stubGlobal("fetch", async () => new Response(body));
}
const req = { courseId: "a", messages: [] };

test("SSE: une fragmentos partidos", async () => {
  sse('event: token\r\ndata: {"te', 'xt":"hola"}\r\n\r', "\nevent: done\ndata: {}\n\n");
  const events: StreamEvent[] = [];
  await streamChat(req, (e) => events.push(e), new AbortController().signal);
  expect(events).toEqual([{ type: "token", text: "hola" }]);
});

test("SSE: un corte sin done es error", async () => {
  sse('event: token\ndata: {"text":"a"}\n\n');
  await expect(streamChat(req, () => {}, new AbortController().signal)).rejects.toThrow(/cortó/);
});
