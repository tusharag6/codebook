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
  module: string | null;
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
      {/* The shelf is the way in; these switch subject once one is open. */}
      <div role="group" aria-label="Filter notes by topic" className={cn("flex flex-wrap gap-2 pb-4", !selected && "hidden")}>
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
          <Shelf notes={notes} topics={topics} onPick={show} />
        )}
      </div>
    </div>
  );
}

const SPINES = ["#c2410c", "#1d4ed8", "#047857", "#7e22ce", "#be123c", "#0e7490", "#a16207", "#4338ca", "#15803d", "#b91c1c", "#6d28d9", "#0369a1"];

/** Each subject is a book: the thicker it is, the more notes it holds. */
function Shelf({ notes, topics, onPick }: { notes: ListedNote[]; topics: string[]; onPick: (topic: string) => void }) {
  return (
    <ul className="mt-4 flex flex-wrap items-end gap-x-1 gap-y-6">
      {topics.map((name, i) => {
        const count = notes.filter((n) => n.topic === name).length;
        return (
          <li key={name}>
            <button
              type="button"
              onClick={() => onPick(name)}
              aria-label={`${name}, ${count} ${count === 1 ? "note" : "notes"}`}
              style={{ backgroundColor: SPINES[i % SPINES.length], width: 34 + count / 4, height: 210 + (i % 4) * 18 }}
              className={cn(
                "flex rotate-180 cursor-pointer items-center justify-between rounded border-b-8 border-double border-white/50 px-2 py-3 text-white shadow-sm transition-[translate] [writing-mode:vertical-rl] hover:-translate-y-2 motion-reduce:transition-none",
                FOCUS_RING
              )}
            >
              <span>{name}</span>
              <span className="text-sm opacity-80">{count}</span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

/** A subject as a track list: each roadmap module is one side of the record. */
function Subject({ name, notes }: { name: string; notes: ListedNote[] }) {
  const sides = [...new Set(notes.map((n) => n.module))];
  return (
    <section className="mt-6">
      <h2 className="text-2xl font-semibold tracking-tight">{name}</h2>
      {sides.map((side, i) => {
        const inSide = notes.filter((n) => n.module === side);
        // A chapter is one track; subjects without chapters list their notes as tracks.
        const tracks = inSide.filter((n, at) => !n.chapter || inSide.findIndex((o) => o.chapter === n.chapter) === at);
        return (
          <div key={side ?? "all"} className="mt-7">
            {side && (
              <h3 className="mb-1 flex flex-wrap items-baseline gap-x-3 font-mono text-xs uppercase tracking-[0.2em] text-slate-500 dark:text-[color:var(--ax-accent)]">
                <span>Side {String.fromCharCode(65 + i)}</span>
                <span className="tracking-normal normal-case text-slate-950 dark:text-[color:var(--ax-ink)]">{side}</span>
              </h3>
            )}
            <ul className="divide-y divide-border">
              {tracks.map((track) => {
                const [, number, title] = (track.chapter ?? track.title).match(/^(\d+) · (.+)$/) ?? [null, null, track.chapter ?? track.title];
                const lessons = track.chapter ? inSide.filter((n) => n.chapter === track.chapter).length : 0;
                return (
                  <li key={track.href}>
                    <Link href={track.chapterHref ?? track.href} prefetch={false} className={cn("group flex items-baseline gap-4 py-3", FOCUS_RING_LINK)}>
                      {number && <span className="font-mono text-xs text-muted-foreground">{number}</span>}
                      <span className="flex-1 group-hover:underline underline-offset-4">{title}</span>
                      <span className="shrink-0 font-mono text-xs text-muted-foreground">
                        {lessons ? <><span aria-hidden="true">×{lessons}</span><span className="sr-only">{lessons} lessons</span></> : track.readingTime}
                      </span>
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>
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
