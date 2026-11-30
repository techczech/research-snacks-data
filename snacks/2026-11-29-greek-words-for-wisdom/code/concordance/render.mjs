import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = name => readFileSync(new URL(name, import.meta.url), 'utf8');
const terms = JSON.parse(read('../forms.json'));
const {notes, profile, samples, published, interlinear, senses: readings, lexicon: glosses} =
  JSON.parse(read('../../data/concordance.json'));
const lexicon = new Map(Object.entries(glosses));
const senses = new Map(Object.entries(readings));
assert.equal(samples.length, 250);
assert(samples.every(row => ['aristotle', 'ethics', 'drama'].includes(row.corpus)));
assert.equal(Object.keys(published).length, samples.length);
assert.equal(Object.keys(interlinear).length, samples.length);
const corpusNames = {
  aristotle: 'Aristotle', ethics: 'Nicomachean Ethics VI', drama: 'Greek Drama',
  'aristotle-gr': 'Aristotle · Greek', dracor: 'Greek Drama · Sketch Engine', eltenten: 'Greek Web 2019 · Sketch Engine',
  'aristotle-en': 'Aristotle · English translations', bnc: 'British National Corpus · Sketch Engine',
};
const builds = {
  'aristotle-gr': 'Aristotle Parallel Reader 19ac26c (30 unflagged works)',
  dracor: 'preloaded/drama_el, compiled 14 November 2023',
  eltenten: 'preloaded/eltenten19_tt3, May 2022',
  'aristotle-en': 'Aristotle Parallel Reader 19ac26c (six licensed English translations)',
  bnc: 'preloaded/bnc2, CLAWS, compiled 02/01/2016',
};
const pinned = 'https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/';
const cc = 'https://creativecommons.org/licenses/by-sa/4.0/';
const letters = {α:'a', β:'b', γ:'g', δ:'d', ε:'e', ζ:'z', η:'ē', θ:'th', ι:'i',
  κ:'k', λ:'l', μ:'m', ν:'n', ξ:'x', ο:'o', π:'p', ρ:'r', σ:'s', ς:'s', τ:'t',
  υ:'y', φ:'ph', χ:'ch', ψ:'ps', ω:'ō'};
const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const number = value => Number(value).toLocaleString('en-GB');
const clearMarkup = value => value.replace(/\[\/?(?:url|quote|i|b)(?:=[^\]]*)?\]/gi,'').trim();
const senseShift = /maxim|opinion|intention|change of mind|craft excellence|apparent wisdom|contrivance|wise saying|plans|cunning|counsel|proper name|abbreviation fragment|matching form|disputed|uncertain|negative homograph/i;
const qs = text => '"' + String(text ?? '').replaceAll('"','""') + '"';
const safeCsv = text => qs(typeof text === 'string' && /^[=+@]/.test(text) ? "'" + text : text);
const sourceLink = (url, text) => url ? `<a href="${escape(url)}">${escape(text)}</a>` : escape(text);
const authorLink = (translator, label) => `<a href="${pinned + translator.source}">${escape(label)}</a>`;

function transliterate(greek) {
  const text = greek.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
  return [...text].map(char => letters[char] || char).join('').replace(/oy/g, 'ou');
}

export function kwicWindow(text, side, fits = candidate => candidate.length <= 60) {
  const words = text.trim().split(/\s+/).filter(Boolean);
  let trimmed = false;
  while (words.length) {
    const context = words.join(' ');
    const display = !trimmed ? context : side === 'left' ? '… ' + context : context + ' …';
    if (fits(display)) return display;
    if (side === 'left') words.shift();
    else words.pop();
    trimmed = true;
  }
  return trimmed && fits('…') ? '…' : '';
}

const neighbour = (text, index) => text.match(/[\p{L}\p{N}]+(?:[’'][\p{L}\p{N}]+)*/gu)?.at(index) ?? '';
const windowText = (text, side, limit = 60) =>
  `<span class="kwic-${side}" data-kwic-window="${side}" data-context="${escape(text)}" data-limit="${limit}">${escape(kwicWindow(text, side, candidate => candidate.length <= limit))}</span>`;

function greekDisclosure(row) {
  const gloss = interlinear[row.id];
  assert(gloss?.[1].length, row.id);
  const tokens = gloss.flatMap((group, i) => group.map(([word, meaning]) => {
    const token = `<span lang="grc">${escape(word)}</span>`;
    return `<span class="kwic-gloss-token">${i === 1 ? `<mark>${token}</mark>` : token}<span class="kwic-gloss-meaning">${escape(meaning)}</span></span>`;
  })).join('');
  return `<details class="kwic-greek"><summary>Show Greek</summary><div class="kwic-gloss">${tokens}</div><small>AI word glosses · lexical reading aid</small></details>`;
}

function download(name, columns, rows) {
  const csv = [columns, ...rows].map(row => row.map(safeCsv).join(',')).join('\r\n') + '\r\n';
  const value = Buffer.from(csv).toString('base64');
  return `<a class="kwic-download" download="${name}.csv" href="data:text/csv;charset=utf-8;base64,${value}">Download CSV</a>`;
}

function head(label, key, numeric = false) {
  return `<th role="columnheader" scope="col"><button type="button" data-kwic-sort="${key}"${numeric ? ' data-numeric="1"' : ''}>${label}</button><span class="kwic-static">${label}</span></th>`;
}

function kwicTable(term, group) {
  const rows = samples.filter(row => row.term === term && row.corpus === group);
  if (!rows.length) return '';
  const id = 'kwic-' + term + '-' + group;
  const title = group === 'aristotle' && ['phronesis','sophia'].includes(term) ? 'Aristotle outside Ethics VI' : corpusNames[group];
  const sourceCorpus = {aristotle:'aristotle-gr', ethics:'aristotle-gr', drama:'dracor'}[group];
  const target = profile.series.find(line => line.term === term && line.corpus === sourceCorpus);
  const termQuery = target.query.replace(/ \(collocate attribute: .*\)$/, '');
  const sampleRule = group === 'drama' ? (rows.length < 20 ? ' | r15 (all matches returned)' : ' | r20')
    : ' | ' + title + ' | SHA-256 draw, up to 20';
  const statuses = {aligned:0, 'no-span':0, unavailable:0};
  const downloadRows = [];
  const body = rows.map(row => {
    const entry = published[row.id];
    assert(entry, row.id);
    statuses[entry.status] += 1;
    const sense = senses.get(row.id);
    const {before = '', keyword = '', after = '', excerpt = '', translator = ''} = entry;
    const hasEnglish = entry.status !== 'unavailable';
    const ref = group === 'drama' && entry.ref ? 'line ' + entry.ref : row.location;
    const citation = [row.work, row.book, ref].filter(Boolean).join(' · ');
    const location = entry.href || row.url;
    const wording = entry.status === 'no-span' ? 'No matching span in ' + translator : 'Published English unavailable';
    const roman = transliterate(row.hit);
    const greekWord = `<span class="kwic-original"><span lang="grc">${escape(row.hit)}</span> · <span>${escape(roman)}</span></span>`;
    const english = keyword
      ? `<span class="kwic-context">${windowText(before, 'left')} <span class="kwic-centre"><mark>${escape(keyword)}</mark></span> ${windowText(after, 'right')}</span>`
      : windowText(excerpt || wording, 'plain', 120);
    const sentence = keyword
      ? `${escape(entry.sentenceBefore)}<mark>${escape(keyword)}</mark>${escape(entry.sentenceAfter)}`
      : escape(entry.sentence || excerpt);
    const credit = hasEnglish
      ? `Published English · ${sourceLink(entry.source, translator)} · ${sourceLink(entry.licence, entry.licence === cc ? 'CC BY-SA 4.0' : 'public domain')}`
      : escape(entry.reason + (translator ? ' in ' + translator : ''));
    const left = clearMarkup(row.left), right = clearMarkup(row.right);
    downloadRows.push([row.id, title, builds[sourceCorpus], left, row.hit, roman, right, before, keyword, after, excerpt,
      entry.status, entry.reason || '', sense, citation, location, translator, entry.source || '', entry.licence || '',
      keyword ? 'AI span match' : '', termQuery + sampleRule, row.receipt]);
    return `<tr role="row" id="${row.id}" data-status="${entry.status}" data-greek="${escape(row.hit)}" data-english="${escape(keyword)}" data-sense="${escape(sense)}" data-source="${escape(citation)}" data-left-word="${escape(neighbour(before, -1))}" data-right-word="${escape(neighbour(after, 0))}">
      <td role="cell"><details class="kwic-row"><summary class="kwic-row-summary">${english}</summary>
        <div class="kwic-row-detail">
          ${sentence ? `<p class="kwic-sentence">${sentence}</p>` : ''}
          <div class="kwic-line-meta">${keyword ? '' : `<span>${escape(wording)}</span>`}
          ${greekWord}<span class="kwic-sense${senseShift.test(sense) ? ' kwic-shift' : ''}">${escape(sense)}</span>
          <span>${sourceLink(location, citation)}</span><span>${credit}${keyword ? ' · AI span match' : ''}</span></div>
          ${greekDisclosure(row)}</div></details></td></tr>`;
  }).join('');
  const count = `${statuses.aligned + statuses['no-span']} published · ${statuses.aligned} highlighted · ${statuses['no-span']} without a matching span · ${statuses.unavailable} unavailable`;
  return `<details class="kwic-group" id="${id}"${group === 'aristotle' ? ' open' : ''}>
    <summary>${escape(title)} <span class="kwic-num">${rows.length} lines</span></summary>
    <p class="kwic-meta">${count}</p>
    <div class="kwic-toolsbar">${download(id,['ID','Corpus','Build','Greek left','Greek keyword','Greek transliteration','Greek right','English left','English keyword','English right','Nearby published English','Match status','Unavailability reason','Sense','Passage','Source URL','Translation credit','Translation source','Translation licence','Span alignment','Exact query and sample','Response SHA-256'],downloadRows)}
      <label class="kwic-select-only">Sort <select data-kwic-order="${id}-table"><option value="">Sample order</option><option value="english">English keyword</option><option value="leftWord">Word before</option><option value="rightWord">Word after</option><option value="greek">Greek keyword</option><option value="source">Source</option><option value="sense">Sense</option></select></label>
      <label class="kwic-select-only"><input type="checkbox" data-kwic-details aria-controls="${id}-table"> Show details</label></div>
    <table role="table" class="kwic-pairs" id="${id}-table" aria-label="${escape(title + ' English concordance for ' + terms[term].ancient)}">
    <thead role="rowgroup"><tr role="row">${head('English keyword','english')}</tr></thead><tbody role="rowgroup">${body}</tbody></table>
    </details>`;
}

function collTable(term, corpus) {
  const lines = profile.series.filter(row => row.term === term && row.corpus === corpus);
  const id = 'coll-' + term + '-' + corpus;
  const english = ['bnc','aristotle-en'].includes(corpus);
  const targetCell = english ? head('Search','target') : '';
  const downloadRows = [];
  const tbody = lines.flatMap(line => (line.collocates.length ? line.collocates : [{word:'', pairs:'', background:'', score:''}]).map(coll => {
    const lex = english || !coll.word ? null : lexicon.get(coll.word);
    assert(english || !coll.word || lex, coll.word);
    downloadRows.push([corpusNames[corpus], builds[corpus], line.target, line.hits, coll.word, lex?.gloss || '',
      coll.pairs, coll.background, coll.score, '±5 positions', 3, line.query]);
    const word = lex?.display || coll.word || 'No eligible neighbour';
    return `<tr data-target="${escape(line.target)}" data-word="${escape(word)}" data-pairs="${coll.pairs}" data-background="${coll.background}" data-score="${coll.score}">
    ${english ? `<td>${escape(line.target)} <small>${number(line.hits)} hits</small></td>` : ''}
    <td>${escape(word)}${lex ? `<small>${escape(lex.gloss)}</small>` : ''}</td>
    <td class="kwic-num">${coll.pairs === '' ? '–' : number(coll.pairs)}</td>
    <td class="kwic-num">${coll.background === '' ? '–' : number(coll.background)}</td>
    <td class="kwic-num">${coll.score === '' ? '–' : Number(coll.score).toFixed(2)}</td></tr>`;
  })).join('');
  const hits = english ? '' : ` · ${escape(lines[0].target)} · ${number(lines[0].hits)} hits`;
  return `<section id="${id}" class="kwic-coll-source">
    <h4>${corpusNames[corpus]}</h4><p class="kwic-meta">${builds[corpus]}${hits}</p>
    ${download(id,['Corpus','Build','Target','Target hits','Collocate as queried','English gloss','Window pairs','Corpus occurrences','logDice','Window','Minimum frequency','Exact query'],downloadRows)} <span class="kwic-meta">Exact queries in CSV</span>
    <table class="kwic-colls" aria-label="${escape(corpusNames[corpus] + ' collocates for ' + terms[term].ancient)}"><thead><tr>
    ${targetCell}${head('Collocate','word')}${head('Pairs','pairs',true)}${head('Corpus','background',true)}${head('logDice','score',true)}
    </tr></thead><tbody>${tbody}</tbody></table></section>`;
}

const sampled = Object.keys(terms);
const [coverageHeader, ...coverageRows] = read('../../data/published-coverage.csv').trim().split(/\r?\n/).map(row => row.split(','));
const coverage = download('kwic-published-coverage', coverageHeader, coverageRows).replace('Download CSV', 'Download translation coverage CSV');
const ccSources = profile.sources.map(x => authorLink(x, x.work + ' · ' + x.credit)).join(' · ');
const profiles = Object.keys(terms).map((term, index) => {
  const lex = notes[term];
  const links = lex.evidence.map(([label, id]) => `<a data-kwic-jump href="#${id}">${escape(label)}</a>`).join(' · ');
  return `<details class="kwic-word" data-word="${term}" id="kwic-${term}"${index === 0 ? ' open' : ''}>
    <summary><strong lang="grc">${escape(terms[term].ancient)}</strong> <span>${escape(lex.latin)} · ${escape(lex.gloss)}</span></summary>
    <p>${escape(lex.notes)}</p>
    <p class="kwic-evidence"><a data-kwic-jump href="#coll-${term}">Collocate tables for this word</a> · ${links}</p>
    <div class="kwic-concordances">${['aristotle','ethics','drama'].map(group => kwicTable(term,group)).join('')}</div>
    <details class="kwic-profile" id="coll-${term}"><summary>Collocates in Greek and English</summary>
      <p class="kwic-meta">Pairs counts neighbouring occurrences. Corpus counts the collocate across the source corpus. Higher logDice indicates a stronger association. A minimum of three pairs applies.</p>
      ${['aristotle-gr','dracor','eltenten','aristotle-en','bnc'].map(group => collTable(term,group)).join('')}
    </details>
    </details>`;
}).join('');

export const inspector = `<div class="kwic-report" id="kwic-inspector">
  <p class="kwic-pick"><label for="kwic-word-picker">Choose a word</label>
    <select id="kwic-word-picker">${sampled.map(term => `<option value="${term}">${terms[term].ancient} · ${notes[term].latin}</option>`).join('')}</select></p>
  <p>Select a line to read its full sentence and source. <strong>Show details</strong> expands every line in a table. Greek and AI word glosses are available inside each line. The Greek web results are available as aggregate counts and collocates.</p>
  <p>${coverage}</p>
  ${profiles}
  <details class="kwic-method" id="kwic-method"><summary>Sampling, sources and licences</summary>
    <p><strong>Aristotle.</strong> For each word, up to 20 form hits were sampled from the 30 unflagged works of the Aristotle Parallel Reader at commit <code>19ac26c</code>. The draw ranks the SHA-256 of the fixed seed <code>2026-11-30-greek-wisdom-kwic-v1</code>, corpus, word and source-row index, then preserves source order. For φρόνησις and σοφία, Book VI and the rest of the works are sampled separately. Groups with fewer than 20 hits show every match. The Athenian Constitution uses chapter and section numbers.</p>
    <p><strong>Sketch Engine.</strong> The 25 elTenTen19 rows per word are the original saved <code>r25</code> draws. Greek Drama uses saved <code>r20</code> draws for the larger sets and all matches for φρόνησις, ἐπιστήμη and μῆτις. Greek Drama shows up to five words either side. The saved match identifiers and response hashes identify the draws.</p>
    <p><strong>Published Aristotle translations.</strong> The Perseus files carry the clause <q>Available under a Creative Commons Attribution-ShareAlike 4.0 International License</q>. The excerpts cite the named translator and carry the same <a href="${cc}">CC BY-SA 4.0</a> terms where that licence applies. Other lines cite public-domain editions carried by the reader. The original draw was kept. Bekker numbers identify the Greek lines. English passage boundaries can be approximate between the reader’s fixed anchors. <a href="https://aristotle.johnhboyer.com/attribution/">Reader attribution</a> · ${ccSources}.</p>
    <p><strong>Published drama translations.</strong> The <a href="https://greekdrama.johnhboyer.com/attribution/">Greek Drama Reader’s licence note</a> for the named Perseus texts reads <q>CC BY-SA 4.0. This site's data derived from them carries the same licence.</q> Other excerpts use public-domain historical English editions. The Greek draws come from <a href="https://dracor.org/doc/corpora">DraCor</a>, whose Perseus-derived texts carry CC BY-SA 3.0 US, with play-level exceptions. Greek web concordance text and its row-level files remain private. <a href="https://www.sketchengine.eu/terms-of-use/">Sketch Engine terms</a>.</p>
    <p><strong>Reading aids.</strong> AI span matches point to words in the published text. Rows without a clear span are marked. The optional AI word glosses use a form-to-lemma table from <a href="https://doi.org/10.5281/zenodo.21884913">Source Library</a> and <a href="https://doi.org/10.5281/zenodo.15251724">Söderholm’s LSJ-based dictionary</a>, with short glosses selected for reading. A word can have several senses, and a gloss may differ from the translator’s choice.</p>
    <p><strong>Windows and scores.</strong> All series use five positions each side and a minimum of three pair occurrences, with corpus collocate frequency at least three. The local counts use words, with punctuation gaps omitted. Sketch Engine uses corpus token positions. The ranking is logDice, <code>14 + log₂(2 × pairs / (target hits + corpus collocate frequency))</code>. Tables show up to five eligible neighbours per query after excluding frequent grammatical words, punctuation and the target itself. Sketch Engine rankings came from the first 25 Greek or 100 English candidates. A dash marks a search with no eligible neighbour among these results.</p>
    <p><strong>Greek form matching.</strong> Aristotle and Greek Drama use declared ancient noun forms, with accents retained for selected homographs. The Aristotle neighbours are mostly accent-folded word forms, with the seven noun families grouped. The displayed Greek accents on such neighbours are illustrative reconstructions. Greek Drama uses lowercased forms, while elTenTen19 uses automatic lemmatisation. Greek Drama’s Modern Greek tagging, polytonic spelling and homographs limit interpretation. The full queries and primary frequencies are in the main preview's query downloads.</p>
    <p><strong>English comparison.</strong> The local corpus uses all prose from the six licensed English editions of the Athenian Constitution, Nicomachean Ethics, Metaphysics, Poetics, Politics and Rhetoric. It searches the proposed English words independently, with selected regular plurals grouped. It includes uses that may translate other Greek words. The British National Corpus, build <code>preloaded/bnc2</code>, uses exact Sketch Engine <code>lemma</code> searches, or adjacent <code>practical</code> and <code>wisdom</code> lemmas. Grammar and genre differ across the corpora. <a href="https://sara.natcorp.ox.ac.uk/">BNC1994</a>.</p>
  </details></div>`;
