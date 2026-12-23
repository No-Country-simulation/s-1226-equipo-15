"use client";

import { motion, useReducedMotion } from "motion/react";
import { Card } from "@/components/ui/card";
import {
  MOTION_SPRINGS,
  VIEWPORT_ONCE,
  createStaggerContainer,
  elevateCardInteraction,
  fadeUpVariants,
  popScaleVariants,
} from "@/lib/motion";
import { cn } from "@/lib/utils";
import { StarBurstDecoration } from "./star-burst";

interface CashflowBarItem {
  month: string;
  amount: string;
  heightClass: string;
  colorClass: string;
}

interface BottomMetricItem {
  value: string;
  caption: string;
}

const CASHFLOW_BARS: CashflowBarItem[] = [
  {
    month: "Ene",
    amount: "$120",
    heightClass: "h-[80px]",
    colorClass: "bg-chart-bar-muted",
  },
  {
    month: "Feb",
    amount: "$240",
    heightClass: "h-[116px]",
    colorClass: "bg-brand-lavender",
  },
  {
    month: "Mar",
    amount: "$180",
    heightClass: "h-[92px]",
    colorClass: "bg-brand-orange",
  },
  {
    month: "Abr",
    amount: "$320",
    heightClass: "h-[138px]",
    colorClass: "bg-brand-lavender",
  },
];

const BOTTOM_METRICS: BottomMetricItem[] = [
  { value: "+277.56K", caption: "Líder de proyectos" },
  { value: "+87.54%", caption: "Confianza al diseñar" },
  { value: "+67.89%", caption: "Mayor constancia" },
];

const sectionStaggerVariants = createStaggerContainer(0.1, 0.05);
const barsStaggerVariants = createStaggerContainer(0.09, 0.18);

export function CommonErrorsSection() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section
      aria-labelledby="section-common-errors"
      className="overflow-hidden border-b border-border bg-surface-card"
    >
      <div className="mx-auto max-w-[1280px] px-6 py-12 lg:px-[66px] lg:py-[68px]">
        {/* Encabezado: Título + Star burst + Progress metric */}
        <motion.header
          variants={sectionStaggerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="relative flex flex-col gap-6 md:flex-row md:items-end md:justify-between"
        >
          <div className="max-w-[645px]">
            <motion.h2
              id="section-common-errors"
              variants={fadeUpVariants}
              className="font-heading text-[32px] font-medium leading-[1.18] tracking-[-0.01em] sm:text-[38px] lg:text-[44px]"
            >
              <span data-slot="title-line-1" className="block text-text-primary">
                Errores comunes y
              </span>
              <span data-slot="title-line-2" className="block text-brand-lavender">
                cómo evitarlos
              </span>
            </motion.h2>
            <motion.p
              data-slot="title-context"
              variants={fadeUpVariants}
              className="mt-3 font-heading text-[15px] font-normal text-text-secondary sm:text-[16px]"
            >
              Identifica el patrón y mejora tus hábitos de aprendizaje.
            </motion.p>
          </div>

          <div className="hidden lg:absolute lg:left-1/2 lg:-top-4 lg:block lg:-translate-x-1/2">
            <StarBurstDecoration />
          </div>

          <motion.div
            variants={fadeUpVariants}
            className="flex flex-col md:items-end md:text-right"
          >
            <span
              data-slot="progress-metric"
              className="font-heading text-[34px] font-semibold leading-none text-text-primary lg:text-[42px]"
            >
              +80.21%
            </span>
            <span
              data-slot="progress-caption"
              className="mt-2 font-sans text-[14px] font-normal text-text-secondary"
            >
              Mejora tras la práctica guiada
            </span>
          </motion.div>
        </motion.header>

        {/* Bloque central: Student discussion photo + Cashflow chart card */}
        <motion.div
          variants={sectionStaggerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="mt-10 grid grid-cols-1 gap-6 lg:grid-cols-2 lg:gap-8"
        >
          {/* Student discussion photo */}
          <motion.div
            data-slot="student-discussion-photo"
            variants={fadeUpVariants}
            whileHover={shouldReduceMotion ? undefined : { y: -4, scale: 1.01 }}
            transition={MOTION_SPRINGS.gentle}
            className="group relative h-[220px] overflow-hidden rounded-[18px] bg-surface-subtle sm:h-[248px]"
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/images/student-discussion.png"
              alt="Estudiantes colaborando frente a una laptop"
              width={559}
              height={373}
              className="size-full object-cover object-center transition-transform duration-300 group-hover:scale-[1.03]"
            />
          </motion.div>

          {/* Cashflow chart card */}
          <motion.div
            variants={fadeUpVariants}
            {...(shouldReduceMotion ? {} : elevateCardInteraction)}
          >
            <Card
              data-slot="cashflow-chart-card"
              className="h-full min-h-[248px] justify-between gap-4 rounded-[20px] border-transparent bg-surface-subtle px-5 py-5 shadow-none sm:px-7"
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="font-heading text-[18px] font-semibold leading-snug text-text-primary">
                    Flujo de caja
                  </h3>
                  <p className="mt-0.5 font-sans text-[13px] font-normal text-text-secondary">
                    Aprendizaje por mes
                  </p>
                </div>

                <motion.div
                  variants={popScaleVariants}
                  whileHover={shouldReduceMotion ? undefined : { scale: 1.06 }}
                  transition={MOTION_SPRINGS.pop}
                  className="flex h-[38px] min-w-[96px] items-center justify-center rounded-[10px] bg-surface-card px-4 font-heading text-[20px] font-semibold text-brand-lavender"
                >
                  $657
                </motion.div>
              </div>

              <motion.div
                variants={barsStaggerVariants}
                initial="hidden"
                whileInView="visible"
                viewport={VIEWPORT_ONCE}
                className="flex items-end justify-between gap-3 px-2 pt-2 sm:px-6"
              >
                {CASHFLOW_BARS.map((bar) => (
                  <div
                    key={bar.month}
                    className="flex flex-1 flex-col items-center gap-1.5"
                  >
                    <span className="font-sans text-[12px] font-medium text-text-secondary">
                      {bar.amount}
                    </span>
                    <motion.div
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
                      whileHover={shouldReduceMotion ? undefined : { scaleY: 1.06 }}
                      style={{ originY: 1 }}
                      className={cn(
                        "w-11 rounded-[7px] sm:w-[54px]",
                        bar.heightClass,
                        bar.colorClass
                      )}
                    />
                    <span className="font-sans text-[12px] font-normal text-text-secondary">
                      {bar.month}
                    </span>
                  </div>
                ))}
              </motion.div>
            </Card>
          </motion.div>
        </motion.div>

        {/* Fila inferior: 3 Bottom metrics */}
        <motion.div
          variants={sectionStaggerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="mt-12 grid grid-cols-1 gap-6 sm:grid-cols-3 lg:gap-10"
        >
          {BOTTOM_METRICS.map((metric) => (
            <motion.div
              key={metric.value}
              variants={fadeUpVariants}
              whileHover={shouldReduceMotion ? undefined : { y: -2 }}
              transition={MOTION_SPRINGS.gentle}
              className="flex flex-col"
            >
              <span
                data-slot="bottom-metric"
                className="font-heading text-[21px] font-semibold leading-snug text-text-primary"
              >
                {metric.value}
              </span>
              <span
                data-slot="bottom-caption"
                className="mt-1 font-sans text-[14px] font-normal text-text-secondary"
              >
                {metric.caption}
              </span>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
