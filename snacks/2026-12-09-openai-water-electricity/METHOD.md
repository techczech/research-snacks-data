# Method

**Question.** Can a model's electricity use be estimated from its API price?

**Chain.** Electricity per dollar of API spend k (kWh per $) = (1 − gross margin) × electricity share of serving cost ÷ electricity price. Model electricity = k × model factor × price. Per million output tokens uses the output price only; per reference query uses the bill for 1,000 uncached input and 500 output tokens.

**Calibration.** Each prior draw predicts OpenAI's mean ChatGPT/Codex query (2.9 Wh, July 2026): k × OpenAI factor × consumer-to-API ratio × revenue per query, where revenue per query = July revenue × (1 − API share) ÷ (31 × queries per day). The draw is weighted by a lognormal likelihood (log sd 0.1) of 2.9 Wh. Weighted quantiles give the posterior; each model's estimate adds a fresh between-model factor (log sd 0.4).

**What is identified.** Only the product k (via ChatGPT/Codex electricity per dollar). The separate links stay at their priors.

**Judgement steps.** Every prior range in `data/priors.csv`; the consumer-to-API ratio (set after a rough back-of-envelope of the calibration value; see ANALYSIS-LOG); the between-model spread; the reference query; counting the output price only per million output tokens.

**Checks.** Data hygiene on the input CSVs (`tools/hygiene.py`: no flags after quoting the basis column of `priors.csv`); `check.py` reproduces all seven tables; small multiverse (`multiverse.csv`); comparison with two independent models (`three-models.csv`).
