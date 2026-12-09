---
title: "Analysis log: Is Czech the most represented language in Common Crawl per speaker?"
date: 2026-12-09
provenance: Pilot record, written on 9 December 2026 from the session transcripts of the 5 December run. Preview only.
---

# Analysis log

Every calculation the run tried, in order, including ones that were dropped. It is the counterpart of the search log: a run that tries several cut-offs, filters or samples and reports one has a path that a reader cannot see from the final tables. Requests to sources are in `queries.jsonl`; this file covers what was done with the data once it was in hand.

**How it was made.** A script read the transcripts of the three instances that worked on the snack (below) and listed every tool call; the entries were then written by reading each calculation and its output. "Before" or "after" says whether the choice was made before or after the agent had seen the result it affects. The evidence is the agent's own notes at the time (its recorded reasoning summaries) and the order of its commands. Where those do not say, the entry says "unclear from the record".

| Instance | Model | Time on 5 December (UK) | Part |
|---|---|---|---|
| Research agent (Claude Code) | claude-sonnet-5-5 | 21:09 to 21:35, then 23:16 to 23:52 | Built the snack; revised it after the review |
| Review agent (Antigravity) | gemini-4-neon | 23:07 to 23:15 | Independent review of the preview |
| Re-check agent (Antigravity) | gemini-4-neon | 23:34 to 23:40 | Checked the fixes |

The usage table on the page covers only the research agent; the two Antigravity runs keep no token record that can be read here.

**Counts.** 37 entries (A01 to A37): 24 in the first build, 5 reviewer checks, 7 in the revision, 1 added on 9 December. Kept: 30. Kept in part: 3 (A03, A10, A23). Dropped or replaced: 3 (A02, A04, A21); the revision also superseded parts of A05, A08 and A18. Seven choices without a calculation are listed at the end (C1 to C7). Entries are in the order the calculations were first run.

---

## First build (research agent, 21:09 to 21:35)

### A01 · 21:09 · Language shares in the latest crawl
- **Computed.** From Common Crawl's `languages.csv`, the pages and share of pages for each primary language in crawl CC-MAIN-2026-47, top 15, and Czech's share in every fourth of the last 30 crawls.
- **Showed.** 162 categories including `<unknown>`; English 42.7%, Czech 1.186%.
- **Outcome.** Kept: it is the footprint measure.
- **Choice made.** Before. The latest crawl as reference was fixed when the crawl list had been inspected and before any ranking.

### A02 · 21:10 · Pages per speaker for every language, Wikidata speaker counts
- **Computed.** Latest-crawl share divided by Wikidata's speaker count (latest dated value per language code; non-numeric and zero values dropped), all languages, no size threshold.
- **Showed.** Top of the list was tiny or constructed languages (Volapük 30, Latin 27, Interlingue 4); then Estonian 0.120, Icelandic 0.113, English 0.113, Czech 0.111 (11th), Danish 0.094.
- **Outcome.** Dropped. Wikidata counts mix years and definitions (French 77 million, Spanish 89 million looked wrong) and small-language values are noisy. The agent decided to use a speaker threshold and a different speaker source.
- **Choice made.** After. The agent's note at 21:10: "Estonian still tops the list, so I want a minimum speaker threshold". The switch of source followed at 21:11 after it checked French and Spanish.

### A03 · 21:10 · Coverage of the Wikipedia speaker tables
- **Computed.** Looked at how many languages the Ethnologue 2026 table (as tabulated on Wikipedia) and the native-speaker list hold, and whether Czech is among them.
- **Showed.** The Ethnologue table has about 38 languages and no Czech; the native-speaker list is shorter still.
- **Outcome.** Kept in part: the Ethnologue table became the cross-check on CLDR (A07), not the speaker source.
- **Choice made.** After seeing the table (that it was too short). Not a result that bears on Czech's rank.

### A04 · 21:12 to 21:14 · FineWeb-2 table from the dataset card
- **Computed.** Parsed the language table on the FineWeb-2 dataset card.
- **Showed.** 80 languages instead of the roughly 1,800 expected.
- **Outcome.** Replaced by the full distribution file (1,913 rows kept after dropping `_removed` subsets and the test split).
- **Choice made.** After seeing the row count. A coverage error, not a result.

### A05 · 21:17 · First full analysis with CLDR speakers
- **Computed.** `analyse.py` run end to end: pages per speaker for each language with CLDR speaker counts (Wikidata speakers dropped), ranked among languages with 1 million or more speakers.
- **Showed.** Czech 1.98 pages per speaker, first of 119 (later 120); Latvian and Slovene next. Estonian first at the 0.5 million threshold.
- **Outcome.** Kept: the baseline of the page.
- **Choice made.** The 1 million threshold: after the Wikidata ranking in A02 (which had prompted the idea of a threshold), before this ranking was run. Unclear from the record whether Estonian's CLDR count (0.854 million, under the line) had been seen when 1 million was written into the code. With Wikidata's count for Estonian (1.25 million) a 1 million line would not have excluded it. See C1.

### A06 · 21:17 · Seven-choice sensitivity table for Czech's rank
- **Computed.** Czech's rank under: 1M+ speakers (baseline); 0.5M+; 2M+; 5M+; per internet-using speaker; mean of the last four crawls; country view (pages per resident of the main territory).
- **Showed.** First under five choices; second at 0.5M+ and in the country view, where Estonian leads.
- **Outcome.** Kept: all seven appear on the page.
- **Choice made.** Before. The agent's plan at 21:15 lists the variants (thresholds 0.5M to 5M, latest crawl against a recent average, per-capita view) before the CLDR numbers were run.

### A07 · 21:17 · CLDR speaker counts against Ethnologue totals
- **Computed.** For 37 large languages, correlation of log10 CLDR speakers with log10 Ethnologue 2026 totals.
- **Showed.** 0.952.
- **Outcome.** Kept: the page's source-number check.
- **Choice made.** Before (planned in the script design).

### A08 · 21:17 · Models A, B and C
- **Computed.** Least-squares fits of log10 pages on log10 online speakers (A), plus log10 GDP per head (B), plus tertiary enrolment (C), for languages with 0.5 million or more speakers and complete covariates (120 at first, 121 after the revision).
- **Showed.** R² 0.39, 0.66, 0.68 at first (0.38, 0.65, 0.67 after).
- **Outcome.** Kept.
- **Choice made.** Before for the variables (planned); the 0.5 million fitting threshold unclear from the record.

### A09 · 21:18 · Hand check of model A's prediction for Czech
- **Computed.** From the intercept and slope, the pages model A predicts for Czech's 11.7 million online speakers.
- **Showed.** About 466,000, against 26.2 million observed (residual about 57 times); the fit is pulled by languages with few online speakers.
- **Outcome.** Kept as understanding. The agent decided to present residuals as multiples of what a typical language with the same speakers would have.
- **Choice made.** After seeing the A residuals looked "far too large".

### A10 · 21:18 · Residual tables against models A and B
- **Computed.** Observed pages divided by expected pages for every language, top and bottom 14, against A and against B.
- **Showed.** Against A: Estonian 166 times, Latvian 78, Slovene 67. Against B: Estonian 26.9, Kirundi 21.5, Lingala 21.4, Malagasy 19.8, Latvian 17.6, Ukrainian 15.5, Macedonian 13.2, Slovene 10.5, Somali 10.0, Czech 9.8.
- **Outcome.** Kept in part: model B is the page's reference; the A residuals stay in `residuals.csv` only.
- **Choice made.** After. Using B rather than A for the winners and losers followed the A result looking implausible (A09).

### A11 · 21:18 · Languages with pages but no CLDR speakers
- **Computed.** List of Common Crawl categories with no CLDR speaker count.
- **Showed.** Ten: Bihari, Esperanto, Gothic, Hmong, Interlingue, Interlingua, Nynorsk, Sumerian, Tagalog and Volapük.
- **Outcome.** Kept as a list; Tagalog and Nynorsk were mapped only after the review (A31). The agent noted the summary line "unmatched CLDR codes 0.0" as suspicious at 21:17; the record shows no further check on it before the review.
- **Choice made.** After.

### A12 · 21:18 · FineWeb-2 and Wikipedia coverage among 1M+ languages
- **Computed.** Of 324 languages with 1M+ speakers, how many have FineWeb-2 rows (249) and Wikipedia editions (174); median FineWeb-2 words per speaker (1.9); the 75 with no FineWeb-2 row (English, Lahnda, Xiang and others).
- **Outcome.** Kept.
- **Choice made.** After seeing that code mismatches caused some gaps (A13).

### A13 · 21:18 · Code aliases between sources
- **Computed.** Added FineWeb-2 and Wikipedia code aliases (npi to nep, gaz/gax/hae to orm, quy/quz to que, azb to aze and others), then re-ran.
- **Showed.** Spearman figures and coverage changed slightly (A16).
- **Outcome.** Kept. Data cleaning, not a choice about Czech.
- **Choice made.** After seeing unmatched codes.

### A14 · 21:18 · Model D: national official status
- **Computed.** Model C plus a flag for official or de facto official status in some territory.
- **Showed.** R² 0.78; official languages have about ten times the pages.
- **Outcome.** Kept, labelled exploratory on the page ("added after seeing first results").
- **Choice made.** After. Added once the A to C results were in.

### A15 · 21:18 · FineWeb-2 Bible ratio against model B residuals
- **Computed.** Pearson correlation for the 66 languages that have a Bible ratio.
- **Showed.** r = −0.22.
- **Outcome.** Kept, labelled exploratory and called a weak test.
- **Choice made.** After. The hypothesis (missionary text inflates small languages) came from seeing Kirundi, Lingala and Malagasy among the winners.

### A16 · 21:18 · Rank agreement between footprints
- **Computed.** Spearman correlation of pages-per-speaker ranks: Common Crawl against FineWeb-2, and against Wikipedia.
- **Showed.** 0.96 and 0.78 (113 languages at first, 114 after).
- **Outcome.** Kept.
- **Choice made.** Before (a planned cross-check; the choice of FineWeb-2 and Wikipedia as comparators was made at 21:11).

### A17 · 21:19 · Where Common Crawl and FineWeb-2 ranks disagree most
- **Computed.** Common Crawl rank minus FineWeb-2 rank per speaker, eight largest gaps each way.
- **Showed.** Waray (64th against 112th), Sango, Guarani, Scots, Quechua; Norwegian, Russian, Bosnian the other way.
- **Outcome.** Kept.
- **Choice made.** After seeing the correlations; the number of rows (8 and 8) unclear.

### A18 · 21:19 · Winners and losers limited to 1M+ speakers
- **Computed.** Model B residuals restricted to languages with 1 million or more speakers (116) for the winners and losers chart and table.
- **Showed.** Estonian (0.854 million speakers, 24.9 times expected after the revision, the largest gap of all 121 modelled languages) falls outside; Czech ranks 12th of 116 (13th of 121 when Estonian is included).
- **Outcome.** Kept. The restriction is stated on the page; the page does not say that it removes the largest winner.
- **Choice made.** After. The agent's note at 21:19: "Lingala has only about 13,500 CC pages ... I'll keep Lingala out of the headline winners and restrict that list to languages with at least 1M speakers". Lingala stayed in the table (it has 4.0 million speakers). Whether the restriction was meant to remove Estonian is unclear from the record. See C6.

### A19 · 21:20 · Czech's rank in each crawl
- **Computed.** Czech's rank by pages per speaker among 1M+ languages in each of the 79 crawls since 2018-34, with speaker counts held fixed.
- **Showed.** First in 36 crawls, worst rank 4; Estonian above Czech in all 79. The chart title written at 21:19 said Czech "has led by pages per speaker since at least 2018"; the result showed first place in only 36 of 79 crawls, and the title was rewritten ("first to fourth ... in every crawl").
- **Outcome.** Kept; title corrected.
- **Choice made.** The title: before, then corrected after seeing the result. The start crawl (2018-34): before; reason unclear from the record.

### A20 · 21:20 · Data hygiene run on every table
- **Computed.** The repository's hygiene script on each extract.
- **Showed.** FineWeb-2 has 43 dashes in the word column for subsets with no word count; Bible and Wikipedia ratios use dashes for missing; two Ethnologue cells blank.
- **Outcome.** Kept. Dashes in words read as zero, the others as missing (METHOD.md).
- **Choice made.** After seeing the flags. Does not affect Czech's rank.

### A21 · 21:21 to 21:22 · Country-domain pages per resident
- **Computed.** Pages for each country-code domain in the latest crawl (a table of about 99 domains) divided by CLDR territory population, for territories of 1 million or more residents.
- **Showed.** .ee 3.31, .cz 2.32 (second), .nl 1.87, .dk 1.86. Estonia ahead of Czechia with no language detection.
- **Outcome.** Kept, revised in A33.
- **Choice made.** After. The check was added after the first Estonian result "to test whether the Czech and Estonian pattern comes from the language detector" (the page's timeline says so).

### A22 · 21:23 · Same tables without numpy
- **Computed.** Re-ran the analysis in plain Python so the checker needs no extra package.
- **Showed.** Identical output; the agent noted that the only possible difference is how Spearman ranks ties.
- **Outcome.** Kept (plain-Python version).
- **Choice made.** After; no effect on results.

### A23 · 21:25 · Lookup of named low-footprint languages
- **Computed.** Speakers, pages per speaker, FineWeb-2 words per speaker and Wikipedia articles for 47 named languages (Welsh, Irish, Scottish Gaelic, Basque, Yoruba, Igbo, Hausa, Amharic, Tigrinya, Wolof, Quechua, Guarani, Navajo, Maori, Hawaiian, Fula, Zulu, Xhosa, Khmer, Lao, Burmese, Maltese, Icelandic, Faroese, Latin, Esperanto and others).
- **Showed.** For example Irish 0.129 pages per speaker, Igbo 0.0010, Hausa 0.0019, Basque 0.84.
- **Outcome.** Kept in part: the page's table shows Czech, Welsh and Basque for comparison and Hausa, Yoruba, Swahili, Amharic, Quechua, Wolof and Cebuano. Irish, Igbo and the rest of the 47 were left out; the rule for the choice is not recorded.
- **Choice made.** After seeing the numbers. The names were chosen first; which rows to show was decided after. The chart above the table (20 lowest among 1M+ languages) is rule-based.

### A24 · 21:27 · Page draft checked against the tables
- **Computed.** Every figure in the draft against `expected/`.
- **Showed.** "Icelandic and Faroese pass Czech" was wrong: Faroese is 1.73, under Czech's 1.98. Czech's range over 79 crawls is 1.71 to 2.93.
- **Outcome.** The claim was dropped and the range added.
- **Choice made.** After; corrections.

---

## Independent review (review agent, 23:07 to 23:15)

These are the reviewer's own checks; results are as it reported them.

### A25 · CLDR variants counted twice
- **Computed.** For each territory, the sum of `populationPercent` across rows of the same base language.
- **Showed.** Norway nb 100% + no 100% + nn 25% = 225%: Norwegian 12.4 million speakers. Bosnian and Serbian 198% each; Yue 10.4%. Chart 1 omitted Norwegian; Czech unaffected.
- **Outcome.** Kept as a finding; fixed in A30.
- **Choice made.** Reviewer's check, made after reading the preview.

### A26 · Code mappings
- **Computed.** Common Crawl codes for Norwegian, Bosnian, Serbian, Tagalog; Wikipedia code mapping.
- **Showed.** Tagalog and Nynorsk orphaned (pages with no speaker row); `als` (Alemannic) mapped to Albanian.
- **Outcome.** Kept as a finding; fixed in A31.
- **Choice made.** After reading the preview.

### A27 · Country-domain filter
- **Computed.** Which domains the 1 million resident filter removes.
- **Showed.** .is (364,000 residents) dropped without a note.
- **Outcome.** Kept as a finding; fixed in A33.
- **Choice made.** After reading the preview.

### A28 · Winners and losers table and chart 5
- **Computed.** Compared the page's tables with the full residual list; checked the log axis.
- **Showed.** Rows omitted without a note from the winners and losers table; Kashmiri hidden by the log axis on chart 5; clipped labels on charts 3 and 4.
- **Outcome.** Kept as findings; fixed in A35.
- **Choice made.** After reading the preview.

### A29 · Live source check
- **Computed.** SHA-256 of the live Common Crawl language and domain files against the stored copies.
- **Showed.** Both match; Czech 26,205,406 pages, Estonian 3,311,029.
- **Outcome.** Kept.
- **Choice made.** Before seeing any difference (a verification).

---

## Revision (research agent, 23:16 to 23:42)

### A30 · One count per language and territory
- **Computed.** For each language and territory, the largest `populationPercent` among script and standard variants instead of their sum; then all tables regenerated.
- **Showed.** Norwegian 12.4 million to 5.51 million; Bosnian, Serbian, Yue and Hausa (45.2 to 42.8 million) corrected. Czech unchanged (CZ and SK only).
- **Outcome.** Kept; replaces the sum.
- **Choice made.** After seeing the review's figures. The rule (maximum, not sum) is a judgement; it leaves a small undercount for Uzbek (14%) and Azerbaijani (3%), stated in METHOD.md.

### A31 · Nynorsk, Tagalog, Alemannic mappings
- **Computed.** Nynorsk pages added to Norwegian in every crawl; `fil` to `tgl`; `als` to `gsw`; `zh-yue` to `yue`; recomputed.
- **Showed.** Norwegian 1.46 pages per speaker, sixth; first on FineWeb-2 and Czech ninth there (from eighth); the 5M+ threshold's third place changed from Finnish to Norwegian.
- **Outcome.** Kept.
- **Choice made.** After the review. Adding Nynorsk to Norwegian moved Norwegian past Finnish (1.457 against 1.455).

### A32 · Model D relabelled, model D2 added
- **Computed.** Model D labelled national official status; D2 counts regional official status too.
- **Showed.** D: R² 0.78, coefficient 1.01; D2: R² 0.69, coefficient 0.68. The 0.78 depends on how "official" is defined.
- **Outcome.** Kept; both on the page.
- **Choice made.** After the review pointed out that regional status (Basque, Welsh, Marathi) was counted without a label.

### A33 · Country-domain filter re-specified
- **Computed.** Territories of 300,000 or more residents, excluding generic-use domains (.cc, .io, .nu, .tv, .ai, .me, .co, .eu, .su), instead of 1 million or more.
- **Showed.** .is enters at 3.06; .cz moves from second to third (3rd of 64).
- **Outcome.** Kept; replaces A21's filter.
- **Choice made.** After the review. The page now states that .is and .ee are above .cz.

### A34 · Full recomputation after the fixes
- **Computed.** All eleven tables rerun; every figure on the page and the social card re-read.
- **Showed.** Czech first with 1.98, now of 120 languages (119 before the fixes). Estonian still 3.88.
- **Outcome.** Kept.
- **Choice made.** After; verification.

### A35 · Winners and losers: full ranks, twelve each way
- **Computed.** Rank of each language within the 116 by model B residual; the table shows ranks 1 to 12 and 105 to 116.
- **Showed.** Czech 12th (9.53 times expected).
- **Outcome.** Kept; replaces the table with omitted rows.
- **Choice made.** After the review.

### A36 · Re-check of the fixes
- **Computed.** The re-check agent compared the page, five chart files and the social card with `expected/`.
- **Showed.** All numbers match. One bug: `summary.csv` labelled model D2's coefficient (0.675) as model D. Welsh and Basque rows lacked comparison labels.
- **Outcome.** Kept; both fixed in the research agent's last edits.
- **Choice made.** After; verification.

---

## Added on 9 December 2026 (with the correction)

### A37 · Pages per speaker with no minimum number of speakers
- **Computed.** Pages per speaker (latest crawl, CLDR 49 speakers) for every language with a CLDR speaker count above zero and at least one page, any size: 152 languages, 32 of them under 1 million speakers; the top 20 charted (chart 6, table `pages-per-speaker-all-sizes.csv`).
- **Showed.** Czech sixth (1.98): Latin (2,546), Manx (7.4), Sanskrit (5.2; each with 17,000 or fewer CLDR speakers), Estonian (3.88) and Icelandic (2.20) above it; Faroese (1.73) just below.
- **Outcome.** Kept: added to the page next to the correction, so that the effect of the 1 million cut-off is visible in a picture.
- **Choice made.** After seeing the earlier results, at Dominik's request that a chart of languages under 1 million speakers be on the page. No minimum was applied, to avoid a further cut-off; the three tiny languages are marked in the chart note. Not a test of Czech's first place under a chosen line.

---

## Choices without a calculation

- **C1. The 1 million speaker cut-off** (baseline for "first"). Written into the code at 21:17, after the Wikidata ranking (21:10) had shown Estonian above Czech and prompted the idea of a threshold, and before the CLDR ranking was run. Round number; no reason recorded for 1 million rather than another. It decides the headline: at 0.5 million Estonian is first. After.
- **C2. Speaker source: Wikidata dropped for CLDR.** After seeing the Wikidata ranking. The stated reason is data quality (French and Spanish counts looked wrong). The switch also moved Estonian below the 1 million line (1.25 million to 0.854 million). Whether the agent saw that effect before 21:17:58 is unclear from the record.
- **C3. GDP and population source.** World Bank GDP per head and population were downloaded and not used; CLDR's territory GDP and population were used instead. The reason is not recorded.
- **C4. Crawls since 2018-34 for the over-time chart.** Before; reason not recorded.
- **C5. Language-code mappings** (`CLDR_FIX`, `ALIAS`). After seeing unmatched codes; changes no figure about Czech.
- **C6. Winners and losers restricted to 1M+ speakers.** See A18.
- **C7. Which low-footprint languages the table shows.** See A23.

## Did any choice that reached the page look chosen after seeing results?

Yes. Three choices that reached the page look chosen or shaped after seeing results. First, the 1 million cut-off that makes Czech first (C1) was set after the agent had seen Estonian ahead in a first, discarded ranking, and the change of speaker source (C2) is what put Estonian under it. The page discloses the cut-off's effect (Estonian is shown beside Czech and the seven-choice table shows the flip at 0.5 million) but says the cut-off "was fixed at the outset", which the record supports only in part: it was fixed before the CLDR numbers were run, not before the first look at the data. Second, the restriction of the winners table to 1 million speakers (A18) was decided after seeing the results and removes the largest winner, Estonian, from it; the page states the restriction but not that effect. Third, the low-footprint table rows (A23) were picked after seeing the numbers. A fourth item, the by-crawl chart title (A19), was written before the check and corrected after it. The country-domain check, models D and D2, and the Bible test were added after the first results, and the page says so. None of the fixes after the review changed Czech's first place. No figure on the page rests on a web search: there were none.
