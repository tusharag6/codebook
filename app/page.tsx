import NoteList from "@/components/note-list";
import { chapterHref, getNotes, readHref } from "@/lib/notes";

export default function Home() {
  const notes = getNotes().map((note) => ({
    href: readHref(note),
    chapterHref: chapterHref(note),
    module: note.module,
    title: note.title,
    topic: note.topic,
    chapter: note.chapter,
    readingTime: note.readingTime,
  }));

  return (
    <main id="main-content" tabIndex={-1} className="pt-4 pb-14 outline-none">
      <header className="pb-4">
        <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-slate-950 dark:text-[color:var(--ax-ink)] text-balance">
          Notes
        </h1>
        <p className="mt-2.5 text-base sm:text-lg text-slate-600 dark:text-[color:var(--ax-muted)] max-w-prose leading-relaxed text-pretty">
          Programming languages, system design and problem solving, written for revision.
        </p>
      </header>
      <NoteList notes={notes} />
    </main>
  );
}
