import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import type { Attempt, Question, Quiz, QuizApi } from "./api";
import "./quiz.css";

const pct = (n: number) => `${Math.round(n * 100)}%`;
const newId = () => `${Date.now()}-${Math.random().toString(36).slice(2)}`;

type Props = { api: QuizApi; studentId: string; topic?: string };

export function QuizView({ api, studentId, topic }: Props) {
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [loadError, setLoadError] = useState(false);
  const [results, setResults] = useState<Attempt[]>([]);
  const [index, setIndex] = useState(0);
  const started = useRef(false);

  const load = useCallback(async () => {
    setQuiz(null);
    setLoadError(false);
    setResults([]);
    setIndex(0);
    try {
      const q = await api.createQuiz({ studentId, topic });
      if (!q.questions.length) throw new Error("Quiz vacío");
      setQuiz(q);
    } catch {
      setLoadError(true);
    }
  }, [api, studentId, topic]);

  // El ref evita generar dos quizzes en React StrictMode.
  // Para cambiar de alumno o tema, montar con otra `key`.
  useEffect(() => {
    if (started.current) return;
    started.current = true;
    void load();
  }, [load]);

  if (loadError)
    return (
      <main className="quiz">
        <div role="alert">
          <p>No pudimos generar el quiz. Revisa tu conexión e inténtalo otra vez.</p>
          <button onClick={load}>Reintentar</button>
        </div>
      </main>
    );
  if (!quiz)
    return (
      <main className="quiz">
        <p role="status">Generando tu quiz…</p>
      </main>
    );

  const total = quiz.questions.length;
  if (index >= total)
    return (
      <main className="quiz">
        <Summary results={results} onRestart={load} />
      </main>
    );

  const question = quiz.questions[index];
  const result = results[index];

  return (
    <main className="quiz">
      <label className="progress">
        Pregunta {index + 1} de {total}
        <progress max={total} value={results.length} />
      </label>
      {result ? (
        <Feedback
          result={result}
          last={index === total - 1}
          onNext={() => setIndex(index + 1)}
        />
      ) : (
        <QuestionForm
          key={question.id}
          question={question}
          submit={async (answer, attemptId) => {
            const r = await api.submitAttempt({
              attemptId, answer, quizId: quiz.id, questionId: question.id,
            });
            setResults((prev) => [...prev, r]);
          }}
        />
      )}
    </main>
  );
}

/** Lleva el foco al título al cambiar de pantalla (teclado y lectores). */
function Title({ children }: { children: string }) {
  const ref = useRef<HTMLHeadingElement>(null);
  useEffect(() => ref.current?.focus(), []);
  return <h2 ref={ref} tabIndex={-1}>{children}</h2>;
}

function QuestionForm({ question, submit }: {
  question: Question;
  submit: (answer: string, attemptId: string) => Promise<void>;
}) {
  const [answer, setAnswer] = useState("");
  const [sending, setSending] = useState(false);
  const [failed, setFailed] = useState(false);
  const lock = useRef(false); // bloquea el doble envío antes del re-render
  const attemptId = useRef(newId());

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (lock.current || !answer.trim()) return;
    lock.current = true;
    setSending(true);
    setFailed(false);
    try {
      await submit(answer.trim(), attemptId.current);
    } catch {
      lock.current = false;
      setSending(false);
      setFailed(true);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <Title>{question.prompt}</Title>
      <fieldset disabled={sending}>
        <legend className="sr-only">Tu respuesta</legend>
        {question.type === "multiple_choice" ? (
          <MultipleChoice options={question.options} value={answer} onChange={setAnswer} />
        ) : (
          <OpenAnswer value={answer} onChange={setAnswer} />
        )}
      </fieldset>
      {failed && (
        <p role="alert">No pudimos corregir tu respuesta. Sigue aquí: vuelve a intentarlo.</p>
      )}
      {sending && <p role="status">Corrigiendo tu respuesta…</p>}
      <button type="submit" disabled={sending || !answer.trim()}>
        {failed ? "Reintentar envío" : "Enviar respuesta"}
      </button>
    </form>
  );
}

function MultipleChoice({ options, value, onChange }: {
  options: { id: string; text: string }[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <>
      {options.map((o) => (
        <label className="option" key={o.id}>
          <input type="radio" name="answer" value={o.id}
            checked={value === o.id} onChange={() => onChange(o.id)} />
          {o.text}
        </label>
      ))}
    </>
  );
}

function OpenAnswer({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <label>
      Escribe tu respuesta
      <textarea rows={6} value={value} onChange={(e) => onChange(e.target.value)} />
    </label>
  );
}

function Feedback({ result, last, onNext }: {
  result: Attempt; last: boolean; onNext: () => void;
}) {
  return (
    <section>
      <Title>{`Puntaje: ${pct(result.score)}`}</Title>
      <p>{result.feedback}</p>
      <h3>Explicación por criterio</h3>
      <ul>
        {result.criteria.map((c) => (
          <li key={c.name}>
            <strong>{c.name}: {c.score}/{c.maxScore}</strong>
            <p>{c.justification}</p>
          </li>
        ))}
      </ul>
      {result.reinforce.length > 0 && (
        <>
          <h3>Qué reforzar</h3>
          <ul>{result.reinforce.map((r) => <li key={r}>{r}</li>)}</ul>
        </>
      )}
      <button onClick={onNext}>{last ? "Ver resumen" : "Siguiente pregunta"}</button>
    </section>
  );
}

function Summary({ results, onRestart }: { results: Attempt[]; onRestart: () => void }) {
  // Por tema: dominio antes del primer intento y después del último.
  const topics = new Map<string, { before: number; after: number }>();
  for (const { mastery: m } of results)
    topics.set(m.topic, { before: topics.get(m.topic)?.before ?? m.before, after: m.after });
  const average = results.reduce((sum, r) => sum + r.score, 0) / results.length;

  return (
    <section>
      <Title>Quiz terminado</Title>
      <p>Puntaje promedio: {pct(average)}</p>
      <h3>Cambio de dominio por tema</h3>
      <ul>
        {[...topics].map(([name, { before, after }]) => {
          const diff = Math.round(after * 100) - Math.round(before * 100);
          return (
            <li key={name}>
              <strong>{name}</strong>: de {pct(before)} a {pct(after)} (
              {diff > 0 ? "+" : ""}{diff} puntos)
            </li>
          );
        })}
      </ul>
      <button onClick={onRestart}>Hacer otro quiz</button>
    </section>
  );
}
