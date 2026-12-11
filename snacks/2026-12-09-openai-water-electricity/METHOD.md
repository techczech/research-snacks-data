# Method

**Question.** Can a model's electricity use be estimated from its API price?

**Stage 1: the first estimate (10 December, 16:03 to 16:50; Claude Opus 5.5).** Electricity per dollar of API spend k (kWh per $) = (1 − gross margin) × electricity share of serving cost ÷ electricity price. Model electricity = k × model factor × price. Per million output tokens uses the output price only. Each prior draw predicts OpenAI's mean ChatGPT/Codex query (2.9 Wh, July 2026): k × OpenAI factor × consumer-to-API ratio × revenue per query, where revenue per query = July revenue × (1 − API share) ÷ (31 × queries per day). The draw is weighted by a lognormal likelihood (log sd 0.1) of 2.9 Wh; weighted quantiles give the posterior. Only the product k is identified. Code: `code/model.py`; tables `energy-per-dollar*.csv`, `model-estimates.csv`, `multiverse.csv`, `summary.csv`, `electricity-share-basis.csv`.

**Stage 2: three more independent estimates.** Claude Fable 5.2 and GPT-6.2 Astra (16:06 to 16:17) and Gemini 4 Carbon (19:31 to 19:46) each built their own model without seeing the others (`independent-models/`). Carbon also split electricity per dollar by token type. `code/compare.py` puts the four side by side for the seven models all four priced (`four-models.csv`).

**Stage 3: the council (19:47 to 20:25).** Carbon, Astra and Fable read all four estimates (round 1, `council/PACKET-round1.md`), then each other's round-1 answers (round 2, `council/PACKET-round2.md`), and gave final figures with 90% intervals. No new model runs: the figures are judgement over the four estimates. A synthesis (Claude Opus 5.5, `council/SYNTHESIS.md`) set the adopted figures. The positions are transcribed in `data/council-positions.csv`; `code/council.py` writes `council-adopted.csv` and `council-movement.csv`.

**Token types and the session.** `code/council.py` prices the 93-call session of stage 1 (`data/session-tokens.csv`, from `usage.json`) by token type at the council's relative rates (`data/token-type-rates.csv`: output 1, uncached input 0.6, cache write 0.55, cached read 0.15; long context triples decode energy, the extra booked on cached reads) at 60 Wh per Opus 5.5 output dollar (1.2 kWh per million output tokens ÷ $20), and compares flat per-dollar rates (`session-by-token-type.csv`).

**Everyday units.** `data/everyday-units.csv` (mug of tea 26 Wh; minute of streaming video 1.28 Wh; both sources opened 10 December); `everyday-equivalents.csv`.

**Judgement steps.** Every prior range in `data/priors.csv`; the consumer-to-API ratio; the between-model spread; counting the output price only per million output tokens; each modeller's own choices; the council's adopted figures and intervals (judgemental 90% intervals); the relative token-type rates; the typical agent call (80,000 cached-read, 2,500 cache-write, 1,000 uncached input, 800 output tokens).

**Checks.** Data hygiene on the input CSVs; `check.py` reproduces all eleven tables; small multiverse (`multiverse.csv`); four independent models; a council of three in two rounds; source pages for the everyday units opened and their figures found.

## A cross-check from the cost side (11 December 2026)

`code/cost_check.py` estimates electricity per dollar of API revenue without the council or the priors: rated server power per GPU (NVIDIA DGX H100, B200 and GB200 specifications), the average draw while serving as a share of that (a judgement step: 0.6, 0.4 to 0.85), facility overhead (PUE from Google, Meta and Microsoft), what a provider pays per GPU-hour (rental price lists and the Silicon Data index), and gross margin. Wh per revenue dollar = 1,000 × kW per GPU × draw share × PUE × (1 − margin) / dollars per GPU-hour; the electricity price cancels. Margin is run as three scenarios (50%, 70%, 85.5%); the other inputs are drawn as lognormal or logit-normal distributions (200,000 draws, seed 20261211). Inputs: `data/cost-inputs.csv`; sources with quotes: `data/cost-sources.csv`; electricity rates for the cost lines: `data/cost-rates.csv`. Outputs: `expected/cost-check-*.csv`.
