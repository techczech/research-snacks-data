# Method

**Footprint.** Pages in the latest Common Crawl monthly crawl (CC-MAIN-2026-47) whose *primary* language is the named one, from [Common Crawl's own statistics](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages). The primary language is the first language the CLD2 detector returns for a page; a page with no confident language counts as `<unknown>` (3.0% of pages). Codes are ISO 639-3.

**Speakers.** Unicode CLDR release 49 (`supplementalData.xml`): for each territory, population × the percentage that use the language, summed over territories. This counts second-language users (English 1.7 billion, Ethnologue 1.5 billion). Territory data also give GDP (PPP) and literacy. World Bank gives internet users (% of population) and tertiary enrolment; latest value 2015–2024.

**Online speakers.** Speakers × the speaker-weighted mean internet use of the territories where the language is spoken. Territories without a World Bank value are left out of the mean.

**Model.** Ordinary least squares of log10(pages) on log10(online speakers) (A), plus log10(GDP per head) (B), plus tertiary enrolment (C), plus a flag for official status in some territory (D). Languages with 0.5 million or more speakers and complete covariates (120). "Observed ÷ expected" is 10 to the residual.

## Judgement steps

1. Ranking threshold: 1 million speakers. Varied in `multiverse-czech-rank.csv` (0.5, 2, 5 million).
2. CLDR language codes that needed a manual match to Common Crawl codes (`CLDR_FIX`) and FineWeb-2/Wikipedia codes folded into the Common Crawl code (`ALIAS`). Examples: Mandarin `cmn` to `zho`; Norwegian Bokmål and Nynorsk to `nor`.
3. Country view: languages with 60% or more of their CLDR speakers in one territory are assigned to it.
4. ccTLD to territory: the upper-case two-letter code, with `uk` as GB.
5. Model variables and the 0.5 million cut-off for fitting; four models are shown, none preferred as a causal account.

## Data hygiene (tools/hygiene.py)

Flags and decisions: FineWeb-2 `words` has 43 dashes in subsets where the card reports no word count; they are read as zero words (documents are still counted). `bible_ratio` and `wiki_ratio` use dashes for missing and are kept as missing. Blank cells in `languages-latest.csv` mean "no data", never zero. The Ethnologue table has two blank L1/L2 cells.

## Rigour checks

Check log started. Data hygiene run on every table. Source number check: CLDR speakers against Ethnologue 2026 totals (36 languages, correlation of log10 totals 0.944). Small multiverse on the ranking (seven choices). Cross-checks with two other footprints (FineWeb-2, Wikipedia) and a language-detector-free measure (country-code domains). No second coder (nothing was hand-coded) and no blind rerun.
