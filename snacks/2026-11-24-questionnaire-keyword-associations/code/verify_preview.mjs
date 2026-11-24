// Structural evidence checks; this does not validate the semantic judgements.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const run = path.join(root, 'private/2026-11-24-first-pass');
const rendererRoot = path.resolve(process.argv[2]);
const { parseHTML } = await import(pathToFileURL(path.join(rendererRoot, 'node_modules/linkedom/esm/index.js')));
const html = fs.readFileSync(path.join(run, 'preview-questionnaire-keywords.html'), 'utf8');
const { document } = parseHTML(html);
const all = fs.readdirSync(run).filter(f => /^passages-.*\.json$/.test(f)).flatMap(f => JSON.parse(fs.readFileSync(path.join(run, f))));
const passages = new Map(all.map(p => [p.id, p]));
const normalise = s => s.replace(/\s+/g, ' ').trim();
const errors = [];
const selected = [];
for (const article of document.querySelectorAll('article.example')) {
  const id = article.querySelector('.tag').textContent.match(/[a-z]{2}-(?:noun|phrase)-\d{2}/)?.[0];
  const passage = passages.get(id);
  if (!passage) { errors.push('Missing passage: ' + id); continue; }
  const quote = normalise(article.querySelector('blockquote').textContent);
  let tail = normalise(passage.text);
  for (const part of quote.split('…').map(normalise).filter(Boolean)) {
    const at = tail.indexOf(part);
    if (at < 0) errors.push('Excerpt is not verbatim: ' + id);
    else tail = tail.slice(at + part.length);
  }
  if (quote.split(/\s+/).length > 25) errors.push('Excerpt exceeds 25 words: ' + id);
  const link = article.querySelector('a').getAttribute('href');
  if (decodeURI(link) !== decodeURI(passage.url)) errors.push('Source URL differs: ' + id);
  selected.push(id);
}
for (const anchor of document.querySelectorAll('a[href^="#"]')) {
  if (!document.getElementById(anchor.getAttribute('href').slice(1))) errors.push('Broken local anchor');
}
if (selected.length !== 20 || new Set(selected).size !== 20) errors.push('Expected 20 different examples');
if (document.querySelectorAll('details').length !== 3) errors.push('Expected three expandable method sections');
if (document.querySelectorAll('table').length !== 4) errors.push('Expected four rendered tables');
if (document.querySelector('[src],script,link[rel="stylesheet"]')) errors.push('Unexpected runtime resource');
const result = { selected, errors, checks: ['IDs join saved passages', 'quotes verbatim with explicit ellipsis', 'short excerpts', 'URLs match locators', 'navigation anchors exist', 'four tables and three details sections', 'no runtime resources'] };
fs.writeFileSync(path.join(run, 'preview-checks.json'), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
if (errors.length) process.exitCode = 1;
