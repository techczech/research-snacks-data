---
title: "How much electricity does an AI model use? An estimate from its price: checking guide"
date: 2026-12-10
provenance: Research Snack preview, 10 December 2026 (reframed from the 9 December version)
---

# How much electricity does an AI model use? An estimate from its price

The page (preview until published) will be at https://researchsnacks.semanticmachines.fyi/2026-12-09-openai-water-electricity/ (short link semanticmachines.fyi/rs-aq53).

From the repository root:

```sh
uv sync --locked
uv run check.py 2026-12-09-openai-water-electricity
```

The check reruns `code/model.py` (Python standard library only, seed 20261210, 400,000 draws, about 25 seconds) and compares its seven tables with `expected/`. `code/charts.py` draws the five graphics and needs `matplotlib` (`uv run --with matplotlib python -I code/charts.py ENTRY_DIR`).

| Output | Numbers on the page |
|---|---|
| `energy-per-dollar.csv` | Prior and posterior for electricity per dollar of API spend and for each link (margin, electricity share, tariff, queries per day, consumer-to-API ratio, ChatGPT/Codex electricity per dollar). |
| `energy-per-dollar-distribution.csv` | The prior and posterior histograms (chart 2). |
| `model-estimates.csv` | Per model: prior and posterior kWh per million output tokens and Wh per reference query (1,000 input + 500 output tokens). |
| `three-models.csv` | This model against the two independent models for the seven models all three priced (chart 5). |
| `multiverse.csv` | One-at-a-time alternatives fixed before the run. |
| `electricity-share-basis.csv` | Electricity share of hourly cost in the eight-B200 server scenarios (basis of the electricity-share prior). |
| `summary.csv` | Draws, seed, effective sample size, where the 2 December figure falls, interval narrowing, capacity bound. |

Inputs in `data/`: `priors.csv` (every prior with median, 90% range and basis), `model-prices.csv` (list prices checked 10 December 2026), `paper-table1.csv`, `tariffs.csv`, `server-constants.csv`, `server-scenarios.csv`, `anthropic-financials.csv`, `source-checksums.csv` (9 December sources).

`independent-models/fable/` and `independent-models/astra/` hold the two independent models (Claude Fable 5.2; GPT-6.2 Astra in Codex), built in parallel without seeing this one: code, results, method, analysis log and query log as each modeller left them. Their results feed `three-models.csv`.

Other files: `queries.jsonl` (every search and data request, rule 18), `ANALYSIS-LOG.md` (rule 19), `METHOD.md`, `DATA-SOURCES.md`, `usage.json` (token record).
