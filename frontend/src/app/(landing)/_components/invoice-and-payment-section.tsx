"use client";

import { useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  MOTION_DURATIONS,
  MOTION_EASE,
  MOTION_SPRINGS,
  VIEWPORT_ONCE,
  createStaggerContainer,
  fadeUpVariants,
  popButtonInteraction,
  popScaleVariants,
} from "@/lib/motion";
import { cn } from "@/lib/utils";

interface PricingPlan {
  id: string;
  slot: string;
  packageLabel: string;
  title: string;
  priceRange: string;
  features: string[];
  expandedSummary: string;
  expandedBillingNote: string;
  elevated?: boolean;
}

const PRICING_PLANS: PricingPlan[] = [
  {
    id: "pricing-1",
    slot: "pricing-card-1",
    packageLabel: "Paquete 1",
    title: "Aplicación en el trabajo",
    priceRange: "$1,000 – $4,000",
    features: [
      "Asesoría personalizada",
      "Incluye una evaluación de habilidades",
      "Plan de aprendizaje para tu equipo",
    ],
    expandedSummary:
      "Ideal para equipos pequeños que quieren aplicar SQL básico en proyectos reales desde la primera semana.",
    expandedBillingNote: "Factura electrónica · Pago único o en 2 cuotas",
  },
  {
    id: "pricing-4",
    slot: "pricing-card-4",
    packageLabel: "Paquete 1",
    title: "Aplicación en el trabajo",
    priceRange: "$1,000 – $4,000",
    features: [
      "Asesoría personalizada",
      "Incluye una evaluación de habilidades",
      "Plan de aprendizaje para tu equipo",
    ],
    expandedSummary:
      "Incluye seguimiento semanal con métricas de dominio y sesiones guiadas para consolidar el aprendizaje.",
    expandedBillingNote: "Factura electrónica · Prioridad en soporte",
    elevated: true,
  },
  {
    id: "pricing-5",
    slot: "pricing-card-5",
    packageLabel: "Paquete 1",
    title: "Aplicación en el trabajo",
    priceRange: "$1,000 – $4,000",
    features: [
      "Asesoría personalizada",
      "Incluye una evaluación de habilidades",
      "Plan de aprendizaje para tu equipo",
    ],
    expandedSummary:
      "Pensado para instituciones y cohortes que buscan reportes de progreso y evaluación con rúbrica.",
    expandedBillingNote: "Factura institucional · Acceso multi-grupo",
  },
];

const staggerContainer = createStaggerContainer(0.1, 0.05);

export function InvoiceAndPaymentSection() {
  const shouldReduceMotion = useReducedMotion();
  const [selectedPlanId, setSelectedPlanId] = useState<string | null>(null);

  const togglePlan = (planId: string) => {
    setSelectedPlanId((current) => (current === planId ? null : planId));
  };

  return (
    <section
      aria-labelledby="section-invoice-payment"
      className="overflow-hidden bg-surface-card"
    >
      <div className="mx-auto max-w-[1280px] px-6 py-14 lg:px-[70px] lg:py-[64px]">
        {/* Encabezado */}
        <motion.header
          variants={staggerContainer}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="mx-auto flex max-w-[760px] flex-col items-center text-center"
        >
          <motion.h2
            id="section-invoice-payment"
            variants={fadeUpVariants}
            className="font-heading text-[30px] font-medium leading-[1.18] tracking-[-0.01em] sm:text-[36px] lg:text-[39px]"
          >
            <span data-slot="title-lead" className="text-text-primary">
              Factura y{" "}
            </span>
            <span data-slot="title-accent" className="text-brand-lavender">
              detalles de pago
            </span>
          </motion.h2>

          <motion.p
            data-slot="pricing-subtitle"
            variants={fadeUpVariants}
            className="mt-3 font-heading text-[14px] font-normal text-text-secondary"
          >
            Elige el paquete que mejor se adapte a tu forma de aprender, enseñar o
            crear.
          </motion.p>
        </motion.header>

        {/* Tarjetas de precios */}
        <motion.div
          variants={staggerContainer}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="mt-12 grid grid-cols-1 items-start justify-items-center gap-12 lg:mt-16 lg:grid-cols-3 lg:gap-[75px]"
        >
          {PRICING_PLANS.map((plan) => {
            const isSelected = selectedPlanId === plan.id;

            return (
              <motion.div
                key={plan.id}
                layout={!shouldReduceMotion}
                variants={fadeUpVariants}
                whileHover={
                  shouldReduceMotion ? undefined : { y: isSelected ? -6 : -4 }
                }
                transition={MOTION_SPRINGS.gentle}
                className={cn(
                  "relative flex w-full max-w-[330px] flex-col items-center pb-6",
                  plan.elevated && "lg:-mt-6"
                )}
              >
                <Card
                  data-slot={plan.slot}
                  role="button"
                  tabIndex={0}
                  aria-expanded={isSelected}
                  onClick={() => togglePlan(plan.id)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" || event.key === " ") {
                      event.preventDefault();
                      togglePlan(plan.id);
                    }
                  }}
                  className={cn(
                    "relative w-full cursor-pointer gap-0 overflow-hidden rounded-[34px] border-2 bg-brand-lavender px-7 pb-12 pt-6 text-surface-card shadow-[0px_7px_20px_0px_rgba(0,0,0,0.09)] transition-shadow focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-ring",
                    isSelected
                      ? "border-brand-orange shadow-[0px_14px_30px_0px_rgba(94,86,182,0.28)]"
                      : "border-transparent"
                  )}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-heading text-[14px] font-medium text-surface-card">
                      {plan.packageLabel}
                    </span>
                    {isSelected ? (
                      <motion.span
                        initial={
                          shouldReduceMotion
                            ? { opacity: 1 }
                            : { opacity: 0, scale: 0.8 }
                        }
                        animate={{ opacity: 1, scale: 1 }}
                        transition={MOTION_SPRINGS.pop}
                        className="rounded-pill bg-brand-orange px-2.5 py-0.5 font-heading text-[11px] font-semibold text-text-primary"
                      >
                        Seleccionado
                      </motion.span>
                    ) : null}
                  </div>

                  <h3 className="mt-2 font-heading text-[19px] font-semibold leading-snug text-surface-card">
                    {plan.title}
                  </h3>

                  {/* Price band */}
                  <motion.div
                    variants={popScaleVariants}
                    className="-ml-7 mt-5 flex h-[54px] w-[86%] items-center justify-center rounded-r-[27px] bg-brand-orange px-6"
                  >
                    <span className="font-heading text-[21px] font-semibold text-text-primary">
                      {plan.priceRange}
                    </span>
                  </motion.div>

                  {/* Features */}
                  <ul className="mt-8 space-y-5">
                    {plan.features.map((feature) => (
                      <li key={feature} className="flex items-center gap-3">
                        <span className="relative flex size-[22px] shrink-0 items-center justify-center">
                          {/* eslint-disable-next-line @next/next/no-img-element */}
                          <img
                            src="/images/feature-check.svg"
                            alt=""
                            width={22}
                            height={22}
                            aria-hidden="true"
                            className="size-[22px] object-contain"
                          />
                          <span
                            aria-hidden="true"
                            className="absolute inset-0 flex items-center justify-center font-heading text-[13px] font-bold text-brand-lavender"
                          >
                            ✓
                          </span>
                        </span>
                        <span className="font-sans text-[13px] font-normal leading-snug text-surface-card">
                          {feature}
                        </span>
                      </li>
                    ))}
                  </ul>

                  {/* Contenido extendido al seleccionar el plan */}
                  <AnimatePresence initial={false}>
                    {isSelected ? (
                      <motion.div
                        key="expanded-details"
                        initial={
                          shouldReduceMotion
                            ? { opacity: 1 }
                            : { opacity: 0, y: -8, scale: 0.98 }
                        }
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={
                          shouldReduceMotion
                            ? { opacity: 0 }
                            : { opacity: 0, y: -6, scale: 0.98 }
                        }
                        transition={{
                          duration: MOTION_DURATIONS.base,
                          ease: MOTION_EASE.pop,
                        }}
                        className="mt-6 rounded-2xl bg-surface-card/15 p-3.5 text-left"
                      >
                        <p className="font-sans text-[12px] font-medium leading-relaxed text-surface-card">
                          {plan.expandedSummary}
                        </p>
                        <p className="mt-2 font-sans text-[11px] font-normal text-surface-card/90">
                          {plan.expandedBillingNote}
                        </p>
                      </motion.div>
                    ) : null}
                  </AnimatePresence>
                </Card>

                {/* Checkout button superpuesto en el borde inferior */}
                <motion.div
                  {...(shouldReduceMotion ? {} : popButtonInteraction)}
                  className="relative z-10 -mt-[21px]"
                >
                  <Button
                    type="button"
                    variant="warm"
                    data-slot="checkout-button"
                    onClick={() => setSelectedPlanId(plan.id)}
                    className="h-[42px] w-[146px] rounded-[12px] font-heading text-[14px] font-semibold text-text-primary shadow-sm"
                  >
                    {isSelected ? "Continuar pago" : "Ir al pago"}
                  </Button>
                </motion.div>
              </motion.div>
            );
          })}
        </motion.div>
      </div>
    </section>
  );
}
