---
title: "Analysis log: OpenAI's electricity figures against the 2 December price-based estimate"
date: 2026-12-09
provenance: Research run by an OpenAI model (GPT-6.2 Sol) in a Codex-harness child thread, 9 December 2026, 22:05 to 22:14 UK time; page and package built afterwards by Claude Code (Claude Sonnet 5.5)
---

# Analysis log (house rule 19)

Every calculation tried, in order, with what it showed, whether it was kept, and whether the choice was made before or after seeing the result. Times are UK time (UTC in December).

## Choices fixed before the calculations ran

Recorded by the research run after it had read the paper, the 2 December note and the source values, before it ran the calculations below. They are exploratory assumptions motivated by the disclosed data, not a preregistered plan.

1. Recreate the 2 December lower, central and upper estimates and its coding-task extrapolation. Keep the old 500-answer-token assumption; bracket it with 250 and 1,000; compute where the central estimate equals the paper's median, 90th percentile and mean. No whole-task comparison.
2. A same-supplier cross-check: the same price-to-energy chain at GPT-5.6 Sol's July output price. Illustrative bills of 500 uncached input and 500 output tokens at five July GPT-5.6 rates, holding the paper's pooled energy fixed across prices. Keep a deliberately unmatched mean and 90th-percentile pairing visible.
3. Price the paper's median, 90th percentile and mean at the US July 2026 industrial average, with Tennessee and California (September) as illustrative low and high tariffs.
4. One generic eight-B200 server: infer the busy throughput from the median energy at 500 answer tokens, then hold it fixed across three scenarios (85/65/40% productive time, five/four/three years, $400k/$475k/$550,475.10, PUE 1.10/1.20/1.30). Busy power 80% and idle 25% of NVIDIA's maximum. A second total with Lenovo's colocation and maintenance, omitting its power line to avoid counting power twice.
5. Recompute gross margins from the Anthropic prospectus period totals; substitute only the margin into the old chain.
6. Recompute every completed local benchmark cell, keeping means per answer and ratio-of-sums per million answer tokens; exclude the archived interrupted MacBook run.

## Outcomes in run order

| Work | What it returned | Decision and timing |
|---|---|---|
| 1. Recreate the old arithmetic | Opus proxy 1.40 / 4.21 / 21.43 kWh per million answer tokens; 0.88 / 2.65 / 13.51 kWh per coding task. At 500 tokens, 2.11 Wh is 6.38 times the median, 0.78 times the 90th percentile and 0.73 times the mean. Median ratio spans 3.19 to 12.76 across 250 to 1,000 tokens. Equalities at 78, 641 and 689 tokens. | Kept, as conditional. Fixed before output. The notion of a measured whole-task ratio was discarded before computing it. |
| 2. Same-supplier comparison | GPT-5.6 Sol's $30 per million through the old chain gives 6.32 kWh per million, 9.57 times the median. Five July rates give illustrative bills of $0.00070 to $0.01750. A current API model table lacked the July model data and was dropped after inspection. | Kept as price sensitivity. Selection of July prices preceded calculation and followed the discovery of the paper's July boundary. |
| 3. Cost of electricity | At 9.77 cents per kWh: $0.0000322 / $0.000264 / $0.000283 per median / 90th percentile / mean query. Median share of the bill 0.18 to 4.61%; at the state rates 0.13 to 11.39%. The mean against the fixed bill reaches 40.48% nationally and 100.13% at the most expensive state rate and cheapest price. | Median and mean as separate outputs: fixed before calculation. After seeing the result, the mean and cheap-bill pairing was highlighted as a workload-mismatch warning, not as a finding. |
| 4. Server model | Reference case: 6,750 answer tokens per second per node while busy. Three scenarios give $0.48 / $0.92 / $2.37 per million answer tokens for hardware and power; $0.95 / $1.53 / $3.36 with colocation and maintenance. Left of an illustrative bill after the full cost: 90.4 to 97.3% at Sol's price; Luna from 30 July from −140.1 to 32.5%. | All three scenarios kept, chosen before seeing outputs. The stronger cost scope was added next to the requested one. Showing the differing Sol and Luna residuals is an illustration chosen after seeing outputs. |
| 5. Filed margin | Derived gross margin 39.52% (2025), 29.43% (nine months to September 2025), 85.52% (nine months to September 2026). Compute and infrastructure across all functions 56.58% of revenue in 2026. Substituting 85.52% into the old chain gives 3.05 kWh per million. | Kept. Company aggregates are context. A Fed staff paper's 30 to 40% was dropped from the calculation after tracing its secondary sources. A guessed in-page lookup for a commitment figure found no match; any result tied to it was excluded. |
| 6. Local benchmark | 34 valid completed samples, two per 17 cells. Short-prompt MacBook gross range 0.420 to 0.576 Wh per answer; DGX Spark 0.262 to 0.325 Wh. Stored Wh reconciled to raw joules in every row. | Kept as separate device observations. The completed-file and short-prompt criteria preceded output. |
| 7. Reproduction and an independent units check | The calculator rebuilt its results file byte for byte. An independent Decimal calculation recovered 6.38 times, 0.18%, $0.92 and 85.52%. | Kept as a check on arithmetic. No access to the underlying July telemetry. |

## Work done afterwards for the page and package (Claude Code, Claude Sonnet 5.5, 9 December from 22:43)

| Work | What it returned | Decision and timing |
|---|---|---|
| 8. Check every page number against the archived sources | Re-ran the calculator (identical to the saved results) and all 17 source hashes. Paper Table 1 and Section 4, EIA July 9.77 and September 9.52, Tennessee 6.81 and California 24.17, Lenovo $550,475.10 and the $7.54 and $2.08 hourly lines, NVIDIA 14.3 kW, the three GPT-5.6 launch prices and the 30 July update, and the nine printed values of the Anthropic statements were all found in the archived copies. The Information's archived page holds only its paywall, so its figures are not used. | Kept. Found one source inconsistency: Lenovo's worked example labels the $550,475.10 system "Config B" while its price list gives that price to the eight-B200 Config C. Said on the page. |
| 9. Rebuild the calculations as a package | `code/analyse.py` reads transcribed inputs from `data/` and writes ten tables to `expected/`; the server, margin and local tables match the research run's results to the printed precision. Added one derived number: the old chain implies electricity is 2% of price (20% cost of revenue times 10% electricity share). | The 2% comparison was added after seeing that the median-based shares span 0.18 to 4.61%. It is arithmetic on the old assumptions, and the page says it is not a validation. |
| 10. Charts | Five graphics: the headline card, the estimate against the paper, electricity share of the bill, server cost scenarios, filed margin. The share chart shows the mean-query bars (up to 40.5%) next to the median bars, labelled as not like for like. | Chosen after seeing the numbers. The mean bars were kept visible rather than hidden because dropping them would have made the "small slice" message look cleaner than the data allow. |
| 11. What to leave off the page | Cerebras 750 MW, the Fed staff paper, The Information's paywalled figures (except one sentence saying only excerpts could be read), the Altman 0.34 Wh comparison. | Chosen after reading the sources: none can be tied to a figure the page needs, and each has a boundary the paper's figures do not share. |

## Did any choice that reached the page follow the results?

Yes, four. The prominence given to the mean-and-cheap-bill pairing as a warning, the Sol-against-Luna residual spread as an illustration, the 2% implied share comparison, and the decision to draw the mean-query bars on the share chart were all made after seeing the outputs; the page says so where it uses them. The scenario axes, the 500-token anchor, the three assumed answer lengths, the three tariffs, the local-benchmark filters and the headline comparison figures were fixed before the outputs. No exclusion or parameter was changed in response to a result.
