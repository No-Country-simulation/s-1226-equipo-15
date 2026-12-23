import type { Transition, Variants } from "motion/react";

/**
 * Configuración centralizada de animaciones (estilo pop y divertido).
 * Anima únicamente propiedades compuestas (`transform` y `opacity`) y se
 * combina con `<MotionConfig reducedMotion="user">` para respetar
 * `prefers-reduced-motion`.
 */

export const MOTION_DURATIONS = {
  fast: 0.18,
  base: 0.3,
  slow: 0.5,
} as const;

export const MOTION_EASE = {
  pop: [0.22, 1, 0.36, 1] as const,
  smooth: [0.4, 0, 0.2, 1] as const,
};

export const MOTION_SPRINGS = {
  pop: {
    type: "spring",
    stiffness: 420,
    damping: 22,
    mass: 0.8,
  } satisfies Transition,
  elastic: {
    type: "spring",
    stiffness: 320,
    damping: 18,
    mass: 0.9,
  } satisfies Transition,
  gentle: {
    type: "spring",
    stiffness: 260,
    damping: 24,
  } satisfies Transition,
};

export const VIEWPORT_ONCE = {
  once: true,
  amount: 0.2,
} as const;

export const popButtonInteraction = {
  whileHover: { scale: 1.03 },
  whileTap: { scale: 0.94 },
  transition: MOTION_SPRINGS.pop,
} as const;

export const elevateCardInteraction = {
  whileHover: { y: -4, scale: 1.01 },
  transition: MOTION_SPRINGS.gentle,
} as const;

export function createStaggerContainer(
  staggerChildren = 0.1,
  delayChildren = 0.05
): Variants {
  return {
    hidden: {},
    visible: {
      transition: {
        staggerChildren,
        delayChildren,
      },
    },
  };
}

export const fadeUpVariants: Variants = {
  hidden: { opacity: 0, y: 18 },
  visible: {
    opacity: 1,
    y: 0,
    transition: MOTION_SPRINGS.gentle,
  },
};

export const popScaleVariants: Variants = {
  hidden: { opacity: 0, scale: 0.72 },
  visible: {
    opacity: 1,
    scale: 1,
    transition: MOTION_SPRINGS.pop,
  },
};

export const elasticModalVariants: Variants = {
  hidden: { opacity: 0, scale: 0.9, y: 12 },
  visible: {
    opacity: 1,
    scale: 1,
    y: 0,
    transition: MOTION_SPRINGS.elastic,
  },
  exit: {
    opacity: 0,
    scale: 0.94,
    y: 8,
    transition: { duration: MOTION_DURATIONS.fast, ease: MOTION_EASE.smooth },
  },
};
