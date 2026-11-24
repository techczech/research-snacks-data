// Render the authored private Markdown using the site's existing pinned renderer.
// Usage: node code/build_preview.mjs /path/to/research-snacks [markdown-source]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const rendererRoot = path.resolve(process.argv[2]);
const source = process.argv[3] ? path.resolve(process.argv[3]) : path.join(root, 'private/2026-11-24-first-pass/preview-questionnaire-keywords.md');
const load = p => import(pathToFileURL(path.join(rendererRoot, 'node_modules', p)).href);
const { micromark } = await load('micromark/index.js');
const { gfm } = await load('micromark-extension-gfm/index.js');
const { gfmHtml } = await load('micromark-extension-gfm/index.js');
const { parse } = await load('yaml/dist/index.js');
const { parseHTML } = await load('linkedom/esm/index.js');
const raw = fs.readFileSync(source, 'utf8');
const match = raw.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
if (!match) throw new Error('Source requires YAML front matter');
const meta = parse(match[1]);
if (/<!-- (?:PROFILE-SUMMARY|USAGE-TABLE) -->/.test(match[2])) throw new Error('Unfilled evidence section');
const body = micromark(match[2], { allowDangerousHtml: true, extensions: [gfm()], htmlExtensions: [gfmHtml()] });
const { document } = parseHTML('<!doctype html><html lang="en"><head></head><body><main></main></body></html>');
document.title = meta.title;
document.head.insertAdjacentHTML('beforeend', '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">');
document.querySelector('main').innerHTML = body;
let section = '';
for (const el of document.querySelectorAll('h1,h2,h3,p,blockquote,li,summary,th,td')) {
  if (/^H[123]$/.test(el.tagName)) {
    section = el.textContent.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, '').trim().replace(/\s+/g, '-');
    if (!el.id) el.id = section;
  }
  el.setAttribute('data-source-ref', path.basename(source) + '#' + section);
}
const css = fs.readFileSync(path.join(here, 'preview-keywords.css'), 'utf8');
const site = document.toString().replace('</head>', '<link rel="stylesheet" href="../../code/preview-keywords.css"></head>');
const output = source.replace(/\.md$/, '.html');
// Keep a normal multi-file rendering beside the packaged deliverable.
fs.writeFileSync(output.replace(/\.html$/, '.site.html'), site);
fs.writeFileSync(output, document.toString().replace('</head>', '<style>' + css + '</style></head>'));
console.log(JSON.stringify({ output, bytes: fs.statSync(output).size, examples: document.querySelectorAll('article.example').length }));
