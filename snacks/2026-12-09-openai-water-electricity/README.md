---
title: "How much electricity does an AI model use? An estimate from its price: checking guide"
date: 2026-12-10
provenance: Research Snack preview, 10 December 2026 (reframed from the 9 December version; council revision the same evening)
---

# How much electricity does an AI model use? An estimate from its price

The page (preview until published) will be at https://researchsnacks.semanticmachines.fyi/2026-12-09-openai-water-electricity/ (short link semanticmachines.fyi/rs-aq53).

From the repository root:

```sh
uv sync --locked
uv run check.py 2026-12-09-openai-water-electricity
```

The check reruns `code/model.py` (Python standard library only, seed 20261210, 400,000 draws, about 25 seconds) and compares its fifteen tables with `expected/`; four of them (`expected/cost-check-*.csv`) come from `code/cost_check.py`, the cross-check from the cost side added on 11 December 2026 (seed 20261211, 200,000 draws; inputs `data/cost-inputs.csv`, rates `data/cost-rates.csv`, sources with quotes `data/cost-sources.csv`). `code/charts.py` draws the seven graphics and needs `matplotlib` (`uv run --with matplotlib python -I code/charts.py ENTRY_DIR`).

| Output | Numbers on the page |
|---|---|
| `energy-per-dollar.csv` | Prior and posterior for electricity per dollar of API spend and for each link (margin, electricity share, tariff, queries per day, consumer-to-API ratio, ChatGPT/Codex electricity per dollar). |
| `energy-per-dollar-distribution.csv` | The prior and posterior histograms (chart 2). |
| `model-estimates.csv` | Per model: prior and posterior kWh per million output tokens and Wh per reference query (1,000 input + 500 output tokens). |
| `four-models.csv` | The first estimate against the three other independent models for the seven models all four priced (chart 5). |
| `council-adopted.csv` | The council's adopted figures with each member's round-2 figure (headline card, adopted table). |
| `council-movement.csv` | Each member's round-1 and round-2 positions (chart 6). |
| `session-by-token-type.csv` | The 93-call session priced by token type, and four ways of turning its bill into electricity (chart 7). |
| `everyday-equivalents.csv` | Mugs of tea and minutes of streaming for a query, an agent call and the session. |
| `multiverse.csv` | One-at-a-time alternatives fixed before the run. |
| `electricity-share-basis.csv` | Electricity share of hourly cost in the eight-B200 server scenarios (basis of the electricity-share prior). |
| `summary.csv` | Draws, seed, effective sample size, where the 2 December figure falls, interval narrowing, capacity bound. |

Inputs in `data/`: `priors.csv` (every prior with median, 90% range and basis), `model-prices.csv` (list prices checked 10 December 2026), `paper-table1.csv`, `tariffs.csv`, `server-constants.csv`, `server-scenarios.csv`, `anthropic-financials.csv`, `source-checksums.csv` (9 December sources), `council-positions.csv`, `token-type-rates.csv`, `session-tokens.csv`, `everyday-units.csv`.

`independent-models/` holds the three other independent models (Claude Fable 5.2; GPT-6.2 Astra in Codex; Gemini 4 Carbon in Antigravity), each built without seeing the others: code, results, method, analysis log and query log as each modeller left them. Their results feed `four-models.csv`. `council/` holds the two council packets, the six round answers and the synthesis.

Other files: `queries.jsonl` (every search and data request, rule 18), `ANALYSIS-LOG.md` (rule 19), `METHOD.md`, `DATA-SOURCES.md`, `usage.json` (token record).
