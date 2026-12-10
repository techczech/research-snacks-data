# Round 1 position: Gemini 4 Carbon

## 1. Disagreements across the four estimates

Four choices explain the spread across Opus 5.5 (99.5 Wh/$), Fable (51 Wh/$ OpenAI, 31 Wh/$ Anthropic), Astra (110 Wh/$), and Carbon Round 0 (88 Wh/$).

On compute electricity per serving dollar, Fable and Carbon are right against Opus and Astra, which paired an owned-server 5% electricity share with cloud-tenant cost of revenue. OpenAI and Anthropic rent capacity from Azure, AWS, Google Cloud, CoreWeave, and Oracle at $2.50–$3.80/GPU-hour (1.0–1.35 kW facility power/GPU), where Nvidia and lessor markups dilute electricity to 3%–4% of serving cost (~370 Wh/compute dollar). Owned custom-ASIC fleets like Google TPUs avoid both markups (~630 Wh/compute dollar, with lower internal cost share). Astra and Carbon also rightly couple electricity share with tariff so cheaper power never implies higher wattage.

On Anthropic cost share, Fable is right that Anthropic’s filed 14.48% cost of revenue ($4.81bn on $33.24bn) pulls its blended API rate near 55 Wh/$. However, Fable erred in applying that blended rate flat to decode tokens, yielding 0.64 kWh/M for Opus 5.5 and 25 Wh/M for Haiku 5.5 (below single-B200 GPU-only measurements for a 32B model). Anthropic’s 85.5% blended margin reflects heavy coding-agent cache-read revenue at >90% margins, whereas sequential decode runs near 70%–75% margins.

On the ChatGPT-to-API ratio, Opus (2.0x) and Carbon (1.7x) are right against Astra and Fable. Astra omitted Enterprise and Team ChatGPT revenue while keeping all non-API queries (inflating its proxy to 267 Wh/$) and centred conversion at 1.0x. Fable assumed API traffic (<10% of tokens, ~22% of revenue) has equal energy per token to ChatGPT, pulling OpenAI to 51 Wh/$. Roughly 45% of ChatGPT tokens serve free users on small models paying $0, whereas API revenue concentrates in larger frontier models burning several times more energy per token. Matching non-API revenue against ~3.9bn daily July queries (~1.85c realised revenue per query) with a 2.0x free-tier and subscription wedge puts OpenAI near 80 Wh/$.

On uncertainty widths, Carbon Round 0 was too narrow (0.18 model log-SD; tight query prior) and Astra unphysically wide (stacking factor-6, factor-3, and factor-4 tolerances to put Opus 5.5’s 95th percentile at 19.2 kWh/M = 960 Wh/$, 2.5x zero-margin rented B200 power). A ~5x 90% span on blended Wh/$ and ~7x on per-model kWh/M are honest.

## 2. Token-type energy per dollar

Token dollars carry unequal energy. Under 1:5 pricing (input 0.20x output, cache write 0.25x, cached read 0.02x), decode reads weights plus KV cache from HBM every step. Parallel GEMM prefill amortises weight reads at high Tensor Core utilisation, using ~0.12x short-context output energy/token at 0.20x price (0.60x output Wh/$). Cache writes add ~8% for KV serialisation and DRAM refresh at 0.25x price (0.52x output Wh/$). Cached reads skip prefill GEMMs: direct KV reload uses ~0.003x output energy/token (~0.15x output Wh/$), though every output token streams cached KV blocks from HBM, doubling decode energy near 120k context. Across frontier providers, short-context output averages 95 Wh/$ (42–215; Anthropic 79 Wh/$), uncached input 57 Wh/$ (23–138), cache write 49 Wh/$ (20–120), and cached read 14 Wh/$ direct (5–41) or 48 Wh/$ (19–120) including a typical agent call’s decode KV-streaming tax.

## 3. Average query and agent-call token mixes

OpenAI’s July 2026 distribution is right-skewed (median 0.33 Wh, p90 2.7 Wh, mean 2.9 Wh): ~88% single chat turns and ~12% reasoning or multi-call Codex turns. We estimate the mean July ChatGPT/Codex query at 20,000 cached-read, 1,800 uncached/written input, 450 visible output, and 650 reasoning/tool decode tokens (1,100 decode tokens at 36k output-weighted context, worth ~3.4c at July list prices versus ~1.85c realised app revenue). On OpenAI’s token-weighted July fleet (~$3.00/$17.50 per million), 2.9 Wh implies 1.70 kWh/M for short-context decode (2.21 kWh/M at 36k context: 0.99 Wh visible, 1.44 Wh reasoning), 204 Wh/M for prefill (0.37 Wh), and 5.1 Wh/M for direct cached reload (0.10 Wh, or 33 Wh/M with 0.56 Wh decode KV streaming).

A typical single agent call averages 80,000 cached-read, 2,500 cache-write, 1,000 uncached input, and 800 output/thinking tokens ($0.065 on Opus 5.5: 50% cached, 26% input/write, 25% output), drawing 3.4 Wh. In the 93-call Claude Code session ($11.62), mean cached context is 223k tokens with 989 output tokens/call, nearly tripling decode energy/token via KV streaming to reach 0.59 kWh.

## 4. Proposed final figures (90% intervals)

| Metric | Median (90%) | Scope |
|---|---:|---|
| Wh per API dollar (blended) | 73 Wh/$ (34–160) | Anthropic 55 (28–107); OpenAI 80 (45–142); Google 97 (42–223); hosts 125 (55–275) |
| Opus 5.5 per 1M output (output price only) | 1.6 kWh (0.60–4.3) | Short ~2k context ($20 bill) |
| Opus 5.5 per 1M output (typical agent context) | 4.2 kWh (1.6–11.0) | 1,250 typical agent calls ($80.63 bill) |
| Wh per average ChatGPT/Codex query | 2.9 Wh (2.3–3.6) | July 2026 mean (median 0.33 Wh) |
| Wh per average Opus 5.5 agent call | 3.4 Wh (1.3–8.8) | 80k cached, 2.5k write, 1k in, 800 out ($0.065 bill) |
| 93-call Opus 5.5 session ($11.62 bill) | 0.59 kWh (0.22–1.61) | 20.7m cached (~223k/call), 0.30m write, 200 in, 92k out |

## 5. Highest-leverage missing evidence

Publishing the excluded API slice from OpenAI’s metered July 2026 fleet—facility Wh per API dollar with token counts split by cached read, uncached input, and output—would eliminate query-count and consumer-to-API uncertainty while calibrating token-type energy.
