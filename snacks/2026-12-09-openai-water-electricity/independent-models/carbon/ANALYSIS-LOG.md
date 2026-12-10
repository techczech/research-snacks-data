# Analysis Log: Electricity from API Prices (Gemini 4 Carbon)

- **2026-12-10T19:31:00Z — Session initialised.**
  - Read `BRIEF.md` and established strict workspace isolation inside `~/gitrepos/01_reading-research/research-snacks-data/scratch/2026-12-10-energy-from-prices/carbon/`.
  - No sibling folders (`fable/`, `astra/`) or existing snack pages read.
  - Plan before seeing any numbers or running code:
    1. Gather primary empirical inputs via web search and direct PDF/URL fetches, logging every query and fetch to `queries.jsonl`:
       - OpenAI July 2026 paper (`https://cdn.openai.com/pdf/inference-energy-and-water-use.pdf`) and blog post (`https://openai.com/index/how-much-water-and-electricity-does-ai-use/`).
       - Google Gemini Apps paper (`https://arxiv.org/abs/2508.15734`, Elsworth et al. 2025).
       - US data centre electricity prices in 2025–2026 (EIA industrial retail tariffs by major data-centre state / US average, hyperscale PPA prices for 2025–2026).
       - AI accelerator / data-centre TCO breakdown (SemiAnalysis / Epoch AI / hyperscaler GPU server TCO: capex amortisation, networking, colocation/facility shell, power & cooling share of inference serving cost; PUE benchmarks).
       - Anthropic and OpenAI 2026 gross margin / cost-of-revenue and OpenAI July 2026 query volume, active users, revenue, and token mix.
       - Transformer inference physics & Roofline / memory-bandwidth energy benchmarks (prefill FLOP-bound vs decode HBM-bandwidth-bound vs KV-cache DRAM/SRAM/SSD read & long-context attention decode energy).
    2. Commit to the full mathematical structure and prior distributions in `ANALYSIS-LOG.md` *before* running `model.py`.
    3. Run `model.py` (fixed seed) to compute prior and posterior distributions; verify against analytical checks; log any diagnostics or model adjustments transparently if needed without retroactive editing.

- **2026-12-10T19:38:00Z — Empirical synthesis and pre-run mathematical specification locked (before running any simulation).**
  - **Empirical anchors gathered (all logged in `queries.jsonl`)**:
    1. *Anthropic S-1/A (Jan–Sep 2026)*: Revenue $33.242B, Cost of Revenue $4.812B (14.48%, gross margin 85.52%). Cost of revenue reflects direct customer-serving inference for paying API and subscription users; pretraining sits in R&D, and free-tier compute plus ~48% cloud-marketplace channel partner fees sit in Sales & Marketing.
    2. *OpenAI 2026 financials & July 2026 traffic*: Q1 2026 revenue $5.7B, Q2 2026 revenue $6.7B (~$2.23B/mo), accelerating sharply in July 2026 toward $35B–$42.6B ARR (~$2.85B July recognized revenue). API + licensing is ~15%–20% of revenue (~80%–85% ChatGPT consumer/Team/Work/Enterprise, Codex, and ChatGPT ads). FY2026 inference cost budgeted at $14.1B (~2/3 paying users, ~1/3 free tier & dev); API gross margin ~70%–75%. Daily ChatGPT+Codex queries: >2.5B/day in July 2025 (~2.57B/day), scaling to ~2.5B–3.8B/day in July 2026 as WAU crossed 1 billion.
    3. *OpenAI July 2026 telemetry (Chun et al., Dec 9, 2026)*: 0.1% sample of July 2026 ChatGPT + Codex queries across >27% of fleet (Google Cloud, Azure, CoreWeave), including all site IT load (accelerators, host CPU/RAM, networking, storage, idle/spare/repair GPUs) × site PUE. Facility electricity per query: median 0.33 Wh (0.25 Wh IT), 90th percentile 2.7 Wh (2.5 Wh IT), mean 2.9 Wh (2.5 Wh IT, implied fleet-mean PUE = 1.16). API traffic excluded and <10% of total token volume.
    4. *Google May 2025 telemetry (Elsworth et al., Aug 2025)*: Median Gemini Apps text prompt = 0.24 Wh total facility energy (0.14 Wh active accelerators, 0.06 Wh host CPU/DRAM, 0.02 Wh idle machines, 0.02 Wh PUE overhead; 1.71× active-accelerator-to-facility multiplier, PUE ~1.09).
    5. *US data-centre electricity tariffs (2026)*: EIA industrial retail average 8.89–9.52 c/kWh (low-cost hubs 5.4–7.0 c/kWh); LevelTen North America P25 PPAs 6.42 c/kWh solar, 6.83 c/kWh wind, plus transmission/firming/capacity charges (~1.2–2.5 c/kWh) yielding ~6.2–11.2 c/kWh delivered.
    6. *Hardware TCO vs CSP GPU rental*: Multi-year reserved H100 (~$1.80–$2.50/GPU-hr, ~1.0–1.2 kW facility/GPU) and B200/GB200 (~$3.50–$5.50/GPU-hr, ~1.3–1.6 kW facility/GPU) imply electricity is ~2.5%–6% of CSP rental cost (because Nvidia silicon + CSP margins sit in the rental denominator), whereas for owner-operated custom ASICs (Google TPUs) or depreciated bare-metal TCO (~$0.65–$1.50/chip-hr), electricity is ~7%–15% of serving cost while internal serving-cost share of API list price is correspondingly lower.

  - **Pre-committed Prior Model (Monte Carlo, `seed = 20261210`, `N = 300,000`)**:
    - Latent vertical-integration index $u \sim \text{Uniform}(0, 1)$ ($u=0$: pure CSP-rented GPU tenant; $u=1$: custom-ASIC owner-operator):
      - Delivered electricity price (\$/kWh): $p_{\text{elec}} \sim \text{LogNormal}(\ln 0.083,\; 0.18^2)$.
      - Non-electricity serving cost per facility kWh (\$/kWh): $\ln h_{\text{non-elec}} \sim \mathcal{N}(\ln 2.05 - u \ln(2.05/0.82),\; 0.30^2)$, giving structural electricity share of serving cost:
        $$s_{\text{elec}} = \frac{p_{\text{elec}}}{h_{\text{non-elec}} + p_{\text{elec}}}.$$
      - Direct compute serving-cost share of API list-price spend: $\ln c_{\text{serve}} \sim \mathcal{N}(\ln 0.22 - u \ln(0.22/0.115),\; 0.24^2)$, clipped to $[0.05, 0.65]$.
      - Fleet-average facility Wh per dollar of blended API list-price spend:
        $$W_{\$, \text{avg}} = 1000 \cdot \frac{c_{\text{serve}} \cdot s_{\text{elec}}}{p_{\text{elec}}} = \frac{1000 \cdot c_{\text{serve}}}{h_{\text{non-elec}} + p_{\text{elec}}}.$$
    - **Token-Type Physical Submodel & Fleet Conservation**:
      - Relative to short-context output token facility energy $e_{\text{out,0}}$:
        - Uncached prefill energy ratio: $r_{\text{in}} \sim \text{LogNormal}(\ln 0.12,\; 0.28^2)$.
        - 5-minute cache-write energy ratio: $r_{\text{cw}} = r_{\text{in}} (1 + \alpha_{\text{store}})$, $\alpha_{\text{store}} \sim \text{LogNormal}(\ln 0.08,\; 0.35^2)$.
        - Cached-read direct reload/setup ratio (excluding decode steps): $r_{\text{cr,0}} \sim \text{LogNormal}(\ln 0.0030,\; 0.40^2)$.
        - Decode KV-cache streaming doubling context length (tokens): $L_{\text{double}} \sim \text{LogNormal}(\ln 120000,\; 0.45^2)$, so decoding $m_{\text{out}}$ tokens over total context $L$ costs $m_{\text{out}} \, e_{\text{out,0}} (1 + L / L_{\text{double}})$.
      - Fleet-wide API revenue shares $(w_{\text{out}}, w_{\text{in}}, w_{\text{cw}}, w_{\text{cr}}) \sim \text{Dirichlet}(25, 12.5, 3.5, 9.0)$ and fleet-average decode context $\bar{L}_{\text{fleet}} \sim \text{LogNormal}(\ln 22000,\; 0.35^2)$ enforce exact conservation between $W_{\$, \text{avg}}$ and short-context output Wh/\$:
        $$\bar{\eta}_{\text{fleet}} = w_{\text{out}}\!\left(1 + \frac{\bar{L}_{\text{fleet}}}{L_{\text{double}}}\right) + w_{\text{in}}\!\left(\frac{r_{\text{in}}}{0.20}\right) + w_{\text{cw}}\!\left(\frac{r_{\text{cw}}}{0.25}\right) + w_{\text{cr}}\!\left(\frac{r_{\text{cr,0}}}{0.02}\right), \qquad W_{\$, \text{out,0}} = \frac{W_{\$, \text{avg}}}{\bar{\eta}_{\text{fleet}}}.$$
      - Individual model dispersion around the price line: $\delta_m \sim \text{LogNormal}(0,\; 0.18^2)$, with output-equivalent list price anchor $p_{\text{anchor}, m} = 0.65 \, p_{\text{out}, m} + 0.35 \, (5 \, p_{\text{in}, m})$ (equal to $p_{\text{out}, m}$ for all 12 models with 1:5 pricing, and $\$28.25$ for GPT-5.6 Sol at $\$5/\$30$). Standalone 1M-output benchmark evaluated at reference prompt context $L_{\text{bench}} = 2{,}000$ tokens.
      - Claude Code Opus 5.5 session ($20.7\text{M}$ cached reads, $0.30\text{M}$ cache writes, $200$ uncached input, $92\text{k}$ output; list bill $\$11.6208$): output-weighted effective cached context per decode step $\bar{L}_{\text{eff}} \sim \text{ClippedLogNormal}(\ln 95000,\; 0.25^2,\; [35000, 185000])$.

  - **Pre-committed OpenAI July 2026 Likelihood (Importance Weighting to Posterior)**:
    - Provider heterogeneity offset for OpenAI relative to industry mean: $\Delta_{\text{OAI}} \sim \mathcal{N}(0,\; 0.20^2)$.
    - July 2026 OpenAI recognized monthly revenue ($B): $R_{\text{July}} \sim \text{LogNormal}(\ln 2.85,\; 0.13^2)$.
    - API share of OpenAI July 2026 revenue: $\text{logit}(\phi_{\text{rev, API}}) \sim \mathcal{N}(\text{logit}(0.18),\; 0.22^2)$.
    - Daily ChatGPT + Codex queries (billions/day): $Q_{\text{day}} \sim \text{LogNormal}(\ln 2.95,\; 0.15^2)$.
    - Free-tier + flat-subscription API-list-equivalent compute multiplier per dollar of ChatGPT+Codex revenue: $\lambda_{\text{app/API}} \sim \text{LogNormal}(\ln 1.70,\; 0.22^2)$.
    - Predicted July 2026 mean facility Wh per ChatGPT/Codex query:
      $$\bar{E}_{q, \text{pred}} = W_{\$, \text{avg}} \, e^{\Delta_{\text{OAI}}} \cdot \frac{(1 - \phi_{\text{rev, API}}) \, R_{\text{July}} \times 10^9}{31 \cdot Q_{\text{day}} \times 10^9} \cdot \lambda_{\text{app/API}}.$$
    - Observation likelihood against OpenAI's measured $\bar{E}_{q, \text{obs}} = 2.9\text{ Wh/query}$ (with 27%-fleet extrapolation / regional-PUE measurement uncertainty $\sigma_{\text{obs}} = 0.12$):
      $$w_i \propto \exp\!\left(-\frac{1}{2}\left(\frac{\ln 2.9 - \ln \bar{E}_{q, \text{pred}, i}}{0.12}\right)^2\right).$$

- **2026-12-10T19:41:00Z — Monte Carlo execution and invariant verification completed.**
  - Executed `model.py` (`N = 300,000`, `SEED = 20261210`) under both system `python3` (NumPy 2.2.6) and `uv run` (NumPy 2.4.6); outputs matched bit-for-bit and wrote `results.csv`.
  - **Zero post-hoc parameter changes**: all pre-committed prior and likelihood distributions were retained unchanged.
  - **Verification checks passed**:
    1. *Fleet token-type energy conservation*: reconstructed blended `Wh/$` across `(w_out, w_in, w_cw, w_cr)` matched macro `wh_per_dollar_avg` on all 300,000 draws to `5.58e-16` max relative error.
    2. *Importance-sampling stability*: Kish Effective Sample Size `ESS = 56,962` (19.0% efficiency); maximum single draw weight share `max(w)/sum(w) < 1e-3`.
    3. *Blended Wh per dollar*: Prior `114.91 Wh/$` (90% `[61.83, 211.05]`) → Posterior `88.14 Wh/$` (90% `[56.57, 136.80]`).
    4. *Opus 5.5 kWh per million output tokens*: Prior `2.8385 kWh` (90% `[1.3891, 5.7538]`) → Posterior `2.1807 kWh` (90% `[1.2363, 3.8339]`). The 2 December one-line hypothesis (`4.21 kWh/M` = `210.5 Wh/$`) sits at the `82.0th` percentile of the Opus 5.5 prior (`94.9th` of blended `Wh/$` prior) and `97.2nd` percentile of the Opus 5.5 posterior, because pairing a 20% CSP-tenant cost-of-revenue with a 10% owner-TCO electricity share omits Nvidia/CSP margins from the serving-cost denominator.
    5. *Out-of-sample micro-prompt check*: for a `1,000 uncached input + 500 output` query, posterior medians are `0.25 Wh` on Gemini 3.8 Flash (`$0.75/$3.75`) and `0.34 Wh` on GPT-6.1 Terra (`$1/$5`), aligning closely with Google's May 2025 median (`0.24 Wh`) and OpenAI's July 2026 median (`0.33 Wh`).
    6. *Opus 5.5 Claude Code agent session (`$11.6208` list bill)*: flat single `Wh/$` gives posterior `1,023.3 Wh` (90% `[602.4, 1,737.2]`); physical token-type model gives posterior `593.3 Wh` (90% `[329.2, 1,079.4]`), a `0.58×` ratio (90% `[0.45×, 0.77×]`). Posterior component medians: `197.1 Wh` base decode, `156.3 Wh` long-context decode KV-cache streaming, `133.3 Wh` cached-read KV reload/setup, `83.8 Wh` 5-minute cache writes, `0.05 Wh` uncached prefill.
