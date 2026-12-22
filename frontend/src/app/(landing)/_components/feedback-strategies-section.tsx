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

interface FeedbackMethodItem {
  id: "student" | "teacher";
  letter: string;
  title: string;
  description: string;
  tileBgClass: string;
}

const FEEDBACK_METHODS: FeedbackMethodItem[] = [
  {
    id: "student",
    letter: "E",
    title: "Estudiante",
    description: "Pide comentarios claros y oportunos sobre tu progreso.",
    tileBgClass: "bg-brand-orange",
  },
  {
    id: "teacher",
    letter: "D",
    title: "Docente",
    description: "Haz una revisión breve para acordar los próximos pasos.",
    tileBgClass: "bg-brand-lavender",
  },
];

const staggerContainer = createStaggerContainer(0.1, 0.05);

export function FeedbackStrategiesSection() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section
      aria-labelledby="section-feedback-strategies"
      className="overflow-hidden border-b border-border bg-surface-card"
    >
      <div className="mx-auto max-w-[1280px] px-6 py-12 lg:px-[62px] lg:py-[82px]">
        <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
          {/* Columna izquierda: Teacher phone edge + Student phone edge */}
          <motion.div
            variants={staggerContainer}
            initial="hidden"
            whileInView="visible"
            viewport={VIEWPORT_ONCE}
            className="grid grid-cols-2 justify-items-center gap-4 sm:gap-7 lg:col-span-5"
          >
            <motion.div
              data-slot="teacher-phone-edge"
              variants={fadeUpVariants}
              whileHover={shouldReduceMotion ? undefined : { y: -6, scale: 1.015 }}
              transition={MOTION_SPRINGS.gentle}
              className="group relative h-[340px] w-full max-w-[236px] overflow-hidden rounded-[28px] border-[6px] border-border-phone-edge bg-surface-subtle sm:h-[460px] lg:h-[555px]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/images/feedback-teacher-phone.png"
                alt="Estudiante concentrado frente a su computadora"
                width={839}
                height={559}
                className="size-full object-cover object-center transition-transform duration-300 group-hover:scale-[1.03]"
              />
            </motion.div>

            <motion.div
              data-slot="student-phone-edge"
              variants={fadeUpVariants}
              whileHover={shouldReduceMotion ? undefined : { y: -6, scale: 1.015 }}
              transition={MOTION_SPRINGS.gentle}
              className="group relative h-[340px] w-full max-w-[236px] overflow-hidden rounded-[28px] border-[6px] border-border-phone-edge bg-surface-subtle sm:h-[460px] lg:h-[555px]"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/images/feedback-student-phone.png"
                alt="Estudiante sonriendo con cuadernos en el campus"
                width={438}
                height={663}
                className="size-full object-cover object-top transition-transform duration-300 group-hover:scale-[1.03]"
              />
            </motion.div>
          </motion.div>

          {/* Columna derecha: Contenido y tarjetas de retroalimentación */}
          <motion.div
            variants={staggerContainer}
            initial="hidden"
            whileInView="visible"
            viewport={VIEWPORT_ONCE}
            className="relative flex flex-col lg:col-span-7 lg:pl-4"
          >
            <div className="relative flex items-start justify-between gap-4">
              <motion.h2
                id="section-feedback-strategies"
                variants={fadeUpVariants}
                className="font-heading text-[30px] font-medium leading-[1.18] tracking-[-0.01em] sm:text-[38px] lg:text-[43px]"
              >
                <span data-slot="title-line-1" className="block text-text-primary">
                  Retroalimentación para
                </span>
                <span
                  data-slot="title-line-2"
                  className="block text-brand-lavender"
                >
                  impulsar el aprendizaje
                </span>
              </motion.h2>

              <div className="shrink-0 pt-2">
                <StarBurstDecoration barColorClass="bg-brand-orange" />
              </div>
            </div>

            <motion.p
              data-slot="intro-copy"
              variants={fadeUpVariants}
              className="mt-5 max-w-[550px] font-heading text-[15px] font-normal leading-relaxed text-text-secondary sm:text-[16px]"
            >
              La retroalimentación útil aclara el siguiente paso. Dale a tus
              estudiantes orientación concreta que puedan aplicar de inmediato.
            </motion.p>

            <motion.div variants={fadeUpVariants} className="mt-7 flex flex-col">
              <div className="flex flex-wrap items-baseline gap-6 sm:gap-10">
                <span
                  data-slot="educator-metric"
                  className="font-heading text-[28px] font-semibold leading-none text-brand-orange sm:text-[31px]"
                >
                  +878K
                </span>
                <span
                  data-slot="educator-label"
                  className="font-heading text-[16px] font-medium text-text-primary"
                >
                  Docentes
                </span>
              </div>
              <span
                data-slot="metric-note"
                className="mt-2 font-sans text-[13px] font-normal text-text-secondary"
              >
                Hábitos de aprendizaje más sólidos
              </span>
            </motion.div>

            <motion.div
              data-slot="feedback-divider"
              initial={shouldReduceMotion ? { scaleX: 1 } : { scaleX: 0 }}
              whileInView={{ scaleX: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
              style={{ originX: 0 }}
              className="my-7 h-[2px] w-full max-w-[555px] rounded-[1px] bg-border-timeline"
            />

            <motion.h3
              variants={fadeUpVariants}
              className="font-heading text-[19px] font-semibold text-text-primary sm:text-[20px]"
            >
              Cómo recibir retroalimentación útil
            </motion.h3>

            <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-[18px]">
              {FEEDBACK_METHODS.map((method) => (
                <motion.div
                  key={method.id}
                  variants={fadeUpVariants}
                  {...(shouldReduceMotion ? {} : elevateCardInteraction)}
                >
                  <Card
                    data-slot={`feedback-method-${method.id}`}
                    className="h-full min-h-[145px] justify-between gap-3.5 rounded-[18px] border-transparent bg-surface-subtle p-[18px] shadow-none"
                  >
                    <div className="flex items-center gap-3.5">
                      <motion.span
                        variants={popScaleVariants}
                        whileHover={
                          shouldReduceMotion
                            ? undefined
                            : { scale: 1.08, rotate: -4 }
                        }
                        transition={MOTION_SPRINGS.pop}
                        className={cn(
                          "flex size-11 shrink-0 items-center justify-center rounded-[12px] font-heading text-[18px] font-bold text-text-primary select-none",
                          method.tileBgClass
                        )}
                      >
                        {method.letter}
                      </motion.span>
                      <span className="font-heading text-[18px] font-semibold text-text-primary">
                        {method.title}
                      </span>
                    </div>

                    <p className="font-heading text-[13px] font-normal leading-relaxed text-text-secondary">
                      {method.description}
                    </p>
                  </Card>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
