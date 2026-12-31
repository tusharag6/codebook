"use client";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { ArrowRight } from "lucide-react";
import { motion } from "motion/react";
import { FOCUS_RING, FOCUS_RING_LINK } from "@/components/ui/styles";
import { SPRING_PILL } from "@/lib/motion";
import { cn } from "@/lib/utils";

export type ListedNote = {
  href: string;
  title: string;
  topic: string;
  chapter: string | null;
  chapterHref: string | null;
  readingTime: string;
};

/** Reads ?topic= on its own, so that Suspense does not replace and redraw the whole list. */
function TopicFromQuery({ onChange }: { onChange: (topic: string | null) => void }) {
  const topic = useSearchParams().get("topic");
  useEffect(() => onChange(topic), [topic, onChange]);
  return null;
}

export default function NoteList({ notes }: { notes: ListedNote[] }) {
  const [topic, setTopic] = useState<string | null>(null);
  const topics = [...new Set(notes.map((n) => n.topic))];
  const selected = topic && topics.includes(topic) ? topic : null;
  const [search, setSearch] = useState("");
  const words = search.toLowerCase().split(/\s+/).filter(Boolean);
  const matches = words.length
    ? notes.filter((n) => {
        const text = `${n.title} ${n.chapter ?? ""} ${n.topic}`.toLowerCase();
        return words.every((word) => text.includes(word));
      })
    : [];
  const show = (name: string | null) => {
    const query = name === null ? "" : `?topic=${encodeURIComponent(name)}`;
    window.history.pushState(null, "", window.location.pathname + query);
  };

  return (
    <div className="mt-6">
      <Suspense>
        <TopicFromQuery onChange={setTopic} />
      </Suspense>
      <input
        type="search"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
        placeholder={`Search ${notes.length} note titles`}
        aria-label="Search note titles"
        className="mb-4 w-full max-w-3xl rounded-[6px] border border-input bg-card px-3 py-2 text-base outline-none focus-visible:ring-2 focus-visible:ring-ring"
      />
      <div role="group" aria-label="Filter notes by topic" className="flex flex-wrap gap-2 pb-4">
        {[null, ...topics].map((key) => {
          const active = selected === key;
          return (
            <Link
              key={key ?? "all"}
              href={{ pathname: "/", query: key === null ? {} : { topic: key } }}
              onClick={(event) => {
                // The notes are already here, so only the address changes. No request, no reload.
                if (event.metaKey || event.ctrlKey || event.shiftKey) return;
                event.preventDefault();
                setSearch("");
                show(key);
              }}
              prefetch={false}
              aria-current={active ? "true" : undefined}
              className={cn(
                "relative inline-flex items-center rounded-[6px] px-2.5 py-1 text-xs font-medium transition-colors cursor-pointer",
                FOCUS_RING,
                active
                  ? "text-white dark:text-[color:var(--ax-btn-ink)]"
                  : "border border-slate-200 dark:border-[var(--ax-sec-border)] bg-white dark:bg-[var(--ax-sec-bg)] text-slate-600 dark:text-[color:var(--ax-muted)] hover:text-slate-950 dark:hover:text-[color:var(--ax-ink)] dark:hover:border-[var(--ax-sec-hover-border)]"
              )}
            >
              {active && (
                <motion.span
                  layoutId="topic-pill"
                  transition={SPRING_PILL}
                  aria-hidden="true"
                  className="absolute inset-0 rounded-[6px] bg-slate-950 dark:bg-[var(--ax-btn-bg)]"
                />
              )}
              <span className="relative z-10">{key ?? `All (${notes.length})`}</span>
            </Link>
          );
        })}
      </div>

      <div className="max-w-3xl">
        {words.length > 0 ? (
          <>
            <p role="status" className="mt-4 font-mono text-xs text-muted-foreground">
              {matches.length} {matches.length === 1 ? "match" : "matches"}
              {matches.length > 50 && ", showing 50"}
            </p>
            <Rows notes={matches.slice(0, 50)} withTopic />
          </>
        ) : selected ? (
          <Subject name={selected} notes={notes.filter((n) => n.topic === selected)} />
        ) : (
          <ul className="mt-4 grid gap-3 sm:grid-cols-2">
            {topics.map((name) => {
              const inTopic = notes.filter((n) => n.topic === name);
              const chapters = new Set(inTopic.map((n) => n.chapter).filter(Boolean)).size;
              return (
                <li key={name}>
                  <button
                    type="button"
                    onClick={() => show(name)}
                    className={cn(
                      "group block w-full cursor-pointer rounded-xl border border-border bg-card p-5 text-left transition-colors hover:border-slate-300 dark:hover:border-[var(--ax-accent)]/45",
                      FOCUS_RING
                    )}
                  >
                    <span className="flex items-baseline justify-between gap-4">
                      <span className="text-xl font-semibold tracking-tight">{name}</span>
                      <ArrowRight className="w-4 h-4 shrink-0 text-muted-foreground transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
                    </span>
                    <span className="mt-1.5 block font-mono text-xs text-muted-foreground">
                      {inTopic.length} {inTopic.length === 1 ? "note" : "notes"}
                      {chapters > 0 && ` · ${chapters} chapters`}
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </div>
  );
}

/** One subject: a chapter opens as one page with all its lessons. */
function Subject({ name, notes }: { name: string; notes: ListedNote[] }) {
  const chapters = [...new Set(notes.map((n) => n.chapter))];
  return (
    <section className="mt-6">
      <h2 className="text-2xl font-semibold tracking-tight">{name}</h2>
      {chapters.map((chapter) => {
        const inChapter = notes.filter((n) => n.chapter === chapter);
        return chapter ? (
          <Link
            key={chapter}
            href={inChapter[0].chapterHref!}
            prefetch={false}
            className={cn("group flex items-baseline justify-between gap-4 border-b border-border py-4 font-medium", FOCUS_RING_LINK)}
          >
            <span className="group-hover:underline underline-offset-4">{chapter}</span>
            <span className="shrink-0 font-mono text-xs text-muted-foreground">
              {inChapter.length} {inChapter.length === 1 ? "lesson" : "lessons"}
            </span>
          </Link>
        ) : (
          <Rows key="none" notes={inChapter} />
        );
      })}
    </section>
  );
}

function Rows({ notes, withTopic = false }: { notes: ListedNote[]; withTopic?: boolean }) {
  return (
    <ul className="divide-y divide-border">
      {notes.map((note) => (
        <li key={note.href}>
          <Link href={note.href} prefetch={false} className={cn("group flex items-baseline justify-between gap-4 py-3", FOCUS_RING_LINK)}>
            <span className="text-base group-hover:underline underline-offset-4">{note.title}</span>
            <span className="shrink-0 font-mono text-xs text-muted-foreground">{withTopic ? note.chapter ?? note.topic : note.readingTime}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
