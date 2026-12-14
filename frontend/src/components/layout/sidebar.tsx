"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

export interface NavItem {
  href: string;
  label: string;
}

const STUDENT_NAV: NavItem[] = [
  { href: "/estudiante", label: "Inicio" },
  { href: "/estudiante/tutor", label: "Tutor IA en sesión" },
  { href: "/estudiante/progreso", label: "Mi progreso" },
  { href: "/estudiante/temas", label: "Estudiar un tema" },
  { href: "/estudiante/examen", label: "Examen asignado" },
  { href: "/estudiante/resultado", label: "Resultado de práctica" },
  { href: "/estudiante/perfil", label: "Mi perfil" },
];

const TEACHER_NAV: NavItem[] = [
  { href: "/docente", label: "Panel general" },
  { href: "/docente/estudiantes", label: "Estudiantes y registro" },
  { href: "/docente/seguimiento", label: "Seguimiento individual" },
  { href: "/docente/recursos", label: "Recursos de aprendizaje" },
  { href: "/docente/temario", label: "Temario de estudio" },
];

export interface SidebarProps {
  role: "estudiante" | "docente";
  className?: string;
}

export function Sidebar({ role, className }: SidebarProps) {
  const pathname = usePathname();
  const items = role === "estudiante" ? STUDENT_NAV : TEACHER_NAV;

  return (
    <aside
      aria-label={`Menú de ${role}`}
      className={cn(
        "w-64 shrink-0 border-r border-sidebar-border bg-sidebar p-4",
        className
      )}
    >
      <nav className="flex flex-col gap-1">
        {items.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive ? "page" : undefined}
              className={cn(
                "rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
