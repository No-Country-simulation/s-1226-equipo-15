// Contrato propuesto: acordar con backend. Si cambia, solo se toca este archivo.
export type Question = { id: string; topic: string; prompt: string } & (
  | { type: "multiple_choice"; options: { id: string; text: string }[] }
  | { type: "open" }
);
export type Quiz = { id: string; questions: Question[] };
export type Attempt = {
  score: number; // 0 a 1
  feedback: string;
  criteria: { name: string; score: number; maxScore: number; justification: string }[];
  reinforce: string[];
  mastery: { topic: string; before: number; after: number }; // 0 a 1
};
export type AttemptInput = {
  attemptId: string; // se repite al reintentar: el backend no debe contarlo dos veces
  quizId: string;
  questionId: string;
  answer: string; // id de la opción o texto libre
};
export type QuizApi = {
  createQuiz(input: { studentId: string; topic?: string }): Promise<Quiz>;
  submitAttempt(input: AttemptInput): Promise<Attempt>;
};

async function post<T>(url: string, body: unknown): Promise<T> {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(60_000),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export const httpApi = (base = ""): QuizApi => ({
  createQuiz: (input) => post(`${base}/quizzes`, input),
  submitAttempt: (input) => post(`${base}/attempts`, input),
});

/** Datos de ejemplo para desarrollar sin backend. */
export const mockApi = (delay = 600): QuizApi => {
  const wait = <T,>(v: T) => new Promise<T>((r) => setTimeout(() => r(v), delay));
  return {
    createQuiz: () =>
      wait<Quiz>({
        id: "demo",
        questions: [
          {
            id: "q1", topic: "Fracciones", type: "multiple_choice",
            prompt: "¿Cuánto es 1/2 + 1/4?",
            options: [{ id: "a", text: "2/6" }, { id: "b", text: "3/4" }],
          },
          {
            id: "q2", topic: "Fracciones", type: "open",
            prompt: "Explica por qué se necesita un denominador común.",
          },
        ],
      }),
    submitAttempt: ({ questionId, answer }) => {
      const score = questionId === "q1" ? (answer === "b" ? 1 : 0) : 0.5;
      return wait<Attempt>({
        score,
        feedback: score === 1 ? "Respuesta correcta." : "Hay algo por mejorar.",
        criteria: [{
          name: "Comprensión", score: score * 4, maxScore: 4,
          justification: "Evaluación de ejemplo.",
        }],
        reinforce: score === 1 ? [] : ["Fracciones equivalentes"],
        mastery: questionId === "q1"
          ? { topic: "Fracciones", before: 0.4, after: score ? 0.5 : 0.35 }
          : { topic: "Fracciones", before: 0.5, after: 0.55 },
      });
    },
  };
};
