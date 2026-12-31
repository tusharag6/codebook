// Copies lessons, reading pages and figures from a learning-labs checkout into docs/.
// Usage: node scripts/sync-notes.mjs <path to learning-labs>
// The four track folders in docs/ are generated: edit the lessons in learning-labs.
import fs from 'node:fs';
import path from 'node:path';

const TRACKS = {
  'system-design': 'System Design',
  'systems-programming': 'Systems Programming',
  cp: 'CP',
  dsa: 'DSA',
};

const source = process.argv[2];
if (!source) throw new Error('Usage: node scripts/sync-notes.mjs <path to learning-labs>');
const labs = path.join(source, 'labs');
const docs = path.join(import.meta.dirname, '..', 'docs');

const list = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).sort() : []);

// Old path (relative to labs/) -> new path (relative to docs/).
const pages = new Map();
const chapters = [];
for (const track of Object.keys(TRACKS)) {
  const before = pages.size;
  for (const chapter of list(path.join(labs, track)).filter((n) => /^chapter-\d+$/.test(n))) {
    const dir = `${track}/${chapter}`;
    const count = pages.size;
    if (fs.existsSync(path.join(labs, dir, 'READING.md')))
      pages.set(`${dir}/READING.md`, `${dir}/00-reading.md`);
    for (const file of list(path.join(labs, dir, 'lessons')).filter((n) => n.endsWith('.md')))
      pages.set(`${dir}/lessons/${file}`, `${dir}/${file}`);
    if (pages.size > count) chapters.push(dir);
  }
  // Fail before deleting anything, so a bad checkout cannot wipe the published notes.
  if (pages.size === before) throw new Error(`No lessons found for ${track} in ${labs}`);
}

// Sidebar names for lessons come from the file name: 03-tls-and-trust.md -> "03 · TLS and trust".
const SPELLING = Object.fromEntries(
  `1D 2D API BFS BST CPU DFS DNS DP DSU GCD GDB HTTP ID IDs KMP LCA LCM LCS LFU LIS LRU MCM mmap nCr PACELC SQL STL TLS TTL TopK Vitest
   Dijkstra Kadane Kahn Karp Kosaraju Morris Rabin Linux C ACID IO OOP`
    .split(/\s+/)
    .map((word) => [word.toLowerCase(), word]),
);
function lessonLabel(file) {
  const [, number, slug] = file.match(/^(\d+)-(.+)\.md$/) ?? [];
  if (!number) return;
  const words = slug.split('-').map((word) => SPELLING[word] ?? word).join(' ');
  return `${number} · ${words[0].toUpperCase()}${words.slice(1)}`;
}

// Chapter names come from the Topic column of each track's ROADMAP.md table.
function topics(track) {
  const roadmap = fs.readFileSync(path.join(labs, track, 'ROADMAP.md'), 'utf8');
  const found = new Map();
  for (const [, number, topic] of roadmap.matchAll(/^\| *\*\*(\d+)\*\* *\| *\*\*(.+?)\*\*/gm))
    if (!found.has(number)) found.set(number, topic.replace(/`/g, ''));
  return found;
}

// Which module each chapter belongs to, from the "## Module N — Name" sections of ROADMAP.md.
function modules(track) {
  const roadmap = fs.readFileSync(path.join(labs, track, 'ROADMAP.md'), 'utf8');
  const found = new Map();
  for (const section of roadmap.split(/^## /m)) {
    const name = section.match(/^Module \d+ — (.+?)(?: *\*\(.*)?\r?$/m)?.[1].replace(/`/g, '');
    if (!name) continue;
    for (const [, number] of section.matchAll(/^\| *\*\*(\d+)\*\* *\|/gm))
      if (!found.has(number)) found.set(number, name);
  }
  return found;
}

// Links between copied pages are repointed; links to anything left behind become plain text.
function rewrite(markdown, from, to) {
  const relative = (target) => path.posix.relative(path.posix.dirname(to), target);
  return markdown.replace(
    // Code blocks and inline code are matched first so that links inside them are left alone.
    /(```[\s\S]*?```|`[^`\n]*`)|(!?)\[((?:`[^`\n]*`|[^\]])*)\]\(([^)\s]+)((?:\s+"[^"]*")?)\)/g,
    (match, code, bang, text, url, title) => {
      if (code || /^(https?:|mailto:|#)/.test(url)) return match;
      const app = url.match(/^\/\?open=([\w-]+)\/(\d+)\/(\d+)$/);
      const [file, hash] = url.split('#');
      let target;
      if (app) {
        const [, track, chapter, lesson] = app;
        target = [...pages.values()].find((p) => p.startsWith(`${track}/chapter-${chapter}/${lesson}-`));
      } else {
        const old = path.posix.join(path.posix.dirname(from), file);
        if (bang) {
          if (!fs.existsSync(path.join(labs, old))) throw new Error(`${from}: missing image ${url}`);
          return `![${text}](${relative(old)}${title})`; // figures keep their place under <track>/
        }
        target = pages.get(old);
      }
      if (!target) return text;
      return `[${text}](${relative(target)}${hash ? `#${hash}` : ''})`;
    },
  );
}

const write = (file, content) => {
  fs.mkdirSync(path.dirname(path.join(docs, file)), {recursive: true});
  fs.writeFileSync(path.join(docs, file), content);
};
const category = (dir, label, position, module) =>
  write(`${dir}/_category_.json`, `${JSON.stringify({label, position, module}, null, 2)}\n`);

Object.entries(TRACKS).forEach(([track, label], i) => {
  fs.rmSync(path.join(docs, track), {recursive: true, force: true});
  category(track, label, i + 1);
  fs.cpSync(path.join(labs, track, 'figures'), path.join(docs, track, 'figures'), {recursive: true});
});

const names = Object.fromEntries(Object.keys(TRACKS).map((track) => [track, topics(track)]));
const groups = Object.fromEntries(Object.keys(TRACKS).map((track) => [track, modules(track)]));
for (const dir of chapters) {
  const [track, chapter] = dir.split('/');
  const number = chapter.split('-').pop();
  const topic = names[track].get(number);
  category(dir, topic ? `${number} · ${topic}` : `Chapter ${number}`, Number(number) + 1, groups[track].get(number));
}

for (const [from, to] of pages) {
  const markdown = fs.readFileSync(path.join(labs, from), 'utf8').replace(/\r\n/g, '\n');
  const name = path.posix.basename(to);
  const label = name === '00-reading.md' ? 'Further reading' : lessonLabel(name);
  const sidebar = label ? `sidebar_label: ${JSON.stringify(label)}\n` : '';
  // format: md keeps characters such as < and { from being read as JSX.
  write(to, `---\n${sidebar}mdx:\n  format: md\n---\n\n${rewrite(markdown, from, to)}`);
}

console.log(`Synced ${pages.size} pages in ${chapters.length} chapters.`);
