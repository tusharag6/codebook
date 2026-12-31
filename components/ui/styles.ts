/**
 * Shared focus-visible ring and inline token utility classes aligned with DESIGN.md.
 * Light mode uses Deep Ink (#020617); dark mode uses Signal Orange (var(--ax-accent)).
 */

export const FOCUS_RING_BASE =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-950 dark:focus-visible:ring-[var(--ax-accent)]";

export const FOCUS_RING = `${FOCUS_RING_BASE} focus-visible:ring-offset-2 focus-visible:ring-offset-slate-50 dark:focus-visible:ring-offset-[var(--ax-canvas)]`;

export const FOCUS_RING_CARD = `${FOCUS_RING_BASE} focus-visible:ring-offset-2 focus-visible:ring-offset-white dark:focus-visible:ring-offset-[var(--ax-panel)]`;

export const FOCUS_RING_WELL = `${FOCUS_RING_BASE} focus-visible:ring-offset-2 focus-visible:ring-offset-slate-100 dark:focus-visible:ring-offset-[var(--ax-surface)]`;

export const FOCUS_RING_LINK = `${FOCUS_RING_BASE} focus-visible:ring-offset-4 focus-visible:ring-offset-slate-50 dark:focus-visible:ring-offset-[var(--ax-canvas)] rounded-sm`;

export const INLINE_LINK =
  `text-slate-950 dark:text-[color:var(--ax-accent)] underline decoration-slate-300 dark:decoration-[var(--ax-accent)]/45 underline-offset-4 hover:decoration-slate-950 dark:hover:decoration-[var(--ax-accent)] transition-colors ${FOCUS_RING_BASE} focus-visible:ring-offset-2 focus-visible:ring-offset-slate-50 dark:focus-visible:ring-offset-[var(--ax-canvas)] rounded-sm`;

export const INLINE_CODE =
  "font-mono text-[0.875em] bg-slate-100 dark:bg-[var(--ax-panel)] text-slate-900 dark:text-[color:var(--ax-ink)] px-1.5 py-0.5 rounded";
