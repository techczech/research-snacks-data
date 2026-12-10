# Electricity from API prices: method and results (Fable run)

10 Dec 2026 (Thu). Independent run; the other two runs were not seen. Reproduce with `python3 model.py` (numpy, seed 20261210, 600,000 draws, about 30 s). Outputs: `results.csv` (per model), `summary.json` (parameters and observations), `sensitivity.csv`, `run-output.txt`, `queries.jsonl`, `ANALYSIS-LOG.md` (what was fixed before and after seeing data and results).

All intervals are 90% unless marked; the 50% interval is in `results.csv`. Energy is facility electricity (servers, idle equipment, cooling), the boundary of OpenAI's paper.

## Headline

Wh of facility electricity per dollar of list-price API revenue, for a model priced near $10 per million output tokens:

| Provider | Prior median (90%) | Posterior median (50%; 90%) | 95th ÷ 5th percentile, prior → posterior |
|---|---:|---:|---:|
| OpenAI (July 2026 prices) | 94 (21–451) | 51 (37–71; 24–113) | 22 → 4.8 |
| Anthropic | 45 (11–196) | 31 (21–48; 11–91) | 18 → 8.1 |
| Google | 141 (24–863) | 87 (48–156; 20–372) | 36 → 18 |
| xAI | 150 (28–815) | 92 (54–158; 24–350) | 29 → 14 |
| Mistral | 131 (24–726) | 81 (47–139; 21–308) | 30 → 14 |
| DeepSeek (first party) | 291 (56–1,581) | 204 (119–355; 53–791) | 28 → 15 |
| Open-weight host (Together) | 205 (51–888) | 125 (91–171; 57–270) | 18 → 4.7 |

At 9.77 c/kWh these medians make electricity 0.3% of Anthropic's list price, 0.5% of OpenAI's, 0.9% of Google's and 1.2% of an open-weight host's. The 2 December chain assumed 2%.

Per model (posterior; Wh per million output tokens, and Wh for 500 output tokens):

| Provider | Model | Price in / out per M | Wh per M output: median (50%; 90%) | Wh per 500-token answer: median (90%) | Prior Wh per M output: median (90%) |
|---|---|---:|---:|---:|---:|
| Anthropic | Claude Fable 5.2 | $8 / $40 | 1,171 (644–2,137; 269–5,189) | 0.59 (0.13–2.6) | 1,606 (283–9,573) |
| Anthropic | Claude Opus 5.5 | $4 / $20 | 637 (354–1,142; 151–2,735) | 0.32 (0.076–1.4) | 891 (161–5,199) |
| Anthropic | Claude Sonnet 5.5 | $2 / $10 | 346 (194–617; 84–1,459) | 0.17 (0.042–0.73) | 494 (90–2,865) |
| Anthropic | Claude Haiku 5.5 | $0.10 / $0.50 | 25 (13–46; 5.3–117) | 0.012 (0.0027–0.058) | 39 (6.0–259) |
| OpenAI | GPT-5.6 Sol, July 2026 price | $5 / $30 | 1,353 (823–2,226; 399–4,564) | 0.68 (0.20–2.3) | 2,385 (401–14,810) |
| OpenAI | GPT-5.6 Terra, 30 July price | $2 / $12 | 604 (372–980; 184–1,978) | 0.30 (0.092–0.99) | 1,094 (188–6,613) |
| OpenAI | GPT-5.6 Luna, 30 July price | $0.20 / $1.20 | 80 (48–134; 23–281) | 0.040 (0.011–0.14) | 155 (25–1,007) |
| OpenAI | GPT-6.2 Astra | $8 / $40 | 2,262 (1,270–4,016; 556–9,233) | 1.1 (0.28–4.6) | 3,963 (584–27,920) |
| OpenAI | GPT-6.2 Sol | $2 / $10 | 667 (383–1,167; 172–2,606) | 0.33 (0.086–1.3) | 1,220 (185–8,338) |
| OpenAI | GPT-6.1 Terra (Flex) | $0.50 / $2.50 | 198 (112–350; 50–786) | 0.099 (0.025–0.39) | 376 (56–2,644) |
| OpenAI | GPT-6 Luna (Flex) | $0.05 / $0.25 | 26 (14–50; 5.4–125) | 0.013 (0.0027–0.063) | 53 (6.6–442) |
| Google | Gemini 4 Carbon | $4 / $20 | 1,598 (793–3,207; 287–8,930) | 0.80 (0.14–4.5) | 2,535 (343–19,270) |
| Google | Gemini 4 Neon | $3 / $15 | 1,238 (617–2,489; 226–6,850) | 0.62 (0.11–3.4) | 1,984 (270–14,950) |
| Google | Gemini 4 Hydrogen | $1.50 / $7.50 | 676 (337–1,343; 123–3,696) | 0.34 (0.062–1.8) | 1,104 (150–8,277) |
| Google | Gemini 3.8 Flash | $0.75 / $3.75 | 365 (183–732; 67–2,017) | 0.18 (0.034–1.0) | 612 (82–4,660) |
| Google | Gemini 3.5 Flash-Lite | $0.30 / $2.50 | 256 (128–516; 47–1,428) | 0.13 (0.023–0.71) | 433 (58–3,344) |
| xAI | Grok 4.7 | $2 / $6 | 588 (305–1,132; 119–2,908) | 0.29 (0.059–1.5) | 972 (143–6,587) |
| Mistral | Mistral Large | $0.50 / $1.50 | 153 (78–299; 30–782) | 0.076 (0.015–0.39) | 262 (37–1,892) |
| DeepSeek | V4 Pro (peak) | $1.32 / $3.96 | 905 (468–1,758; 180–4,576) | 0.45 (0.090–2.3) | 1,327 (201–9,091) |
| DeepSeek | Flash (peak) | $0.30 / $1.20 | 318 (162–625; 60–1,672) | 0.16 (0.030–0.84) | 481 (68–3,463) |
| Together | Kimi K3.1 Pro | $2 / $10 | 1,245 (767–2,019; 382–4,038) | 0.62 (0.19–2.0) | 2,057 (389–11,420) |
| Together | Qwen4 Max | $1.50 / $4.50 | 616 (385–989; 195–1,939) | 0.31 (0.097–0.97) | 1,044 (196–5,822) |
| Together | Muse Glimmer 30B | $0.35 / $1.50 | 236 (146–377; 74–745) | 0.12 (0.037–0.37) | 410 (73–2,412) |

The 2 December point estimate for Opus 5.5 (4,210 Wh per million output tokens, 2.1 Wh per 500 tokens) is above the posterior's 95th percentile; the posterior probability of a value that high is 1.7% (prior 7.3%). `results.csv` also has a column for 500 output tokens plus 1,000 uncached input tokens, and Wh per dollar for each model.

## Model

κ is facility Wh per dollar of list-price API revenue. For a model m of provider p with output price P:

    κ(m) = c_p × (P ÷ $10)^β × ε_m × g × φ_p × drift
    Wh per million output tokens = κ(m) × P × a_m

- **c_p**: cost of revenue ÷ API revenue (1 − gross margin), read at a $10 reference price.
- **β**: price tilt. Cost fraction rises as price falls; Normal(−0.15, 0.15).
- **ε_m**: model-level margin spread, lognormal, GSD 1.6. **a_m**: how well the output price tracks energy attributable to output tokens, GSD 1.3.
- **g**: compute share of cost of revenue, Beta(18, 2).
- **φ_p**: facility Wh per dollar of serving compute. A GPU-hour has a price and a power draw, so φ is a physical ratio that software efficiency does not move: faster serving lowers cost and energy per token together.
- **drift**: prices have changed since the period the margin evidence covers. Current OpenAI rows ×lognormal(1.3, GSD 1.5); Anthropic rows ×(1.1, 1.25); July GPT-5.6 rows and others none.

### Priors and sources

| Quantity | Prior | Source |
|---|---|---|
| φ, chain A = electricity share ÷ tariff | share lognormal median 5%, GSD 1.8; tariff lognormal median 9 c/kWh, GSD 1.35 → median 555 Wh/$ (188–1,648) | Rented B200 at $7.69–9.86 per GPU-hour (Lambda, Together, 2 Dec) implies 2–3%; owner cost models 9–12% (Meta H100 cluster, CloudRift); 8×B200 server model 4–9%. EIA industrial 9.77 c July 2026, states 6.8–24 c. |
| φ, chain B = kW × load × PUE ÷ $ per GPU-hour | kW per GPU incl. host U(1.3, 1.8); load Beta(6.5, 3.5); PUE lognormal 1.15, GSD 1.07; price paid lognormal $3.5, GSD 1.6 → median 323 Wh/$ (130–772) | NVIDIA DGX B200 14.3 kW per 8 GPUs; H100 servers 10.2 kW. Oracle–OpenAI contract, about $300bn over 5 years for 4.5 GW, is about $13bn per GW-year, or $2.7–3.3 per B200-class GPU-hour. |
| φ population | equal-weight mixture of A and B; provider offsets Normal(0, τ), τ half-normal(0.4) | Two chains kept to carry model uncertainty. |
| φ extra factors | Google ×lognormal(1.5, 1.4) (owns its chips, so no cloud margin in its cost); DeepSeek ×(1.3, 1.6) | Judgement. |
| c Anthropic | lognormal median 0.12, GSD 1.5 | 424B4: cost of revenue $4.812bn on $33.242bn, 14.48%, nine months to Sep 2026; subscriptions reported as more compute-heavy than API. |
| c OpenAI API | median 0.25, GSD 1.7 | Paid-user compute margin about 70% in Oct 2025 (The Information via Fortune). |
| c Google / xAI / Mistral | medians 0.25 / 0.40 / 0.35, GSD 2.0 | No disclosure. A shared error term (log SD 0.4) links these with OpenAI. |
| c DeepSeek / open-weight host | medians 0.60 / 0.55, GSD 1.6 / 1.5 | Sacra estimates of 45–50% gross margin for Together and Fireworks. |

c is truncated at 1.5.

## Calibration

OpenAI's paper gives a mean of 2.9 Wh of facility electricity per ChatGPT or Codex query in July 2026. The mean is the statistic that scales to a total. Three observations enter the likelihood.

**1. Wh per dollar of OpenAI's serving compute (φ).** July energy = queries per day × 31 × 2.9 Wh ÷ (1 − API token share), divided by July inference spend. Median 300 Wh/$ (150–601).

**2. Wh per dollar of OpenAI's API revenue (κ).** The paper says API traffic is under 10% of token volume and that tokens are the main driver of energy. So API energy ≈ API token share × total energy, and κ_API = that ÷ API revenue. Median 39 Wh/$ (14–110). This is the quantity the question asks for, measured for one provider in one month. For comparison, the same energy over all OpenAI revenue is 115 Wh/$ (68–194): API revenue buys under 10% of the tokens but is roughly a fifth of revenue.

Observations 1 and 2 share the energy total, so they enter as a bivariate normal on the log scale with covariance from simulating their inputs:

| Input | Distribution | Source |
|---|---|---|
| Queries per day, July 2026 | lognormal median 4.0bn, GSD 1.3 | No 2026 count is published. Over 1bn weekly users on 31 Aug 2026 and over 900m in Feb; 2.63bn messages a day in June 2025 at about 3.6 per weekly user; OpenAI says users send 50% more after six months. |
| Sample representativeness | lognormal 1, GSD 1.15 | Energy data cover 27% of inference capacity; 0.1% query sample. |
| API share of tokens | 0.03 + 0.07 × Beta(3, 1.5) | Paper §3.4.3: "less than 10%". |
| API vs ChatGPT energy per token | lognormal 1, GSD 1.5 | Model and context mix differ; not disclosed. |
| July revenue | lognormal $3.4bn, GSD 1.12 | Run-rate above $40bn after a >20% rise in July (Bloomberg, 13 Aug); Q2 revenue $6.7bn. |
| API share of revenue | lognormal 0.22, GSD 1.35 | Third-party estimates 15–32%. |
| July inference spend | lognormal $1.3bn, GSD 1.35 | $14.1bn projected for 2026 (The Information); Q1 gross margin 39% on $5.7bn. |

**3. A physical anchor for open-weight hosts.** ML.ENERGY measured 0.15–0.31 J per output token (GPU only) for a 32B model on one B200. Scaled to facility by lognormal(2.2, GSD 1.4) and divided by a host output price of lognormal($1.0, GSD 1.6) (Together lists a 30B model at $1.50 and flash models at $0.47–0.60), this gives 133 Wh/$ (48–365) for a host model priced near $1.

Weights are the product of the three likelihood terms (importance sampling from the prior; effective sample size 188,081 of 600,000).

## What the data identify

- **Identified well: energy per dollar for OpenAI's API in July 2026**, 51 Wh/$ (24–113), and for an open-weight host, 125 Wh/$ (57–270). The interval ratio falls from about 20 to under 5.
- **Identified moderately: Wh per dollar of compute, φ**, shared across providers through the hierarchy: population posterior 294 Wh/$ (166–539) from a prior of 411 (147–1,312). The data favour the tariff-free chain B (posterior weight on chain A 0.37).
- **Not identified by the calibration: each other provider's margin.** Anthropic's c stays at its filing-based prior (0.12, 0.062–0.23); its κ narrows only through φ. Google, xAI and Mistral narrow through φ and slightly through the shared margin term (OpenAI's c moved from 0.25 to 0.20).
- **Not identified: energy by model within a provider.** Every per-model row is the provider's κ times price, widened by the model spread, the price tilt and attribution.

## Sensitivity

Share of posterior variance (log scale) removed by fixing one input at its median (`sensitivity.csv`):

| Input | Opus 5.5 | GPT-6.2 Sol | Gemini 4 Carbon | Haiku 5.5 |
|---|---:|---:|---:|---:|
| φ, Wh per dollar of compute | 33% | 9% | 32% | 23% |
| Model-level margin spread | 28% | 33% | 20% | 25% |
| Provider cost fraction c | 21% | 16% | 38% | 19% |
| Output-vs-input attribution | 9% | 10% | 6% | 8% |
| Price drift since calibration | 7% | 24% | 0% | 6% |
| Price tilt β | 3% | 0% | 2% | 14% |
| Compute share g | 0.5% | 0% | 0% | 0% |

For the calibration itself: half the uncertainty in the φ observation comes from OpenAI's July inference spend and 38% from the query count. For the κ_API observation, 41% comes from the unknown API-vs-ChatGPT energy per token, 22% from the API share of revenue, 17% from the query count and 12% from the API token share.

Moving one data input and refitting (median Wh per million output tokens, Opus 5.5 / GPT-6.2 Sol; base 637 / 667): queries 2.6bn a day 509 / 486; 6bn a day 790 / 899; API revenue share 0.15 656 / 813; 0.32 620 / 550; inference spend $1.0bn a month 719 / 707; $1.8bn 550 / 621.

Leave-one-out: with OpenAI data only, Anthropic κ is 34 (12–107) and OpenAI 54 (24–120); with the host anchor only, 34 (10–119) and 70 (18–281). The two independent sources agree on φ.

## Checks against figures not used in the fit

- OpenAI's median query is 0.33 Wh and its mean 2.9 Wh. GPT-5.6 Terra at July prices comes out at 0.30 Wh (0.09–0.99) for 500 output tokens, and 0.41 Wh (0.13–1.3) with 1,000 input tokens.
- Google's median Gemini text prompt was 0.24 Wh in May 2025. Gemini 3.8 Flash comes out at 0.18 Wh (0.034–1.0) for 500 output tokens.
- Lab GPU-only energy for a 32B open model is 42–87 Wh per million output tokens. Haiku 5.5 (25, 5–117) and GPT-6 Luna (26, 5–125) have medians below that; if they are models of that size, their values lie in the upper half of their intervals.
- Total: 4bn queries a day at 2.9 Wh is about 390 GWh in July, an average draw of about 520 MW, against 1.9 GW of total OpenAI capacity reported for the end of 2025.
