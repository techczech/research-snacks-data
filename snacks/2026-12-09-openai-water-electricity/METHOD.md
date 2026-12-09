# Method

**What is compared.** OpenAI's paper reports electricity, water and emissions per ChatGPT or Codex query in July 2026 (median, 90th percentile, mean; Table 1, printed p. 11). The 2 December estimate converts a list price into energy: `output price x (1 - gross margin) x electricity share of cost / price per kWh`, for Claude Opus 5.5 ($20 per million output tokens, 80%, 10%, $0.095 per kWh) = 4.21 kWh per million output tokens.

**Putting them on one footing.** The paper has no tokens, so a query length has to be assumed. At an assumed number of answer tokens, the estimate in Wh per query is `4.21 x tokens / 1000`. The paper's Wh per query is expressed per million answer tokens as `Wh x (1,000,000 / tokens) / 1000` kWh, charging all facility energy of an interaction (input processing included) to the answer tokens. The ratios are computed at 250, 500 and 1,000 tokens (`old-vs-paper.csv`), and the length at which the estimate equals each paper statistic is `paper Wh x 1000 / 4.21` (`break-even.csv`).

**Electricity cost.** `Wh / 1000 x price per kWh` at three industrial tariffs (`electricity-cost.csv`). Share of an illustrative API bill: the same cost divided by `(500 x input price + 500 x output price) / 1,000,000` at five GPT-5.6 July rates (`electricity-share-of-bill.csv`).

**Server model.** One owned eight-B200 server. Busy IT power 80% and idle 25% of NVIDIA's 14.3 kW maximum. The reference case infers the busy throughput from the paper's median: `busy tokens per hour = (reference kW x PUE x 1,000,000 / reference kWh per million tokens) / productive fraction`, giving 6,750 answer tokens per second. Throughput while busy is then held fixed and scaled by each scenario's productive fraction. Hardware = `price / (years x 8,760 x million tokens per calendar hour)`. Power = `PUE x (busy kW x productive + idle kW x (1 - productive)) / million tokens per calendar hour x tariff`. Colocation and maintenance = `$9.62 per node-hour / million tokens per calendar hour`. The model is anchored to the paper's median, so its electricity cost is not independent evidence; it omits financing, fabric, redundancy beyond modelled idle, spares, software, model development, staff, third-party fees and supplier mark-up (`server-scenarios.csv`, `left-after-modelled-cost.csv`).

**Filed margins.** `(revenue - cost of revenue) / revenue` from the printed statements (`anthropic-margin.csv`). Substituting only the derived 85.52% into the old chain gives 3.05 kWh per million output tokens (`old-proxy.csv`).

**Local measurements.** Mean over two completed runs per setting; kWh per million answer tokens is summed energy over summed answer tokens (`local-benchmark.csv`). Metering boundary: the MacBook figures come from system power telemetry with background activity present; the Spark figures from GPU power telemetry; neither at the wall; idle between queries and warm-up are outside the measured windows. Original run files (SHA-256): MacBook `10e63682aefaa270574036c9bbd7d7c1cdfc8f5b526b0afc73e00cd2f9becdf5`, Spark `504a517a1c61ea1c3111a81cb97b6e0ad54265f27322ac89118b4d911f6c02bd`.

## Judgement steps

1. The assumed answer lengths (250, 500, 1,000 tokens). 500 is carried from the 2 December note. They are assumptions, not measurements.
2. Using the paper's pooled median, 90th percentile and mean as three separate comparators, rather than choosing one.
3. The illustrative bill (500 input and 500 output tokens, standard list prices, no caching or tools) and the choice of the five July GPT-5.6 rates.
4. The three tariffs (US July industrial average; Tennessee and California as low and high illustrations), applied to a global sample.
5. Every server-model input: busy and idle power fractions, three server prices, lifetimes, productive-time fractions and PUE values, and the decision to infer throughput from the paper's median.
6. The side comparison with local measurements: only short-prompt cells are quoted on the page; all 17 cells are in `local-benchmark.csv`.

## Rigour checks

Check log entry (started 9 December, UK time). Source number reproduced first: every paper value on the page was matched to the paper's text (Table 1 and Section 4); the research run's calculator output was rebuilt byte for byte and an independent Decimal calculation recovered four headline figures; this package's tables were compared with that output. A small multiverse (three answer lengths, three tariffs, three server scenarios, five price rates). Data hygiene: inputs are transcribed figures and two small JSON-lines files, not tables to clean; the local files were checked for non-positive counts and for energy against Wh (all rows reconcile). Query log and analysis log kept. No second coder (nothing was hand-coded). No model council.

## Query log (house rule 18)

`queries.jsonl` holds 81 records from the research run: 11 web searches and 70 page lookups, retrievals and archive requests, all by one agent instance (GPT-6.2 Sol, 9 December 2026). One record was marked by the run as carrying an unestablished value (a find for "$305 billion"); it matched nothing. Three further records carry a value, name or word the record cannot show was already found (a capacity figure, a journalist's name, one word); each is annotated in its `coordinator_review` field. No figure on the page rests on any of the four. The coordinating session, the writer and the page build ran no web searches or data requests; any request by a reviewer is appended to the file.
