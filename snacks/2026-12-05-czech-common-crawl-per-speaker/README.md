---
title: "Is Czech the most represented language in Common Crawl per speaker? — checking guide"
date: 2026-12-05
provenance: Research Snack published 5 December 2026; public sources fetched 5 December 2026
---

# Is Czech the most represented language in Common Crawl per speaker?

The page is at https://researchsnacks.semanticmachines.fyi/2026-12-05-czech-common-crawl-per-speaker/.

From the repository root:

```sh
uv sync --locked
uv run check.py 2026-12-05-czech-common-crawl-per-speaker
```

`data/` holds the tidy extracts of the public sources (and `source-checksums.csv` with the hash of each download). `code/analyse.py` turns them into the twelve tables in `expected/`; `code/reproduce.py` is what the checker calls. `code/fetch.py` refreshes `data/` from the sources (network needed; later crawls will change the numbers). `code/charts.py` draws the charts and needs `matplotlib`. Read [METHOD.md](METHOD.md) for the judgement steps.

| Output | Numbers on the page |
|---|---|
| `summary.csv` | Czech pages, share, speakers, pages per speaker, rank among 1M+ languages; crawl counts; footprint correlations; the ccTLD rank. |
| `multiverse-czech-rank.csv` | Czech's rank under seven reasonable choices. |
| `models.csv`, `residuals.csv` | The five regression models (A, B, C, D, D2) and every language's observed ÷ expected pages. |
| `languages-latest.csv` | One row per language: pages, speakers, covariates and the other footprints. |
| `czech-and-peers-by-crawl.csv` | Pages per speaker and rank in each crawl since 2018-34. |
| `cctld-pages-per-resident.csv` | Pages per resident for country-code domains. |
| `pages-per-speaker-all-sizes.csv` | Pages per speaker for every language with a CLDR speaker count and a page, any size (152); chart 6 shows its top 20, with languages under 1M speakers marked. |
| `three-footprints.csv`, `cc-vs-fineweb2-rank-gaps.csv` | Common Crawl, FineWeb-2 and Wikipedia per speaker, and where Common Crawl and FineWeb-2 disagree most. |
| `cldr-vs-ethnologue.csv` | The speaker-count cross-check (37 large languages). |
| `no-cld2-category-1m-speakers.csv` | Languages with 1M+ speakers that the detector has no category for. |

Two records of how the work went (added 9 December 2026): `queries.jsonl` lists every web search (none) and every request to a data source (85; one marked) from the three instances that worked on the snack; `ANALYSIS-LOG.md` lists every calculation tried (37), including dropped ones, and whether each choice was made before or after its result was seen. Neither is checked by `check.py`.
