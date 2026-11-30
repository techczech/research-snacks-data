---
title: Greek words for wisdom in Aristotle and on the web
date: 2026-11-29
register: FOR AGENTS
status: public checking package
provenance: Research Snacks commission, 29 November 2026, and the primary sources in DATA-SOURCES.md
---

# Greek words for wisdom

Aristotle divides the ways of attaining truth in *Nicomachean Ethics* VI. He calls a wise saying a γνώμη in *Rhetoric* II.21. The modern web retains several of the words and uses them in wider and overlapping senses.

This package accompanies the [published Research Snack](https://researchsnacks.semanticmachines.fyi/2026-11-29-greek-words-for-wisdom/). The Ancient Greek concordance includes short source passages and published English excerpts. The Modern Greek web results are available as aggregates.

- [Method](METHOD.md) states exactly what was counted and how.
- [Source and licence register](DATA-SOURCES.md) distinguishes source editions, files, provider access and sharing.
- [Work counts](data/aristotle-counts.csv) includes 46 bodies of work, two Ethics slices and the aggregate over 30 unflagged works.
- [Corpus query counts](data/sketch-counts.csv), [window collocates](data/sketch-collocates.csv) and [word sketches](data/sketch-word-sketches.csv) give the Sketch Engine results.
- [Query receipts](data/sketch-receipts.csv) give corpus builds, timestamps and SHA-256 fingerprints.
- [Modern Greek sample totals](data/web-reading-totals.csv) aggregate the 175 judgements.
- [Concordance records](data/concordance.json) contain the 250 Ancient Greek rows, selected English spans, optional AI glosses and collocates. The [coverage table](data/published-coverage.csv) lists the counts by word and corpus.

Rebuild the public concordance snippet with `node code/concordance/build.mjs concordance.html` from this folder. The output is the snippet used by the snack. It preserves the source and licence links in each row.

From the data repository, run `uv run check.py 2026-11-29-greek-words-for-wisdom`. The check reruns the Aristotle analysis at the pinned commit and checks saved counts against the expected tables. It uses the private local checkout if present. Otherwise it fetches only the needed paths from the pinned public commit into a temporary checkout and never imports or executes upstream code. It verifies the arithmetic and exact identity of the Sketch Engine snapshot. Actual Sketch Engine requests require separate licensed access. Re-run `python3 -I code/query_sketch.py all` from this snack folder with your own existing credential injected at runtime. Take the newly drawn samples as new evidence. The saved manual judgements belong to the original draws.
