"use client";
import React, { useEffect, useState } from "react";
import { Card } from "@/components/ui/card";
import { FOCUS_RING_BASE } from "@/components/ui/styles";
import type { BlogHeading } from "@/lib/notes";
import { cn } from "@/lib/utils";

export default function BlogToc({ headings }: { headings: BlogHeading[] }) {
  const [expanded, setExpanded] = useState(false);
  const [activeId, setActiveId] = useState<string>(headings[0]?.id ?? "");

  useEffect(() => {
    if (headings.length === 0) return;

    const elements = headings
      .map((h) => document.getElementById(h.id))
      .filter((el): el is HTMLElement => el !== null);

    if (elements.length === 0) return;

    // The last heading above this line is the section being read, however far one scroll jumped.
    const update = () => {
      const line = window.innerHeight * 0.3;
      const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
      const passed = elements.filter((el) => el.getBoundingClientRect().top <= line);
      setActiveId(((atEnd ? elements.at(-1) : passed.at(-1)) ?? elements[0]).id);
    };

    update();
    window.addEventListener("scroll", update, { passive: true });
    return () => window.removeEventListener("scroll", update);
  }, [headings]);

  if (headings.length < 2) {
    return null;
  }

  return (
    <Card
      asChild
      variant="subtle"
      radius="xl"
      className="p-4 xl:border-0 xl:bg-transparent xl:dark:bg-transparent xl:shadow-none xl:p-0"
    >
      <nav aria-label="On this page">
        <button
          type="button"
          aria-expanded={expanded}
          aria-controls="blog-headings"
          onClick={() => setExpanded(!expanded)}
          className={cn(
            "xl:hidden inline-flex items-center font-mono text-xs text-slate-700 dark:text-[color:var(--ax-ink)] hover:text-slate-950 dark:hover:text-[color:var(--ax-accent)] transition-colors cursor-pointer rounded-sm",
            FOCUS_RING_BASE
          )}
        >
          {expanded ? "Hide" : "Show"} table of contents
        </button>
        <p className="hidden xl:block font-mono text-[11px] uppercase tracking-wider text-slate-500 dark:text-[color:var(--ax-accent)]">
          On this page
        </p>
        <ul
          id="blog-headings"
          className={`${expanded ? "block" : "hidden"} xl:block mt-3 space-y-2 border-l border-slate-200 dark:border-[var(--ax-line)]/60 pl-3`}
        >
          {headings.map((heading) => {
            const isActive = activeId === heading.id;
            return (
              <li
                key={heading.id}
                className={heading.level === 3 ? "pl-3" : undefined}
              >
                <a
                  href={`#${heading.id}`}
                  onClick={() => setActiveId(heading.id)}
                  className={cn(
                    "block text-xs leading-snug transition-colors rounded-sm",
                    FOCUS_RING_BASE,
                    isActive
                      ? "font-medium text-slate-950 dark:text-[color:var(--ax-accent)]"
                      : "text-slate-500 dark:text-[color:var(--ax-muted)] hover:text-slate-950 dark:hover:text-[color:var(--ax-ink)]"
                  )}
                >
                  {heading.text}
                </a>
              </li>
            );
          })}
        </ul>
      </nav>
    </Card>
  );
}
