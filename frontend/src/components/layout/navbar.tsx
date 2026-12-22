"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, Sparkles, X } from "lucide-react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { Button } from "@/components/ui/button";
import {
  MOTION_DURATIONS,
  MOTION_EASE,
  MOTION_SPRINGS,
  popButtonInteraction,
} from "@/lib/motion";
import { cn } from "@/lib/utils";

export type AppRole = "landing" | "estudiante" | "docente";

const ROLE_LABELS: Record<AppRole, string> = {
  landing: "Inicio",
  estudiante: "Estudiante",
  docente: "Docente",
};

const LANDING_LINKS = [
  { href: "#section-key-concepts", label: "Conceptos" },
  { href: "#section-common-errors", label: "Errores comunes" },
  { href: "#section-essential-tools", label: "Herramientas" },
  { href: "#section-feedback-strategies", label: "Retroalimentación" },
  { href: "#section-invoice-payment", label: "Planes" },
] as const;

export interface NavbarProps {
  role: AppRole;
  className?: string;
}

export function Navbar({ role, className }: NavbarProps) {
  const pathname = usePathname();
  const shouldReduceMotion = useReducedMotion();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isStudentActive = role === "estudiante" || pathname.startsWith("/estudiante");
  const isTeacherActive = role === "docente" || pathname.startsWith("/docente");

  return (
    <header
      className={cn(
        "sticky top-0 z-30 w-full border-b border-border bg-surface-card/95 backdrop-blur-sm",
        className
      )}
    >
      <div className="mx-auto flex h-16 max-w-[1280px] items-center justify-between gap-4 px-6">
        {/* Marca + badge de rol */}
        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="group flex items-center gap-2.5 font-heading text-base font-semibold text-text-primary transition-colors hover:text-brand-lavender-accessible"
          >
            <motion.span
              whileHover={shouldReduceMotion ? undefined : { rotate: -8, scale: 1.08 }}
              whileTap={shouldReduceMotion ? undefined : { scale: 0.92 }}
              transition={MOTION_SPRINGS.pop}
              className="flex size-8 items-center justify-center rounded-lg bg-brand-lavender-accessible text-surface-card"
            >
              <Sparkles className="size-4" aria-hidden="true" />
            </motion.span>
            <span>AI Learning Mentor</span>
          </Link>

          {role !== "landing" ? (
            <span className="rounded-pill bg-secondary px-2.5 py-0.5 font-sans text-xs font-medium text-secondary-foreground">
              {ROLE_LABELS[role]}
            </span>
          ) : null}
        </div>

        {/* Enlaces de secciones en landing (desktop) */}
        {role === "landing" ? (
          <nav
            aria-label="Secciones de la página"
            className="hidden items-center gap-6 lg:flex"
          >
            {LANDING_LINKS.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="font-sans text-sm font-medium text-text-secondary transition-colors hover:text-brand-lavender-accessible"
              >
                {item.label}
              </Link>
            ))}
          </nav>
        ) : null}

        {/* Accesos de rol (desktop) */}
        <nav
          aria-label="Navegación principal"
          className="hidden items-center gap-2.5 md:flex"
        >
          <motion.div {...(shouldReduceMotion ? {} : popButtonInteraction)}>
            <Link href="/estudiante">
              <Button
                type="button"
                size="sm"
                variant={isStudentActive ? "default" : "outline"}
                aria-current={isStudentActive ? "page" : undefined}
              >
                Estudiante
              </Button>
            </Link>
          </motion.div>

          <motion.div {...(shouldReduceMotion ? {} : popButtonInteraction)}>
            <Link href="/docente">
              <Button
                type="button"
                size="sm"
                variant={isTeacherActive ? "default" : "warm"}
                aria-current={isTeacherActive ? "page" : undefined}
              >
                Docente
              </Button>
            </Link>
          </motion.div>
        </nav>

        {/* Botón menú móvil */}
        <Button
          type="button"
          variant="ghost"
          size="icon-sm"
          aria-label={mobileOpen ? "Cerrar menú" : "Abrir menú"}
          aria-expanded={mobileOpen}
          onClick={() => setMobileOpen((prev) => !prev)}
          className="md:hidden"
        >
          {mobileOpen ? <X className="size-5" /> : <Menu className="size-5" />}
        </Button>
      </div>

      {/* Menú móvil desplegable */}
      <AnimatePresence initial={false}>
        {mobileOpen ? (
          <motion.div
            initial={shouldReduceMotion ? { opacity: 1 } : { opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={shouldReduceMotion ? { opacity: 0 } : { opacity: 0, y: -8 }}
            transition={{ duration: MOTION_DURATIONS.fast, ease: MOTION_EASE.pop }}
            className="border-t border-border bg-surface-card px-6 py-4 md:hidden"
          >
            {role === "landing" ? (
              <nav
                aria-label="Secciones móviles"
                className="mb-4 flex flex-col gap-2"
              >
                {LANDING_LINKS.map((item) => (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className="rounded-md px-2 py-1.5 font-sans text-sm font-medium text-text-secondary transition-colors hover:bg-surface-subtle hover:text-brand-lavender-accessible"
                  >
                    {item.label}
                  </Link>
                ))}
              </nav>
            ) : null}

            <div className="flex items-center gap-2.5">
              <Link
                href="/estudiante"
                onClick={() => setMobileOpen(false)}
                className="flex-1"
              >
                <Button
                  type="button"
                  size="sm"
                  variant={isStudentActive ? "default" : "outline"}
                  className="w-full"
                >
                  Estudiante
                </Button>
              </Link>
              <Link
                href="/docente"
                onClick={() => setMobileOpen(false)}
                className="flex-1"
              >
                <Button
                  type="button"
                  size="sm"
                  variant={isTeacherActive ? "default" : "warm"}
                  className="w-full"
                >
                  Docente
                </Button>
              </Link>
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </header>
  );
}
