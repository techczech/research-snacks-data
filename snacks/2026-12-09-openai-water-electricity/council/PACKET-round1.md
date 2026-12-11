# Model council, round 1: electricity from API prices (10 Dec 2026, 19:50)

FOR AGENTS. You are one of three council members (Gemini 4 Carbon, GPT-6.2 Astra, Claude Fable 5.2). Each of you, or a model of your family, built one of four independent estimates today. Now argue towards the right figures. This is round 1: give your own position after reading all four estimates. A round 2 will show you the other two members' round-1 positions so you can converge.

Read-only: you may read the files below. Write only your answer file: `council/round1-<your-name>.md` (carbon, astra or fable) in this folder. No commits, no other files, no other models.

## The four estimates (read their method.md / METHOD.md and results first)

- Opus 5.5 (the snack page's model): `~/gitrepos/01_reading-research/research-snacks-data.worktrees/openai-water-electricity/snacks/2026-12-09-openai-water-electricity/` (METHOD.md, ANALYSIS-LOG.md, expected/). Headline: 99.5 Wh per API dollar (42.5–232); Opus 5.5 2.0 kWh per million output tokens (0.68–5.8), output price only.
- Fable: `../fable/` (method.md, results.csv, summary.json). OpenAI 51 Wh/$ (24–113), Anthropic 31 (11–91); Opus 5.5 0.64 kWh/M output (0.15–2.7).
- Astra: `../astra/` (method.md, results.csv). 110 Wh/$ (31–382); Opus 5.5 2.2 kWh/M output (0.25–19.2).
- Carbon: `../carbon/` (method.md, results.csv, model.py). 88 Wh/$ (57–137); Opus 5.5 2.18 kWh/M output (1.24–3.83); separate energy per dollar by token type: output 107, uncached input 64, cache write 56, cached read 16 (36.6 with long-context decode attention attributed to the cached prefix).

All intervals are 90%.

## What Dominik wants settled

He wants rough estimates and comparisons across providers, with honest wide uncertainty, no caveats. Two points he raised tonight:

1. **Real bills are mostly cached tokens, then input, then output.** Example Opus 5.5 agent session (Claude Code, 93 calls): 20.7m cached-read, 0.30m cache-write, ~200 uncached input, 92k output tokens. List prices $4 in / $20 out per million; cache read 0.1× input, 5-minute cache write 1.25× input. Bill ≈ $11.6 (cached reads ~71%, cache writes ~13%, output ~16%). Flat 0.10 kWh/$ gives ~1.2 kWh; output-price-only gives ~0.18 kWh; Carbon's token-type model gives 0.59 kWh.
2. **OpenAI's 2.9 Wh mean per ChatGPT/Codex query already includes long context and caching.** So we need averages: the typical token mix (cached, uncached input, output, reasoning) of a ChatGPT/Codex query and of an API or agent call, so that per-query figures compare like with like and the ChatGPT-dollar to API-dollar step is grounded.

## Answer, in your file (≤ 900 words, plain prose and one table)

1. Where the four estimates disagree and which side you think is right on each, with reasons (e.g. Fable's lower compute cost per dollar and Anthropic cost share; Astra's wide transfer factors; Carbon's narrow interval; the ChatGPT-to-API ratio).
2. Token types: is a cached-read dollar, input dollar and output dollar the same energy? Give your numbers for Wh per dollar by token type, or argue for a flat rate.
3. Averages: your best estimate of the token mix of an average ChatGPT/Codex query in July 2026, and of an average API/agent call, and what the 2.9 Wh mean then implies per token type.
4. Your proposed final figures, each with a 90% interval: Wh per API dollar (blended); Claude Opus 5.5 kWh per million output tokens (output price only) and per million output tokens with a typical agent context; Wh per average ChatGPT query vs per average Opus 5.5 agent call; the session above in kWh.
5. What single piece of evidence would most change your numbers.
