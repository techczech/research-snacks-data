---
title: "Data sources and redistribution decisions: OpenAI's electricity figures against a price-based estimate"
date: 2026-12-09
provenance: Provider pages read and archived on 9 December 2026; archives held locally with SHA-256 hashes, not republished
---

# Data sources and redistribution

Sources were read and archived on 9 December 2026. The archives (and their hashes, in `data/source-checksums.csv`) are kept outside this repository. This package publishes transcribed figures with locators, our own calculations, and links. It does not publish any provider's document.

| Source | Terms or position | What is here | What to obtain yourself |
|---|---|---|---|
| OpenAI, "Inference Water and Energy Use" (Chun, Donnelly, Mohammad and Gaubert, 9 December 2026) [PDF](https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf) | No licence or reuse statement found on the PDF. Not republished. | Table 1 and Section 4 values transcribed in `data/paper-table1.csv` with printed page locators; the paper's SHA-256 so a reader can confirm they hold the same file. | The PDF itself. |
| OpenAI post, "How much water and electricity does AI use?" (9 December 2026) | Web page; no reuse licence. Not republished. | Nothing copied beyond one short attributed quotation on the snack page. | The page. |
| OpenAI, GPT-5.6 launch (9 July 2026) and price update (30 July 2026) | Web pages; no reuse licence. Not republished. | Five input and output prices per million tokens (facts), with dates, in `data/api-prices.csv`. | The two pages. |
| US Energy Information Administration, Electric Power Monthly Tables 5.3 and 5.6.A (release of 24 November 2026) | US federal government statistics, public domain. | Three industrial-sector rates (US July, Tennessee September, California September) in `data/tariffs.csv`. | The tables. |
| NVIDIA, DGX B200 user guide | Vendor documentation; no reuse licence. Not republished. | One figure: 14.3 kW maximum AC input (`data/server-constants.csv`). | The guide. |
| Lenovo Press LP2368, "On-Premise vs Cloud: Generative AI TCO, 2026 edition" | Vendor article; no reuse licence. Not republished. | Three facts: the $550,475.10 eight-B200 system price, $7.54 maintenance and $2.08 colocation per node-hour. Lenovo's worked example labels the same system "Config B" while its price list gives that price to the eight-B200 Config C; the figures are used as the eight-B200 case. | The article. |
| Anthropic PBC final prospectus (Form 424B4, filed 19 November 2026) [SEC filing](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) | A public SEC filing. Not republished (large; link and hash kept). | Revenue and the all-functions compute-and-infrastructure total from the Consolidated Statements of Operations (p. F-8), and cost of revenue from Note 8, Supplemental Operating Expense Information (p. F-41), for three periods; the two nine-month periods are unaudited interim figures (`data/anthropic-financials.csv`). | The filing; the issuer's investor-relations PDF carries the same figures. |
| Our own local benchmark of 2 December 2026 (two completed runs per setting) | Our own measurement. | An eight-field projection of each completed run (`data/local-benchmark-laptop.jsonl`, `data/local-benchmark-spark.jsonl`): setting label, context target, repetition, input and output tokens, joules, joules above sampled idle, Wh. Hostnames, timestamps and other metadata omitted. | Nothing; the original run files are described in `METHOD.md` with their hashes. |
| The 2 December price-based estimate | Our own internal scoping note, never published. | Its assumptions and sources in `data/old-estimate-inputs.csv`; the note itself is not published. | Nothing. |

## Considered and not used

- **Cerebras Systems, 10-Q for the quarter ended 30 September 2026, Note 3** (a 750 MW capacity commitment by OpenAI; $72.4 million recognised in the quarter). Read, not used: contracted capacity and one supplier's recognised revenue cannot be turned into OpenAI-wide electricity cost.
- **Federal Reserve staff paper, "Artificial Intelligence and the U.S. Economy", p. 10 note 18** (a rough 30 to 40% OpenAI inference margin). Not used: it rests on media reports that could not be read.
- **The Information, two articles on OpenAI's compute margin and inference costs.** Paywalled. The one archived page holds only the paywall; the other was seen only in search-result excerpts (a roughly 70% compute margin on paid users in October 2025 and $8.4 billion of 2025 inference cost, as reported). Not used in any calculation.
- **A supplier page for B200 prices (Gatewell).** The downloaded page did not reproduce the quote the search result had shown. The $400,000 and $475,000 server prices are rounded scenarios against Lenovo's $550,475.10, with no claim about anyone's procurement.
- **Artificial Analysis Coding Agent Index and the other sources of the 2 December note** are used only through the note's recorded assumptions.

## Added 10 December 2026 (reframed version)

| Source | What is used | Redistribution decision |
|---|---|---|
| Anthropic, Google and OpenAI API price pages (10 Dec 2026) | List prices per million tokens, transcribed to `data/model-prices.csv` | Facts transcribed; pages linked, not republished |
| OpenAI, Accelerating the next phase of AI (31 Mar 2026) | $2bn revenue a month; >900m weekly users; >50m subscribers | Quoted figures only; linked |
| OpenAI (Sarah Friar), A business that scales with the value of intelligence (18 Jan 2026) | ~1.9 GW compute and $20bn+ ARR in 2025 (sanity bound) | Quoted figures only; linked |
| Chatterji et al., How People Use ChatGPT (Sept 2025) | 18bn messages a week from 700m users, July 2025 | Quoted figures only; linked |
| Bloomberg / WSJ reporting of OpenAI Q3 2026 revenue (~$10bn) | July revenue prior | Quoted figure only; linked |
| Elsworth et al. 2025 (arXiv 2508.15734) | Google median 0.24 Wh per Gemini Apps text prompt (reference line) | Quoted figure only; linked |
| Independent models (Claude Fable 5.2; GPT-6.2 Astra) | Code, results, methods and logs in `independent-models/` | Written for this project; published in full |
| Gemini 4 Carbon independent model; council of three (Gemini 4 Carbon, GPT-6.2 Astra, Claude Fable 5.2) | Code, results, method and logs in `independent-models/carbon/`; packets, six round answers and synthesis in `council/`; positions transcribed to `data/council-positions.csv` | Written for this project; published in full |

## Added 10 December 2026, evening (council revision)

Both pages were opened on 10 December 2026 and the figures found in their text.

| Source | What is used | Redistribution decision |
|---|---|---|
| UK Tea and Infusions Association, Join the Smart Boil campaign (23 Oct 2021), https://www.tea.co.uk/news/article/join-the-smart-boil-campaign-and-help-save-the-planet | "0.106 kWh energy required to heat one litre of water in a kettle (with 85% efficiency)"; "One mug of tea is 250ml"; "0.026 kWh in electricity" per mug | Quoted figures only; linked |
| IEA, The carbon footprint of streaming video: fact-checking the headlines (2020, updated), https://www.iea.org/commentaries/the-carbon-footprint-of-streaming-video-fact-checking-the-headlines | "typically consumed around 0.077 kWh of electricity per hour" (2019); devices 72%, transmission 23%, data centres 5% | Quoted figures only; linked |
| Eco Cost Savings, Toaster wattage, https://ecocostsavings.com/toaster-wattage/ | "0.05 kWh of electricity was consumed overall to toast 2 slices of bread at the medium setting" | Quoted figure only; linked. Checked 14 Dec 2026 (replaces the Centre for Sustainable Energy leaflet used until then) |

A toast figure proposed in the council (25 Wh a slice, attributed to MacKay, *Sustainable Energy — Without the Hot Air*, ch. 7 p. 50) was not on that page (it gives only a 1 kW toaster power), so it is not used. The page instead gives a slice of toast as context only. Until 14 December 2026 it was about 20 Wh (1,000 W for an assumed 2.5 minutes for two slices); since then it is 25 Wh, from an energy-monitor test (0.05 kWh for two slices), the value the AI electricity calculator uses. A mug of tea is 26.5 Wh (0.106 × 0.25) since the same date, also the calculator's value.

## Cost check sources (11 December 2026)

`data/cost-sources.csv` holds short quotations and single figures from published pages (NVIDIA DGX user guides, POLCA on arXiv, Google, Meta and Microsoft sustainability reports, cloud price lists, the Silicon Data index page, Anthropic's prospectus, Fortune's report of The Information, Ofgem, LevelTen, LBNL, US EIA and press reports of power deals), with links. No source file is republished; quoting figures with attribution is the same practice as the rest of this package. Rows marked `verified_on_page` false were seen only in search results and are not used in the model.
