# Method

**The method prompt.** `METHOD-PROMPT.md` is the product: an agent reads the person's local usage logs (counts only), prices tokens at list prices of 10 December 2026, converts dollars to facility electricity with per-token-type rates (central and 90% interval) and reports in kWh, mugs of tea (25 Wh) and minutes of streaming (1.3 Wh). The page's calculator is an illustration of the same arithmetic.

**Log test.** `code/claude_code_week.py` follows the method for Claude Code: assistant records with usage, deduplicated on message id and request id, `<synthetic>` skipped, model priced by id prefix, cache writes split into 5-minute (1.25× input) and 1-hour (2× input) for the list-price dollars; for energy every cache write is priced at 1.25× input, because the 1-hour premium pays for keeping the cache longer, not for more compute (decided 11 December 2026 after the first result). Energy is counted from tokens processed, so time agents spend waiting on tools adds nothing; agent hours only express the rate per hour. Active time sums gaps of at most 5 minutes between consecutive calls, per session (agent time) and over all calls merged (wall-clock time). Run on 11 December 2026 for the window 3 December 22:50 to 10 December 22:50 UTC (UK time is UTC in December).

**Subscriptions.** A plan is converted to API dollars: price × multiplier × share of the plan's limit used (default 80%). The multiplier is the plan's API-equivalent value at full use per dollar of price. Sources were searched on 11 December 2026 for provider statements first, then measurements; every source found is in `data/subscription-sources.csv`, including ones not used. Weekly figures become months at 52/12 weeks; 30-day figures at 365/12 days.

**Judgement steps.**
1. *One Claude multiplier.* Anthropic states Max = 5× Pro usage at 5× price and Ultra = 10× Pro at 10× price, so the value per dollar is the same for all three plans.
2. *Adjusting ml0x.* The 131× month was measured on Max 20x (20× Pro at $200) during a +50% weekly boost. Scaled to Ultra (10× Pro at $200): ÷2; without the boost: ÷1.5; 44×.
3. *Excluded as a full-use figure:* Huryn's $1,588 month (not known to be at the limit).
4. *Central values* chosen within each range after reading the sources: Claude 20× (geometric middle of 10–45 is 21), ChatGPT Plus 13× (between 11.5 and 14.5), ChatGPT Pro $100 8× (two measurements near 7.6), ChatGPT Pro $200 24× (Wokey's measured 23.7).
5. *Per-dollar rates for plan-only estimates:* agent use 25 Wh per list-price dollar for Anthropic (the measured week gave 25.2), OpenAI 40 and others 38 (the same mix at their rates); chat use 50, 80 and 75 (mostly output).
7. *Cache writes at the 5-minute rate for energy* (set after the first result; see the analysis log, step 7).
6. *The 5-minute pause rule*, fixed in the method before the log test.

**Gemini CLI.** Field names taken from the Gemini CLI source (`chatRecordingTypes.ts`, `chatRecordingService.ts`) and the Gemini API reference (`promptTokenCount` includes cached content). Not tested on real Gemini CLI logs; the method says so.
