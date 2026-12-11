# Council synthesis (Claude Opus 5.5, final pass), 10 Dec 2026 20:25

FOR AGENTS. Members: Gemini 4 Carbon (Antigravity, thought high), GPT-6.2 Astra (Codex Personal, reasoning high), Claude Fable 5.2 (Claude Oxford Teams). Two rounds; files round1-*.md, round2-*.md. All intervals 90%.

## Converged figures (round 2: Astra / Fable / Carbon → adopted)

| Quantity | Astra | Fable | Carbon | Adopted |
|---|---:|---:|---:|---:|
| Wh per blended API dollar | 65 (25–160) | 60 (22–160) | 65 (24–175) | 65 (22–170) |
| Anthropic Wh per $ | ~40 | 40 (15–100) | 50 | 45 (15–110) |
| OpenAI Wh per $ | — | 65 (28–150) | 68 | 65 (28–150) |
| Opus 5.5 kWh / M output, output price only | 1.2 | 1.1 | 1.4 | 1.2 (0.35–4.5) |
| Opus 5.5 kWh / M output, typical agent context | 2.4 | 2.6 | 2.9 | 2.6 (0.8–9) |
| Avg ChatGPT/Codex query (measured mean; median 0.33) | 2.9 | 2.9 | 2.9 | 2.9 (2.4–3.5) |
| Avg Opus 5.5 agent call (≈80k cached, 2.5k write, 1k in, 800 out) | 2.4 | 2.1 | 2.9 | 2.5 (0.7–9) |
| The 93-call Opus session ($11.62) | 0.44 | 0.32 | 0.51 | 0.4 kWh (0.1–1.5) |

Token-type energy relative to an output dollar (all three agree): uncached input ~0.6, cache write ~0.55, cached read ~0.15 direct; long cached context roughly triples decode energy per output token at ~220k tokens. Book that attention on cached-read dollars (Fable's argument: a bill shows cached-read dollars, not context per call).

Agreed: one Opus agent call ≈ one average ChatGPT query. The page's 2.0 kWh/M output and 100 Wh/$ are high; flat Wh/$ over a cache-heavy bill overstates by ~2.5×.

## Still open

- Anthropic level 40 vs 50 Wh/$ (Carbon high). Adopted 45 with the wide interval.
- Calls per agent hour: Astra 30, Carbon 50, Fable 120 → an Opus agent hour is 72, 145 or 360 Wh. Settle from Dominik's own Claude Code session logs (calls per active hour), not judgement.

## Calculator design (merged)

- Headline unit: Astra and Fable a mug of tea (25–26.5 Wh, kettle only); Carbon a slice of toast (25 Wh, MacKay ch. 7). Both ≈25 Wh → "tea and toast" option. Dominik decides.
- Ladder: LED bulb hour 10; minute of Netflix 1.3 (IEA 77 Wh/h, the only one with a data-centre-inclusive boundary); phone charge 15–16; microwave minute 17; toast 20–25; mug 25; kettle full boil 100; electric shower minute 150; EV mile 250–300; dishwasher load ~950; oven hour 1,200. Every URL needs a page check before publication (Fable read search summaries only).
- Default: one ChatGPT chat computed on load; presets: a chat, an hour of coding agent, a $200 month. Chats switch typical (0.33 Wh median) vs average (2.9 Wh mean). Usage modes: chats, agent hours, token bill (cached/write/input/output), dollars (with profile: agent-mostly-cached vs chat-mostly-output). Range ×÷ ~3 for a single model.
- Must ask whether $ is an API bill or a subscription (subscriptions buy several times more tokens per dollar).
- Examples (central): one chat 2.9 Wh mean ≈ 1/9 mug, median 0.33 Wh ≈ 1/75 mug; Opus agent hour 0.07–0.36 kWh ≈ 3–14 mugs (depends on calls/hour); $200 Anthropic API month 5.6–10 kWh ≈ 220–400 mugs.
