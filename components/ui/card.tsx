import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

export const cardVariants = cva("border", {
  variants: {
    variant: {
      elevated:
        "border-slate-200/90 dark:border-[var(--ax-line)]/60 bg-white dark:bg-[var(--ax-panel)]/95 dark:shadow-[inset_0_1px_0_var(--ax-rim)]",
      interactive:
        "border-slate-200/90 dark:border-[var(--ax-line)]/60 bg-white dark:bg-[var(--ax-panel)]/95 dark:shadow-[inset_0_1px_0_var(--ax-rim)] transition-all duration-200 hover:border-slate-300 dark:hover:border-[var(--ax-accent)]/45 hover:shadow-md dark:hover:shadow-[0_12px_32px_rgba(0,0,0,0.45)]",
      subtle:
        "border-slate-200/90 dark:border-[var(--ax-line)]/60 bg-white/80 dark:bg-[var(--ax-surface)]/85 shadow-2xs",
      well:
        "border-slate-200/90 dark:border-[var(--ax-line)]/60 bg-slate-100/75 dark:bg-[var(--ax-surface)]",
      dashed:
        "border-dashed border-slate-300/90 dark:border-[var(--ax-line)]/80 bg-white/70 dark:bg-[var(--ax-surface)]",
    },
    radius: {
      xl: "rounded-xl",
      "2xl": "rounded-2xl",
    },
  },
  defaultVariants: {
    variant: "elevated",
    radius: "xl",
  },
});

export type CardProps = React.HTMLAttributes<HTMLDivElement> &
  VariantProps<typeof cardVariants> & {
    asChild?: boolean;
  };

/** Tonal-layered surface shell enforcing 1px hairline borders and dark-mode rim highlights. */
export function Card({
  className,
  variant,
  radius,
  asChild = false,
  ...props
}: CardProps) {
  const Comp = asChild ? Slot : "div";
  return (
    <Comp
      className={cn(cardVariants({ variant, radius }), className)}
      {...props}
    />
  );
}
