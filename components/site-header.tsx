"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "motion/react";
import ThemeToggle from "@/components/theme-toggle";
import { FOCUS_RING_LINK } from "@/components/ui/styles";
import { EASE_FLUID } from "@/lib/motion";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Notes" },
  { href: "/disclaimer", label: "Disclaimer" },
  { href: "https://github.com/tusharag6/codebook", label: "GitHub" },
];

/** Site-wide top navigation header with subtle entrance motion. */
export default function SiteHeader() {
  const pathname = usePathname();
  return (
    <motion.header
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.36, ease: EASE_FLUID }}
      className="pt-8 md:pt-14 pb-8 flex items-center justify-between gap-4"
    >
      <Link
        href="/"
        aria-label="Codebook - Home"
        className={cn(
          "inline-flex items-center text-base font-mono font-semibold tracking-tight text-slate-950 hover:text-slate-700 dark:text-[color:var(--ax-ink)] dark:hover:text-[color:var(--ax-accent)] transition-colors",
          FOCUS_RING_LINK
        )}
      >
        cb
      </Link>
      <div className="flex items-center justify-end gap-6">
        <nav
          aria-label="Primary"
          className="flex items-center gap-6 text-xs font-mono text-slate-500 dark:text-[color:var(--ax-muted)]"
        >
          {navItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={
                (item.href === "/" && (pathname === "/" || pathname.startsWith("/docs/"))) ||
                pathname === item.href
                  ? "page"
                  : undefined
              }
              className={cn(
                "min-h-10 items-center aria-[current]:underline underline-offset-4 aria-[current]:text-slate-950 dark:aria-[current]:text-[color:var(--ax-accent)] hover:text-slate-950 dark:hover:text-[color:var(--ax-ink)] transition-colors",
                "inline-flex",
                FOCUS_RING_LINK
              )}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        <ThemeToggle />
      </div>
    </motion.header>
  );
}
