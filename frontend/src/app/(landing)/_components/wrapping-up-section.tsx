"use client";

import { motion, useReducedMotion } from "motion/react";
import {
  MOTION_SPRINGS,
  VIEWPORT_ONCE,
  createStaggerContainer,
  fadeUpVariants,
  popScaleVariants,
} from "@/lib/motion";
import { cn } from "@/lib/utils";
import { StarBurstDecoration } from "./star-burst";

interface RecapItem {
  number: string;
  title: string;
  description: string;
  badgeBgClass: string;
  slot: string;
}

interface TakeawayItem {
  title: string;
  description: string;
  markerSrc: string;
}

interface AscendingArrowItem {
  id: string;
  colorClass: string;
  fillClass: string;
  shaftClass: string;
  headWidth: number;
  headHeight: number;
  marginBottomClass?: string;
}

const RECAP_ITEMS: RecapItem[] = [
  {
    number: "01",
    title: "Conceptos importantes",
    description: "Quédate con las ideas que cambian tu forma de aprender.",
    badgeBgClass: "bg-brand-lavender",
    slot: "concept-badge",
  },
  {
    number: "02",
    title: "Explora y aplica",
    description: "Explora una herramienta nueva, pregúntate por qué y pruébala.",
    badgeBgClass: "bg-brand-orange",
    slot: "application-badge",
  },
];

const TAKEAWAYS: TakeawayItem[] = [
  {
    title: "Ideas clave",
    description: "Con la práctica, las buenas ideas se convierten en hábitos.",
    markerSrc: "/images/marker-lavender.svg",
  },
  {
    title: "Aplicación práctica",
    description: "Relaciona cada lección con una situación real.",
    markerSrc: "/images/marker-orange.svg",
  },
  {
    title: "Próximos pasos",
    description: "Elige una acción y sigue avanzando.",
    markerSrc: "/images/marker-neutral.svg",
  },
];

const ASCENDING_ARROWS: AscendingArrowItem[] = [
  {
    id: "purple",
    colorClass: "bg-brand-lavender",
    fillClass: "fill-brand-lavender",
    shaftClass: "h-[160px] w-[78px] rounded-b-[12px] sm:h-[220px] sm:w-[105px]",
    headWidth: 156,
    headHeight: 112,
    marginBottomClass: "mb-8 sm:mb-12",
  },
  {
    id: "orange",
    colorClass: "bg-brand-orange",
    fillClass: "fill-brand-orange",
    shaftClass: "h-[108px] w-[54px] rounded-b-[10px] sm:h-[148px] sm:w-[71px]",
    headWidth: 106,
    headHeight: 76,
    marginBottomClass: "mb-3 sm:mb-5",
  },
  {
    id: "neutral",
    colorClass: "bg-chart-bar-neutral",
    fillClass: "fill-chart-bar-neutral",
    shaftClass: "h-[70px] w-[38px] rounded-b-[8px] sm:h-[94px] sm:w-[48px]",
    headWidth: 72,
    headHeight: 52,
  },
];

const staggerContainer = createStaggerContainer(0.09, 0.05);
const arrowsStagger = createStaggerContainer(0.12, 0.15);

export function WrappingUpSection() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section
      aria-labelledby="section-wrapping-up"
      className="overflow-hidden border-b border-border bg-surface-card"
    >
      <div className="mx-auto max-w-[1280px] px-6 py-12 lg:px-[66px] lg:py-[72px]">
        <div className="grid grid-cols-1 gap-12 lg:grid-cols-12 lg:items-end lg:gap-8">
          {/* Zona izquierda: Título + Foto con rail REPASO + Métrica + Badges 01/02 */}
          <motion.div
            variants={staggerContainer}
            initial="hidden"
            whileInView="visible"
            viewport={VIEWPORT_ONCE}
            className="relative flex flex-col lg:col-span-6"
          >
            <div className="relative flex items-start justify-between gap-4">
              <div className="max-w-[540px]">
                <motion.h2
                  id="section-wrapping-up"
                  variants={fadeUpVariants}
                  className="font-heading text-[30px] font-medium leading-[1.18] tracking-[-0.01em] sm:text-[38px] lg:text-[42px]"
                >
                  <span data-slot="title-line-1" className="block text-text-primary">
                    Para cerrar:
                  </span>
                  <span
                    data-slot="title-line-2"
                    className="block text-brand-lavender"
                  >
                    qué aprendimos hoy
                  </span>
                </motion.h2>

                <motion.p
                  data-slot="intro-copy"
                  variants={fadeUpVariants}
                  className="mt-4 max-w-[525px] font-heading text-[15px] font-normal leading-relaxed text-text-secondary"
                >
                  Lleva lo que aprendiste hoy a tu próximo reto con estas ideas
                  prácticas.
                </motion.p>
              </div>

              <div className="shrink-0 lg:-mr-6 lg:-mt-4">
                <StarBurstDecoration />
              </div>
            </div>

            {/* Bloque medio: Lesson recap photo + Learning label rail + Recap metric */}
            <motion.div
              variants={fadeUpVariants}
              className="mt-10 flex flex-col gap-5 sm:flex-row sm:items-center lg:mt-20"
            >
              <div className="flex items-stretch">
                <motion.div
                  data-slot="lesson-recap-photo"
                  whileHover={
                    shouldReduceMotion ? undefined : { y: -3, scale: 1.01 }
                  }
                  transition={MOTION_SPRINGS.gentle}
                  className="relative h-[153px] w-[240px] overflow-hidden rounded-[16px] bg-surface-subtle sm:w-[285px]"
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src="/images/wrapping-up-recap.png"
                    alt="Estudiantes levantando la mano en clase durante el repaso"
                    width={285}
                    height={153}
                    className="size-full object-cover object-center"
                  />
                </motion.div>

                <div
                  data-slot="learning-label-rail"
                  className="-ml-2 flex h-[153px] w-[40px] shrink-0 items-center justify-center rounded-[14px] bg-brand-lavender"
                >
                  <span
                    data-slot="learning-rail-copy"
                    className="rotate-90 font-heading text-[12px] font-bold tracking-wider text-text-primary select-none"
                  >
                    REPASO
                  </span>
                </div>
              </div>

              <div className="flex flex-col sm:pl-2">
                <span
                  data-slot="recap-metric"
                  className="font-heading text-[31px] font-semibold leading-none text-text-primary"
                >
                  +80.21%
                </span>
                <span
                  data-slot="recap-metric-label"
                  className="mt-2 font-heading text-[13px] font-normal text-text-secondary"
                >
                  Mejora tras el repaso
                </span>
              </div>
            </motion.div>

            {/* Badges inferiores: 01 Concept badge + 02 Application badge */}
            <div className="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:mt-11">
              {RECAP_ITEMS.map((item) => (
                <motion.article
                  key={item.number}
                  variants={fadeUpVariants}
                  whileHover={shouldReduceMotion ? undefined : { y: -2 }}
                  transition={MOTION_SPRINGS.gentle}
                  className="flex items-start gap-3.5"
                >
                  <motion.div
                    data-slot={item.slot}
                    variants={popScaleVariants}
                    whileHover={
                      shouldReduceMotion ? undefined : { scale: 1.08, rotate: -4 }
                    }
                    transition={MOTION_SPRINGS.pop}
                    className={cn(
                      "flex size-12 shrink-0 items-center justify-center rounded-[14px] font-heading text-[16px] font-bold text-surface-card select-none",
                      item.badgeBgClass
                    )}
                  >
                    {item.number}
                  </motion.div>
                  <div className="min-w-0 flex-1">
                    <h3 className="font-heading text-[17px] font-semibold leading-snug text-text-primary">
                      {item.title}
                    </h3>
                    <p className="mt-1 font-heading text-[13px] font-normal leading-relaxed text-text-secondary">
                      {item.description}
                    </p>
                  </div>
                </motion.article>
              ))}
            </div>
          </motion.div>

          {/* Zona derecha: 3 flechas ascendentes + 3 takeaways */}
          <div className="grid grid-cols-1 items-end gap-10 md:grid-cols-12 lg:col-span-6 lg:gap-6">
            {/* 3 Flechas ascendentes */}
            <motion.div
              variants={arrowsStagger}
              initial="hidden"
              whileInView="visible"
              viewport={VIEWPORT_ONCE}
              aria-hidden="true"
              className="flex items-end justify-center gap-2 sm:gap-3 md:col-span-7"
            >
              {ASCENDING_ARROWS.map((arrow) => (
                <motion.div
                  key={arrow.id}
                  variants={{
                    hidden: shouldReduceMotion
                      ? { opacity: 1, scaleY: 1 }
                      : { opacity: 0, scaleY: 0 },
                    visible: {
                      opacity: 1,
                      scaleY: 1,
                      transition: MOTION_SPRINGS.pop,
                    },
                  }}
                  whileHover={shouldReduceMotion ? undefined : { y: -8 }}
                  style={{ originY: 1 }}
                  className={cn(
                    "flex flex-col items-center",
                    arrow.marginBottomClass
                  )}
                >
                  <svg
                    width={arrow.headWidth}
                    height={arrow.headHeight}
                    viewBox={`0 0 ${arrow.headWidth} ${arrow.headHeight}`}
                    className="-mb-3 h-auto w-24 sm:w-auto"
                  >
                    <polygon
                      points={`${arrow.headWidth / 2},0 ${arrow.headWidth},${arrow.headHeight} 0,${arrow.headHeight}`}
                      className={arrow.fillClass}
                    />
                  </svg>
                  <div className={cn(arrow.shaftClass, arrow.colorClass)} />
                </motion.div>
              ))}
            </motion.div>

            {/* Lista de 3 Takeaways */}
            <motion.div
              variants={staggerContainer}
              initial="hidden"
              whileInView="visible"
              viewport={VIEWPORT_ONCE}
              className="flex flex-col gap-10 md:col-span-5 md:pb-6 lg:gap-14"
            >
              {TAKEAWAYS.map((takeaway) => (
                <motion.article
                  key={takeaway.title}
                  variants={fadeUpVariants}
                  whileHover={shouldReduceMotion ? undefined : { x: 3 }}
                  transition={MOTION_SPRINGS.gentle}
                  className="flex items-start gap-3"
                >
                  <motion.div
                    variants={popScaleVariants}
                    className="mt-1 shrink-0"
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={takeaway.markerSrc}
                      alt=""
                      width={16}
                      height={16}
                      aria-hidden="true"
                      className="size-4 object-contain"
                    />
                  </motion.div>
                  <div className="min-w-0 flex-1">
                    <h3 className="font-heading text-[17px] font-semibold leading-snug text-text-primary">
                      {takeaway.title}
                    </h3>
                    <p className="mt-1.5 font-heading text-[13px] font-normal leading-relaxed text-text-secondary">
                      {takeaway.description}
                    </p>
                  </div>
                </motion.article>
              ))}
            </motion.div>
          </div>
        </div>
      </div>
    </section>
  );
}
