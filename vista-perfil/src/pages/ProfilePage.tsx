import { useEffect, useState } from "react";
import { getStudentProfile, type StudentProfile, type TopicMastery } from "../api/client";
import { MasteryBar } from "../components/MasteryBar";

type State =
  | { status: "loading" }
  | { status: "error" }
  | { status: "ready"; profile: StudentProfile };

export function ProfilePage({ studentId }: { studentId: string }) {
  const [state, setState] = useState<State>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const ctrl = new AbortController();
    setState({ status: "loading" });
    getStudentProfile(studentId, ctrl.signal).then(
      (profile) => { if (!ctrl.signal.aborted) setState({ status: "ready", profile }); },
      () => { if (!ctrl.signal.aborted) setState({ status: "error" }); },
    );
    return () => ctrl.abort();
  }, [studentId, attempt]);

  return (
    <main className="profile">
      <h1>Tu perfil</h1>
      {state.status === "loading" && <p role="status">Cargando perfil…</p>}
      {state.status === "error" && (
        <div role="alert">
          <p>No pudimos cargar el perfil.</p>
          <button onClick={() => setAttempt((n) => n + 1)}>Reintentar</button>
        </div>
      )}
      {state.status === "ready" && (state.profile.topics.length === 0
        ? <p>Todavía no hay datos de dominio. Completá tu primer quiz para verlos acá.</p>
        : <ul className="topics">{state.profile.topics.map((t) => <Topic key={t.topic_id} topic={t} />)}</ul>)}
    </main>
  );
}

function Topic({ topic }: { topic: TopicMastery }) {
  const n = topic.recurring_errors.length;
  return (
    <li className="topic">
      <h2>{topic.name}</h2>
      <MasteryBar value={topic.mastery} label={topic.name} />
      {n > 0 && (
        <details className="errors">
          <summary>{n === 1 ? "1 error recurrente" : `${n} errores recurrentes`}</summary>
          <ul>{topic.recurring_errors.map((e) => <li key={e.description}>{e.description} (×{e.count})</li>)}</ul>
        </details>
      )}
    </li>
  );
}
