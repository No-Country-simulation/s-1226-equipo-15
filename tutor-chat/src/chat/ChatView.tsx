import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { useChat, type Message } from "./ChatContext";
import type { Course } from "./api";
import "./chat.css";

function subscribe(cb: () => void) {
  window.addEventListener("online", cb);
  window.addEventListener("offline", cb);
  return () => {
    window.removeEventListener("online", cb);
    window.removeEventListener("offline", cb);
  };
}

export function ChatView({ courses }: { courses: Course[] }) {
  const { course, messages, busy, send, stop, setCourse } = useChat();
  const online = useSyncExternalStore(subscribe, () => navigator.onLine);
  const [draft, setDraft] = useState("");
  const list = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const follow = useRef(true);

  useEffect(() => { if (course) input.current?.focus(); }, [course]);
  useEffect(() => {
    if (follow.current && list.current) list.current.scrollTop = list.current.scrollHeight;
  }, [messages]);

  if (!course)
    return (
      <main className="chat picker">
        <h1>¿Qué curso quieres repasar?</h1>
        {courses.length === 0 && <p>Todavía no hay cursos disponibles.</p>}
        {courses.map((c) => (
          <button key={c.id} onClick={() => setCourse(c)}>{c.name}</button>
        ))}
      </main>
    );

  const canSend = online && !busy && draft.trim() !== "";
  function submit() {
    if (!canSend) return;
    follow.current = true;
    send(draft.trim());
    setDraft("");
    input.current?.focus();
  }
  const last = messages[messages.length - 1];

  return (
    <main className="chat">
      <header>
        <h1>{course.name}</h1>
        <button onClick={() => { setDraft(""); setCourse(null); }}>Cambiar curso</button>
      </header>
      {!online && <p className="banner" role="alert">Sin conexión. Podrás enviar cuando vuelva la red.</p>}
      <div
        className="list" ref={list} role="log" aria-live="off" aria-label="Conversación" tabIndex={0}
        onScroll={(e) => {
          const el = e.currentTarget;
          follow.current = el.scrollHeight - el.scrollTop - el.clientHeight < 80;
        }}
      >
        {messages.length === 0 && (
          <p className="empty">Escribe tu primera duda sobre el curso. El tutor te dará pistas y citará sus fuentes.</p>
        )}
        {messages.map((m) => <Bubble key={m.id} message={m} isLast={m === last} online={online} />)}
      </div>
      <p className="sr" role="status">
        {busy ? "El tutor está respondiendo" : last?.status === "done" ? `Respuesta del tutor: ${last.content}` : ""}
      </p>
      <form onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <textarea
          ref={input} value={draft} rows={2} aria-label="Tu pregunta" placeholder="Escribe tu pregunta"
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              submit();
            }
          }}
        />
        {busy
          ? <button type="button" onClick={stop}>Detener</button>
          : <button type="submit" disabled={!canSend}>Enviar</button>}
      </form>
    </main>
  );
}

function Bubble({ message: m, isLast, online }: { message: Message; isLast: boolean; online: boolean }) {
  const { retry, busy } = useChat();
  return (
    <article className={m.role} aria-label={m.role === "user" ? "Tú" : "Tutor"}>
      {m.content && <p>{m.content}</p>}
      {m.status === "loading" && <p className="muted">El tutor está pensando…</p>}
      {m.status === "stopped" && <p className="muted">Respuesta detenida.</p>}
      {m.status === "error" && (
        <div className="error" role="alert">
          <p>No se pudo completar la respuesta.</p>
          {isLast && <button onClick={retry} disabled={!online || busy}>Reintentar</button>}
        </div>
      )}
      {m.citations.length > 0 && (
        <ul aria-label="Fuentes">
          {m.citations.map((c) => (
            <li key={c.id}>
              <details>
                <summary>{c.title}</summary>
                <blockquote>{c.snippet}</blockquote>
              </details>
            </li>
          ))}
        </ul>
      )}
    </article>
  );
}
