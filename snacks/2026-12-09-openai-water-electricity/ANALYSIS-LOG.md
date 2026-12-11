---
title: "Analysis log: estimating AI models' electricity from API prices"
date: 2026-12-10
provenance: "Reframed 10 December 2026 by Claude Code (Claude Opus 5.5). The 9 December log of the earlier version follows at the end."
---

# Analysis log (house rule 19)

Every calculation tried, in order, with what it showed, whether it was kept, and whether the choice was made before or after seeing the result. Times are UK time (UTC in December).

## 10 December: the reframed question

Can the energy use of any provider's model be estimated from its API price? The chain is energy = price × (1 − gross margin) × electricity share of serving cost ÷ electricity price, set up as a Bayesian estimate: priors on each link, OpenAI's measured mean (2.9 Wh per ChatGPT or Codex query, July 2026) as calibration, Monte Carlo importance sampling for the posterior.

### Choices fixed before any model output (16:10 to 16:15)

Written into `data/priors.csv` and this section before `code/model.py` was first run.

1. **The transferable quantity is energy per dollar of revenue** (kWh per US dollar). The chain gives it directly: (1 − margin) × electricity share ÷ tariff. OpenAI's figures identify it only for ChatGPT and Codex taken together: total energy (mean Wh × queries) over their revenue. Nothing in the data identifies margin, electricity share and tariff separately; the calibration can move only their product.
2. **Priors** as in `data/priors.csv`: margin logit-normal, median 0.80 (90% 0.56 to 0.93); electricity share lognormal, median 4.5% (2% to 10%); tariff lognormal, median $0.085 per kWh ($0.055 to $0.13). The share prior was set from the eight-B200 server model of the 9 December version (3.9% to 6.5% of owned cost), lowered for cloud rental and other cost-of-revenue items; the 2 December note's 10% sits at the top.
3. **Calibration route.** Predicted mean Wh per query = generic energy per dollar × OpenAI's own factor × consumer-to-API ratio × ChatGPT/Codex revenue per query. Revenue per query = July revenue × (1 − API share) ÷ (31 × queries per day). Nuisance priors in `data/priors.csv`. The likelihood compares the predicted mean with 2.9 Wh on a log scale with standard deviation 0.1.
4. **Consumer-to-API ratio** median 2 (1 to 4): free users' energy with no revenue (press figure of about 46% of OpenAI's 2025 inference cost going to non-paying users would give 1.86 on its own) and flat-rate subscriptions. This prior was set at a time when a rough back-of-envelope of the calibration had already been done in planning (about 0.13 to 0.19 kWh per dollar for ChatGPT and Codex), so it is not blind to the data; its effect is shown in the multiverse.
5. **Queries per day** median 5 billion (3 to 8.5 billion). Set after reading the OpenAI usage paper (2.6 billion a day in July 2025, fivefold growth in the year before) and the March 2026 announcement (more than 900 million weekly users).
6. **Transfer to other models**: each model's energy per dollar = generic value × its own factor, lognormal with log standard deviation 0.4 (90% ×/÷ 1.93), the same for OpenAI's own API models.
7. **Outputs**: per model, kWh per million output tokens counting the output price only (the 2 December definition), and Wh for a reference query of 1,000 input and 500 output tokens with no caching. Prior and posterior for energy per dollar. The 2 December figure (4.21 kWh per million output tokens for Claude Opus 5.5) placed against the Opus prior and posterior.
8. **Multiverse** (alternatives chosen now): consumer-to-API ratio median 1, 2 or 3; between-model log standard deviation 0.25, 0.4 or 0.6; queries per day median 3.6, 5 or 7 billion; measurement error 0.1 or 0.25. One at a time, reporting the Opus posterior.
9. **Sanity bound** (not in the likelihood): OpenAI's CFO gave about 1.9 GW of compute and more than $20 billion of annualised revenue for 2025; running 1.9 GW all year would be about 0.83 kWh per dollar for everything, training included. ChatGPT/Codex energy per dollar should come out well below that.
10. Seeded Monte Carlo, 400,000 draws, Python standard library only.

### Outcomes in run order

| Work | What it returned | Decision and timing |
|---|---|---|
| 1. First run of `code/model.py` (16:10) | Energy per dollar of API revenue: prior median 0.104 kWh per dollar (90% 0.027 to 0.358, a 13-fold spread); posterior median 0.0995 (0.042 to 0.232, 5.5-fold). Effective sample size 53,578 of 400,000. Claude Opus 5.5: prior 2.06 kWh per million output tokens (0.46 to 8.42), posterior 1.99 (0.68 to 5.81). The 2 December figure of 4.21 sits at the 79th percentile of the prior and the 88th of the posterior. ChatGPT/Codex energy per dollar, posterior 0.19 (0.11 to 0.34), well under the 0.83 capacity bound. | Kept as the result. All settings were the ones fixed above; nothing was changed after seeing the output. |
| 2. Comparison with two independent models (16:17 to 16:20) | Read the Claude Fable 5.2 and GPT-6.2 Astra models only after this model's outputs were written and committed to the expected tables. Opus 5.5 median kWh per million output tokens: this model 1.99, Fable 0.637, Astra 2.21. Gap with Fable traced to two links: electricity per dollar of serving cost (Fable about 290 Wh per dollar, this model's prior about 515) and Anthropic's own margin (Fable 0.12 cost share from the filing, this model 0.20 generic). Astra's centre matches; its intervals are wider because of a factor-6 consumer-to-API allowance and provider and model factors of 3 and 4. | Kept as a comparison table and chart, not averaged. This model was not changed after seeing the other two. |
| 1b. Multiverse (same run as 1) | Opus posterior median 1.59 to 2.97 kWh per million across the alternatives; the consumer-to-API ratio (median 1 or 3) and the queries per day (3.6 or 7 billion) move it most; the between-model spread changes the width, not the centre; doubling the measurement error changes almost nothing. | Kept; the alternatives were chosen before the run. |


## 9 December version (superseded)


# Analysis log (house rule 19)

Every calculation tried, in order, with what it showed, whether it was kept, and whether the choice was made before or after seeing the result. Times are UK time (UTC in December).

## Choices fixed before the calculations ran

Recorded by the research run after it had read the paper, the 2 December note and the source values, before it ran the calculations below. They are exploratory assumptions motivated by the disclosed data, not a preregistered plan.

1. Recreate the 2 December lower, central and upper estimates and its coding-task extrapolation. Keep the old 500-answer-token assumption; bracket it with 250 and 1,000; compute where the central estimate equals the paper's median, 90th percentile and mean. No whole-task comparison.
2. A same-supplier cross-check: the same price-to-energy chain at GPT-5.6 Sol's July output price. Illustrative bills of 500 uncached input and 500 output tokens at five July GPT-5.6 rates, holding the paper's pooled energy fixed across prices. Keep a deliberately unmatched mean and 90th-percentile pairing visible.
3. Price the paper's median, 90th percentile and mean at the US July 2026 industrial average, with Tennessee and California (September) as illustrative low and high tariffs.
4. One generic eight-B200 server: infer the busy throughput from the median energy at 500 answer tokens, then hold it fixed across three scenarios (85/65/40% productive time, five/four/three years, $400k/$475k/$550,475.10, PUE 1.10/1.20/1.30). Busy power 80% and idle 25% of NVIDIA's maximum. A second total with Lenovo's colocation and maintenance, omitting its power line to avoid counting power twice.
5. Recompute gross margins from the Anthropic prospectus period totals; substitute only the margin into the old chain.
6. Recompute every completed local benchmark cell, keeping means per answer and ratio-of-sums per million answer tokens; exclude the archived interrupted laptop run.

## Outcomes in run order

| Work | What it returned | Decision and timing |
|---|---|---|
| 1. Recreate the old arithmetic | Opus proxy 1.40 / 4.21 / 21.43 kWh per million answer tokens; 0.88 / 2.65 / 13.51 kWh per coding task. At 500 tokens, 2.11 Wh is 6.38 times the median, 0.78 times the 90th percentile and 0.73 times the mean. Median ratio spans 3.19 to 12.76 across 250 to 1,000 tokens. Equalities at 78, 641 and 689 tokens. | Kept, as conditional. Fixed before output. The notion of a measured whole-task ratio was discarded before computing it. |
| 2. Same-supplier comparison | GPT-5.6 Sol's $30 per million through the old chain gives 6.32 kWh per million, 9.57 times the median. Five July rates give illustrative bills of $0.00070 to $0.01750. A current API model table lacked the July model data and was dropped after inspection. | Kept as price sensitivity. Selection of July prices preceded calculation and followed the discovery of the paper's July boundary. |
| 3. Cost of electricity | At 9.77 cents per kWh: $0.0000322 / $0.000264 / $0.000283 per median / 90th percentile / mean query. Median share of the bill 0.18 to 4.61%; at the state rates 0.13 to 11.39%. The mean against the fixed bill reaches 40.48% nationally and 100.13% at the most expensive state rate and cheapest price. | Median and mean as separate outputs: fixed before calculation. After seeing the result, the mean and cheap-bill pairing was highlighted as a workload-mismatch warning, not as a finding. |
| 4. Server model | Reference case: 6,750 answer tokens per second per node while busy. Three scenarios give $0.48 / $0.92 / $2.37 per million answer tokens for hardware and power; $0.95 / $1.53 / $3.36 with colocation and maintenance. Left of an illustrative bill after the full cost: 90.4 to 97.3% at Sol's price; Luna from 30 July from −140.1 to 32.5%. | All three scenarios kept, chosen before seeing outputs. The stronger cost scope was added next to the requested one. Showing the differing Sol and Luna residuals is an illustration chosen after seeing outputs. |
| 5. Filed margin | Derived gross margin 39.52% (2025), 29.43% (nine months to September 2025), 85.52% (nine months to September 2026). Compute and infrastructure across all functions 56.58% of revenue in 2026. Substituting 85.52% into the old chain gives 3.05 kWh per million. | Kept. Company aggregates are context. A Fed staff paper's 30 to 40% was dropped from the calculation after tracing its secondary sources. A guessed in-page lookup for a commitment figure found no match; any result tied to it was excluded. |
| 6. Local benchmark | 34 valid completed samples, two per 17 cells. Short-prompt laptop gross range 0.420 to 0.576 Wh per answer; DGX Spark 0.262 to 0.325 Wh. Stored Wh reconciled to raw joules in every row. | Kept as separate device observations. The completed-file and short-prompt criteria preceded output. |
| 7. Reproduction and an independent units check | The calculator rebuilt its results file byte for byte. An independent Decimal calculation recovered 6.38 times, 0.18%, $0.92 and 85.52%. | Kept as a check on arithmetic. No access to the underlying July telemetry. |

## Work done afterwards for the page and package (Claude Code, Claude Sonnet 5.5, 9 December from 22:43)

| Work | What it returned | Decision and timing |
|---|---|---|
| 8. Check every page number against the archived sources | Re-ran the calculator (identical to the saved results) and all 17 source hashes. Paper Table 1 and Section 4, EIA July 9.77 and September 9.52, Tennessee 6.81 and California 24.17, Lenovo $550,475.10 and the $7.54 and $2.08 hourly lines, NVIDIA 14.3 kW, the three GPT-5.6 launch prices and the 30 July update, and the nine printed values of the Anthropic statements were all found in the archived copies. The Information's archived page holds only its paywall, so its figures are not used. | Kept. Found one source inconsistency: Lenovo's worked example labels the $550,475.10 system "Config B" while its price list gives that price to the eight-B200 Config C. Recorded in `DATA-SOURCES.md`; the page uses the figures as the eight-B200 case. |
| 9. Rebuild the calculations as a package | `code/analyse.py` reads transcribed inputs from `data/` and writes ten tables to `expected/`; the server, margin and local tables match the research run's results to the printed precision. Added one derived number: the old chain implies electricity is 2% of price (20% cost of revenue times 10% electricity share). | The 2% comparison was added after seeing that the median-based shares span 0.18 to 4.61%. It is arithmetic on the old assumptions, and the page now says it compares two different denominators and validates nothing. |
| 10. Charts | Five graphics: the headline card, the estimate against the paper, electricity share of the bill, server cost scenarios, filed margin. The share chart shows the mean-query bars (up to 40.5%) next to the median bars, labelled in the first draft as not like for like; after the independent review the page and chart present them as a fixed-bill sensitivity, because nothing in the paper shows that heavy queries pay larger bills. | Chosen after seeing the numbers. The mean bars were kept visible rather than hidden because dropping them would have made the "small slice" message look cleaner than the data allow. |
| 11. What to leave off the page | Cerebras 750 MW, the Fed staff paper, The Information's paywalled figures (except one sentence saying only excerpts could be read), the Altman 0.34 Wh comparison. | Chosen after reading the sources: none can be tied to a figure the page needs, and each has a boundary the paper's figures do not share. |

## Did any choice that reached the page follow the results?

Yes, four. The prominence given to the mean-and-cheap-bill pairing as a warning, the Sol-against-Luna residual spread as an illustration, the 2% implied share comparison, and the decision to draw the mean-query bars on the share chart were all made after seeing the outputs; the methods section of the page says so. The record does not give independent timestamps for these choices, so their order relative to individual outputs is unclear from the record. The scenario axes, the 500-token anchor, the three assumed answer lengths, the three tariffs, the local-benchmark filters and the headline comparison figures were fixed before the outputs. No parameter was changed in response to a result. One interrupted laptop benchmark run was excluded by a completion rule fixed before the results (the longer valid runs are reported in `local-benchmark.csv`).

## After the independent review (Claude Code, Claude Sonnet 5.5, 9 December)

An independent reviewer (Codex, GPT-6.2 Sol) found seven blockers and seventeen should-fix items in the first draft. Changes that followed: the break-even lengths are described as approximate and the whole-token range is 79 to 688; the mean-query share is described as a conditional calculation, not an overstatement; the two filing locators were corrected (revenue and all-functions compute and infrastructure on p. F-8, cost of revenue in Note 8 on p. F-41); the Anthropic chart now says the margin is calculated from filed figures and the 2026 period is unaudited; unit conversions were added to the calculation notes; the claim that every ratio depends on answer length was narrowed. Not done: legend-selection on the single-series charts (the specs carry tooltips, PNG and CSV), and splitting the headline card's supporting CSV rows from its exact card values.

## 10 December, evening: fourth model, council and revision

| Work | What it returned | Decision and timing |
|---|---|---|
| Gemini 4 Carbon independent model (19:31 to 19:46, blind to the other three) | 88 Wh per dollar (57 to 137); Opus 5.5 2.18 kWh per million output tokens (1.24 to 3.83); Wh per dollar by token type (output 107, uncached input 64, cache write 56, cached read 16 direct, 36.6 with long-context attention); the 93-call session 1.02 kWh flat, 0.59 kWh by token type | Kept as the fourth estimate; Carbon's own log records its priors as fixed at 19:38 before its run at 19:41 |
| Council round 1 (19:47 to 20:01) | Positions: Wh per dollar 70 / 73 / 50 (Astra / Carbon / Fable); Opus output-only 1.2 / 1.6 / 1.0 kWh | Judgement over the four estimates; no new runs |
| Council round 2 (20:04 to 20:19) | Converged: 65 / 65 / 60 Wh per dollar; Opus 1.2 / 1.4 / 1.1; session 0.44 / 0.51 / 0.32 kWh | Same |
| Synthesis (20:25) | Adopted: 65 (22 to 170) Wh per dollar; Anthropic 45, OpenAI 65; Opus 1.2 (0.35 to 4.5) and 2.6 (0.8 to 9) kWh per million output tokens; agent call 2.5 Wh (0.7 to 9); session 0.4 kWh (0.1 to 1.5) | Adopted by Dominik for the page at 22:47; all made after seeing the four estimates, by design |
| `code/council.py`: the session by token type (22:55 onwards) | 455 Wh at the council's rates; 1,157 Wh at the first estimate's flat 99.5 Wh per dollar (2.5 times); 523 Wh at a flat 45 | Kept. The 60 Wh per output dollar is derived from the adopted 1.2 kWh; chosen before computing |
| Everyday units | Mug of tea 26 Wh (UK Tea and Infusions Association); a minute of streaming video 1.28 Wh (IEA). A 25 Wh toast slice proposed in the council was not found on its cited page and was dropped | Unit choice by Dominik before the conversion; conversions made afterwards |
| Headline equivalents (11 Dec, 01:50) | At Dominik's request each headline figure also in mugs of tea and minutes of streaming: 65 Wh per dollar = 2.5 mugs, 51 minutes; 1.2 kWh per million output tokens = 46 mugs, 16 hours; agent call = 1/10 mug, 2 minutes. Toast slice about 21 Wh (1,000 W, 2.5 minutes for two slices, time assumed) added as context only | Kept. Conversions only; no figure chosen after seeing a result |
| Charts dropped | The reference-query chart (1,000 input + 500 output tokens) of the first estimate | Dropped after the council: an agent call and a measured query compare better |

**Did any choice that reached the page follow the results?** Yes, by design: the council's figures were set after seeing all four estimates, and the page says so. The token-type rates and the session calculation follow the council's figures without further choices. The reference-query chart was dropped after the council's figures were known.

## 11 December, afternoon: a cross-check from the cost side (`code/cost_check.py`)

Requested by Dominik at 15:50 with his own back-of-envelope (about 10 kW per 8-GPU node, about $1 an hour of electricity against $16 to $25 an hour of rental, 50% margin, so more than 200 Wh per dollar). Built without the council's figures or the priors in `data/priors.csv`; the inputs come from `data/cost-sources.csv`, gathered 15:52 to 15:57 UK time by two sourcing subagents.

| Work | What it returned | Decision and timing |
|---|---|---|
| Model form: Wh per revenue dollar = rated kW per GPU × average draw share × PUE × (1 − gross margin) / cost per GPU-hour | Electricity price cancels out; it only sets electricity's share of the bill | Chosen before any numbers were run |
| Input ranges (`data/cost-inputs.csv`), first set | Cost per GPU-hour 4 (2 to 8) dollars | Set after the sources were read, before the first run |
| First run | 129 / 77 / 37 Wh per dollar at 50% / 70% / 85.5% margin | Seen |
| Cost per GPU-hour high end widened from 8 to 10 dollars | 128 (48–327) / 77 (28–202) / 37 (13–99) | Changed after the first run, on reading the on-demand prices (CoreWeave B200 14.38, GB200 13.77 per GPU-hour) that the first range left out; medians unchanged, intervals wider |
| Average draw share 0.6 (0.4 to 0.85) | One of the two largest drivers (54 to 114 at the 70% margin) | Judgement step: no published average for inference; set before the first run |
| Margin as three scenarios, not one distribution | 50% (Dominik's figure), 70% (OpenAI compute margin as reported), 85.5% (Anthropic's filed nine-month figure) | Chosen before running, so the reader can see that the margin carries the answer |
| Dominik's envelope recomputed (`expected/cost-check-envelope.csv`) | 200 to 312 Wh per dollar; electricity 3.9% to 6.1% of rent | Kept as stated; the difference comes from full rated draw, $2 to $3 per GPU-hour and the 50% margin |
| Cost lines for 85.5 kWh (`expected/cost-check-week-cost.csv`) | £22.50 at 26.32p; £27.95 at 32.69p; $8.35 at 9.77 cents; $5.49 to $9.83 at PPA prices | Rates chosen before computing; the Amazon–Talen deal has no published price per MWh and is not used |

**Did any choice that reached the page follow the results?** One: the high end of the cost per GPU-hour was widened after the first run. It changed the intervals, not the medians, and the page gives the final range.
