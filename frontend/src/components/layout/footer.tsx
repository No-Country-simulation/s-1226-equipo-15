"use client";

import Link from "next/link";
import { Sparkles } from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import {
  MOTION_SPRINGS,
  VIEWPORT_ONCE,
  createStaggerContainer,
  fadeUpVariants,
} from "@/lib/motion";

const LANDING_SECTIONS = [
  { href: "#section-key-concepts", label: "Conceptos clave" },
  { href: "#section-common-errors", label: "Errores comunes" },
  { href: "#section-essential-tools", label: "Herramientas" },
  { href: "#section-feedback-strategies", label: "Retroalimentación" },
  { href: "#section-wrapping-up", label: "Cierre de clase" },
  { href: "#section-invoice-payment", label: "Planes y pago" },
] as const;

const STUDENT_LINKS = [
  { href: "/estudiante", label: "Inicio estudiante" },
  { href: "/estudiante/tutor", label: "Tutor IA en sesión" },
  { href: "/estudiante/temas", label: "Estudiar SQL básico" },
  { href: "/estudiante/progreso", label: "Mi progreso" },
] as const;

const TEACHER_LINKS = [
  { href: "/docente", label: "Panel general" },
  { href: "/docente/estudiantes", label: "Estudiantes y registro" },
  { href: "/docente/recursos", label: "Recursos de aprendizaje" },
  { href: "/docente/temario", label: "Temario de estudio" },
] as const;

const footerStagger = createStaggerContainer(0.08, 0.04);

export function Footer() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <footer className="relative z-20 border-t border-border bg-surface-subtle">
      <motion.div
        variants={footerStagger}
        initial="hidden"
        whileInView="visible"
        viewport={VIEWPORT_ONCE}
        className="mx-auto max-w-[1280px] px-6 py-12 lg:px-12"
      >
        <div className="grid grid-cols-1 gap-10 md:grid-cols-12">
          {/* Columna de marca */}
          <motion.div variants={fadeUpVariants} className="md:col-span-5">
            <Link
              href="/"
              className="inline-flex items-center gap-2.5 font-heading text-base font-semibold text-text-primary"
            >
              <motion.span
                whileHover={
                  shouldReduceMotion ? undefined : { rotate: -8, scale: 1.08 }
                }
                transition={MOTION_SPRINGS.pop}
                className="flex size-8 items-center justify-center rounded-lg bg-brand-lavender-accessible text-surface-card"
              >
                <Sparkles className="size-4" aria-hidden="true" />
              </motion.span>
              <span>AI Learning Mentor</span>
            </Link>

            <p className="mt-3 max-w-sm font-sans text-sm leading-relaxed text-text-secondary">
              Mentor de aprendizaje con IA para cursos de{" "}
              <span className="font-medium text-text-primary">SQL básico</span>.
              Práctica guiada, evaluación con rúbricas y seguimiento en tiempo
              real.
            </p>

            <div className="mt-4 inline-flex items-center gap-2 rounded-pill bg-surface-card px-3 py-1 border border-border">
              <span
                aria-hidden="true"
                className="size-2 rounded-full bg-brand-orange"
              />
              <span className="font-sans text-xs font-medium text-text-secondary">
                Simulación No Country · Equipo 15
              </span>
            </div>
          </motion.div>

          {/* Enlaces de la landing */}
          <motion.div variants={fadeUpVariants} className="md:col-span-3">
            <h2 className="font-heading text-sm font-semibold text-text-primary">
              Presentación
            </h2>
            <ul className="mt-3 space-y-2">
              {LANDING_SECTIONS.map((item) => (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className="font-sans text-sm text-text-secondary transition-colors hover:text-brand-lavender-accessible"
                  >
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </motion.div>

          {/* Enlaces Estudiante */}
          <motion.div variants={fadeUpVariants} className="md:col-span-2">
            <h2 className="font-heading text-sm font-semibold text-text-primary">
              Estudiante
            </h2>
            <ul className="mt-3 space-y-2">
              {STUDENT_LINKS.map((item) => (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className="font-sans text-sm text-text-secondary transition-colors hover:text-brand-lavender-accessible"
                  >
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </motion.div>

          {/* Enlaces Docente */}
          <motion.div variants={fadeUpVariants} className="md:col-span-2">
            <h2 className="font-heading text-sm font-semibold text-text-primary">
              Docente
            </h2>
            <ul className="mt-3 space-y-2">
              {TEACHER_LINKS.map((item) => (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    className="font-sans text-sm text-text-secondary transition-colors hover:text-brand-lavender-accessible"
                  >
                    {item.label}
                  </Link>
                </li>
              ))}
            </ul>
          </motion.div>
        </div>

        {/* Barra inferior */}
        <motion.div
          variants={fadeUpVariants}
          className="mt-10 flex flex-col items-start justify-between gap-3 border-t border-border pt-6 sm:flex-row sm:items-center"
        >
          <p className="font-sans text-xs text-text-secondary">
            © 2026 AI Learning Mentor
          </p>
          <p className="font-sans text-xs text-text-secondary">
            Diseñado con <span className="font-medium text-brand-lavender-accessible">IA-LEARNING-MENTOR-DS</span>
          </p>
        </motion.div>
      </motion.div>
    </footer>
  );
}
