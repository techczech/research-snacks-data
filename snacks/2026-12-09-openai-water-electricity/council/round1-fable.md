# Council round 1: Fable

FOR AGENTS. Claude Fable 5.2, 10 Dec 2026. Position after reading all four estimates. Intervals are 90%. No new model run: the figures below are arithmetic on the four runs' reported quantities, and the token mixes in section 3 are my judgement, not data.

## 1. Where the estimates disagree

**Wh per dollar of serving compute.** Opus (4.4% ÷ 8.6 c), Astra (5% ÷ 9.8 c) and Carbon (6% ÷ 8.3 c) put it at 510–720 from an electricity share over a tariff. Fable's 294 (166–539) comes from OpenAI's own July figures: about 390 GWh over about $1.3bn of inference spend, and agrees with the tariff-free chain (GPU kW over rental price per GPU-hour, 323). Share-over-tariff uses owner cost models; the labs mostly rent, where power is 2–3% of the price. I keep about 300. This explains roughly a factor 1.7 of the gap.

**Cost share.** Anthropic's filed 14.5% is the only audited figure. Opus applies a generic 20% to Anthropic; Carbon 16%. I keep 12–15% for Anthropic and 20–25% for OpenAI's API. Providers differ and one blended figure hides a factor of about 1.6 between these two.

**ChatGPT-to-API ratio.** This is the largest disagreement. Opus sets 2, Carbon 1.7, Astra 1 with a factor 6 either way. Only Fable used the paper's statement that API traffic is under 10% of tokens. With API at about 22% of revenue, a consumer dollar carries about 3 times the energy of an API dollar (1.5–8). Opus's own multiverse gives 79 Wh/$ at ratio 3, and about 65 with 4bn rather than 5bn queries a day. So Opus and Fable converge at 50–65 for OpenAI once that evidence is used. Astra's upward calibration (73 → 110) comes from centring the mapping at 1; centred at one third it gives 78.

**Interval width.** Carbon's 57–137 is too narrow: the query count alone is uncertain by a factor 2 and the consumer-to-API step by 3. Astra's is too wide: a factor 4 per model within a provider means prices carry almost no information, which contradicts the exercise. About a factor 2.5 either side for a provider and 4 for a single model is right.

## 2. Token types

Not a flat rate. Carbon's structure is right; its level is too high for Anthropic. An uncached input token costs about a seventh of an output token in energy against a fifth in price. A cached read skips prefill, but every later token still attends over the cached prefix, and at 200k tokens of context the key-value cache is as large as the weights, so decode costs 2–3 times its short-context energy. Charging that extra decode to the cached-read dollars gives about 0.35 of an output dollar. Relative Wh per dollar: output 1, uncached input 0.7, cache write 0.6, cached read 0.35 (0.15–0.7).

Physical check on the session: 92k output tokens at 1.0 kWh/M is 92 Wh at short context, about 270 Wh at 223k average context, plus about 45 Wh for 0.3m tokens of cache-write prefill: about 0.3 kWh. The price route gives 0.28.

## 3. Averages

The mean (2.9 Wh) is nine times the median (0.33), so the mean is mostly agentic and reasoning work. My estimate of the mean ChatGPT/Codex query in July 2026: about 65k cached-read tokens, 3.5k uncached input, 1.5k output including reasoning. Composition: roughly 4% Codex turns (about 1.5m cached, 40k uncached, 15k output across many calls, about 50 Wh each) and 96% chat (about 6k cached, 2k uncached, 900 output). The median chat query is about 2k context and 350 output tokens.

At July API prices for a Terra-to-Sol mix this mean query would bill $0.04–0.07, so 2.9 Wh is 40–75 Wh per API-equivalent dollar, the same range as section 1 by a route that does not use revenue. Per token type for OpenAI's fleet-average model: about 1.2 kWh per million output tokens, 0.17 per million uncached input, 0.008 per million cached-read (0.003–0.02).

An average Opus 5.5 agent call in the session: 223k cached-read, 3.2k cache-write, 1k output, $0.125, about 3 Wh. One Opus agent call is about one mean ChatGPT/Codex query and nine median ones. A ChatGPT "query" is a user turn that can contain many calls; an agent user turn of 10–30 calls is 30–90 Wh.

## 4. Proposed figures

| Quantity | Median | 90% interval |
|---|---:|---:|
| Wh per API dollar, blended, cross-provider | 50 | 20–130 |
| OpenAI | 55 | 25–120 |
| Anthropic | 35 | 12–95 |
| Anthropic Wh per output dollar | 50 | 17–140 |
| Anthropic Wh per uncached input dollar | 35 | 11–105 |
| Anthropic Wh per cache-write dollar | 30 | 9–95 |
| Anthropic Wh per cached-read dollar | 17 | 4–60 |
| Opus 5.5 kWh per million output tokens, output price only, short context | 1.0 | 0.25–3.5 |
| Opus 5.5 kWh per million output tokens with a typical agent context (whole bill) | 2.0 | 0.5–8 |
| The same for the session above (223k context) | 3.0 | 0.8–11 |
| Wh per average ChatGPT/Codex query (measured mean) | 2.9 | n/a |
| Wh per average Opus 5.5 agent call | 3.0 | 0.8–11 |
| The session, kWh | 0.28 | 0.08–1.0 |

Changes from my own run: the blended Anthropic figure moves from 31 to 35 (queries may be nearer 5bn a day, per Opus). Opus output-only moves from 0.64 to 1.0 because output dollars carry more than the blended rate once cached reads carry less. OpenAI multiplies the Anthropic token-type rows by about 1.6.

## 5. Evidence that would most change this

OpenAI's mean tokens per query by type (cached, uncached, output, reasoning) for the July sample, with the July query count. That fixes the API-equivalent bill of the 2.9 Wh mean directly and removes the consumer-to-API ratio, which is the main source of the gap between 35–55 and 90–110. Second: Anthropic's cost of revenue for API alone.
