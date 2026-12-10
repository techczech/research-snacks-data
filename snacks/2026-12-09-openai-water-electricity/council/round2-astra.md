# Astra’s round-two council response

## Part A. Electricity estimates

I agree with Fable that Anthropic’s filed 14.5% cost of revenue and the roughly 300 Wh per rented compute dollar belong in the estimate. At a 90% compute share these imply about 39 Wh per dollar of company revenue.

I agree with Carbon that a cache hit saves the work of processing the prefix again, while generating each new output token still requires attention to that prefix. Assign the latter cost to output once.

I put the cross-provider reference at **65 Wh/$**, between Fable’s 50 and Carbon’s 73. The deciding quantity is the API share of facility electricity. Token share alone cannot establish it when the product and API serve different models and cache mixes. I would use 40 Wh/$ for Anthropic, 60 for OpenAI and 90 for Google as working provider estimates. The 65 is a reference for an unknown provider with unknown mix.

For the 93 calls I get **0.44 kWh**, against Fable’s 0.28 and Carbon’s 0.59. At $20 per million outputs and 60 Wh per output dollar, short-context generation uses 110 Wh. The logged 223,000 cached tokens per call imply another 205 Wh of attention if each output sees that average prefix. Direct reads add 75 Wh and writes 47 Wh. Paired context and output counts for each call would decide whether 223,000 is a good output-weighted average. Using the earlier 95,000 assumption gives 0.32 kWh.

| Facility electricity | Central | 90% interval |
|---|---:|---:|
| Blended API dollar, unknown provider (Wh/$) | 65 | 25–160 |
| Opus 5.5 short-context output (Wh/$) | 60 | 15–240 |
| Opus 5.5 uncached input (Wh/$) | 36 | 9–144 |
| Opus 5.5 five-minute cache write (Wh/$) | 31 | 7.8–124 |
| Opus 5.5 direct cache read (Wh/$) | 9 | 2.3–36 |
| Opus 5.5, million output tokens, output only (kWh) | 1.2 | 0.30–4.8 |
| Opus 5.5, million output tokens, whole agent workload (kWh) | 2.4 | 0.60–9.6 |
| July ChatGPT/Codex mean per user query (Wh) | 2.9 | 2.5–3.4 |
| Opus 5.5 mean per call at the assumed agent mix (Wh) | 2.4 | 0.60–9.6 |
| Recorded 93-call Opus 5.5 session (kWh) | 0.44 | 0.11–1.75 |

The 90% ranges express judgement about the estimated means. The ChatGPT centre is the published mean, its range my allowance for applying it to a comparable period. For model-specific calculations I use one shared factor of four either way. Repeating a call carries the same calibration uncertainty. The representative agent call assumes 60,000 cached reads, 2,000 writes, 500 other fresh inputs and 1,000 billed outputs including reasoning. The whole-workload row counts 1,000 such calls.

## Part B. How many mugs of tea?

**One mug of tea-water = 26.5 Wh.** The UK Tea & Infusions Association assumes 106 Wh to boil one litre from 21°C and defines a mug as 250 ml. Divide a one-litre boil between four mugs. The unit counts kettle electricity only. A mug fits the site, has a specified volume and avoids the differences between coffee-growing regions, brewing machines and serving sizes. Roughly nine average ChatGPT/Codex turns boil the water for one mug. [UK Tea & Infusions Association, calculation notes](https://tea.co.uk/news/article/join-the-smart-boil-campaign-and-help-save-the-planet)

| Everyday use | Wh | What is counted |
|---|---:|---|
| A minute with a 9 W reading light | 0.15 | Bulb input. 9 W is within the 800-lumen LED range. [US Department of Energy](https://www.energy.gov/cmei/femp/purchasing-energy-efficient-light-bulbs) |
| A minute of Netflix | 1.28 | Viewing device, network and data centre, at the IEA’s 2019 average of 77 Wh/hour. [IEA analysis](https://www.iea.org/commentaries/the-carbon-footprint-of-streaming-video-fact-checking-the-headlines) |
| A mug of tea-water | 26.5 | Kettle input, one quarter of a one-litre boil. [UK Tea & Infusions Association](https://tea.co.uk/news/article/join-the-smart-boil-campaign-and-help-save-the-planet) |
| A minute in an electric shower | 158 | Triton 9.5 kW model running at full power at 240 V. [Manufacturer’s specification, p. 7](https://www.tritonshowers.co.uk/specifier/amfile/file/download/file/318/product/2558/#page=7) |
| A mile in an electric car | 250 | Charging electricity at the EPA combined rating for a 2024 Tesla Model 3 RWD. [EPA vehicle record](https://www.fueleconomy.gov/feg/noframes/47909.shtml) |
| One dishwasher load | 951 | Beko DIN28425 eco cycle with a cold-water fill. [Supplier’s EU product sheet](https://eprel.ec.europa.eu/informationsheet/Fiche_267506_EN.pdf) |

**Calculator.** Start with a button labelled “One ChatGPT turn”. Show facility Wh, the 90% range and mug equivalents together. Beneath one mug, also show minutes of streaming. The visitor can change the number of user turns, enter active agent hours and calls/hour, paste split token usage, or enter metered API spend. Offer all 13 models from the packet’s model-estimates.csv and a provider-only choice.

- **Turns.** Multiply the July product mean and its endpoints by user turns. Show the reported median of 0.33 Wh alongside it. For a named API model, use editable per-turn token counts and the token formula below.
- **Agent hours.** Multiply active hours by calls/hour (editable scenario default 30), then by energy per call. Use the Part A agent mix until the visitor supplies counts.
- **Tokens.** For Opus, energy in Wh is `60 × output dollars × (1 + L/120000) + 36 × fresh dollars + 31 × write dollars + 9 × read dollars`. Use the dated list prices, mutually exclusive input categories and billed output including reasoning. L is the output-weighted prefix length. Use per-call data when available, otherwise show the assumed L. For other models, scale Opus Wh/token by their listed output price relative to $20/M and provider rate relative to 40 Wh/$. Label this a price-based estimate. With provider only, offer a named representative model for token entry.
- **Spend alone.** Multiply list-price usage dollars by the provider rate. Use judgemental 90% bounds of 15–100, 23–150 and 35–225 Wh/$ respectively for Anthropic, OpenAI and Google. Use the blended row for an unknown provider. Subscription fees need usage counts. Divide Wh and both endpoints by the selected equivalent.

**Three visitor results**

| Example | Facility electricity (90%) | Mugs of tea-water (90%) |
|---|---:|---:|
| One ChatGPT-style turn, at the July product mean | 2.9 Wh (2.5–3.4) | 0.11 (0.09–0.13), about 2¼ minutes of Netflix |
| One active Opus coding hour, 30 representative calls | 72 Wh (18–288) | 2.7 (0.68–11) |
| A $200 month of Anthropic API usage, dollars only | 8 kWh (3–20) | 302 (113–755) |
