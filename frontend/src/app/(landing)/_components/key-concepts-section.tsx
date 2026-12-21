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

interface TimelineMilestoneItem {
  id: string;
  number: string;
  heading: string;
  description: string;
  metric: string;
  metricLabel: string;
  badgeSrc: string;
  milestoneSrc: string;
  accentClass: string;
  position: "top" | "bottom";
}

const MILESTONES: TimelineMilestoneItem[] = [
  {
    id: "participacion",
    number: "01",
    heading: "Participación estudiantil",
    description:
      "Participar activamente fortalece la confianza y despierta la curiosidad.",
    metric: "+78%",
    metricLabel: "Impacto interanual en el aprendizaje",
    badgeSrc: "/images/badge-lavender.svg",
    milestoneSrc: "/images/milestone-lavender.svg",
    accentClass: "text-brand-lavender",
    position: "top",
  },
  {
    id: "evolucion",
    number: "02",
    heading: "Evolución del aprendizaje",
    description: "Las metas claras te ayudan a avanzar con cada lección.",
    metric: "+54%",
    metricLabel: "Impacto interanual en el aprendizaje",
    badgeSrc: "/images/badge-violet.svg",
    milestoneSrc: "/images/milestone-violet.svg",
    accentClass: "text-brand-violet",
    position: "top",
  },
  {
    id: "metodos",
    number: "03",
    heading: "Métodos de aprendizaje preferidos",
    description:
      "Las lecciones visuales y prácticas hacen que las ideas sean más fáciles de recordar.",
    metric: "+88%",
    metricLabel: "Impacto interanual en el aprendizaje",
    badgeSrc: "/images/badge-violet.svg",
    milestoneSrc: "/images/milestone-violet.svg",
    accentClass: "text-brand-violet",
    position: "bottom",
  },
  {
    id: "impacto",
    number: "04",
    heading: "Impacto del aprendizaje activo",
    description:
      "Practicar con un objetivo claro te ayuda a convertir lo aprendido en avances concretos.",
    metric: "+63%",
    metricLabel: "Impacto interanual en el aprendizaje",
    badgeSrc: "/images/badge-orange.svg",
    milestoneSrc: "/images/milestone-orange.svg",
    accentClass: "text-brand-orange",
    position: "bottom",
  },
];

const headerContainerVariants = createStaggerContainer(0.08, 0.04);
const timelineGridVariants = createStaggerContainer(0.12, 0.15);

function LearningIconBadge({
  number,
  badgeSrc,
}: {
  number: string;
  badgeSrc: string;
}) {
  return (
    <motion.div
      data-slot="learning-icon-badge"
      variants={popScaleVariants}
      whileHover={{ scale: 1.1, rotate: -4 }}
      whileTap={{ scale: 0.94 }}
      transition={MOTION_SPRINGS.pop}
      className="relative flex size-14 shrink-0 items-center justify-center select-none"
    >
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={badgeSrc}
        alt=""
        width={56}
        height={56}
        aria-hidden="true"
        className="size-14 object-contain"
      />
      <span
        data-slot="badge-number"
        className="absolute inset-0 flex items-center justify-center font-heading text-[17px] font-semibold leading-none text-surface-card"
      >
        {number}
      </span>
    </motion.div>
  );
}

function TimelineMilestoneDot({ milestoneSrc }: { milestoneSrc: string }) {
  return (
    <motion.div
      data-slot="timeline-milestone"
      variants={popScaleVariants}
      whileHover={{ scale: 1.25 }}
      transition={MOTION_SPRINGS.pop}
      className="relative z-10 flex size-[22px] shrink-0 items-center justify-center"
    >
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={milestoneSrc}
        alt=""
        width={22}
        height={22}
        aria-hidden="true"
        className="size-[22px] object-contain"
      />
    </motion.div>
  );
}

function StarBurstDecoration() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <motion.div
      aria-hidden="true"
      initial={shouldReduceMotion ? { opacity: 1 } : { opacity: 0, scale: 0.5, rotate: -25 }}
      whileInView={{ opacity: 1, scale: 1, rotate: 0 }}
      viewport={VIEWPORT_ONCE}
      whileHover={shouldReduceMotion ? undefined : { scale: 1.12, rotate: 18 }}
      transition={MOTION_SPRINGS.elastic}
      className="relative hidden size-[52px] shrink-0 md:block"
    >
      <span className="absolute left-[23px] top-0 h-[51px] w-[4.29px] rounded-[2px] bg-brand-lavender" />
      <span className="absolute left-0 top-[23px] h-[4.29px] w-[49px] rounded-[2px] bg-brand-lavender" />
      <span className="absolute left-[23px] top-0 h-[50.78px] w-[4.29px] origin-center -rotate-[26.46deg] -skew-x-[1.78deg] rounded-[2px] bg-brand-lavender" />
      <span className="absolute left-[23px] top-[-2px] h-[55.72px] w-[4.29px] origin-center rotate-[46.15deg] skew-x-[2.29deg] rounded-[2px] bg-brand-lavender" />
    </motion.div>
  );
}

function SpiralArrowDecoration() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <motion.div
      aria-hidden="true"
      initial={shouldReduceMotion ? { opacity: 1 } : { opacity: 0, scale: 0.7, y: -10 }}
      whileInView={{ opacity: 1, scale: 1, y: 0 }}
      viewport={VIEWPORT_ONCE}
      transition={MOTION_SPRINGS.elastic}
      className="pointer-events-none hidden h-[144px] w-[126px] shrink-0 items-center justify-center md:flex"
    >
      <div className="rotate-[116.83deg]">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src="/images/spiral-arrow.png"
          alt=""
          width={121}
          height={81}
          className="h-[80.631px] w-[120.946px] object-cover"
        />
      </div>
    </motion.div>
  );
}

function DesktopTimelineItem({
  item,
  className,
  headingSize = "md",
  badgeAlign = "start",
}: {
  item: TimelineMilestoneItem;
  className?: string;
  headingSize?: "md" | "sm";
  badgeAlign?: "start" | "end";
}) {
  const isTop = item.position === "top";

  return (
    <motion.article
      variants={fadeUpVariants}
      className={cn("group relative flex flex-col", className)}
    >
      {isTop ? (
        <div className="flex items-start gap-[18px] pb-5">
          <div className="relative flex flex-col items-center">
            <LearningIconBadge number={item.number} badgeSrc={item.badgeSrc} />
          </div>
          <motion.div
            whileHover={{ y: -3 }}
            transition={MOTION_SPRINGS.gentle}
            className="min-w-0 flex-1 pt-0.5"
          >
            <h3
              data-slot="topic-heading"
              className="font-heading text-[22px] font-semibold leading-snug text-text-primary"
            >
              {item.heading}
            </h3>
            <p
              data-slot="topic-description"
              className="mt-1.5 font-heading text-[15px] font-normal leading-snug text-text-secondary"
            >
              {item.description}
            </p>
            <div className="mt-3 flex items-baseline gap-2.5">
              <span
                className={cn(
                  "font-heading text-[20px] font-semibold leading-none",
                  item.accentClass
                )}
              >
                {item.metric}
              </span>
              <span className="font-sans text-[12px] font-normal text-text-secondary">
                {item.metricLabel}
              </span>
            </div>
          </motion.div>
        </div>
      ) : (
        <div className="flex flex-col pt-5">
          <div
            className={cn(
              "flex",
              badgeAlign === "end" ? "justify-end pr-[90px]" : "justify-start"
            )}
          >
            <LearningIconBadge number={item.number} badgeSrc={item.badgeSrc} />
          </div>
          <motion.div
            whileHover={{ y: -3 }}
            transition={MOTION_SPRINGS.gentle}
            className="mt-2.5"
          >
            <h3
              data-slot="topic-heading"
              className={cn(
                "font-heading font-semibold leading-snug text-text-primary",
                headingSize === "sm" ? "text-[19px]" : "text-[22px]"
              )}
            >
              {item.heading}
            </h3>
            <p
              data-slot="topic-description"
              className={cn(
                "mt-1.5 font-heading font-normal leading-snug text-text-secondary",
                headingSize === "sm" ? "text-[14px]" : "text-[15px]"
              )}
            >
              {item.description}
            </p>
            <div className="mt-3 flex items-baseline gap-2.5">
              <span
                className={cn(
                  "font-heading text-[20px] font-semibold leading-none",
                  item.accentClass
                )}
              >
                {item.metric}
              </span>
              <span className="font-sans text-[12px] font-normal text-text-secondary">
                {item.metricLabel}
              </span>
            </div>
          </motion.div>
        </div>
      )}
    </motion.article>
  );
}

export function KeyConceptsSection() {
  const shouldReduceMotion = useReducedMotion();

  return (
    <section
      aria-labelledby="section-key-concepts"
      className="overflow-hidden border-b border-border bg-surface-card"
    >
      <div className="mx-auto max-w-[1280px] px-6 py-10 lg:px-12 lg:py-9">
        {/* Header: Eyebrow + Title lead/accent + Decoraciones */}
        <motion.header
          variants={headerContainerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="relative flex flex-col items-center text-center"
        >
          <motion.p
            data-slot="eyebrow"
            variants={fadeUpVariants}
            className="font-sans text-[13px] font-medium text-text-secondary"
          >
            Presentación didáctica
          </motion.p>

          <div className="relative mt-2 flex w-full items-center justify-center">
            <div className="hidden lg:absolute lg:left-[118px] lg:-top-3 lg:block">
              <SpiralArrowDecoration />
            </div>

            <motion.h2
              id="section-key-concepts"
              variants={fadeUpVariants}
              className="font-heading text-[30px] font-medium leading-[1.15] tracking-[-0.01em] sm:text-[38px] lg:text-[44px]"
            >
              <span data-slot="title-lead" className="text-text-primary">
                Conceptos clave{" "}
              </span>
              <span data-slot="title-accent" className="text-brand-lavender">
                en imágenes
              </span>
            </motion.h2>

            <div className="hidden lg:absolute lg:right-[48px] lg:-top-1 lg:block">
              <StarBurstDecoration />
            </div>
          </div>
        </motion.header>

        {/* Desktop (lg+): Timeline horizontal alternado fiel al frame 117:2 */}
        <motion.div
          variants={timelineGridVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="mx-auto mt-10 hidden max-w-[1088px] lg:block"
        >
          {/* Fila superior: 01 y 02 */}
          <div className="relative flex min-h-[155px] items-start">
            <div className="ml-[59px] w-[420px]">
              <DesktopTimelineItem item={MILESTONES[0]} />
            </div>
            <div className="ml-[229px] w-[380px]">
              <DesktopTimelineItem item={MILESTONES[1]} />
            </div>

            {/* Conectores superiores hacia la línea central */}
            <motion.div
              data-slot="milestone-connector"
              initial={shouldReduceMotion ? { scaleY: 1 } : { scaleY: 0 }}
              whileInView={{ scaleY: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={MOTION_SPRINGS.gentle}
              style={{ originY: 1 }}
              className="pointer-events-none absolute bottom-0 left-[114px] h-[98px] w-[2px] bg-border-timeline"
            />
            <motion.div
              data-slot="milestone-connector"
              initial={shouldReduceMotion ? { scaleY: 1 } : { scaleY: 0 }}
              whileInView={{ scaleY: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={MOTION_SPRINGS.gentle}
              style={{ originY: 1 }}
              className="pointer-events-none absolute bottom-0 left-[763px] h-[98px] w-[2px] bg-border-timeline"
            />
          </div>

          {/* Timeline rule horizontal + 4 Timeline milestones */}
          <div className="relative flex h-6 items-center">
            <motion.div
              data-slot="timeline-rule"
              initial={shouldReduceMotion ? { scaleX: 1 } : { scaleX: 0 }}
              whileInView={{ scaleX: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
              style={{ originX: 0 }}
              className="h-[3px] w-full rounded-[2px] bg-border-timeline"
            />

            <div className="absolute left-[87px]">
              <TimelineMilestoneDot milestoneSrc={MILESTONES[0].milestoneSrc} />
            </div>
            <div className="absolute left-[367px]">
              <TimelineMilestoneDot milestoneSrc={MILESTONES[2].milestoneSrc} />
            </div>
            <div className="absolute left-[736px]">
              <TimelineMilestoneDot milestoneSrc={MILESTONES[1].milestoneSrc} />
            </div>
            <div className="absolute left-[970px]">
              <TimelineMilestoneDot milestoneSrc={MILESTONES[3].milestoneSrc} />
            </div>
          </div>

          {/* Fila inferior: 03 y 04 */}
          <div className="relative flex items-start">
            {/* Conectores inferiores desde la línea central */}
            <motion.div
              data-slot="milestone-connector"
              initial={shouldReduceMotion ? { scaleY: 1 } : { scaleY: 0 }}
              whileInView={{ scaleY: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={MOTION_SPRINGS.gentle}
              style={{ originY: 0 }}
              className="pointer-events-none absolute left-[394px] top-0 h-[98px] w-[2px] bg-border-timeline"
            />
            <motion.div
              data-slot="milestone-connector"
              initial={shouldReduceMotion ? { scaleY: 1 } : { scaleY: 0 }}
              whileInView={{ scaleY: 1 }}
              viewport={VIEWPORT_ONCE}
              transition={MOTION_SPRINGS.gentle}
              style={{ originY: 0 }}
              className="pointer-events-none absolute left-[997px] top-0 h-[98px] w-[2px] bg-border-timeline"
            />

            <div className="ml-[339px] w-[420px] pt-[96px]">
              <DesktopTimelineItem item={MILESTONES[2]} />
            </div>
            <div className="ml-[15px] w-[314px] pt-[96px]">
              <DesktopTimelineItem
                item={MILESTONES[3]}
                headingSize="sm"
                badgeAlign="end"
              />
            </div>
          </div>
        </motion.div>

        {/* Mobile / Tablet (< lg): Timeline vertical responsive */}
        <motion.div
          variants={timelineGridVariants}
          initial="hidden"
          whileInView="visible"
          viewport={VIEWPORT_ONCE}
          className="relative mt-8 space-y-6 pl-8 lg:hidden"
        >
          <div
            data-slot="timeline-rule"
            className="absolute bottom-4 left-[10px] top-4 w-[3px] rounded-[2px] bg-border-timeline"
          />

          {MILESTONES.map((item) => (
            <motion.article
              key={item.id}
              variants={fadeUpVariants}
              whileHover={{ y: -2 }}
              transition={MOTION_SPRINGS.gentle}
              className="relative flex flex-col gap-3 rounded-xl border border-border bg-surface-card p-4"
            >
              <div className="absolute -left-[32px] top-6">
                <TimelineMilestoneDot milestoneSrc={item.milestoneSrc} />
              </div>

              <div
                data-slot="milestone-connector"
                className="absolute -left-[10px] top-[34px] h-[2px] w-[10px] bg-border-timeline"
              />

              <div className="flex items-start gap-4">
                <LearningIconBadge number={item.number} badgeSrc={item.badgeSrc} />
                <div className="min-w-0 flex-1">
                  <h3
                    data-slot="topic-heading"
                    className="font-heading text-lg font-semibold leading-snug text-text-primary"
                  >
                    {item.heading}
                  </h3>
                  <p
                    data-slot="topic-description"
                    className="mt-1 font-heading text-sm font-normal leading-snug text-text-secondary"
                  >
                    {item.description}
                  </p>
                  <div className="mt-2.5 flex flex-wrap items-baseline gap-2">
                    <span
                      className={cn(
                        "font-heading text-lg font-semibold leading-none",
                        item.accentClass
                      )}
                    >
                      {item.metric}
                    </span>
                    <span className="font-sans text-xs font-normal text-text-secondary">
                      {item.metricLabel}
                    </span>
                  </div>
                </div>
              </div>
            </motion.article>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
