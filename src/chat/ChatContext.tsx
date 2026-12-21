import { createContext, useContext, useEffect, useReducer, useRef, type ReactNode } from "react";
import type { Citation, Course, Stream, StreamEvent } from "./api";

export type Message = {
  id: string; role: "user" | "assistant"; content: string; citations: Citation[];
  status: "loading" | "streaming" | "done" | "error" | "stopped";
};
type State = { course: Course | null; messages: Message[] };
type Action =
  | { type: "course"; course: Course | null }
  | { type: "start"; messages: Message[] }
  | { type: "event"; id: string; event: StreamEvent }
  | { type: "end"; id: string; status: "done" | "error" | "stopped" };

function reducer(state: State, a: Action): State {
  if (a.type === "course") return { course: a.course, messages: [] };
  if (a.type === "start") return { ...state, messages: a.messages };
  return {
    ...state,
    messages: state.messages.map((m) => {
      if (m.id !== a.id) return m;
      if (a.type === "end") return { ...m, status: a.status };
      if (a.event.type === "token") return { ...m, status: "streaming", content: m.content + a.event.text };
      return { ...m, citations: [...m.citations, a.event.citation] };
    }),
  };
}

const newMessage = (role: Message["role"], content: string): Message => ({
  id: Math.random().toString(36).slice(2), role, content, citations: [],
  status: role === "user" ? "done" : "loading",
});

function useChatStore(stream: Stream) {
  const [state, dispatch] = useReducer(reducer, { course: null, messages: [] });
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  const busy = state.messages.some((m) => m.status === "loading" || m.status === "streaming");

  async function run(history: Message[]) {
    if (!state.course || active.current) return;
    const controller = new AbortController();
    active.current = controller;
    const reply = newMessage("assistant", "");
    dispatch({ type: "start", messages: [...history, reply] });
    let status: "done" | "error" | "stopped" = "done";
    try {
      await stream(
        {
          courseId: state.course.id,
          messages: history.filter((m) => m.content).map(({ role, content }) => ({ role, content })),
        },
        (event) => { if (!controller.signal.aborted) dispatch({ type: "event", id: reply.id, event }); },
        controller.signal,
      );
    } catch {
      status = "error";
    }
    if (controller.signal.aborted) status = "stopped";
    dispatch({ type: "end", id: reply.id, status });
    if (active.current === controller) active.current = null;
  }

  return {
    ...state,
    busy,
    send: (text: string) => run([...state.messages, newMessage("user", text)]),
    retry: () => run(state.messages.slice(0, -1)),
    stop: () => active.current?.abort(),
    setCourse: (course: Course | null) => {
      active.current?.abort();
      active.current = null;
      dispatch({ type: "course", course });
    },
  };
}

const Ctx = createContext<ReturnType<typeof useChatStore> | null>(null);
export function ChatProvider({ stream, children }: { stream: Stream; children: ReactNode }) {
  return <Ctx.Provider value={useChatStore(stream)}>{children}</Ctx.Provider>;
}
export function useChat() {
  const value = useContext(Ctx);
  if (!value) throw new Error("useChat requiere ChatProvider");
  return value;
}
