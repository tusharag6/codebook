import type { Transition, Variants } from "motion/react";

/** Smooth editorial deceleration used across section and item reveals. */
export const EASE_FLUID = [0.22, 1, 0.36, 1] as const;

/** Apple-style symmetric curve for container expansion and surface glides. */
export const EASE_SMOOTH = [0.32, 0.72, 0, 1] as const;

/** Shared spring for sliding pill indicators (theme toggle, view switch, tag filters). */
export const SPRING_PILL: Transition = {
  type: "spring",
  stiffness: 380,
  damping: 32,
  mass: 0.85,
};

/** Consistent scroll-into-view trigger across the site. */
export const VIEWPORT_ONCE = {
  once: true,
  amount: 0.15,
} as const;

/** Standard scroll-reveal motion props for top-level sections. */
export const SECTION_REVEAL = {
  initial: { opacity: 0, y: 12 },
  whileInView: { opacity: 1, y: 0 },
  transition: { duration: 0.42, ease: EASE_FLUID },
  viewport: VIEWPORT_ONCE,
} as const;

export function makeStaggerContainer(
  staggerChildren = 0.05,
  delayChildren = 0.04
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

export const STAGGER_ITEM: Variants = {
  hidden: { opacity: 0, y: 10 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.36, ease: EASE_FLUID },
  },
};

export const STAGGER_CHIP: Variants = {
  hidden: { opacity: 0, y: 8, scale: 0.96 },
  visible: {
    opacity: 1,
    y: 0,
    scale: 1,
    transition: { duration: 0.32, ease: EASE_FLUID },
  },
};
