"use client";
import React, { useEffect, useSyncExternalStore } from "react";
import { Moon, Sun } from "lucide-react";
import { motion } from "motion/react";
import { SPRING_PILL } from "@/lib/motion";

type ThemeMode = "light" | "dark";

const STORAGE_KEY = "theme";
let sessionTheme: ThemeMode | null = null;
const themeListeners = new Set<() => void>();

function notifyThemeChange() {
  for (const listener of themeListeners) {
    listener();
  }
}

function readSystemTheme(): ThemeMode {
  if (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-color-scheme: dark)").matches
  ) {
    return "dark";
  }
  return "light";
}

function readExplicitTheme(): ThemeMode | null {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    // Storage can be unavailable in private browsing.
  }
  return sessionTheme;
}

function readStoredTheme(): ThemeMode {
  return readExplicitTheme() ?? readSystemTheme();
}

function getThemeServerSnapshot(): ThemeMode | null {
  return null;
}

function applyTheme(mode: ThemeMode) {
  const root = document.documentElement;
  const isDark = mode === "dark";
  root.classList.toggle("dark", isDark);
  root.style.colorScheme = isDark ? "dark" : "light";
}

function subscribeTheme(onStoreChange: () => void) {
  themeListeners.add(onStoreChange);

  const handleStorage = (event: StorageEvent) => {
    if (event.key === null || event.key === STORAGE_KEY) {
      sessionTheme = null;
      applyTheme(readStoredTheme());
      onStoreChange();
    }
  };

  const mediaQuery =
    typeof window.matchMedia === "function"
      ? window.matchMedia("(prefers-color-scheme: dark)")
      : null;

  const handleSystemChange = () => {
    if (readExplicitTheme() === null) {
      applyTheme(readSystemTheme());
      onStoreChange();
    }
  };

  window.addEventListener("storage", handleStorage);
  mediaQuery?.addEventListener("change", handleSystemChange);
  return () => {
    themeListeners.delete(onStoreChange);
    window.removeEventListener("storage", handleStorage);
    mediaQuery?.removeEventListener("change", handleSystemChange);
  };
}

function selectTheme(next: ThemeMode) {
  sessionTheme = next;
  try {
    localStorage.setItem(STORAGE_KEY, next);
  } catch {
    // Ignore storage access errors in restricted environments.
  }
  applyTheme(next);
  notifyThemeChange();
}

export default function ThemeToggle() {
  const mode = useSyncExternalStore(
    subscribeTheme,
    readStoredTheme,
    getThemeServerSnapshot
  );

  useEffect(() => {
    if (mode !== null) {
      applyTheme(mode);
    }
  }, [mode]);

  const options: { value: ThemeMode; label: string; icon: React.ReactNode }[] =
    [
      {
        value: "light",
        label: "Light theme",
        icon: <Sun className="w-3.5 h-3.5" aria-hidden="true" />,
      },
      {
        value: "dark",
        label: "Dark theme",
        icon: <Moon className="w-3.5 h-3.5" aria-hidden="true" />,
      },
    ];

  return (
    <div
      role="group"
      aria-label="Color theme"
      className="inline-flex shrink-0 items-center gap-0.5 rounded-lg border border-slate-200/90 dark:border-[var(--ax-line)]/60 bg-white dark:bg-[var(--ax-surface)] p-0.5"
    >
      {options.map((option) => {
        const isActive = mode === option.value;
        return (
          <button
            key={option.value}
            type="button"
            onClick={() => selectTheme(option.value)}
            aria-label={option.label}
            aria-pressed={isActive}
            title={option.label}
            className={`relative inline-flex h-7 w-7 items-center justify-center rounded-md transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-950 dark:focus-visible:ring-[var(--ax-accent)] ${
              isActive
                ? "text-slate-950 dark:text-[color:var(--ax-accent)]"
                : "text-slate-600 hover:text-slate-900 dark:text-[color:var(--ax-subtle)] dark:hover:text-[color:var(--ax-ink)]"
            }`}
          >
            {mode === null && (
              <span aria-hidden="true" className={option.value === "dark"
                ? "absolute inset-0 hidden rounded-md dark:block dark:bg-[var(--ax-panel)]"
                : "absolute inset-0 rounded-md bg-slate-100 dark:hidden"} />
            )}
            {isActive && (
              <motion.span
                layoutId="theme-toggle-pill"
                transition={SPRING_PILL}
                aria-hidden="true"
                className="absolute inset-0 rounded-md bg-slate-100 shadow-2xs dark:bg-[var(--ax-panel)] dark:shadow-[inset_0_1px_0_var(--ax-rim)]"
              />
            )}
            <span className="relative z-10 inline-flex items-center justify-center">
              {option.icon}
            </span>
          </button>
        );
      })}
    </div>
  );
}
