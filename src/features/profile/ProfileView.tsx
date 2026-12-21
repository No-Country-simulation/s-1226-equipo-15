import { useEffect, useState } from "react";
import { getStudentProfile, type StudentProfile } from "./api";
import { MasteryBar } from "./MasteryBar";
import "./profile.css";

type State =
  | { status: "loading" }
  | { status: "error" }
  | { status: "ready"; profile: StudentProfile };

export function ProfileView({ studentId }: { studentId: string }) {
  const [state, setState] = useState<State>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setState({ status: "loading" });
    getStudentProfile(studentId, controller.signal)
      .then((profile) => {
        if (!controller.signal.aborted) setState({ status: "ready", profile });
      })
      .catch(() => {
        if (!controller.signal.aborted) setState({ status: "error" });
      });
    return () => controller.abort();
  }, [studentId, attempt]);

  if (state.status === "loading") {
    return <p role="status">Cargando perfil…</p>;
  }

  if (state.status === "error") {
    return (
      <div role="alert">
        <p>No pudimos cargar el perfil.</p>
        <button type="button" onClick={() => setAttempt((n) => n + 1)}>
          Reintentar
        </button>
      </div>
    );
  }

  const { topics } = state.profile;
  if (topics.length === 0) {
    return <p>Todavía no hay datos de dominio. Aparecerán después de tu primera evaluación.</p>;
  }

  return (
    <section className="profile">
      <h1>Tu dominio por tema</h1>
      <ul>
        {topics.map((topic) => (
          <li key={topic.topicId}>
            <MasteryBar label={topic.topicName} value={topic.mastery} />
            {topic.recurringErrors.length > 0 && (
              <details>
                <summary>Errores recurrentes: {topic.recurringErrors.length}</summary>
                <ul>
                  {topic.recurringErrors.map((error) => (
                    <li key={error.description}>
                      {error.description} (veces: {error.count})
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
