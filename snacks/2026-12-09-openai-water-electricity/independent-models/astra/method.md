---
title: Electricity inferred from API prices
audience: research agents
as_of: 2026-12-10
currency: USD
seed: 20261210
---
# Estimate to carry forward

**110 Wh per dollar of standard API list-price revenue**, with a central 50% interval of **66–184** and a central 90% interval of **31–382**. This is the modelled centre across providers on a logarithmic scale. A market-wide revenue-weighted mean would require sales weights. For OpenAI's own provider-level coefficient the estimate is **136 Wh/$** (central 50% **79–237**, central 90% **36–525**). An individual model has a wider range.

| Quantity | Prior median | Prior 50% | Prior 90% | Posterior median | Posterior 50% | Posterior 90% |
|---|---:|---:|---:|---:|---:|---:|
| Reference Wh/$ | 73 | 39–136 | 16–329 | 110 | 66–184 | 31–382 |
| OpenAI Wh/$ | 73 | 34–157 | 11–473 | 136 | 79–237 | 36–525 |

Calibration moves both centres up. The reference 90% interval's high/low ratio falls from 20.8 to 12.2. Its absolute width increases from 313 to 351 Wh/$. Treat the prior column as the result when the consumer-to-API mapping is given no evidential weight.

| Model | USD per million tokens, input / output | Wh per million billed output, output component only (90%) | Wh per reference query, 500 input + 500 billed output (90%) |
|---|---:|---:|---:|
| GPT-5.6 Sol | 5 / 30 | 4,100 (590–28,200) | 2.39 (0.35–16.47) |
| Claude Opus 5.5 | 4 / 20 | 2,210 (250–19,200) | 1.32 (0.15–11.50) |
| Gemini 4 Carbon | 4 / 20 | 2,190 (250–19,100) | 1.31 (0.15–11.46) |
| GPT-5.6 Luna | 0.20 / 1.20 | 163 (24–1,130) | 0.095 (0.014–0.659) |
| Claude Haiku 5.5 | 0.10 / 0.50 | 55 (6.3–478) | 0.033 (0.0038–0.287) |

Opus and Carbon have identical prices and exchangeable priors. Round both to **2,200 Wh per million** or **1.3 Wh per reference query**. Their small numerical difference is sampling noise. See results.csv for all 13 models, both stages, 50% and 90% intervals and both query definitions.

## Estimands and prices

K denotes facility Wh per USD of revenue on an ordinary short-context API text request billed at its published rate. Given dollar prices per million tokens P_in and P_out, a draw for one million output tokens' allocated share is K × P_out. A whole query with I uncached prompt tokens and O billed output tokens uses K × (I × P_in + O × P_out) / 1,000,000. The same K applies to both components. This allocation by relative price is a modelling choice. The July study apportions GPU energy within an engine-hour by active tokens; it does not measure a universal prefill/decode split. The CSV includes both 500-output-only Wh and 500-input-plus-500-output Wh to support either display. For electricity per million output *including the matching prompts*, use the column ending in “with_equal_input”. The limits describe uncertainty about a reference workload's allocated energy, not the distribution of random query lengths. A 500-token visible answer can have additional billed reasoning tokens.

Prices are the 10 December snapshot on the vendors' standard schedules. DeepSeek uses peak cache-miss pricing. Its off-peak rates are half the peak rates on the same model, so price alone would halve the energy estimate without evidence of a corresponding physical change. No tools, batch, cache or long-context surcharges enter the reference bill. [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing) · [GPT-5.6 Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol) · [Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra) · [Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna) · [GPT-6.2 pricing](https://developers.openai.com/api/docs/pricing) · [Gemini Standard pricing](https://aistudio.google.com/docs/pricing) · [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing/)

## Structural prior

A “factor F” denotes a lognormal distribution with median m and 5th/95th percentiles m/F and m×F. All ranges and distribution widths here are judgements unless a source is explicitly identified as measuring them.

| Variable | Distribution | Basis |
|---|---|---|
| Serving cost / sales | Median 4,812/33,242 = 0.14476, factor 3.5 | Anthropic's nine-month interim company accounts to September 2026 report cost of revenue and revenue in USD millions. The width allows the reference business to differ materially. Cost/revenue can exceed 1. |
| Power spending / non-power serving cost at reference tariff | Median 0.05/0.95, factor 2.5 | The preceding eight-B200 scenarios gave 3.9–6.5% of all included costs for power and 7–9% of hardware-plus-power. Set 5% as the reference share of all costs. The wider prior admits leasing, idle capacity, colocation terms and different hardware. |
| Facility electricity tariff | Triangular in log price with endpoints 6.81, 24.17 and modal 9.77 US cents/kWh | July US national industrial average and illustrative September Tennessee/California rates. The endpoints are scenario limits. |
| Provider effect on K | Median 1, factor 3 | Differences in amortisation, fleet utilisation, accelerator mix, procurement, utilisation of free capacity and pricing. Shared by a provider's models. |
| Model effect on K | Median 1, factor 4 | Deviations from proportional pricing due to architecture, utilisation and commercial pricing. Independent across models, conditional on provider. No per-model meter fitted these factors. |

The SEC states that customer-serving compute and infrastructure account for substantially all cost of revenue. A provider may allocate free workloads to other expense lines. The nine-month period in 2025 also gives a much higher cost share, 1,796/2,545. The prior adopts the latest interim figure as its centre. The earlier server example fixed nominal throughput to an OpenAI median, but hourly cost shares cancel throughput algebraically. We use only those shares. [Anthropic final prospectus, F-8 and Note 8](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) · [Lenovo B200 cost study](https://lenovopress.lenovo.com/lp2368-on-premise-vs-cloud-generative-ai-total-cost-of-ownership-2026-edition) · [NVIDIA B200 power specification](https://docs.nvidia.com/dgx/dgxb200-user-guide/introduction-to-dgxb200.html) · [EIA national rates](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_03) · [EIA state rates](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_06_a)

With non-electricity cost normalised to $1, let A be power/non-power spending at the reference tariff t₀ = $0.0977/kWh. Facility consumption is h = A/t₀ kWh. The same equipment incurs total cost 1 + h×t at actual tariff t. If C is serving cost/revenue, K = 1,000 × C × h/(1 + h×t). This preserves the dependence between the electricity share and tariff. Sampling them independently would make the same server draw more electricity merely because the local price fell. The server's facility power already contains PUE, so applying PUE again would count cooling overhead twice.

## Evidence and calibration

1. **Metered product energy.** OpenAI's July 2026 mean was 2.9 Wh per ChatGPT/Codex interaction, median 0.33 and 90th percentile 2.7. The sample covers text, images and audio and may include multiple internal inference calls. The paper includes allocated idle and facility overhead, excludes API traffic, and upweights underrepresented Codex traffic. Aggregate energy equals count × arithmetic mean. Use a factor 1.15 as an assumed uncertainty allowance on the mean, not as the paper's reported sampling interval. [OpenAI, Table 1 and §§3–4](https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf)
2. **July revenue proxy.** March revenue was about $2bn/month. SoftBank reported OpenAI's September annualised revenue at about $50bn and growth of more than 70% from July. Exactly 70% would imply $29.4bn at the earlier endpoint. Use uniform $24–30bn annualised as a July working range. SoftBank's finance presentation places the enterprise share near half in June. Set the consumer share to triangular (0.40, 0.50, 0.60). These are proxy distributions for the month, not a July income statement. [OpenAI March disclosure](https://openai.com/index/accelerating-the-next-phase-ai/) · [SoftBank investor briefing, Finance 5 and SVF 2](https://group.softbank/system/files/pdf/ir/presentations/2026/investor-presentation_q2fy2026_01_en.pdf)
3. **Message denominator.** OpenAI reported more than 2.5bn messages/day and 700m weekly active users in July 2025. The ratio of these rounded figures gives approximately 3.57 messages/day per weekly active user. Apply it to a uniform 0.90–1.00bn working range for July 2026, bracketed approximately by March (>900m weekly) and August (>1bn weekly). The 31 July post says “active” without specifying weekly. Allow a factor 2 in the intensity across dates and populations. The rise in individual usage with account age does not directly measure the year-on-year change in the aggregate. Signals v3 releases shares/ranks from a fixed-size monthly sample and excludes Codex. [OpenAI usage paper, conclusion](https://cdn.openai.com/pdf/a253471f-8260-40c6-a2cc-aa93fe9f142e/economic-research-chatgpt-usage-paper.pdf) · [March weekly count](https://openai.com/index/accelerating-the-next-phase-ai/) · [July statement](https://openai.com/index/building-abundant-intelligence/) · [August weekly count](https://openai.com/index/expanding-access-to-ai-with-chatgpt-ads/) · [Signals data dictionary](https://cdn.openai.com/signals/data-dictionary.pdf)
4. **Unobserved product-to-API mapping.** Annual consumer revenue divided by annualised consumer messages gives a central proxy of $0.0109/message before rate drift. Dividing the pooled 2.9 Wh by this proxy gives 267 Wh per *proxy* dollar. Several quantities are missing: consumer-only mean Wh, business and Codex query/revenue shares, free-tier subsidy and the API bill that the pooled traces would have incurred. Model their combined effect with a median-one factor 6 mapping from proxy Wh/$ to OpenAI API Wh/$. A factor of six is an explicit tolerance for lack of identification. The sensitivity table varies it. Neither the API token rate in OpenAI's March press release nor private invoice data enter the estimate.
5. **Update.** Importance-sample the structural prior. For each draw, let K_O = K × OpenAI provider effect and b = consumer USD/message at baseline intensity. For observed log mean, likelihood ∝ exp{−[log(K_O) − log(2.9/b)]²/(2s²)} with s² = [log(6)² + log(2)² + log(1.15)²]/1.64485². This integrates the three independent lognormal errors. The mapping alone supplies about 86% of that log-error variance. Before pooling with costs, the signal including all three errors has median 268 and central 90% interval 38–1,847 Wh/$. Of 400,000 prior draws, the importance weights have effective sample size about 283,400. Weighted quantiles give the fleet estimates. Joint posterior draws preserve correlations for pairwise comparisons.

**What is identified.** The study identifies allocated Wh per sampled product interaction. Matched product revenue and interaction totals would identify aggregate energy per product revenue dollar. The available proxies support a conditional update to OpenAI's API coefficient. They cannot distinguish an API coefficient twice as high from a product-to-API conversion twice as high. There is no observation of either electricity per model or the allocation to input, output, cached, reasoning and hidden calls. The transfer and price-proportionality assumptions produce those rows.

## Sensitivity and comparisons

| Change, one at a time | Reference Wh/$ median (90%) | OpenAI Wh/$ median (90%) |
|---|---:|---:|
| No product-to-API calibration | 73 (16–329) | 73 (11–473) |
| Base case | 110 (31–382) | 136 (36–525) |
| Centre the mapping at one third | 78 (22–271) | 80 (21–308) |
| Centre the mapping at three | 156 (45–540) | 233 (60–888) |
| Narrow its 90% factor to 2 | 141 (49–406) | 200 (82–486) |
| Widen its 90% factor to 20 | 92 (23–360) | 103 (21–512) |
| July total revenue at $40bn annualised | 97 (28–337) | 113 (29–434) |
| Double the historical messages per weekly user | 137 (39–477) | 191 (50–733) |

Before calibration the cost/revenue ratio drives about **68%** of variance in log reference Wh/$, reference electricity odds about **32%**, and tariff alone **0.06%**. These are total effects obtained by independently permuting one input, measuring mean squared change in log K and dividing by twice its variance. At the Opus model level **41%** of posterior log variance comes from the assumed model spread, **26%** from between-provider differences, and **33%** from the common coefficient. Doubling the model log standard deviation expands Opus to about **87–55,800 Wh per million output** at essentially the same median.

Under proportional pricing, the paired GPT-5.6 Sol/Opus output-energy ratio is **1.86** (90% **0.16–21.8**), with **66%** of draws above 1. Opus/Haiku is **40** (90% **5.6–285**), with **99.9%** above 1. These probabilities depend on the assumed relative prices tracking relative energy. A square-root price response, joined to the baseline at $12/M output, changes medians for Sol, Opus and Haiku from **4,092 / 2,208 / 55** to **2,588 / 1,710 / 270 Wh/M**. The within-Anthropic ratio falls from 40 to about 6.3. This is a separate structural sensitivity outside the reported intervals. The data do not estimate that slope.

## Independent physical comparison

DeepSeek reports 226.75 eight-H800 nodes occupied on average over 24 hours in February 2025, with 608bn input tokens (342bn cache hits), 168bn output tokens, and $562,027 if the entire workload had been billed at R1 list prices. Its ledger includes the web, app and API. For each average **1 kW of facility electricity per occupied node**, this is **9.68 Wh per hypothetical R1-price dollar** or **32.39 Wh per million output inclusive of the actual input mix**. At illustrative 4, 8 and 12 kW the corresponding pairs are 39/130, 77/259 and 116/389. This provides an independently constructed order-of-magnitude comparison using actual production volume. Node power and receipts were not metered in the disclosure, the workload used older V3/R1 models, and its input mix differs from the reference query. It has zero weight in the posterior. [DeepSeek serving ledger, Cost and Profit Margins](https://github.com/deepseek-ai/open-infra-index/blob/main/202502OpenSourceWeek/day_6_one_more_thing_deepseekV3R1_inference_system_overview.md)

## Reproduction

Run `/opt/anaconda3/bin/python3 model.py` from this directory, or any Python with NumPy. Tested on Python 3.11.7 and NumPy 2.2.6. All numerical inputs are in model.py. It regenerates results.csv and prints the fleet quantiles, comparison probabilities, sensitivities and the independent production check. Quantile suffixes 05/25/50/75/95 denote equal-tail percentiles. Results are seeded simulation outputs. For display, round to two significant digits. The query ledger records this instance's web searches and source lookups. The earlier source package is in the sibling scratch directory 2026-12-09-openai-water-electricity.

The external query audit covers 15 searches and 36 source lookups. One search used a recalled year and chip name to find DeepSeek's ledger. Its quantities were read afresh from the ledger and used only in the independent physical comparison. No calibrated estimate uses a guessed result as an input.
