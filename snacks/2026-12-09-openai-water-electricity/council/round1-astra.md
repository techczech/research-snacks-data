# Astra’s round-one estimate

## 1. Where the estimates differ

I would use 70 Wh per list-price API dollar as a working cross-provider value. Fable gives the strongest reason to go lower for Anthropic. Its accounts put company-wide cost of revenue at 14.5% of sales, and Fable estimates about 294 Wh per dollar of serving compute. At a 90% compute share, those two numbers imply 38 Wh per revenue dollar. Opus’s starting values of 20% cost of revenue and roughly 515 Wh per serving dollar explain its higher figure. I give more weight to the filing, while allowing individual models and API sales to differ from the company average. For provider comparisons I would use roughly 40 Wh/$ for Anthropic, 60 for OpenAI and 90 for Google. Google’s figure depends heavily on assumptions about its own chips. The cross-provider figure is a reference value without market sales weights.

Fable’s estimate for OpenAI uses API token share and revenue share. That is preferable to inferring API sales from subscription revenue, but an API token share below 10% leaves energy share uncertain when cached tokens dominate counts. Carbon’s 1.7 and Opus’s 2 are plausible ratios of app electricity per revenue dollar to API electricity per dollar. Neither study observes this ratio. Astra was right to give the transfer substantial uncertainty, but stacking independent provider and model factors of three and four gives too little weight to Anthropic’s accounts. Carbon goes too far the other way: its narrow range assumes similar margins across models and a well-known subscription multiplier.

## 2. Energy per token type

For Opus 5.5 I would assign **60 Wh per short-context output dollar, 36 per uncached input dollar, 31 per five-minute cache-write dollar and 9 per direct cache-read dollar**. These use Carbon’s relative energy costs with a lower Anthropic baseline. For long contexts I add one more short-context output allocation for each 120,000 tokens attended per generated token. This puts the cost of attending to the prefix on output, counting it once. In the recorded session Carbon assumes an output-weighted effective prefix of 95,000. At my rates, assigning that attention to cached reads instead would raise their rate to about 20 Wh/$.

## 3. Average workloads

My working July ChatGPT/Codex mix per user query, summed over internal calls, is 8,000 cached input, 2,000 fresh input, 500 visible output and 750 reasoning tokens. The packet supplies no measured split. Using effective per-token weights of 0.003 for cached input, 0.12 for fresh input and 1 for either output type gives 1,514 output-equivalent tokens. Allocating the measured 2.9 Wh across them implies **0.0057, 0.23 and 1.92 milliwatt-hours per token**, respectively, with average context and product overhead already included. As a dollar check, that mix at July Sol prices ($0.50/$5/$30 per million cached/fresh/output, assuming a 90% cache discount) costs 5.15 cents, or 56 Wh/$. Cheaper routing raises Wh per list-price dollar for the same assumed mix and measured mean.

For an Opus coding-agent API call I use 40,000 cached reads, 2,000 five-minute writes, 500 other fresh input and 1,000 billed output (illustratively 500 visible and 500 reasoning). This is a working average for shorter agent contexts. The supplied long session actually averaged 222,581 reads, 3,226 writes, two other fresh tokens and 989 billed output per call. Its reasoning split is unknown. Mixing these two workloads would obscure the extra energy per call in the longer session.

## 4. Proposed figures

| Facility electricity | Central estimate | 90% interval |
|---|---:|---:|
| Blended list-price API dollar | 70 Wh | 20–220 Wh |
| Opus 5.5, million output tokens, output price only | 1.2 kWh | 0.30–4.8 kWh |
| Opus 5.5, million billed output tokens including typical agent context | 2.1 kWh | 0.45–10 kWh |
| July ChatGPT/Codex mean per user query | 2.9 Wh | 2.5–3.4 Wh |
| Opus 5.5 mean per agent call at the working mix | 2.1 Wh | 0.45–10 Wh |
| Recorded Opus 5.5 session, 93 calls | 0.32 kWh | 0.065–1.6 kWh |

These are judgemental 90% intervals. For the query mean I use Astra’s factor of 1.15 for representativeness. For Opus output I allow a factor of four on the rate, widening to about five with context. The session’s 320 Wh comprises about 110 Wh for generation, 87 Wh for attention to the prefix, 75 Wh for direct cache reads and 47 Wh for writes. That gives 3.4 Wh per recorded call.

## 5. Evidence that would change the estimate

A representative week of Opus 5.5 API traffic pairing facility-metered electricity with billed tokens by type, output-weighted context length and call count would replace both the provider transfer and the assumed agent mix.
