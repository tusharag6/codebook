import { cache } from "react";
import fs from "node:fs";
import path from "node:path";
import matter from "gray-matter";
import { unified } from "unified";
import remarkParse from "remark-parse";
import remarkGfm from "remark-gfm";
import remarkRehype from "remark-rehype";
import rehypeSlug from "rehype-slug";
import rehypePrettyCode from "rehype-pretty-code";
import rehypeStringify from "rehype-stringify";

const DOCS = path.join(process.cwd(), "docs");
const BASE = "/codebook"; // same as basePath in next.config.ts

// Names for folders that have no _category_.json.
const LABELS: Record<string, string> = {
  backend: "Backend", cpp: "C++", go: "Go", js: "JavaScript",
  lua: "Lua", oop: "OOP", react: "React", ts: "TypeScript",
};

export type BlogHeading = { id: string; text: string; level: 2 | 3 };

export type Note = {
  file: string; // relative to docs/
  slug: string[];
  title: string;
  topic: string;
  chapter: string | null;
  module: string | null;
  readingTime: string;
};

type HastNode = {
  type: string;
  tagName?: string;
  value?: string;
  properties?: Record<string, unknown>;
  children?: HastNode[];
};

// Docusaurus kept the number when another followed it (05-2d-matrix), so old addresses still match.
const stripNumber = (name: string) => name.replace(/^\d+\s*[-_.]\s*(?!\d)/, "");

function slugFor(file: string): string[] {
  const parts = file.replace(/\.md$/, "").split("/").map(stripNumber);
  const last = parts.at(-1)!.toLowerCase();
  // folder/folder.md is the folder's own page, as it was under Docusaurus.
  if (last === "index" || last === "readme" || last === parts.at(-2)?.toLowerCase()) parts.pop();
  return parts;
}

function category(dir: string): { label: string; position: number; module: string | null } {
  const json = path.join(DOCS, dir, "_category_.json");
  const data = fs.existsSync(json) ? JSON.parse(fs.readFileSync(json, "utf8")) : {};
  const name = path.posix.basename(dir);
  return { label: data.label ?? LABELS[name] ?? name, position: data.position ?? 999, module: data.module ?? null };
}

const read = (file: string) => matter(fs.readFileSync(path.join(DOCS, file), "utf8"));

/** Every note, in reading order: topic, then chapter, then position. */
export const getNotes = cache(function getNotes(): Note[] {
  const files = (fs.readdirSync(DOCS, { recursive: true }) as string[])
    .map((file) => file.replaceAll("\\", "/"))
    .filter((file) => file.endsWith(".md") && !path.posix.basename(file).startsWith("_") && !file.endsWith("raw-notes.md"));

  return files
    .map((file) => {
      const { data, content } = read(file);
      const dirs = file.split("/").slice(0, -1);
      const topic = category(dirs[0] ?? "");
      const chapter = dirs.length > 1 ? category(dirs.join("/")) : null;
      const name = path.posix.basename(file, ".md");
      const words = content.replace(/```[\s\S]*?```/g, " ").split(/\s+/).filter(Boolean).length;
      const heading = content.match(/^# +(.+)$/m)?.[1].replace(/[*`]/g, "").trim();
      const note: Note = {
        file,
        slug: slugFor(file),
        title: data.sidebar_label ?? heading ?? stripNumber(name),
        topic: topic.label,
        chapter: chapter?.label ?? null,
        module: chapter?.module ?? null,
        readingTime: `${Math.max(1, Math.round(words / 200))} min read`,
      };
      const order = [topic.position, topic.label, chapter?.position ?? 0, 
        // "Further reading" (00-reading.md) closes its chapter; its file keeps the address.
        name === "00-reading" ? Infinity : (data.sidebar_position ?? (parseInt(name, 10) || 0)), name];
      return { note, order };
    })
    .sort((a, b) => {
      for (let i = 0; i < a.order.length; i++) {
        if (a.order[i] !== b.order[i]) return a.order[i] < b.order[i] ? -1 : 1;
      }
      return 0;
    })
    .map(({ note }) => note);
});

export const noteHref = (note: Note) => `/docs/${note.slug.join("/")}`;

export type Chapter = { slug: string[]; title: string; topic: string; notes: Note[] };

/** A chapter page is all of a chapter's lessons together, built from the same files. */
export const getChapters = cache(function getChapters(): Chapter[] {
  const chapters = new Map<string, Chapter>();
  for (const note of getNotes()) {
    if (!note.chapter) continue;
    const slug = note.slug.slice(0, -1);
    const key = slug.join("/");
    if (!chapters.has(key)) chapters.set(key, { slug, title: note.chapter, topic: note.topic, notes: [] });
    chapters.get(key)!.notes.push(note);
  }
  return [...chapters.values()];
});

export const chapterHref = (note: Note) => (note.chapter ? `/docs/${note.slug.slice(0, -1).join("/")}` : null);

/** Where the site sends a reader: the lesson's place on its chapter page, if it has a chapter. */
export const readHref = (note: Note) => (note.chapter ? `${chapterHref(note)}#${note.slug.at(-1)}` : noteHref(note));

function visit(node: HastNode, fn: (node: HastNode) => void) {
  fn(node);
  node.children?.forEach((child) => visit(child, fn));
}

const textOf = (node: HastNode): string => node.value ?? node.children?.map(textOf).join("") ?? "";

/** Points relative links and images at their site URLs. A broken one fails the build. */
function resolveUrl(url: string, from: string): string {
  if (/^([a-z]+:|#|\/\/)/i.test(url)) return url;
  const [target, hash] = url.split("#");
  const file = path.posix.join(path.posix.dirname(from), decodeURI(target));
  const note = getNotes().find((n) => n.file === file || n.file === `${file}.md`);
  const suffix = hash ? `#${hash}` : "";
  // A link to a section keeps pointing at the lesson's own page, where the section id is unchanged.
  if (note) return `${BASE}${hash ? noteHref(note) + suffix : readHref(note)}`;
  if (fs.existsSync(path.join(DOCS, file)) && fs.statSync(path.join(DOCS, file)).isFile()) {
    return `${BASE}/docs/${encodeURI(file)}${suffix}`;
  }
  throw new Error(`${from}: broken link ${url}`);
}

/** prefix is set on chapter pages, where lessons share one page and their ids must not collide. */
function prepare(file: string, headings: BlogHeading[], prefix: string) {
  return () => (tree: HastNode) => {
    // The page header already shows the title.
    const h1 = tree.children?.findIndex((n) => n.tagName === "h1") ?? -1;
    if (h1 >= 0) tree.children!.splice(h1, 1);

    visit(tree, (node) => {
      const props = node.properties;
      if (prefix) {
        if (typeof props?.id === "string") props.id = prefix + props.id;
        if (typeof props?.href === "string" && props.href.startsWith("#")) props.href = `#${prefix}${props.href.slice(1)}`;
        // Lesson titles are the h2s of a chapter page, so everything inside moves down one.
        const level = node.tagName?.match(/^h([2-5])$/)?.[1];
        if (level) node.tagName = `h${Number(level) + 1}`;
      }
      if (node.tagName === "a" && typeof props?.href === "string") props.href = resolveUrl(props.href, file);
      if (node.tagName === "img" && typeof props?.src === "string") props.src = resolveUrl(props.src, file);
      if (/^h[2-4]$/.test(node.tagName ?? "") && typeof props?.id === "string") {
        const text = textOf(node).trim();
        headings.push({ id: props.id, text, level: node.tagName === "h2" ? 2 : 3 });
        node.children?.push({
          type: "element",
          tagName: "a",
          properties: { href: `#${encodeURIComponent(props.id)}`, className: ["heading-anchor"], ariaLabel: `Link to ${text}` },
          children: [{ type: "text", value: "#" }],
        });
      }
    });
  };
}

function wrapArticleBlocks(node: HastNode) {
  node.children = node.children?.map((child) => {
    wrapArticleBlocks(child);
    if (child.tagName !== "table" && child.tagName !== "pre") return child;
    return {
      type: "element",
      tagName: "div",
      properties: { className: [child.tagName === "pre" ? "code-block" : "table-scroll"] },
      children: [child],
    };
  });
}

/** Drops the "Chapter 16 · Phase 1 · Estimated time" line a lesson opens with. The file keeps it. */
function withoutLessonHeader(markdown: string) {
  const header = /^> *\*\*Chapter \d+\*\*.*\n/m;
  if (!header.test(markdown)) return markdown;
  // A rule that only separated that line from the lesson goes with it.
  return markdown.replace(header, "").replace(/^(# .*\n\s*)---[ \t]*\n/m, "$1");
}

export async function renderNote(note: Note, prefix = "") {
  const headings: BlogHeading[] = [];
  const html = await unified()
    .use(remarkParse)
    .use(remarkGfm)
    // Raw HTML is kept because the notes are the author's own files.
    .use(remarkRehype, { allowDangerousHtml: true })
    .use(rehypeSlug)
    .use(prepare(note.file, headings, prefix))
    .use(rehypePrettyCode, { theme: { light: "github-light", dark: "github-dark-dimmed" }, keepBackground: false })
    .use(() => wrapArticleBlocks)
    .use(rehypeStringify, { allowDangerousHtml: true })
    .process(withoutLessonHeader(read(note.file).content.replace(/\r\n/g, "\n")));

  return { html: String(html), headings };
}

const escapeHtml = (text: string) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

export async function renderChapter(chapter: Chapter) {
  const headings: BlogHeading[] = [];
  const sections = await Promise.all(
    chapter.notes.map(async (note) => {
      const id = note.slug.at(-1)!;
      const title = escapeHtml(note.title);
      headings.push({ id, text: note.title, level: 2 });
      const { html } = await renderNote(note, `${id}--`);
      return `<h2 id="${escapeHtml(id)}">${title}<a href="#${escapeHtml(id)}" class="heading-anchor" aria-label="Link to ${title}">#</a></h2>${html}`;
    })
  );
  return { html: sections.join("<hr>"), headings };
}
