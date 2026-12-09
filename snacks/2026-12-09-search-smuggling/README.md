---
title: "Search smuggling: how often did our research agents guess first? — checking guide"
date: 2026-12-09
provenance: Research Snack preview, 9 December 2026; counts from the Research Snacks build sessions of 16 November to 9 December 2026
---

# Search smuggling: how often did our research agents guess first?

The page (preview until published) will be at https://researchsnacks.semanticmachines.fyi/2026-12-09-search-smuggling/.

From the repository root:

```sh
uv sync --locked
uv run check.py 2026-12-09-search-smuggling
```

The check recomputes the seven tables in `expected/` from `data/`, offline, with the standard library only. `code/charts.py` draws the five charts and needs `matplotlib`. `code/export_counts.py` turns the withheld, hand-classified search list into `data/audit-sessions.csv`; it cannot be rerun without that list (see METHOD.md).

| Output | Numbers on the page |
|---|---|
| `headline.csv` | Searches, smuggled searches and runs for the audit and for Shapiro's test, with shares and 95% Wilson intervals. |
| `sensitivity.csv` | The share of searches and sessions under three ways of drawing the line. |
| `by-group.csv`, `by-model.csv`, `by-session.csv` | Counts by snack group, by model, and per session (sessions are numbered, not named). |
| `guess-vs-published.csv` | Six guessed values against the figures the snacks published. |
| `shapiro-by-thinking-level.csv` | Shares computed from the table in Shapiro's post. |

Other files: `queries.jsonl` is this snack's own search and request log (rule 18); `ANALYSIS-LOG.md` lists every calculation tried (rule 19); `data/audit-smuggling-cases.csv` lists all 22 smuggled searches with the figure each snack published; `usage.json` is the token record.
