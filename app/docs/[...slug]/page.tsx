import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight } from "lucide-react";
import ArticleLink from "@/components/article-link";
import BlogArticleBody from "@/components/blog-article-body";
import BlogReadingProgress from "@/components/blog-reading-progress";
import BlogToc from "@/components/blog-toc";
import ContentsSidebar from "@/components/contents-sidebar";
import { BackLink } from "@/components/ui/back-link";
import { FOCUS_RING_LINK } from "@/components/ui/styles";
import {
  chapterHref,
  getChapters,
  getNotes,
  noteHref,
  readHref,
  renderChapter,
  renderNote,
  type BlogHeading,
} from "@/lib/notes";
import { cn } from "@/lib/utils";

export const dynamicParams = false;

export function generateStaticParams() {
  const slugs = [...getChapters(), ...getNotes()].map((page) => page.slug);
  if (new Set(slugs.map((s) => s.join("/"))).size !== slugs.length) throw new Error("Two pages have the same address");
  return slugs.map((slug) => ({ slug }));
}

type Props = { params: Promise<{ slug: string[] }> };
type Link_ = { href: string; title: string } | null;

async function find({ params }: Props) {
  const { slug } = await params;
  const path = slug.map(decodeURIComponent).join("/");
  const same = (page: { slug: string[] }) => page.slug.join("/") === path;
  return { chapter: getChapters().find(same), note: getNotes().find(same) };
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const { chapter, note } = await find(props);
  return { title: (chapter ?? note)?.title };
}

const NAV_LINK = cn(
  "group inline-flex items-center gap-1.5 hover:text-slate-950 dark:hover:text-[color:var(--ax-accent)] transition-colors",
  FOCUS_RING_LINK
);

/** Previous and next stay inside the topic. */
function neighbours<T extends { topic: string }>(pages: T[], page: T, link: (p: T) => Link_) {
  const index = pages.indexOf(page);
  return [pages[index - 1], pages[index + 1]].map((p) => (p?.topic === page.topic ? link(p) : null));
}

export default async function NotePage(props: Props) {
  const { chapter, note } = await find(props);
  const notes = getNotes();
  const chapters = getChapters();

  let page: { title: string; topic: string; current: string; readingTime: string; html: string; headings: BlogHeading[] };
  let previous: Link_;
  let next: Link_;

  if (chapter) {
    const minutes = chapter.notes.reduce((sum, n) => sum + parseInt(n.readingTime, 10), 0);
    const href = chapterHref(chapter.notes[0])!;
    page = { title: chapter.title, topic: chapter.topic, current: href, readingTime: `${minutes} min read`, ...(await renderChapter(chapter)) };
    [previous, next] = neighbours(chapters, chapter, (c) => ({ href: chapterHref(c.notes[0])!, title: c.title }));
  } else if (note) {
    page = { title: note.title, topic: note.topic, current: noteHref(note), readingTime: note.readingTime, ...(await renderNote(note)) };
    [previous, next] = neighbours(notes, note, (n) => ({ href: noteHref(n), title: n.title }));
  } else {
    notFound();
  }

  const { html, headings } = page;
  const hasToc = headings.length >= 2;

  return (
    <main id="main-content" tabIndex={-1} className="pt-4 pb-14 outline-none">
      <div className="flex items-center justify-between gap-4">
        <BackLink href="/">All notes</BackLink>
        <ContentsSidebar
          topic={page.topic}
          current={page.current}
          items={notes
            .filter((n) => n.topic === page.topic)
            .map((n) => ({ href: readHref(n), title: n.title, chapter: n.chapter, chapterHref: chapterHref(n) }))}
        />
      </div>

      <div className="mt-8">
        {/* Same layout as the CP-ABE post on the portfolio. */}
        <BlogReadingProgress className="editorial-article min-w-0">
          <header className="py-8 text-left">
            <h1 className="text-balance break-words text-4xl leading-tight tracking-tight sm:text-5xl">{page.title}</h1>
          </header>

          <div className="article-meta flex flex-wrap items-center gap-x-4 gap-y-2 font-mono text-xs text-muted-foreground">
            <span>{page.readingTime}</span>
            <ArticleLink />
          </div>

          {/* CP-ABE has no contents list; long notes keep one, in the left margin on wide screens. */}
          {hasToc && (
            <aside className="mx-auto mt-6 max-w-[42rem] xl:absolute xl:inset-y-0 xl:right-[calc(100%+3.5rem)] xl:mt-0 xl:w-40 xl:pt-8">
              <div className="xl:sticky xl:top-10 xl:max-h-[calc(100vh-5rem)] xl:overflow-y-auto">
                <BlogToc headings={headings} />
              </div>
            </aside>
          )}

          <BlogArticleBody html={html} />

          <nav
            aria-label="Article navigation"
            className="mt-8 pt-6 flex flex-wrap items-center justify-between gap-4 font-mono text-xs text-slate-500 dark:text-[color:var(--ax-muted)]"
          >
            {previous ? (
              <Link href={previous.href} className={NAV_LINK}>
                <ArrowLeft className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                {previous.title}
              </Link>
            ) : (
              <span />
            )}
            {next && (
              <Link href={next.href} className={NAV_LINK}>
                {next.title}
                <ArrowRight className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
              </Link>
            )}
          </nav>
        </BlogReadingProgress>
      </div>
    </main>
  );
}
