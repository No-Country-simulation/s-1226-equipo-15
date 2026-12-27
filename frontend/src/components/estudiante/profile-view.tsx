import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { cn } from "@/lib/utils";

/** Nivel de dominio 0–1 → Bueno ≥ 0.8 · Medio 0.6–0.79 · Bajo < 0.6 (docs/mastery.md) */
type MasteryLevel = "good" | "medium" | "low";

function masteryLevel(value: number): MasteryLevel {
  if (value >= 0.8) return "good";
  if (value >= 0.6) return "medium";
  return "low";
}

const LEVEL_STYLES: Record<
  MasteryLevel,
  { label: string; badge: string; bar: string }
> = {
  good: {
    label: "Bueno",
    badge: "bg-status-good-bg text-status-good-text",
    bar: "bg-status-good",
  },
  medium: {
    label: "Medio",
    badge: "bg-status-medium-bg text-status-medium-text",
    bar: "bg-status-medium",
  },
  low: {
    label: "Bajo",
    badge: "bg-status-support-bg text-status-support-text",
    bar: "bg-status-support",
  },
};

export interface TopicMasteryItem {
  id: string;
  name: string;
  mastery: number; // 0..1
  recurringErrors?: string[];
}

export interface ProfileViewProps {
  studentName?: string;
  courseName?: string;
  topics?: TopicMasteryItem[];
}

/** Datos de demostración (SQL básico — D1 / D15). Sustituir cuando haya API de perfil. */
const DEMO_TOPICS: TopicMasteryItem[] = [
  {
    id: "1",
    name: "SELECT y filtros básicos",
    mastery: 0.85,
    recurringErrors: [],
  },
  {
    id: "2",
    name: "JOINs y relaciones",
    mastery: 0.68,
    recurringErrors: ["Confundir INNER con LEFT JOIN"],
  },
  {
    id: "3",
    name: "Agregaciones (GROUP BY)",
    mastery: 0.42,
    recurringErrors: ["Olvidar HAVING", "Mezclar columnas no agregadas"],
  },
  {
    id: "4",
    name: "Subconsultas",
    mastery: 0.55,
  },
];

function MasteryBar({ value, label }: { value: number; label: string }) {
  const pct = Number.isFinite(value)
    ? Math.round(Math.min(1, Math.max(0, value)) * 100)
    : 0;
  const level = masteryLevel(value);
  const styles = LEVEL_STYLES[level];

  return (
    <div className="flex items-center gap-3">
      <div
        className="h-2 flex-1 overflow-hidden rounded-pill bg-muted"
        role="progressbar"
        aria-label={`Dominio de ${label}`}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
      >
        <div
          className={cn("h-full rounded-pill transition-[width]", styles.bar)}
          style={{ width: `${pct}%` }}
        />
      </div>
      <span className="min-w-10 text-right font-sans text-xs tabular-nums text-muted-foreground">
        {pct}%
      </span>
    </div>
  );
}

export function ProfileView({
  studentName = "Estudiante demo",
  courseName = "SQL básico",
  topics = DEMO_TOPICS,
}: ProfileViewProps) {
  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-6">
      <header className="flex flex-col gap-1">
        <h1 className="font-heading text-2xl font-semibold text-foreground">
          Mi perfil
        </h1>
        <p className="text-sm text-muted-foreground">
          Resumen de tu espacio de aprendizaje
        </p>
      </header>

      {/* Identidad */}
      <Card>
        <CardHeader className="flex flex-row items-center gap-4">
          <div
            className="flex size-14 shrink-0 items-center justify-center rounded-xl bg-brand-lavender-soft font-heading text-lg font-semibold text-brand-lavender-accessible"
            aria-hidden
          >
            {studentName
              .split(" ")
              .map((w) => w[0])
              .join("")
              .slice(0, 2)
              .toUpperCase()}
          </div>
          <div className="min-w-0">
            <CardTitle className="truncate text-lg">{studentName}</CardTitle>
            <CardDescription>Curso · {courseName}</CardDescription>
          </div>
        </CardHeader>
      </Card>

      {/* Espacio de aprendizaje */}
      <section aria-labelledby="learning-space-heading" className="flex flex-col gap-3">
        <h2
          id="learning-space-heading"
          className="font-heading text-base font-semibold text-foreground"
        >
          Espacio de aprendizaje
        </h2>

        {topics.length === 0 ? (
          <Card>
            <CardContent className="py-8 text-center text-sm text-muted-foreground">
              Todavía no hay datos de dominio. Completá tu primer quiz para
              verlos acá.
            </CardContent>
          </Card>
        ) : (
          <ul className="flex flex-col gap-3">
            {topics.map((topic) => {
              const level = masteryLevel(topic.mastery);
              const styles = LEVEL_STYLES[level];
              const errors = topic.recurringErrors ?? [];

              return (
                <li key={topic.id}>
                  <Card size="sm">
                    <CardHeader className="flex flex-row items-start justify-between gap-3">
                      <CardTitle className="text-sm">{topic.name}</CardTitle>
                      <span
                        className={cn(
                          "rounded-pill px-2.5 py-0.5 text-xs font-medium",
                          styles.badge
                        )}
                      >
                        {styles.label}
                      </span>
                    </CardHeader>
                    <CardContent className="flex flex-col gap-2">
                      <MasteryBar value={topic.mastery} label={topic.name} />
                      {errors.length > 0 ? (
                        <details className="text-xs text-muted-foreground">
                          <summary className="cursor-pointer select-none hover:text-foreground">
                            {errors.length === 1
                              ? "1 error recurrente"
                              : `${errors.length} errores recurrentes`}
                          </summary>
                          <ul className="mt-1 list-inside list-disc pl-1">
                            {errors.map((e) => (
                              <li key={e}>{e}</li>
                            ))}
                          </ul>
                        </details>
                      ) : null}
                    </CardContent>
                  </Card>
                </li>
              );
            })}
          </ul>
        )}
      </section>
    </div>
  );
}
