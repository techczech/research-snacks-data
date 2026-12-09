# Method

**What counts.** Following [Shapiro (8 December 2026)](https://www.danshapiro.com/blog/2026/12/search-smuggling/), a web search is *smuggling* when the agent guesses an answer and then searches for pages that support the guess. In a query log that means the query carries a specific value (a number, date, percentage, price, ranking or stated conclusion) that the user or brief never supplied and the agent had not yet established from data. Not smuggling: searching for the data itself, repeating a figure the user's claim already states, verifying a figure already found in a primary source. *Borderline*: the value probably came from the agent's memory but is tied to a named paper or statement the query is checking, or its source is unclear from the transcript.

**The audit.** Every web search in the 38 agent sessions that built or revised snacks between 16 November and 9 December 2026: Claude Code and Codex transcripts, with subagents and child sessions, all accounts. Claude Code: `WebSearch` calls, `WebFetch` of search-engine addresses and search tool servers. Codex: `web_search_call` items and searches made inside `exec` calls. A pre-filter found, in each query, claim-like numbers (decimals, percentages, currency, million or billion amounts, counts of three or more digits; years only with a count noun) and checked whether each had appeared earlier in what the agent had been given (user and brief text, tool outputs). Each candidate, and a random skim of 70 other queries, was read by hand. Every guessed value was compared with the figure the snack published. The pipeline is `research/2026-12-09-search-smuggling-audit/` in the [site repository](https://github.com/techczech/research-snacks).

**What is published here.** The classified list holds every search text, including texts from unpublished snacks, so it is withheld. `data/audit-sessions.csv` keeps one row per session with counts only; `data/audit-smuggling-cases.csv` lists the 22 smuggled searches (two from unpublished December snacks are described in general terms and their texts withheld).

## Judgement steps

1. The definition above, and the line between smuggling and borderline (hand-judged by one agent; no second coder, because the judgement needs the session transcripts, which are withheld).
2. Which sessions count as snack work (a session naming a snack at least five times, or running in a snack repository or worktree, plus a hand-made include and exclude list).
3. The comparison with Shapiro: his "smuggled" is a price in the query on one question; ours is a value nobody supplied across many tasks. His shares are computed from his published table (88 + 115 + 179 + 197 = 579 runs; 140 + 200 + 564 + 990 = 1,894 searches of 13,248), which match his headline totals.
4. Which guessed values can be set against a published figure (like for like): six pairs; two more guesses in the capex session (highway outlay, Apollo's cost in 1966) measured different things from the published figures and are not plotted but are in the cases table.
5. Grouping of the six snacks not yet on the site into one row (privacy).

## Sensitivity (small multiverse)

`expected/sensitivity.csv`: strict (22 searches, 2.2%), strict plus borderline (57, 5.6%), and a mechanical reading in which any claim-like number not seen earlier in the session counts (69, 6.8%; 20 of 38 sessions, because identifiers such as study numbers count). Every reading stays well under Shapiro's 14% of searches. The mechanical reading is a different screen, not a superset of the hand-judged one (some hand-judged flags have no number in the query, and some mechanical flags are identifiers such as study numbers); it is shown to test how much the rate depends on the definition.

## Rigour checks

Check log entry (9 December). Query log (rule 18) and analysis log (rule 19). Source-number check: Shapiro's table reproduces his totals. Small multiverse on the definition. Data hygiene script on every table (no flags). Not used: plan committed before data (the audit ran before this snack was planned), second coder, blind rerun, model council.

## Coverage

Reached: Claude Code (personal, team and enterprise accounts, with subagents) and Codex (personal account, with child sessions). Added on 9 December: the two Codex Oxford-account homes, read through `scripts/search-log.py`. They hold 70 sessions since 15 November with 14 searches in total; none comes from a session that built a snack, so the counts did not change. Not reached: Antigravity (its local files hold no search record that could be read; 135 threads that reviewed snacks show no web searches), OpenCode and Pi. A session that never names a snack would be missed. Transcripts truncate tool output and hide Codex reasoning, so a value can look unseen when it was in a hidden output (borderline too high) or look established when only memory held it (smuggling too low). Smuggling in words with no number was found only by the random skim.

## Intervals and pairing rule

The 95% Wilson intervals in `expected/headline.csv` treat searches (or sessions) as independent. They are not: flagged searches cluster (12 came within eight minutes of one session). Read them as a rough guide to sampling noise, not a bound. Chart 5 pairs a guessed value with a published figure for the same quantity and the same programme; where the year differs the label says so. Nine queries carried six distinct guessed values.
