# How much electricity does your AI use? Ask your agent (11 December 2026; revised 14 December 2026)

Data package for the Research Snacks tool snack `2026-12-10-ai-electricity-calculator` and the calculator at https://energycalculator.semanticmachines.fyi/ (also served at the site's `/ai-electricity/`).

- `METHOD-PROMPT.md`: the method an AI agent follows to estimate a person's AI electricity from their own usage records (copy of the site's `content/ai-electricity/method.md`, version 1.1 of 14 December 2026; the test run used version 1.0).
- `METHOD.md`: how the log test, the subscription multipliers and the page's tables were made; judgement steps.
- `code/claude_code_week.py`: the method's steps for Claude Code logs, as a script. Reads only model names, timestamps and token counts; prints aggregates only. Run for the published week with `--end 2026-12-10T22:50:00Z`.
- `data/claude-code-week-aggregates.json`: its output for one week of Dominik's Claude Code use in December 2026 (the 7 days to 10 December, 22:50 UK time): totals by model and token type, call counts, active hours and the pause-length sensitivity. No session names, paths, daily breakdown or content.
- `data/subscription-sources.csv`: every published source on what Claude, ChatGPT and Google plans are worth in API dollars, with URL, page date, date read, kind (provider statement, measurement, estimate, projection) and the figure.
- `data/everyday-units.csv`: every everyday comparison with its key, watt-hours, when it is shown (always, or from 1 kWh), source, URL, the quote or sum it rests on and the date it was checked against the source (14 December 2026). The calculator's `src/lib/aie/data.ts` in the site repository holds the same values; `code/reproduce.py` reads this file.
- `data/subscription-multipliers.csv`: the multiplier adopted for each plan (central, low, high) and the reasoning.
- `code/chart.py`: writes the page's chart (PNG, CSV, Vega-Lite) from `expected/week-by-token-type.csv` and the aggregates.
- `code/reproduce.py`: rebuilds every table on the page from the three data files; `expected/` holds its output. Check: `uv run check.py 2026-12-10-ai-electricity-calculator` from the repository root.
- `ANALYSIS-LOG.md`: calculations tried, in order. `queries.jsonl`: every web search and data query of the run. `usage.json`: tokens per agent instance. `DATA-SOURCES.md`: sources and redistribution.

Page numbers checked by `expected/`: `week-summary.csv` (the week in numbers), `week-by-token-type.csv` (where it went), `week-by-model.csv` (the Opus share), `gap-sensitivity.csv` (pause-length table), `subscription-source-multiples.csv` (the multipliers' sources), `subscription-examples.csv` (what a month of each plan comes to).

Rates (Wh per list-price dollar by token type) come from the model council of the electricity estimate snack (`2026-12-09-openai-water-electricity`), round 2, adopted 10 December 2026.
