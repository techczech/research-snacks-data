# Model council, round 2: Gemini 4 Carbon (10 Dec 2026)

FOR AGENTS.

## Part A: Converge

### 1. Agreements

- **Serving compute electricity (φ):** Rented cloud GPUs embed Nvidia and lessor markups diluting power to ~3%–4% of serving cost (~300–350 Wh/compute-$, vs 500–700 Wh/$ owned).
- **Provider margins:** Anthropic’s filed 14.5% cost share pulls its blended Wh/$ ~25%–35% below OpenAI’s and ~45% below Google’s custom-TPU fleet.
- **Token-type hierarchy:** Short-context output carries the highest Wh/$, then uncached input (~0.60×), 5-minute cache writes (~0.52×), and direct cached reads (~0.15×; ~0.50× including decode KV streaming).
- **Skewed July 2026 mean:** OpenAI’s 2.9 Wh mean is 9× its 0.33 Wh median because multi-call reasoning and Codex turns (~1,100–1,500 decode tokens plus cached prefixes) dominate.
- **Interval widths:** Carbon Round 0 (2.4×) was overconfident and Astra (12× blended, 77× per-model) unphysically wide; honest 90% intervals span ~7× blended and ~11× per model.

### 2. Remaining disagreements

- **Blended and OpenAI Wh/$ — 65 Wh/$ (OpenAI 68) vs Fable’s 50 Wh/$ (OpenAI 55):** Fable read OpenAI’s "<10% API token share" (~22% revenue) as API dollars buying one-third the energy of ChatGPT dollars. **Deciding argument:** Raw tokens are >80% near-zero-energy cached reads in chat/Codex loops and free nano models, whereas API revenue concentrates in uncached prompts and frontier decode burning 20–300× more energy/token—so <10% of tokens carries ~16%–20% of energy.
- **Anthropic baseline and Opus 5.5 output — 1.4 kWh/M (70 Wh/$ output, 50 Wh/$ blended) vs Fable’s 1.0 kWh/M (50 Wh/$) and Astra’s 1.2 kWh/M (60 Wh/$):** Both multiplied 14.5% cost share by ~300 Wh/compute-$. **Deciding argument:** Anthropic serves heavily on AWS Trainium2 and Google TPUs (~430 Wh/compute-$ without Nvidia markup), and 50 Wh/$ puts Haiku 5.5 ($0.50/M) at 25 Wh/M facility (~12 Wh/M GPU-only), violating ML.ENERGY’s measured 42–87 Wh/M B200 GPU floor for a 32B model.
- **Opus 5.5 agent context and 93-call session — 2.9 kWh/M and 0.51 kWh vs Astra (2.1 kWh/M; 0.32 kWh) and Fable (2.0 kWh/M; 0.28 kWh):** Splitting the gap toward Astra’s 40k/1,000 mix gives a typical call of 60k cached, 2.5k write, 500 uncached input, and 1,000 output tokens ($0.0585, 2.9 Wh). **Deciding argument:** The 93-call session ($11.62) averaged 20.7M ÷ 93 = 223k cached tokens/call rather than Astra’s 95k (lifting Astra to 0.44 kWh), plus ~87 Wh of direct KV-paging reload omitted by Fable.

### 3. Final figures (90% intervals)

| Metric | Central (90%) | Provider split / basis |
|---|---:|---|
| Wh per blended API dollar | **65 Wh/$** (24–175) | Anthropic 50 (20–125); OpenAI 68 (28–165); Google 88 (32–240) |
| Wh per output dollar (short context) | **85 Wh/$** (31–230) | Anthropic 70; OpenAI 90; Google 115 (1.00×) |
| Wh per uncached input dollar | **51 Wh/$** (19–140) | 0.60× output (Anthropic 42; OpenAI 54; Google 69) |
| Wh per 5-min cache-write dollar | **44 Wh/$** (16–120) | 0.52× output (Anthropic 36; OpenAI 47; Google 60) |
| Wh per cached-read dollar | **42 Wh/$** (15–115) | 0.50× incl. KV streaming; **13 Wh/$** (4.5–36) direct |
| Opus 5.5 / 1M output (output only) | **1.4 kWh** (0.42–4.6) | Short context ($20 at Anthropic 70 Wh/$) |
| Opus 5.5 / 1M output (typical agent) | **2.9 kWh** (0.88–9.6) | 1,000 typical calls ($58.50 bill) |
| Wh per average ChatGPT/Codex query | **2.9 Wh** (2.4–3.5) | Metered July 2026 mean (median 0.33 Wh) |
| Wh per average Opus 5.5 agent call | **2.9 Wh** (0.88–9.6) | 60k cached, 2.5k write, 500 in, 1k out ($0.0585) |
| 93-call Opus 5.5 session ($11.62) | **0.51 kWh** (0.15–1.7) | 20.7M cached (223k/call), 0.30M write, 200 in, 92k out |

## Part B: Everyday-equivalents metric and calculator

### 1. Headline unit: One slice of toast (25 Wh)

**Figure, source, and boundary:** **25 Wh**—half of a 3-minute, 2-slice cycle (50 Wh) in a 1 kW pop-up toaster (David MacKay, *Sustainable Energy — Without the Hot Air*, Ch. 7, p. 50: https://www.withouthotair.com/c7/page_50.shtml). Counts **wall-socket electricity at the toaster only** (zero manual standby; excludes bread farming/baking, matching data-centre facility power excluding chip manufacturing).

**Why toast wins:** First, it is literally a snack—fitting *Research Snacks*—scaling from crumbs to slices to 20-slice loaves (500 Wh). Second, self-timed pop-up cycles vary <30%, whereas "cups of coffee" span 10× by method (35 Wh exact-fill mug boil, 100 Wh overfilled kettle, 350 Wh hotplate drip pot). Third, unlike Netflix minutes—where IEA’s ~0.08 kWh/hr (~1.3 Wh/min) combines screen (~72%), network (~23%), and data centre (~5%), varying 10× from phone (12 Wh/hr) to 65-inch TV (120 Wh/hr) and colliding with debunked 2019 Shift Project claims—toast is pure resistive wall power.

### 2. Ladder of 8 everyday equivalents

| Equivalent | Wh | Boundary counted | Primary source |
|---|---:|---|---|
| 1 min Netflix streaming | **1.3** | Screen (~72%) + network (~23%) + data centre (~5%) (~0.08 kWh/hr) | https://www.iea.org/commentaries/the-carbon-footprint-of-streaming-video-fact-checking-the-headlines |
| 1 smartphone charge (0–100%) | **15** | Wall AC (~12.7 Wh cell ÷ 87.9% adapter × 95% charger) | https://www.apple.com/environment/pdf/products/iphone/iPhone_14_PER_Sept2022.pdf |
| **1 slice of toast (headline)** | **25** | Wall draw, half of 3-min cycle on 1 kW 2-slice toaster | https://www.withouthotair.com/c7/page_50.shtml |
| 1 mug boiled water (300 mL) | **35** | Wall kettle draw (29.6 Wh heat 15→100°C ÷ 85% efficiency) | https://assets.publishing.service.gov.uk/media/5a7c2fd940f0b67d0b11f6df/10043_R66141HouseholdElectricitySurveyFinalReportissue4.pdf |
| 1 typical UK kettle boil (~0.9 L) | **100** | Metered household wall draw per boil (habitual overfilling) | https://assets.publishing.service.gov.uk/media/5a7c2fd940f0b67d0b11f6df/10043_R66141HouseholdElectricitySurveyFinalReportissue4.pdf |
| 1 min hot electric shower | **150** | Instantaneous heater circuit (9 kW midpoint of 7–10.5 kW) | https://www.nea.org.uk/wp-content/uploads/2022/03/Electricity-Consumption-Around-the-Home.pdf |
| 1 mile in an electric car | **300** | Wall-to-wheel AC incl. charger losses (30 kWh/100 mi EPA) | https://www.epa.gov/greenvehicles/fuel-economy-and-ev-range-testing |
| 1 hr electric oven baking | **1,200** | Wall circuit at 180–200°C (~50% thermostat duty, 2.4 kW oven) | https://www.nea.org.uk/wp-content/uploads/2022/03/Electricity-Consumption-Around-the-Home.pdf |

### 3. The calculator

- **Default one-click view:** Loads on **"1 ChatGPT chat"** with three one-click pills (*1 ChatGPT chat*, *1 Opus coding-agent hour*, *$200 heavy agent month*) so casual visitors see a live result immediately.
- **Inputs:** (1) **Model/provider:** any of the 13 models (Dec 2026 $P_{\text{in}}, P_{\text{out}}$ per million, $P_{\text{cw}}=1.25 P_{\text{in}}$, $P_{\text{cr}}=0.10 P_{\text{in}}$; provider $W_{\text{out},p}$ = Anthropic 70, OpenAI 90, Google 115, Cross-provider 85 Wh/$; blended $W_{\text{blend},p}$ = 50, 68, 88, 65 Wh/$). (2) **Usage:** *Chats* $Q$ (4k cached, 1k in, 500 out; or metered 2.9 Wh ChatGPT preset), *Agent hours* $H$ ($50H$ calls × [60k cached, 2.5k write, 500 in, 1k out]), *Token bill* $(N_{\text{cr}}, N_{\text{cw}}, N_{\text{in}}, N_{\text{out}})$ in millions (optional calls $C$), or *Dollars* $D$.
- **Formula:** Unsplit dollars: $E_{50} = D \cdot W_{\text{blend},p}$. Token/preset bills ($D_k = N_k P_k$): with calls $C$ ($L = 10^6 N_{\text{cr}}/C$), $E_{50} = W_{\text{out},p}[D_{\text{out}}(1 + L/120{,}000) + 0.60 D_{\text{in}} + 0.52 D_{\text{cw}} + 0.15 D_{\text{cr}}]$; without $C$, $E_{50} = W_{\text{out},p}(D_{\text{out}} + 0.60 D_{\text{in}} + 0.52 D_{\text{cw}} + 0.50 D_{\text{cr}})$.
- **Outputs:** Central Wh/kWh, **slices of toast** ($E/25$), and two nearest ladder units, each with its **90% range** ($\div/\times 1.22$ metered ChatGPT; $\div/\times 2.7$ blended dollars [$\div/\times 2.5$ provider]; $\div/\times 3.3$ single-model).

### 4. Three visitor examples

1. **One ChatGPT-style chat (metered mean):** **2.9 Wh** (2.4–3.5 Wh) — **0.12 slices of toast** (0.10–0.14; ~9 queries/slice), **2.2 min Netflix** (1.8–2.6), or **19% phone charge** *(median chat, 0.33 Wh: 1/75th slice)*.
2. **One hour Opus 5.5 coding agent (50 calls, $2.93 bill):** **145 Wh** (44–480 Wh) — **5.8 slices of toast** (1.8–19), **1.0 min hot electric shower** (0.29–3.2), or **1.4 kettle boils** (0.44–4.8).
3. **One month heavy agent use ($200 blended bill):** **13 kWh** (4.8–35 kWh) — **520 slices of toast / 26 loaves** (190–1,400), **43 EV miles** (16–117), or **11 oven hours** (4.0–29) *(Anthropic $200: **10 kWh** [4.0–25] = **400 slices / 20 loaves**)*.
