import Link from "next/link";
import { cn } from "@/lib/utils";

export type AppRole = "landing" | "estudiante" | "docente";

const ROLE_LABELS: Record<AppRole, string> = {
  landing: "Inicio",
  estudiante: "Estudiante",
  docente: "Docente",
};

export interface NavbarProps {
  role: AppRole;
  className?: string;
}

export function Navbar({ role, className }: NavbarProps) {
  return (
    <header
      className={cn(
        "sticky top-0 z-20 flex h-14 w-full items-center justify-between border-b border-border bg-card px-6",
        className
      )}
    >
      <div className="flex items-center gap-3">
        <Link
          href="/"
          className="font-heading text-base font-semibold text-foreground"
        >
          AI Learning Mentor
        </Link>
        {role !== "landing" ? (
          <span className="rounded-pill bg-secondary px-2.5 py-0.5 text-xs font-medium text-secondary-foreground">
            {ROLE_LABELS[role]}
          </span>
        ) : null}
      </div>

      <nav aria-label="Navegación principal" className="flex items-center gap-4 text-sm">
        <Link
          href="/estudiante"
          className="font-medium text-muted-foreground transition-colors hover:text-primary"
        >
          Estudiante
        </Link>
        <Link
          href="/docente"
          className="font-medium text-muted-foreground transition-colors hover:text-primary"
        >
          Docente
        </Link>
      </nav>
    </header>
  );
}
