# Analysis log: electricity from API prices (Fable run)

Independent run by Claude Fable 5.2, 10 Dec 2026 (Thu). Times are UK local. Nothing from the other two runs (Opus, Astra) was seen.

## 16:06 Before any new search or calculation

Read: the 9 Dec scratch README, the draft snack page, the 2 Dec `numbers.csv` and `sources.md`, and the paper text extract. From these I already know the paper's Table 1 (median 0.33, p90 2.7, mean 2.9 Wh facility), that API is excluded and is "<10% of total token volume", the 27% March→July fall in mean energy per query, Anthropic 85.52%, EIA tariffs, rental prices per GPU-hour (Lambda, Together), the 2 Dec price list, and owner TCO electricity shares (9–12%). I do not yet know OpenAI's query volume, revenue or compute spend for 2026.

Choices fixed now, before calibration data are fetched:

1. **Identified quantity.** κ = facility Wh per US dollar of list-price API revenue. Energy for any model or request = κ × its list-price bill. "Wh per million output tokens" = κ × output price. "Wh per 500-token answer" = κ × 500 × output price ÷ 1e6 (output only, so the three runs are comparable); a second column adds an uncached prompt.
2. **Factorisation.** κ = c × g × φ, where c = cost of revenue ÷ revenue (1 − gross margin), g = compute share of cost of revenue, φ = facility Wh per dollar of serving compute. φ is the physical link (a GPU-hour has a rental price and a power draw); c is commercial and varies by provider, product and model. Software efficiency gains lower cost and energy per token together, so φ should be stable over months while Wh per token is not.
3. **Prior for φ: mixture of two chains, equal weight**, to carry model uncertainty:
   - A (the brief's chain): φ = s ÷ tariff; s = electricity share of serving compute cost, lognormal median 5%, GSD 1.8 (rented on-demand B200 at $7.7–9.9 per GPU-hour gives ~2–3%; owner TCO models give 7–12%; long contracts in between); tariff lognormal median 9 c/kWh, GSD 1.35 (EIA industrial 9.77 c in July, states 6.8–24 c).
   - B (tariff-free): φ = load × PUE × kW per GPU ÷ dollars per GPU-hour actually paid. kW per GPU incl. host 1.3–1.8 (H100 to B200 servers); load factor Beta centred 0.65; PUE lognormal median 1.15; effective price per GPU-hour lognormal median $3.5, GSD 1.6 (list on-demand $4.6–9.9; large committed contracts are well below list). If a dollars-per-GW-year contract figure turns up in search it replaces the per-GPU-hour guess in this chain; decide when seen and log it.
4. **Prior for c (cost fraction of API revenue).** Anthropic: lognormal median 0.12, GSD 1.5 (company-wide 14.48%; subscriptions said to be more compute-heavy than API). OpenAI API: median 0.25, GSD 1.7 (paid-user compute margin 70% in Oct 2025; API unknown). Google, others: median 0.25, GSD 2.0. Open-weight hosts (Together, DeepSeek): median 0.55, GSD 1.5 (Sacra ~45–50% gross margin incl. other lines). Truncate c at 1.5 (selling below cost is possible).
5. **g** ~ Beta(18, 2) (mean 0.9; "substantially all" at Anthropic).
6. **Calibration plan.** Total July 2026 energy for ChatGPT + Codex = queries × 2.9 Wh (mean, the right statistic for a total). Divide by (i) OpenAI's inference compute spend at the July run-rate → an observation of φ for OpenAI, the main update; (ii) revenue → blended κ for OpenAI including free users, used to update OpenAI's company-wide c only, not other providers. Observation error is built from the uncertainty of each input (query count, spend, API share adjustment 3–10%, 27%-coverage sample representativeness GSD 1.15).
7. **Transfer.** Hierarchy on log φ: population mean μ, provider offsets with SD τ, τ half-normal(0.4); OpenAI's observation informs μ through its own offset. Google owns its chips (no cloud margin in cost), so its φ offset gets an additional shift lognormal median 1.5, GSD 1.4. Within a provider, model-level c varies: GSD 1.6. Output-price vs input-price cross-subsidy when attributing energy to output tokens: GSD 1.3.
8. **Out-of-sample check, not used in fitting:** Google's own median Gemini prompt (0.24 Wh, May 2025) and Mistral, compared with the posterior for cheap models.
9. Monte Carlo with seeded numpy, 400k draws, importance weights from the likelihood; report median, 50% and 90% intervals, prior and posterior, plus effective sample size.

## 16:11 After the data searches, before any model output

What came back (all in `queries.jsonl`): no July 2026 query count; weekly users >900m (Feb) and >1bn (31 Aug); 2.63bn daily messages in June 2025. Revenue Q1 $5.7bn, Q2 $6.7bn, run-rate >$40bn after a >20% rise in July. Inference spend $8.4bn in 2025, $14.1bn projected for 2026; gross margin 39% in Q1. API share of revenue 15–32% in third-party estimates. Oracle contract about $13bn per GW-year. Current list prices fetched from six provider pages.

Changes to the plan, made now, with no model run yet:

1. **A second, more direct calibration datum** (new). The paper says API is under 10% of token volume and that tokens are the main driver of energy. With API revenue, that gives energy per dollar of OpenAI API revenue directly: κ_API = a × E_total × m ÷ R_API, where a is the API token share, m an API-vs-ChatGPT energy-per-token ratio, R_API July API revenue. This is the quantity we want, so it enters the likelihood alongside φ. The two observations share E_total, so they are entered as a bivariate normal on the log scale with the covariance taken from simulation of their inputs.
2. **Inputs for the observations** (fixed now): daily queries lognormal median 4.0bn, GSD 1.3 (about 1bn weekly users × 3.6–5 messages each per day; June 2025 ratio was about 3.6); sample representativeness GSD 1.15; a = 0.03 + 0.07 × Beta(3, 1.5) (the paper says "less than 10%"; a much smaller share would probably have been stated as such); m lognormal median 1, GSD 1.5; July revenue lognormal median $3.4bn, GSD 1.12; API share of revenue lognormal median 0.22, GSD 1.35; July inference spend lognormal median $1.3bn, GSD 1.35 (above the $14.1bn ÷ 12 projection because revenue ran far ahead of the plan that projection belonged to; Q1 cost of revenue was about $1.2bn a month including the Microsoft revenue share).
3. **Chain B price per GPU-hour** stays at median $3.5, GSD 1.6. The Oracle figure works out at roughly $2.7–3.3 per B200-class GPU-hour, inside the prior; no change.
4. **Third datum, a physical anchor for open-weight hosts** (new). ML.ENERGY measured 0.15–0.31 J per output token (GPU only) for a 32B dense model on one B200; Together sells a 30B model at $1.50 per million output tokens and similar "flash" models at $0.47–0.60. Facility multiplier over lab GPU energy lognormal median 2.2, GSD 1.4 (Google's own ratio of total to active-accelerator energy is 1.72; production utilisation is below a tuned benchmark). Observed κ_host ≈ 128 Wh per dollar, GSD about 1.95. It enters as a likelihood term for hosts' κ.
5. **Price tilt** (new). Applying one κ to a $0.25 model gives energy below the measured GPU-only energy of mid-size open models, so cost fraction must rise as price falls. Added: log c for a model = provider level + β × ln(output price ÷ $10), β ~ Normal(−0.15, 0.15). The provider-level figure is read as applying at a $10 reference price.
6. **Shared margin error.** A common factor (SD 0.4 on the log scale) on c for labs with no filed margin (OpenAI, Google, xAI, Mistral), so that what OpenAI's data say about API margins moves the others a little. Anthropic is anchored by its filing and stays independent.
7. **Price drift since the calibration month.** OpenAI's κ is identified at July prices. Current GPT-6 list prices are far below July GPT-5.6 prices, so current OpenAI rows get a factor lognormal median 1.3, GSD 1.5; Anthropic rows 1.1, GSD 1.25 (filing covers Jan–Sep). July GPT-5.6 rows get none.
8. Other priors for c: xAI median 0.40, Mistral 0.35 (both GSD 2.0); DeepSeek first-party 0.60, GSD 1.6, with an extra φ factor lognormal 1.3, GSD 1.6 (different hardware and grid).
9. Per-query column: 500 output tokens only; a second column adds 1,000 uncached input tokens.

## 16:13 After the first model run

`model.py` ran once to completion (600,000 draws, effective sample size 188,081) and the priors, likelihood and data inputs were not changed afterwards. One addition after seeing results: a summary line comparing the Opus 5.5 distribution with the 2 December point estimate of 4.21 kWh per million output tokens (prior probability of exceeding it 7.3%, posterior 1.7%). The script was rerun for that line only; all other numbers are identical because the seed is fixed.

Seen in the results and left as they are:

- Cheap models (Haiku 5.5 at $0.50, GPT-6 Luna at $0.25) have medians of about 25 Wh per million output tokens, below the 42–87 Wh GPU-only lab figure for a 32B open model. The price tilt was set before the run and was not retuned; the data moved its median from −0.15 to −0.12. If those models are of that size, their true values sit in the upper half of their intervals.
- The two prior chains for Wh per dollar of compute differ (A median 555, B median 323); the data favour B (posterior weight on A 0.37).
- Leave-one-out: OpenAI data alone and the open-model host anchor alone give the same Anthropic median (34 and 34 Wh per dollar) and similar OpenAI medians (54 and 70).

Times in this log and in `queries.jsonl` are to the nearest couple of minutes, checked against the system clock at 16:08 and 16:13.
