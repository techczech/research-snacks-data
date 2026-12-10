# Brief: independent model by Gemini 4 Carbon (10 Dec 2026, 19:35)

FOR AGENTS. You are one of four independent modellers. Work only in this folder:
`~/gitrepos/01_reading-research/research-snacks-data/scratch/2026-12-10-energy-from-prices/carbon/`.
Write nothing anywhere else. Do not read the sibling folders `fable/`, `astra/`, the snack page in the research-snacks site repo, or `snacks/2026-12-09-openai-water-electricity/` in this data repo: the other models' results must stay unseen until the council round.

## Question

Estimate the electricity (facility kWh, i.e. including cooling and overhead) that AI models from any provider use, from their API prices, with real modelled uncertainty. Give estimates with 90% intervals; do not write caveats or limits sections. Put the effort into the modelling.

## Starting priors you may use and revise

- Anthropic's filed gross margin: 85.5% (company-wide, Jan–Sep 2026; cost of revenue 14.48%).
- The cost of electricity to large data centres (look up current US industrial tariffs and PPA prices).
- Electricity's share of serving cost (GPU rental, owner total-cost-of-ownership models).
- OpenAI's measured figures for July 2026: mean 2.9 Wh per ChatGPT or Codex query (facility), median 0.33 Wh, 90th percentile 2.7 Wh; API traffic excluded and under 10% of tokens. Paper: https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf ; post: https://openai.com/index/how-much-water-and-electricity-does-ai-use/
- Google's median Gemini Apps text prompt: 0.24 Wh (Elsworth et al. 2025, https://arxiv.org/abs/2508.15734).
- A 2 December one-line estimate for Claude Opus 5.5 ($20 per million output tokens): $20 × (1 − 0.80) × 0.10 ÷ $0.095 per kWh = 4.21 kWh per million output tokens. Treat it as a hypothesis to place in your distribution.

Build a prior from the price chain, then use OpenAI's measured figures (with query volume and revenue you find) to get a posterior. Monte Carlo with a fixed seed is fine.

## Token types: required

On a real bill, most tokens are cached reads, then uncached input, then output. A typical Claude Code agent session for Opus 5.5 looked like this: 20.7m cached-read tokens, 0.30m cache-write tokens, ~200 uncached input tokens, 92k output tokens. List prices per million: Opus 5.5 input $4, output $20; Anthropic cache reads are 0.1× input, 5-minute cache writes 1.25× input. Answer:
1. Is electricity per dollar the same for a cached-read dollar, an input dollar and an output dollar? Model each token type's energy per token separately if you can justify it (prefill vs decode, KV-cache reads, long-context attention cost during decode), and say how that changes the estimate.
2. Estimate the electricity of the session above, both with one Wh-per-dollar applied to the whole bill and with your token-type model.

## Models to price (10 Dec 2026 list prices, input / output per million)

Claude Fable 5.2 $8/$40; GPT-6.2 Astra $8/$40; GPT-5.6 Sol (July 2026) $5/$30; Gemini 4 Carbon $4/$20; Claude Opus 5.5 $4/$20; Gemini 4 Neon $3/$15; GPT-6.2 Sol $2/$10; Claude Sonnet 5.5 $2/$10; Gemini 4 Hydrogen $1.50/$7.50; GPT-6.1 Terra $1/$5; Gemini 3.8 Flash $0.75/$3.75; GPT-6 Luna $0.10/$0.50; Claude Haiku 5.5 $0.10/$0.50.

## Outputs (in this folder)

- `ANALYSIS-LOG.md`: timestamped; record choices before seeing results; never change priors after seeing output without logging it.
- `queries.jsonl`: every web search or fetch, one line each (time, query or URL, what it gave).
- `model.py` (seeded, runnable with `uv run` or python3), `results.csv` (prior and posterior median, 5th, 95th for: Wh per dollar of API spend; kWh per million output tokens per model; Wh for a query of 1,000 uncached input + 500 output; Wh for the agent session above), `method.md` (≤ 1 page of plain prose for other research agents).

When done, reply with: Wh per dollar (median, 90%), Opus 5.5 kWh per million output tokens, the agent-session estimate both ways, and your answer on token types, in under 300 words.
