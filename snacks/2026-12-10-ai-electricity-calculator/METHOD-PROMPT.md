# How much electricity did my AI use? A method for your agent

Method version 1.1, 14 December 2026. From the AI electricity calculator, a Research Snacks tool: https://energycalculator.semanticmachines.fyi/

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
- **Subscription without token counts**: turn the plan into API dollars, then use the per-dollar rate for the kind of use. API dollars = plan price × multiplier × share of the usage limit used (default 80%; ask). Show the sum, for example "$200 × 20 × 0.8 = $3,200 of API use". Multipliers are published estimates of how much API use each plan gives at full use, checked 11 December 2026 (sources: https://energycalculator.semanticmachines.fyi/#plans):

  | Plan | Price a month | Multiplier | Range |
  |---|---:|---:|---:|
  | Claude Pro | $20 | 20× | 10–45× |
  | Claude Max | $100 | 20× | 10–45× |
  | Claude Ultra (was Max 20x) | $200 | 20× | 10–45× |
  | ChatGPT Plus | $20 | 13× | 11–15× |
  | ChatGPT Pro | $100 | 8× | 7–15× |
  | ChatGPT Pro | $200 | 24× | 22–29× |

  No published estimate was found for Google's plans: say so and use message counts. API credits that come with a plan are API dollars: add them to the API bill, not to the plan. Per-dollar rates (Wh per list-price dollar, central and 90% range): agent use, mostly cached, Anthropic 25 (8–80), OpenAI 40 (13–128), others 38 (12–120); chat use, mostly output, Anthropic 50 (18–140), OpenAI 80 (29–224), others 75 (27–210). Report the central estimate and the 90% range at the central multiplier, then one line with the range at the plan's lowest and highest multipliers. If you also have token counts, the token-based figure is the better one; give the plan-based figure as a cross-check.
- **Chat app with message counts only**: price each exchange as tokens for the model the person uses: about 300 input and 400 output tokens for a new question, about 3,500 input and 400 output in a long conversation where the history is re-read. Then use the token rates above, uncached input and output. Example, Claude Opus 5.5, a new question: 300 × $4/M × 38 + 400 × $20/M × 55 ≈ 0.49 Wh. Give OpenAI's reported figures as a reference point: 0.33 Wh for a typical ChatGPT message (median, July 2026) and 2.9 Wh on average (2.4–3.5, including long and reasoning turns).
- Evidence for these rates: https://researchsnacks.semanticmachines.fyi/2026-12-09-openai-water-electricity/

## Step 5. Put it in everyday units

Lead with the electric car (full charges from 7 kWh, a tenth of a charge, up; miles below that), then the other comparisons in this order (biggest first). Use plain names only. Large comparisons (marked †) only for totals of 1 kWh or more.

| Comparison | Electricity | Source |
|---|---:|---|
| Full charge of an electric car † | 70 kWh | Average battery of battery-electric cars in the EU in 2025, close to 70 kWh (IEA Global EV Outlook 2026, https://www.iea.org/reports/global-ev-outlook-2026/electric-vehicle-batteries). For totals under 7 kWh, give miles instead, and under half a mile, metres. |
| Week of commuting by electric car † | 16.9 kWh | Car drivers in England: 631 commuting miles on 60 trips a person a year in 2024, averaged over everyone, 10.5 miles a trip (DfT NTS0409, https://assets.publishing.service.gov.uk/media/6a9ecd5ff36e1f225ecb7e8d/nts0409.ods). Assumes 5 one-way trips a week: say so. |
| Hour of a 2 kW heater at full power † | 2 kWh | "Most electric heaters run at a maximum output of 2kW" (Which?, https://www.which.co.uk/news/article/cheap-electric-heaters-apTMt6P91fwW). |
| Hour of an electric oven † | 1.0 kWh | Built-in oven 1.084 kWh for 68 minutes, preheating included (Which?, https://www.which.co.uk/reviews/air-fryers/article/air-fryer-vs-oven-energy-cost-cooking-results-compared-aPpAt8D1Agy5). |
| Washing-machine load at 40 °C | 0.8 kWh | Between an EU average part load (0.57 kWh plus 12%, eceee, https://proceedings.eceee.org/docs/2015/7-187-15_Josephy.pdf) and a full 9 kg cotton load (1.35 kWh, Bosch, https://media3.bosch-home.com/Documents/9001553321_B.pdf). |
| Mile in an electric car | 0.32 kWh | 3.1 miles per kWh from the wall: 303 Wh a mile at the battery (EV Database, https://ev-database.org/uk/cheatsheet/energy-consumption-electric-car) plus about 7% charging loss (ADAC, https://presse.adac.de/meldungen/adac-ev/technik/strom-der-verpufft.html). |
| Air-fryer session | 0.3 kWh | Chips: 23 minutes, 0.287 kWh, preheating included (Which?, oven link above). |
| Hour of a room projector | 0.30 kWh | Laser projector, 260 W in normal mode (Epson EB-L210W specifications). |
| Hour of a large meeting-room display | 0.18 kWh | 75-inch display 145 W, 86-inch 250 W (Sharp NEC E758 and E868 data sheets); 0.18 lies between, nearer the more common 75-inch size. |
| Minute of an electric shower | 158 Wh | A 9.5 kW shower; Triton sells 7.5 to 10.5 kW models (https://www.tritonshowers.co.uk/showers-taps/electric-showers?p=2). |
| Mug of tea | 26.5 Wh | "0.106 kWh energy required to heat one litre of water in a kettle"; "One mug of tea is 250ml" (UK Tea & Infusions Association, https://www.tea.co.uk/news/article/join-the-smart-boil-campaign-and-help-save-the-planet). |
| Slice of toast | 25 Wh | 0.05 kWh to toast 2 slices at the medium setting, measured with an energy monitor (https://ecocostsavings.com/toaster-wattage/). |
| Minute of a microwave | 20 Wh | An 800 W microwave draws 1.21 kW from the socket (Sharp R-247 manual). |
| Minute of streaming video | 1.28 Wh | 0.077 kWh an hour in 2019, counting the screen, the network and the data centre (IEA, https://www.iea.org/commentaries/the-carbon-footprint-of-streaming-video-fact-checking-the-headlines). |

Write amounts under one unit as a fraction ("0.4 of a mug of tea", "1/27 of a mug of tea"); leave out a comparison when it would be under 1/100 of the unit or under a second.

The AI figures count the data centre only; the household comparisons count the appliance only. Streaming is the one comparison with a data-centre share in it. Say this once in the report.

## Step 6. Report

Give these numbers, each with its range where it has one:

Give every energy figure (total, per day, per hour, per call, each breakdown) in Wh or kWh and also in mugs of tea and minutes (or hours) of streaming.

1. Total electricity for the period, in kWh, led by the electric-car comparison, then every comparison from Step 5 that applies.
2. Per day, per agent hour and per call.
3. Calls per agent hour and per wall-clock hour; agent hours and wall-clock hours.
4. Breakdown by token type (tokens, list-price dollars, kWh) and by model (calls, dollars, kWh).
5. What the electricity would cost: at the UK household price cap (26.32p per kWh to 31 December 2026, 32.69p from 1 January to 31 March 2027; Ofgem, Direct Debit average) and at the US industrial average (9.77 cents per kWh, July 2026; US EIA Electric Power Monthly Table 5.3). One line: "At home this would cost £X; a data centre paying the US industrial average pays $Y."
6. What was not counted and why.

Then write one plain paragraph, for example: "In the last 7 days your Claude Code agents made 4,200 calls over 18 agent hours. At list prices that work would cost $420; it took about 10.5 kWh in the data centre (3.4 to 34 kWh): 0.15 of a full charge of an electric car (about 33 miles), 396 mugs of tea or 137 hours of streaming. At home that electricity would cost £2.76 at the UK price cap; a data centre paying the US industrial average pays $1.03. Most of it came from re-reading cached context."

## Step 7. Make a one-page report

Write a single self-contained HTML file in the person's current folder, named `ai-electricity-YYYY-MM-DD.html`, and tell them the path. Rules:

- Works offline: no external scripts, fonts or images; inline CSS and SVG only.
- Contents, top to bottom:
  1. **One big number**: the electric-car comparison ("≈ 1.2 full charges of an electric car"), with kWh, mugs of tea, streaming time and the period underneath, then the cost line from Step 6 (£ at the UK price cap, $ at the US industrial average). For a plan-based estimate, show the sum that turned the plan into API dollars under it.
  2. **A range bar**: a horizontal bar from the low to the high estimate on a log scale, with the central estimate marked and the three numbers labelled.
  3. **A stacked bar by token type**: one bar of kWh split into cache read, cache write, uncached input and output, each labelled with its share.
  4. **Picture rows**: the total set against the comparisons in Step 5, in that order, one row each: a row of up to ten small inline-SVG icons (one icon stands for 1, 10, 100… of the unit; print "one icon = N" on the row; a part-filled icon for the remainder), with the number and the comparison under it.
  5. **The share picture** from Step 8, linked and shown.
  6. **Tables**: by model and by token type, numbers right-aligned.
  7. **How this was calculated**: one paragraph naming the period, the logs read, the price date, the rates and the 5-minute active-time rule, with a link to this method.
- Colours: blues, teals, amber and greys. No purple, no pink. Readable in light and dark mode (`prefers-color-scheme`). Text at least 16 px; works on a phone.
- No prompt, file or conversation text anywhere in the page.

## Step 8. Make a picture to share

Save a 1200 × 630 picture next to the report, named `ai-electricity-YYYY-MM-DD.png` (and the `.svg` it was made from):

1. Fetch the template once: https://energycalculator.semanticmachines.fyi/share-card-template.svg (no data is sent; it is a fixed file). If you cannot fetch it, draw the same layout yourself: a left panel with the electric-car comparison large, the kWh, what was counted and the period; a right panel headed "That is also" with three rows; the calculator's address at the bottom right.
2. Replace the text of the elements with these ids, and nothing else: `lead1`–`lead3` (the electric-car comparison, about 15 characters a line, unused lines empty), `energy` ("86 kWh in the data centre"), `who1`–`who2` (what was counted and the period, about 32 characters a line), `note` ("Central estimate (27 to 260 kWh)"), `row1n`/`row1t` (mugs of tea), `row2n`/`row2t` (streaming time), `row3n`/`row3t` (hours of a 2 kW heater at full power for totals of 1 kWh or more; otherwise change the text to slices of toast). Escape `&`, `<` and `>`.
3. Convert the SVG to PNG with whatever this computer has: `rsvg-convert -w 1200 -h 630`, `qlmanage -t -s 1200 -o .` (macOS), ImageMagick `magick`, Inkscape, or a headless browser screenshot. Check the PNG is 1200 × 630 and not blank. If nothing can convert it, keep the SVG and say so.
4. No name, prompt or file text on the picture: only the numbers, the model and the period.

## Limits

These are estimates from list prices, not measurements. They assume that a provider's electricity per dollar of compute is similar across its models and that list prices track serving cost; the 90% ranges are about threefold either way for a single model. They count the data centre only: not training the model, not the person's computer, not the network. The rates are dated 10 December 2026 and will change as prices and hardware change.
