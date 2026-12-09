---
title: "OpenAI's electricity figures against a price-based estimate: checking guide"
date: 2026-12-09
provenance: Research Snack preview, 9 December 2026; figures transcribed from sources archived on 9 December 2026
---

# OpenAI's electricity figures against a price-based estimate

The page (preview until published) will be at https://researchsnacks.semanticmachines.fyi/2026-12-09-openai-water-electricity/ (short link semanticmachines.fyi/rs-aq53).

From the repository root:

```sh
uv sync --locked
uv run check.py 2026-12-09-openai-water-electricity
```

The check rebuilds the ten tables in `expected/` from `data/`, offline, with the standard library only. `code/charts.py` draws the five graphics and needs `matplotlib`. Nothing here is a measurement of a production system: the inputs are published figures, the assumptions of an earlier note, engineering assumptions for the server model, and a small local benchmark.

| Output | Numbers on the page |
|---|---|
| `old-proxy.csv` | The 2 December estimate recreated: three cases, the coding-task extrapolation, the same chain with the filed margin and at GPT-5.6 Sol's output price. |
| `old-vs-paper.csv`, `break-even.csv` | The estimate against the paper's median, 90th percentile and mean at 250, 500 and 1,000 assumed answer tokens; the lengths at which they would be equal. |
| `electricity-cost.csv` | Electricity per query at three tariffs. |
| `electricity-share-of-bill.csv` | Electricity as a share of an illustrative API bill at five GPT-5.6 July rates. |
| `server-scenarios.csv`, `left-after-modelled-cost.csv` | The server model: hardware, power, colocation and maintenance per million answer tokens; what is left of an illustrative bill. |
| `anthropic-margin.csv` | Gross margin derived from the filing's printed statements. |
| `local-benchmark.csv` | All 17 settings of the local benchmark (the page quotes the short-prompt cells). |
| `summary.csv` | Derived numbers: the old chain's implied 2% electricity share, the implied busy throughput, the mean-to-median ratio. |

Other files: `data/paper-table1.csv` transcribes the paper's Table 1; `data/source-checksums.csv` holds the SHA-256 of each archived source (the sources are linked, not republished); `queries.jsonl` is the search and request log (rule 18); `ANALYSIS-LOG.md` lists every calculation tried (rule 19); `METHOD.md` states the judgement steps; `DATA-SOURCES.md` records redistribution decisions; `usage.json` is the token record.
