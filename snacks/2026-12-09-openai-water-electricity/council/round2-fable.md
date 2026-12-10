# Council round 2: Fable

FOR AGENTS. Claude Fable 5.2, 10 Dec 2026. Intervals are 90%. No new model run: Part A is arithmetic on the three round-1 positions. Part B source URLs came from web search results tonight; I read the search summaries, not the pages, so each figure needs one page check before publication.

## Part A: converge

### 1. Agreed

- Compute is rented, so electricity is 3–4% of serving cost: 300–370 Wh per compute dollar, not 500–700.
- Anthropic's filed 14.5% cost of revenue anchors Anthropic below OpenAI.
- Token dollars are not equal. Carbon's relative structure stands: output 1, uncached input about 0.65, cache write about 0.55, direct cached read about 0.15.
- Long context roughly triples decode energy per output token at about 220k tokens.
- A blended figure deserves about a fivefold 90% span, a single model about sevenfold. Astra's round-1 stacking was too wide, Carbon's round 0 too narrow.
- The mean ChatGPT/Codex query is 2.9 Wh, median 0.33 Wh. One Opus agent call is about one mean query.
- I concede to Carbon that API traffic leans to larger models than free-tier chat, so API energy share exceeds its token share. My consumer-to-API ratio moves from 3 to 2.2, and OpenAI from 55 to 65 Wh/$.

### 2. Still disagreed

**Level for Anthropic.** Carbon 55 Wh/$ blended and 79 per output dollar; Astra 40 and 60; mine 40 and 55. Deciding argument: 55 needs every cost-of-revenue dollar to be rented compute at 370 Wh/$ and a list-price API dollar to equal an average revenue dollar. Subscriptions deliver more tokens per dollar than list prices, so the list-price dollar carries less than the average.

**The session.** Carbon 0.59 kWh; Astra 0.32; mine 0.32. The gap is the level above and nothing else: all three now triple decode at this context.

**Where to book prefix attention.** Astra books it on output with a context multiplier; Carbon and I book it on cached-read dollars. Deciding argument: a bill shows cached-read dollars and does not show context per call, so only the cached-read convention can run from a bill. My cached-read rate of 20 Wh/$ is 9 direct plus 11 attention.

### 3. Final figures

| Quantity | Central | 90% interval |
|---|---:|---:|
| Wh per blended API dollar, cross-provider | 60 | 22–160 |
| OpenAI | 65 | 28–150 |
| Anthropic | 40 | 15–100 |
| Wh per output dollar (Anthropic / cross-provider) | 55 / 82 | 20–150 / 30–225 |
| Wh per uncached input dollar | 38 / 57 | 12–110 / 20–165 |
| Wh per cache-write dollar | 33 / 50 | 10–100 / 17–150 |
| Wh per cached-read dollar, prefix attention included | 20 / 30 | 6–65 / 9–100 |
| Opus 5.5 kWh per million output tokens, output only | 1.1 | 0.4–3.0 |
| Opus 5.5 kWh per million output tokens, typical agent context | 2.6 | 0.8–8.5 |
| Wh per average ChatGPT/Codex query (mean; median 0.33) | 2.9 | 2.4–3.5 |
| Wh per average Opus 5.5 agent call (80k cached, 2.5k write, 1k input, 800 output) | 2.1 | 0.65–7 |
| The 93-call session, kWh ($11.62; 3.4 Wh per call) | 0.32 | 0.10–1.05 |

Session arithmetic: $8.28 cached reads × 20 + $1.50 cache writes × 33 + $1.84 output × 55 = 316 Wh. I adopt Carbon's 80k mix as the typical agent call because it sits between Astra's 40k and the recorded 223k.

## Part B: metric and calculator

### 1. Headline unit: a mug of tea, 25 Wh

One mug is 250 ml of water heated from 15 °C to boiling: 0.25 kg × 4.186 kJ/kg·K × 85 K = 89 kJ = 24.7 Wh, about 28 Wh at the wall with kettle losses, rounded to 25. Source: specific heat of water, https://webbook.nist.gov/chemistry/fluid/ . Cross-check: UK advice leaflets put a full kettle boil at about 0.1 kWh, four mugs (https://www.nea.org.uk/get-help/leaflets/how-much-do-your-electrical-items-cost-to-run/). Boundary: electricity at the kettle only; no tea, milk or water supply.

Why it wins: anyone can check it with school physics, it does not depend on a contested study, and 1 kWh is 40 mugs. It fits a site named after snacks and its UK author. Netflix hours are the obvious rival, but the published figure moved from 6.1 kWh to 0.077 kWh per hour between estimates, so it would import a second uncertain number into the headline. Coffee is worse because an espresso machine's standby heat dominates. A slice of toast (20 Wh) is the runner-up and could sit beside the mug as "tea and toast".

### 2. Ladder

| Equivalent | Wh | Boundary | Source |
|---|---:|---|---|
| LED bulb, one hour | 10 | 10 W lamp at the socket | rated power |
| Phone charge | 16 | 13.8 Wh battery plus 15% charger loss (my assumption) | https://www.macrumors.com/2024/09/19/iphone-16-battery-capacities-revealed/ |
| Microwave, one minute | 17 | 1,000 W at the socket | https://www.nea.org.uk/wp-content/uploads/2021/07/advice_leaflet_what_uses_watt.pdf |
| Slice of toast | 20 | 1,000 W toaster, 2.5 minutes, two slices | same leaflet |
| Mug of tea | 25 | kettle only | above |
| Netflix, one hour | 77 | device, home network, transmission and data centre; 2019 average | https://www.carbonbrief.org/factcheck-what-is-the-carbon-footprint-of-streaming-video-on-netflix/ |
| Electric shower, one minute | 150 | 9 kW shower at the socket | NEA leaflet above (7–10.5 kW) |
| Mile in an electric car | 250 | wall to wheels, charging losses included | https://www.fueleconomy.gov/feg/bymodel/2025_Tesla_Model_3.shtml |

The AI figures are facility electricity at the data centre. Only Netflix has a comparable boundary; the page should say so once.

### 3. Calculator

**Inputs.** Provider or one of the 13 models, then one of four ways to state usage:
1. Chats: a count, with a switch between "typical chat" (0.33 Wh) and "average including long and reasoning work" (2.9 Wh). For a named non-OpenAI model, scale by its output price over OpenAI's fleet average of $17.50 per million.
2. Agent hours: hours × calls per hour (default 120, range 60–250) × Wh per call for the model.
3. Token bill: cached-read, cache-write, uncached input and output tokens.
4. Dollars: amount plus a profile, "agent, mostly cached" or "chat and writing, mostly output".

**Formula.** Wh = Σ over token types of tokens × list price × Wh per dollar for that type, using the Anthropic column for Anthropic models and Anthropic × 1.6 for OpenAI; other providers use the cross-provider column. Dollars mode: Anthropic 28 Wh/$ for the agent profile, 50 for the output profile; OpenAI 45 and 80. Agent call for any model: the 80k mix priced at that model's list prices.

**Range.** Multiply and divide the central figure by 3.2. Do not narrow it when adding token types: the errors share one cause (the provider's level), so they move together.

**Output.** One sentence in mugs, then the ladder, then kWh in small type. When the result is under one unit, invert it: "75 typical chats make one mug of tea".

**Default view.** One typical ChatGPT chat, already computed, with three one-click presets: a chat, an hour of coding agent, a $200 month.

### 4. Example results

| Case | Central (range) | What the visitor reads |
|---|---:|---|
| One typical ChatGPT chat | 0.33 Wh (0.1–1.0) | 75 chats make one mug of tea. One chat is 15 seconds of Netflix or 2 minutes of an LED bulb. The average, counting long reasoning and coding turns, is 2.9 Wh: 9 to a mug. |
| One hour of a coding agent on Opus 5.5 (120 calls at 3 Wh, about $14) | 0.36 kWh (0.11–1.15) | 14 mugs of tea (4 to 46), 4.7 hours of Netflix, 2.4 minutes of electric shower, 1.4 miles in an electric car. |
| A month of heavy agent use, $200 Anthropic API bill | 5.6 kWh (1.75–18) | 224 mugs of tea (70 to 720), 73 hours of Netflix, a 37-minute electric shower, 22 miles in an electric car. |

A $200 subscription is not a $200 API bill: subscriptions buy several times more tokens per dollar, so the calculator must ask which one the visitor means.
