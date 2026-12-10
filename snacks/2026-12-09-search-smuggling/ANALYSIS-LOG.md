---
title: "Analysis log: Search smuggling: how often did our research agents guess first?"
date: 2026-12-09
provenance: Written during the run of 9 December 2026 from the commands and notes of the build session
---

# Analysis log

Every calculation tried for this snack, in order, with whether the choice was made before or after seeing the result. The searches themselves were classified earlier the same day by a separate audit (`research/2026-12-09-search-smuggling-audit/` in the site repository); this log covers what was done with that classification.

### A01 · Share of searches that smuggled
- **Computed.** 22 smuggling of 1,022 searches, with a Wilson 95% interval. **Showed.** 2.2% (1.4 to 3.2). **Outcome.** Kept: headline. **Choice made.** Before (the audit's definition was written first, from Shapiro's post, which was read before any count).

### A02 · Share of sessions with at least one smuggled search
- **Computed.** 4 of 38 sessions (10.5%; 4.2 to 24.1). **Outcome.** Kept, to set beside Shapiro's share of runs. **Choice made.** After: added once Shapiro's run-level figure (54%) was read, to set a run-level figure beside his. The comparison is of different units. The unit is not like for like: sessions are longer than his runs (26.9 searches against 12.3).

### A03 · Counts by snack group
- **Showed.** Smuggling in four of 13 groups. **Outcome.** Kept. **Choice made.** The six snacks not yet on the site are one group: after seeing which groups contained flagged searches, for privacy, not to change a result.

### A04 · Counts by model
- **Showed.** GPT-6.1 Sol 20 of 794 (2.5%); Claude Opus 5.5 2 of 78 (2.6%); others 0. **Outcome.** Kept, with the caveat that exposure differs. Thinking level was not recorded in the audit, so no thinking-level comparison with Shapiro's table was possible. Seven of the eight models made under 80 searches (Claude Opus 5.5 made 78); only GPT-6.1 Sol made more. The 20 GPT-6.1 Sol flags fall in three sessions (12, 7 and 1). **Choice made.** Before.

### A05 · Three ways to draw the line
- **Computed.** Strict 22 (2.2%); plus borderline 57 (5.6%); mechanical any-unseen-claim-like-number 69 (6.8%; 20 of 38 sessions). **Outcome.** Kept as the page's small multiverse. **Choice made.** After: the mechanical reading was added once the hand-judged 2.2% was in, as a test of whether the gap to Shapiro depends on the definition. It does not close the gap per search; per session it comes close (53% against 54%), but the mechanical screen counts any unseen claim-like number, including identifiers, so it is a bound and not a rate of smuggling.

### A06 · Shapiro's table
- **Computed.** Sums of his table against his headline totals (579 runs, 13,248 searches, 1,894 smuggled), and shares by thinking level. **Showed.** They match; per-search 14.3% overall, 13.0 to 15.2% by level. **Outcome.** Kept. **Choice made.** Before.

### A07 · Oxford-account Codex sessions
- **Computed.** Searches in the two Codex Oxford-account homes since 15 November, scoped by working directory and first message. **Showed.** 70 sessions, 14 searches, none from a snack build. **Outcome.** Counts unchanged. **Choice made.** Before; the scoping rule is the audit's (a snack named in the working directory or brief).

### A08 · Guessed against published values
- **Computed.** Ratio of each guessed value to the figure later published. Nine queries carried six distinct guessed values (three Manhattan queries share 906; two US railroad queries share 6). The pairing rule: the same quantity for the same programme, with any difference of year stated beside the point (US railroads queried for 1880 and 1882 against 1881; Apollo queried for 1966 against the peak year 1964). **Showed.** Six pairs from 0.66 to 1.59. **Outcome.** Kept as chart 5. Two other guesses are left out: highway capital outlay in 1959 (1.5% of GDP) against a federal Interstate figure for 1964 (0.44%), because the programme and scope differ; and Apollo's cost in 1966 ($2,967 to 2,977 million, a range of two values) against the 1964 peak ($3,172.8 million), because the guess is a range and not one value. **Choice made.** After seeing the figures. Both exclusions were decided after the ratios were seen; neither is a like-for-like quotient (a different programme and scope; a range against a point), and both are in the cases table on the page. A British Energy turnover figure (a number without a unit) and the 1.5% highway guess are not in the chart. The ratios are guessed value divided by the later published figure, so a difference is relative to the later comparator, and it mixes error with differences of year.

### A09a · Chart 4 and the per-search and per-session figures
- **Computed.** The US railroad pair for chart 4: guessed 2.5% of GDP, published 3.78% (450 of 11,902 million dollars in 1881), a difference of −34% relative to the published figure. Also Shapiro's searches per run (13,248 / 1,075 = 12.3), the audit's searches per session (1,022 / 38 = 26.9), his share of runs at Low and XHigh (88 of 275 = 32.0%, 197 of 250 = 78.8%) and his per-level search shares (15.2, 13.6, 13.0, 15.2%). **Outcome.** Kept as the figures on the page. **Choice made.** Chart 4 used the pair that the page's worked example already follows; the per-level and per-unit figures were computed from his table once it was read, before the audit counts were compared with them.

### A09 · Czech pilot tallies
- **Computed.** Counts of the entries in the Czech Common Crawl pilot analysis log as it stood when the retrospective was written (36 entries; a 37th entry, recording the correction of 9 December, was added later and is not counted here: 24, 5, 7; kept 30, kept in part 3, dropped or replaced 3, with one entry (A21) marked "kept, revised"; seven choices without a calculation) and the three choices the log marks as shaped after results. **Outcome.** Kept as the page's example of extending the log to data analysis. **Choice made.** After: that pilot was chosen as the example because its log had a finding; it is one example, not a sample of snacks.

## Did any choice that reached the page look chosen after seeing results?

Yes, five, and the page says so. The grouping of six unpublished snacks into one row (A03) was decided after seeing which groups held flagged searches, for privacy. The session-level comparison (A02) was added after Shapiro's run-level figure was read; the mechanical definition (A05) was added after the hand-judged rate was known; two guesses were left out of chart 5 (A08) after being seen, under a rule written to state why; and the Czech pilot was picked as the example (A09) because its log had a finding. None changes the headline: 22 of 1,022 under the strict definition, which the audit wrote from Shapiro's post before it counted. The audit's trial decisions (which pre-filter thresholds, which sessions to include or exclude by hand, which of the 70 skimmed queries to read) were not logged call by call and are 'unclear from the record'. The headline graphic and its pairing with Shapiro's figure were chosen for this snack after the counts were known. The audit's classification is one agent's judgement with no second coder, and the audit's own trial classifications were not logged call by call: its record is the README and the classified list, not a step-by-step analysis log.
