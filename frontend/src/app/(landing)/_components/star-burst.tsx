"use client";

import { motion, useReducedMotion } from "motion/react";
import { MOTION_SPRINGS, VIEWPORT_ONCE } from "@/lib/motion";
import { cn } from "@/lib/utils";

export function StarBurstDecoration({
  className,
  barColorClass = "bg-brand-lavender",
}: {
  className?: string;
  barColorClass?: string;
}) {
  const shouldReduceMotion = useReducedMotion();

  return (
    <motion.div
      aria-hidden="true"
      initial={
        shouldReduceMotion
          ? { opacity: 1 }
          : { opacity: 0, scale: 0.5, rotate: -25 }
      }
      whileInView={{ opacity: 1, scale: 1, rotate: 0 }}
      viewport={VIEWPORT_ONCE}
      whileHover={shouldReduceMotion ? undefined : { scale: 1.12, rotate: 18 }}
      transition={MOTION_SPRINGS.elastic}
      className={cn("relative hidden size-[52px] shrink-0 md:block", className)}
    >
      <span className={cn("absolute left-[23px] top-0 h-[51px] w-[4.29px] rounded-[2px]", barColorClass)} />
      <span className={cn("absolute left-0 top-[23px] h-[4.29px] w-[49px] rounded-[2px]", barColorClass)} />
      <span className={cn("absolute left-[23px] top-0 h-[50.78px] w-[4.29px] origin-center -rotate-[26.46deg] -skew-x-[1.78deg] rounded-[2px]", barColorClass)} />
      <span className={cn("absolute left-[23px] top-[-2px] h-[55.72px] w-[4.29px] origin-center rotate-[46.15deg] skew-x-[2.29deg] rounded-[2px]", barColorClass)} />
    </motion.div>
  );
}
