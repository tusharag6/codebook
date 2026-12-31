"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { PanelLeft, X } from "lucide-react";
import { FOCUS_RING_LINK } from "@/components/ui/styles";
import { cn } from "@/lib/utils";

export type ContentsItem = { href: string; title: string; chapter: string | null; chapterHref: string | null };

/** Every note in the current subject. Closed until Ctrl+B (Cmd+B) or the button. */
export default function ContentsSidebar({ topic, items, current }: { topic: string; items: ContentsItem[]; current: string }) {
  const [open, setOpen] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (!(event.ctrlKey || event.metaKey) || event.altKey || event.shiftKey || event.key.toLowerCase() !== "b") return;
      event.preventDefault();
      setOpen((value) => !value);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    const element = dialog.current;
    if (!element) return;
    if (!open) return element.close();
    element.showModal();
    element.querySelector("[aria-current]")?.scrollIntoView({ block: "center" });
  }, [open]);

  const chapters = [...new Set(items.map((item) => item.chapter))];

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        aria-keyshortcuts="Control+B Meta+B"
        className={cn("inline-flex cursor-pointer items-center gap-1.5 font-mono text-xs text-muted-foreground hover:text-foreground", FOCUS_RING_LINK)}
      >
        <PanelLeft className="w-3.5 h-3.5" aria-hidden="true" />
        Contents
        <kbd className="hidden sm:inline rounded border border-border px-1.5 text-[10px]">Ctrl B</kbd>
      </button>

      <dialog
        ref={dialog}
        aria-label={`${topic} contents`}
        onClose={() => setOpen(false)}
        onClick={(event) => event.target === dialog.current && setOpen(false)}
        className="fixed inset-y-0 left-0 m-0 h-dvh max-h-none w-80 max-w-[85vw] border-r border-border bg-background p-0 text-foreground outline-none backdrop:bg-black/50"
      >
        {/* The list is only built while open, so closed pages stay light. */}
        {open && (
          <nav className="h-full overflow-y-auto p-5">
            <div className="flex items-center justify-between gap-3">
              <p className="text-lg font-semibold tracking-tight">{topic}</p>
              <button type="button" onClick={() => setOpen(false)} aria-label="Close contents" className={cn("grid size-8 cursor-pointer place-items-center text-muted-foreground hover:text-foreground", FOCUS_RING_LINK)}>
                <X className="w-4 h-4" aria-hidden="true" />
              </button>
            </div>
            {chapters.map((chapter) => (
              <div key={chapter ?? "none"} className="mt-5">
                {chapter && (
                  <Link
                    href={items.find((item) => item.chapter === chapter)!.chapterHref!}
                    prefetch={false}
                    onClick={() => setOpen(false)}
                    aria-current={items.find((item) => item.chapter === chapter)!.chapterHref === current ? "page" : undefined}
                    className={cn("mb-2 block font-mono text-[11px] uppercase tracking-wider text-slate-500 hover:underline aria-[current]:font-semibold aria-[current]:text-slate-950 dark:text-[color:var(--ax-accent)] dark:aria-[current]:text-[color:var(--ax-accent)]", FOCUS_RING_LINK)}
                  >
                    {chapter}
                  </Link>
                )}
                <ul className="space-y-1 border-l border-border pl-3">
                  {items
                    .filter((item) => item.chapter === chapter)
                    .map((item) => (
                      <li key={item.href}>
                        <Link
                          href={item.href}
                          prefetch={false}
                          onClick={() => setOpen(false)}
                          aria-current={item.href === current ? "page" : undefined}
                          className={cn(
                            "block py-1 text-sm leading-snug text-muted-foreground hover:text-foreground aria-[current]:font-semibold aria-[current]:text-slate-950 dark:aria-[current]:text-[color:var(--ax-accent)]",
                            FOCUS_RING_LINK
                          )}
                        >
                          {item.title}
                        </Link>
                      </li>
                    ))}
                </ul>
              </div>
            ))}
          </nav>
        )}
      </dialog>
    </>
  );
}
