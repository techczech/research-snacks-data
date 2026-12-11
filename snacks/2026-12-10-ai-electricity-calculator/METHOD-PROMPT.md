# How much electricity did my AI use? A method for your agent

Method version 1.0, 11 December 2026. From Research Snacks: https://researchsnacks.semanticmachines.fyi/ai-electricity/

You are an AI agent (Claude Code, Codex, Gemini CLI, Cursor or a chat assistant). The person who gave you this file wants an estimate of the electricity their own AI use took in the data centre, from their own usage records. Follow the steps below. Work on this computer only.

## Rules

1. **Nothing leaves this computer.** Do not upload logs, paste them into a web tool or send them to any service. Do not run web searches with the person's numbers.
2. **Read usage counts only.** From each record take only the model name, the timestamp, the session it belongs to and the token counts. Never read, quote, summarise or store the text of prompts, replies, files or tool output. If you must open a log file to find the field names, look at the field names and numbers only.
3. **Ask before you start**, in one message: which period (default: the last 7 days), which tools they use, and whether they pay by API bill or by subscription (if a subscription: which plan, and roughly how much of its usage limit they use; default 80%). Then work without further questions unless something blocks you.
4. **Say what you could not count.** If a tool keeps no usage records, or a period is missing, say so in the report rather than guessing.

## Step 1. Find the usage records

Use whichever of these exist. Check the field names in one record before you parse many.

| Tool | Where the records are | Fields to take |
|---|---|---|
| Claude Code | `~/.claude/projects/**/*.jsonl` (also any `~/.claude*/projects/` folders for other accounts; subagent logs sit in `subagents/` folders and count too) | lines with `"type": "assistant"`: `message.model`, `timestamp`, `message.usage.input_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens` (split into `cache_creation.ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens` where present), `output_tokens`. One response can span several lines: count each `message.id` once. Skip model `<synthetic>`. |
| Codex CLI | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` | `event_msg` records of type `token_count`: `info.last_token_usage` per call (`input_tokens`, `cached_input_tokens`, `cache_write_input_tokens`, `output_tokens`, `reasoning_output_tokens`). In OpenAI's convention cached tokens are part of `input_tokens` and reasoning tokens part of `output_tokens`: subtract to get uncached input, and do not add reasoning twice. Check against `total_tokens`. Model from the session's `turn_context`. |
| Gemini CLI (untested) | `~/.gemini/tmp/<project-hash>/chats/session-*.jsonl` (older versions: `.json`; subagent sessions in a subfolder named after the parent session) | per-message `tokens`: `input`, `output`, `cached`, `thoughts`, `tool`, `total` (from the Gemini CLI source, `chatRecordingTypes.ts`). `input` includes `cached` (Gemini API convention): uncached input = `input` − `cached`. Count `thoughts` as output; count `tool` as uncached input. Check against `total`. Model from the message's `model` field. We have not run this on real Gemini CLI logs. Gemini CLI was replaced by Antigravity CLI in June 2026; for Antigravity, look for its own session logs and check the field names in one record first. If no counts exist, ask the person to run `/stats` at the end of sessions and paste the totals. |
| Cursor, Windsurf and other editors | the usage page of the account dashboard, exported as CSV | tokens by model and type, if given; otherwise dollars by model. |
| API console (Anthropic, OpenAI, Google) | the usage export of the console (CSV) | tokens by model and type: uncached input, cache write, cache read, output. |
| Chat app on a subscription (ChatGPT, Claude, Gemini apps) | usually no token counts | the number of messages the person sent in the period; ask them to estimate if no export shows it. Also use the plan (Step 4, subscriptions). |

## Step 2. Count calls and active time

- A **call** is one model response (one API request).
- **Active time**: within each session, sort the calls by time and add up the gaps between consecutive calls, counting a gap only if it is 5 minutes or shorter. Sum over sessions. This is **agent time**: two agents running side by side for an hour count as two agent hours. Also give **wall-clock active time**: the same calculation over all calls merged into one timeline.
- Report calls per agent hour and calls per wall-clock hour.
- The electricity is counted from tokens processed, so time agents spend waiting on tools or on the person adds nothing. Active time is used only to express the rate per hour.

## Step 3. Price the tokens at list prices

Multiply each token type by its list price. Use these prices (US dollars per million tokens, checked 10 December 2026). For a model not listed, use its provider's pricing page and say so.

| Provider | Model | Input | Output |
|---|---|---:|---:|
| Anthropic | Claude Fable 5.2 | 8.00 | 40.00 |
| Anthropic | Claude Opus 5.5 | 4.00 | 20.00 |
| Anthropic | Claude Sonnet 5.5 | 2.00 | 10.00 |
| Anthropic | Claude Haiku 5.5 | 0.10 | 0.50 |
| Google | Gemini 4 Carbon | 4.00 | 20.00 |
| Google | Gemini 4 Neon | 3.00 | 15.00 |
| Google | Gemini 4 Hydrogen | 1.50 | 7.50 |
| Google | Gemini 3.8 Flash | 0.75 | 3.75 |
| OpenAI | GPT-6.2 Astra | 8.00 | 40.00 |
| OpenAI | GPT-6.2 Sol | 2.00 | 10.00 |
| OpenAI | GPT-6.1 Terra | 1.00 | 5.00 |
| OpenAI | GPT-6 Luna | 0.10 | 0.50 |
| OpenAI | GPT-5.6 Sol | 5.00 | 30.00 |

Cache prices, as multiples of the input price:

- **Anthropic**: cache read 0.1×; cache write 1.25× for the 5-minute cache, 2× for the 1-hour cache.
- **OpenAI and Google**: use the cached-input price on the provider's pricing page. If you cannot find it, use 0.1× and say so. Cache writes not billed separately count as uncached input.
- Reasoning ("thinking") tokens are billed as output.

A subscription does not change the electricity. When you have token counts, price them at list prices anyway: the dollars are a measuring stick for the work done, not what the person paid.

## Step 4. Convert dollars to electricity

Multiply the dollars of each token type by the rate for its provider. The rates are facility electricity (the data centre, including cooling) per list-price dollar, from the Research Snacks model council of 10 December 2026, with 90% intervals.

| Wh per list-price dollar | Output | Uncached input | Cache write | Cache read* |
|---|---:|---:|---:|---:|
| Anthropic | 55 (20–150) | 38 (12–110) | 33 (10–100) | 20 (6–65) |
| OpenAI | 88 (32–240) | 61 (19–176) | 53 (16–160) | 32 (10–104) |
| Google and others | 82 (30–225) | 57 (20–165) | 50 (17–150) | 30 (9–100) |

\* The cache-read rate includes the extra work that a long cached context adds to generating each output token.

- **Cache writes count at the 5-minute price for electricity.** Where a 1-hour cache write was billed at 2× input, use 1.25× input for the electricity: the premium pays for keeping the cache longer, not for more computing. Keep the 2× price in the dollar figure.
- **Central estimate**: sum dollars × central rate over all token types and models.
- **Range**: sum dollars × low rate, and dollars × high rate. Do not narrow the range by combining types; the errors share one cause and move together.
- **Subscription without token counts**: turn the plan into API dollars, then use the per-dollar rate for the kind of use. API dollars = plan price × multiplier × share of the usage limit used (default 80%; ask). Show the sum, for example "$200 × 20 × 0.8 = $3,200 of API use". Multipliers are published estimates of how much API use each plan gives at full use, checked 11 December 2026 (sources: https://researchsnacks.semanticmachines.fyi/ai-electricity/#plans):

  | Plan | Price a month | Multiplier | Range |
  |---|---:|---:|---:|
  | Claude Pro | $20 | 20× | 10–45× |
  | Claude Max | $100 | 20× | 10–45× |
  | Claude Ultra (was Max 20x) | $200 | 20× | 10–45× |
  | ChatGPT Plus | $20 | 13× | 11–15× |
  | ChatGPT Pro | $100 | 8× | 7–15× |
  | ChatGPT Pro | $200 | 24× | 22–29× |

  No published estimate was found for Google's plans: say so and use message counts. API credits that come with a plan are API dollars: add them to the API bill, not to the plan. Per-dollar rates (Wh per list-price dollar, central and 90% range): agent use, mostly cached, Anthropic 25 (8–80), OpenAI 40 (13–128), others 38 (12–120); chat use, mostly output, Anthropic 50 (18–140), OpenAI 80 (29–224), others 75 (27–210). Report the central estimate and the 90% range at the central multiplier, then one line with the range at the plan's lowest and highest multipliers. If you also have token counts, the token-based figure is the better one; give the plan-based figure as a cross-check.
- **Chat app with message counts only**: 0.33 Wh per typical chat message (OpenAI's reported median, July 2026) and 2.9 Wh per average message (the mean, 2.4–3.5, which includes long and reasoning turns). Give both.
- Evidence for these rates: https://researchsnacks.semanticmachines.fyi/2026-12-09-openai-water-electricity/

## Step 5. Put it in everyday units

| Unit | Wh | What it counts |
|---|---:|---|
| **Tea and toast**: one mug of tea | 26 | Kettle: 0.106 kWh to boil a litre at 85% kettle efficiency, a mug is 250 ml, 0.026 kWh a mug (UK Tea & Infusions Association, https://tea.co.uk/news/article/join-the-smart-boil-campaign-and-help-save-the-planet). Electricity at the appliance only. |
| One slice of toast | 20 | Toaster: about 1,000 W (National Energy Action leaflet gives 800–1,500 W, https://www.nea.org.uk/wp-content/uploads/2021/07/advice_leaflet_what_uses_watt.pdf); two slices in about 2.5 minutes (the time is an assumption). |
| **Stream and scones**: one minute of streaming video | 1.3 | 77 Wh per hour of Netflix in 2019, counting the viewing device, network and data centre (IEA, https://www.iea.org/commentaries/the-carbon-footprint-of-streaming-video-fact-checking-the-headlines). |

Larger units, for totals of 1 kWh or more (show them as well as mugs, so the two scales connect):

| Unit | Wh | What it counts |
|---|---:|---|
| One washing-machine load at 40 °C | 1,000 | A 9 kg washer uses 0.62 kWh for a 4 kg mixed load and 1.35 kWh for a full cotton load at 40 °C (Bosch consumption values, EN 60456, https://media3.bosch-home.com/Documents/9001553321_B.pdf). |
| One hour of a 2 kW electric heater | 2,000 | Electric fire 2,000–3,000 W (NEA leaflet above). |
| One mile in an electric car | 313 | 3.19 miles per kWh, the average of the electric cars Which? tested (https://www.which.co.uk/reviews/new-and-used-cars/article/electric-car-charging-guide/how-much-does-it-cost-to-charge-an-electric-car). |
| One full charge of an electric car | 70,000 | Average battery of battery-electric cars sold in the EU in 2025, close to 70 kWh (IEA Global EV Outlook 2026, https://www.iea.org/reports/global-ev-outlook-2026/electric-vehicle-batteries). Charging losses not included. |

Ladder for context, below 1 kWh (Wh): LED bulb for an hour 10 · microwave for a minute 17 (1,000 W) · slice of toast 20 · mug of tea 26 · hour of streaming 77 · full litre in the kettle 106 · electric shower for a minute 150 (9 kW; the NEA leaflet gives 7,000–10,500 W).

The AI figures count the data centre only; the household units count the appliance only. Streaming is the one unit with a data-centre share in it. Say this once in the report.

## Step 6. Report

Give these numbers, each with its range where it has one:

Give every energy figure (total, per day, per hour, per call, each breakdown) in Wh or kWh and also in mugs of tea and minutes (or hours) of streaming. For figures of 1 kWh or more, add washing-machine loads, heater hours, electric-car miles and full charges of an electric car.

1. Total electricity for the period, in kWh, and in mugs of tea and minutes (or hours) of streaming.
2. Per day, per agent hour and per call.
3. Calls per agent hour and per wall-clock hour; agent hours and wall-clock hours.
4. Breakdown by token type (tokens, list-price dollars, kWh) and by model (calls, dollars, kWh).
5. What was not counted and why.

Then write one plain paragraph, for example: "In the last 7 days your Claude Code agents made 4,200 calls over 18 agent hours. At list prices that work would cost $420; it took about 12 kWh in the data centre (4 to 36 kWh), about 460 mugs of tea or 150 hours of streaming. Most of it came from re-reading cached context."

## Step 7. Make a one-page report

Write a single self-contained HTML file in the person's current folder, named `ai-electricity-YYYY-MM-DD.html`, and tell them the path. Rules:

- Works offline: no external scripts, fonts or images; inline CSS and SVG only.
- Contents, top to bottom:
  1. **One big number**: the total in mugs of tea ("≈ 460 mugs of tea"), with kWh, hours of streaming and the period underneath. For a plan-based estimate, show the sum that turned the plan into API dollars under it.
  2. **A range bar**: a horizontal bar from the low to the high estimate on a log scale, with the central estimate marked and the three numbers labelled.
  3. **A stacked bar by token type**: one bar of kWh split into cache read, cache write, uncached input and output, each labelled with its share.
  4. **The everyday ladder**: the total set against the units in Step 5, as a short list of rows with a number each. Below 1 kWh: mugs of tea, minutes of streaming, slices of toast, microwave and shower minutes. From 1 kWh: mugs of tea, hours of streaming, washing-machine loads, heater hours, electric-car miles and full charges.
  5. **Tables**: by model and by token type, numbers right-aligned.
  6. **How this was calculated**: one paragraph naming the period, the logs read, the price date, the rates and the 5-minute active-time rule, with a link to this method.
- Colours: blues, teals, amber and greys. No purple, no pink. Readable in light and dark mode (`prefers-color-scheme`). Text at least 16 px; works on a phone.
- No prompt, file or conversation text anywhere in the page.

## Limits

These are estimates from list prices, not measurements. They assume that a provider's electricity per dollar of compute is similar across its models and that list prices track serving cost; the 90% ranges are about threefold either way for a single model. They count the data centre only: not training the model, not the person's computer, not the network. The rates are dated 10 December 2026 and will change as prices and hardware change.
