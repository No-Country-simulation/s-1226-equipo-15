"use client";

import { motion, useReducedMotion } from "motion/react";
import {
  MOTION_SPRINGS,
  VIEWPORT_ONCE,
  createStaggerContainer,
  fadeUpVariants,
} from "@/lib/motion";
import { StarBurstDecoration } from "./star-burst";

interface ToolFeatureItem {
  number: string;
  title: string;
  description: string;
  isPrimary?: boolean;
}

interface RightMetricItem {
  value: string;
  label: string;
}

const TOOL_FEATURES: ToolFeatureItem[] = [
  {
    number: "01",
    title: "Sitios web y plataformas en línea",
    description:
      "Encuentra recursos confiables, explicaciones claras y práctica guiada en un solo lugar.",
    isPrimary: true,
  },
  {
    number: "02",
    title: "Apps y métodos prácticos",
    description:
      "Crea rutinas con apps interactivas, pequeños retos y retroalimentación inmediata.",
  },
];

const RIGHT_METRICS: RightMetricItem[] = [
  { value: "+712.123K", label: "Plataformas de aprendizaje" },
  { value: "+277.565", label: "Sitios web" },
  { value: "+891.111M", label: "Libros y recursos" },
];

const staggerContainer = createStaggerContainer(0.09, 0.05);

export function EssentialToolsForLearningSection() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section
      aria-labelledby="section-essential-tools"
      className="relative overflow-hidden border-b border-border bg-surface-card"
    >
      {/* Fondo derecho en desktop (Purple media field) */}
      <div
        data-slot="purple-media-field"
        aria-hidden="true"
        className="pointer-events-none hidden bg-brand-lavender lg:absolute lg:inset-y-0 lg:right-0 lg:block lg:w-[49%]"
      />

      <div className="relative mx-auto max-w-[1280px] lg:grid lg:min-h-[720px] lg:grid-cols-12">
        {/* Columna izquierda */}
        <motion.div
          variants={staggerContainer}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="relative flex flex-col justify-center px-6 py-12 lg:col-span-6 lg:py-11 lg:pl-[62px] lg:pr-12"
        >
          {/* Adornos superiores derechos de la columna izquierda */}
          <div className="hidden lg:absolute lg:right-14 lg:top-[60px] lg:flex lg:items-center lg:gap-4">
            <StarBurstDecoration barColorClass="bg-brand-orange" />
            <motion.div
              data-slot="star-burst-horizontal"
              aria-hidden="true"
              initial={shouldReduceMotion ? { scaleX: 1 } : { scaleX: 0 }}
              whileInView={{ scaleX: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={MOTION_SPRINGS.pop}
              style={{ originX: 0 }}
              className="mt-5 h-1 w-[34px] rounded-[2px] bg-brand-orange"
            />
          </div>

          <motion.p
            data-slot="eyebrow"
            variants={fadeUpVariants}
            className="font-sans text-[13px] font-medium text-text-secondary"
          >
            Presentación didáctica
          </motion.p>

          <motion.h2
            id="section-essential-tools"
            variants={fadeUpVariants}
            className="mt-4 font-heading text-[32px] font-medium leading-[1.18] tracking-[-0.01em] sm:text-[38px] lg:text-[42px]"
          >
            <span data-slot="title-line-1" className="block text-text-primary">
              Herramientas clave
            </span>
            <span data-slot="title-line-2" className="block text-brand-lavender">
              para aprender mejor
            </span>
          </motion.h2>

          <motion.div
            variants={fadeUpVariants}
            className="mt-6 flex flex-wrap items-baseline gap-6 sm:gap-10"
          >
            <span
              data-slot="audience-metric"
              className="font-heading text-[28px] font-semibold leading-none text-brand-orange sm:text-[32px]"
            >
              +878K
            </span>
            <span
              data-slot="audience-label"
              className="font-heading text-[16px] font-medium text-text-primary"
            >
              Docentes
            </span>
          </motion.div>

          <motion.p
            data-slot="audience-note"
            variants={fadeUpVariants}
            className="mt-2 font-heading text-[14px] font-normal text-text-secondary"
          >
            Herramientas prácticas que te ayudan a avanzar.
          </motion.p>

          <motion.div
            data-slot="text-divider"
            initial={shouldReduceMotion ? { scaleX: 1 } : { scaleX: 0 }}
            whileInView={{ scaleX: 1 }}
            viewport={VIEWPORT_ONCE}
            transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
            style={{ originX: 0 }}
            className="my-7 h-[2px] w-full max-w-[459px] rounded-[1px] bg-border-timeline"
          />

          <div className="space-y-7">
            {TOOL_FEATURES.map((item) => (
              <motion.article
                key={item.number}
                variants={fadeUpVariants}
                whileHover={shouldReduceMotion ? undefined : { x: 4 }}
                transition={MOTION_SPRINGS.gentle}
                className="flex items-start gap-5 sm:gap-7"
              >
                <span
                  data-slot={item.isPrimary ? "item-01-number" : "item-02-number"}
                  className="w-[46px] shrink-0 font-heading text-[32px] font-medium leading-none text-text-primary sm:text-[36px]"
                >
                  {item.number}
                </span>
                <div className="min-w-0 flex-1">
                  <h3 className="font-heading text-[18px] font-semibold leading-snug text-text-primary sm:text-[19px]">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 font-heading text-[14px] font-normal leading-relaxed text-text-secondary">
                    {item.description}
                  </p>
                </div>
              </motion.article>
            ))}
          </div>
        </motion.div>

        {/* Columna derecha (Purple media field en mobile + Photo frame + 3 métricas) */}
        <div className="relative bg-brand-lavender px-6 py-10 lg:col-span-6 lg:flex lg:items-center lg:bg-transparent lg:py-12 lg:pl-0 lg:pr-10">
          <div className="flex w-full flex-col items-center gap-8 lg:flex-row lg:items-center lg:justify-between lg:gap-8">
            {/* Photo frame montado sobre la división blanco/lavanda en desktop */}
            <motion.div
              data-slot="photo-frame"
              initial={
                shouldReduceMotion
                  ? { opacity: 1 }
                  : { opacity: 0, y: 20, scale: 0.96 }
              }
              whileInView={{ opacity: 1, y: 0, scale: 1 }}
              viewport={VIEWPORT_ONCE}
              whileHover={shouldReduceMotion ? undefined : { y: -4, scale: 1.01 }}
              transition={MOTION_SPRINGS.gentle}
              className="group relative h-[380px] w-full max-w-[464px] shrink-0 overflow-hidden rounded-[24px] border-2 border-text-primary bg-surface-card sm:h-[460px] lg:-ml-[70px] lg:h-[532px] lg:w-[440px] xl:w-[464px]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/images/essential-tools-classroom.png"
                alt="Docente explicando conceptos en pizarra a estudiantes"
                width={845}
                height={564}
                className="size-full object-cover object-center transition-transform duration-300 group-hover:scale-[1.03]"
              />
              <span
                aria-hidden="true"
                className="pointer-events-none absolute left-3 top-36 -translate-x-1/2 rotate-90 font-heading text-[15px] font-bold tracking-wide text-text-primary"
              >
                HERRAMIENTAS
              </span>
            </motion.div>

            {/* Métricas derechas */}
            <motion.div
              variants={staggerContainer}
              initial="hidden"
              whileInView="visible"
              viewport={VIEWPORT_ONCE}
              className="grid w-full max-w-[464px] grid-cols-1 gap-5 sm:grid-cols-3 lg:flex lg:max-w-[148px] lg:flex-col lg:gap-0"
            >
              {RIGHT_METRICS.map((metric, idx) => (
                <div key={metric.value} className="flex flex-col">
                  <motion.div
                    variants={fadeUpVariants}
                    whileHover={shouldReduceMotion ? undefined : { y: -2 }}
                    transition={MOTION_SPRINGS.gentle}
                    className="flex flex-col"
                  >
                    <span className="font-heading text-[18px] font-semibold leading-snug text-text-primary">
                      {metric.value}
                    </span>
                    <span className="mt-1 font-heading text-[13px] font-normal leading-snug text-text-primary">
                      {metric.label}
                    </span>
                  </motion.div>

                  {idx < RIGHT_METRICS.length - 1 ? (
                    <div
                      aria-hidden="true"
                      className="my-6 hidden h-[2px] w-[116px] rounded-[1px] bg-border-lavender-divider lg:block"
                    />
                  ) : null}
                </div>
              ))}
            </motion.div>
          </div>
        </div>
      </div>
    </section>
  );
}
