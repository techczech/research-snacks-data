# Method

**Footprint.** Pages in the latest Common Crawl monthly crawl (CC-MAIN-2026-47) whose *primary* language is the named one, from [Common Crawl's own statistics](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages). The primary language is the first language the CLD2 detector returns for a page; a page with no confident language counts as `<unknown>` (3.0% of pages). Codes are ISO 639-3.

**Speakers.** Unicode CLDR release 49 (`supplementalData.xml`): for each territory, population × the percentage that use the language, summed over territories. Script and standard variants that CLDR lists as separate rows for the same territory (Norwegian nb, no, nn; Bosnian bs and bs_Cyrl; Yue yue and yue_Hans) are counted once, at the largest percentage. This counts second-language users (English 1.7 billion, Ethnologue 1.5 billion). Territory data also give GDP (PPP) and literacy. World Bank gives internet users (% of population) and tertiary enrolment; latest value 2015–2024.

**Online speakers.** Speakers × the speaker-weighted mean internet use of the territories where the language is spoken. Territories without a World Bank value are left out of the mean.

**Model.** Ordinary least squares of log10(pages) on log10(online speakers) (A), plus log10(GDP per head) (B), plus tertiary enrolment (C), plus a flag for national official or de facto official status in some territory (D; D2 also counts regional official status). Languages with 0.5 million or more speakers and complete covariates (121). "Observed ÷ expected" is 10 to the residual.

## Judgement steps

1. Ranking threshold: 1 million speakers (the Country view also needs 1 million or more residents). Varied in `multiverse-czech-rank.csv` (0.5, 2, 5 million). The 1 million line was set after a first ranking (Wikidata speaker counts) had put Estonian first among real languages; see `ANALYSIS-LOG.md` (C1) and the page's Corrections section.
2. CLDR language codes that needed a manual match to Common Crawl codes (`CLDR_FIX`) and FineWeb-2/Wikipedia codes folded into the Common Crawl code (`ALIAS`). Examples: Mandarin `cmn` to `zho`; Norwegian Bokmål and Nynorsk to `nor`.
3. Country view: languages with 60% or more of their CLDR speakers in one territory are assigned to it.
4. ccTLD to territory: the upper-case two-letter code, with `uk` as GB. Territories under 300,000 residents and ccTLDs sold mainly as generic domains (list in `analyse.py`) are left out.
5. Norwegian Nynorsk (`nno`) pages are added to Norwegian (`nor`) in every crawl. CLDR `fil` maps to `tgl`; Wikimedia `als` is Alemannic German, not Tosk Albanian.
6. Model variables and the 0.5 million cut-off for fitting; five models (A, B, C, D, D2) are shown, none preferred as a causal account.

## Data hygiene (tools/hygiene.py)

Flags and decisions: FineWeb-2 `words` has 43 dashes in subsets where the card reports no word count; they are read as zero words (documents are still counted). `bible_ratio` and `wiki_ratio` use dashes for missing and are kept as missing. Blank cells in `languages-latest.csv` mean "no data", never zero. The Ethnologue table has two blank L1/L2 cells.

## Rigour checks

Check log started. Data hygiene run on every table. Source number check: CLDR speakers against Ethnologue 2026 totals (37 languages, correlation of log10 totals 0.952). Small multiverse on the ranking (seven choices). Cross-checks with two other footprints (FineWeb-2, Wikipedia) and a language-detector-free measure (country-code domains). No second coder (nothing was hand-coded) and no blind rerun.

## Revision after independent review (5 December 2026)

A second model reviewed the first version and found counting and mapping errors (variant double counting, Tagalog and Nynorsk orphaned, Alemannic/Albanian Wikipedia mix-up, a ccTLD size filter that dropped .is, Kashmiri rounded to zero on a log chart). All were fixed and all tables regenerated. FineWeb-2 has no English; that is stated on the page.

Known small undercount: where CLDR splits a territory by script (Uzbek and Azerbaijani, Latin plus Cyrillic), taking the largest percentage drops the second script's speakers (about 14% for Uzbek, 3% for Azerbaijani). It changes no shown table or ranking.
