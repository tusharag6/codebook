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
const category = (dir, label, position) =>
  write(`${dir}/_category_.json`, `${JSON.stringify({label, position}, null, 2)}\n`);

Object.entries(TRACKS).forEach(([track, label], i) => {
  fs.rmSync(path.join(docs, track), {recursive: true, force: true});
  category(track, label, i + 1);
  fs.cpSync(path.join(labs, track, 'figures'), path.join(docs, track, 'figures'), {recursive: true});
});

for (const dir of chapters) {
  const tasks = path.join(labs, dir, 'TASKS.md');
  const heading = fs.existsSync(tasks) && fs.readFileSync(tasks, 'utf8').match(/^# (.+)/)?.[1];
  const number = dir.split('-').pop();
  category(dir, heading ? heading.trim().replace(/ Tasks$/, '') : `Chapter ${number}`, Number(number) + 1);
}

for (const [from, to] of pages) {
  const markdown = fs.readFileSync(path.join(labs, from), 'utf8').replace(/\r\n/g, '\n');
  // format: md keeps characters such as < and { from being read as JSX.
  write(to, `---\nmdx:\n  format: md\n---\n\n${rewrite(markdown, from, to)}`);
}

console.log(`Synced ${pages.size} pages in ${chapters.length} chapters.`);
