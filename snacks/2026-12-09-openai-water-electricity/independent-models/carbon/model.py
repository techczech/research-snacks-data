#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""
Bayesian Monte Carlo price-to-electricity model for frontier AI inference (Dec 2026).

Builds a structural price-chain prior for facility electricity per dollar of API
list-price spend, enforces fleet-wide energy conservation across physical token
types (prefill, cache writes, cached KV reads, short-context decode, and
long-context decode KV-cache streaming), and updates to a posterior via
importance weighting against OpenAI's July 2026 measured facility electricity
(Chun et al., Dec 2026) combined with July 2026 query volume and revenue.
"""

from __future__ import annotations

import csv
from pathlib import Path
import numpy as np

SEED = 20261210
N_DRAWS = 300_000

MODELS: list[tuple[str, float, float]] = [
    ("Claude Fable 5.2", 8.00, 40.00),
    ("GPT-6.2 Astra", 8.00, 40.00),
    ("GPT-5.6 Sol (July 2026)", 5.00, 30.00),
    ("Gemini 4 Carbon", 4.00, 20.00),
    ("Claude Opus 5.5", 4.00, 20.00),
    ("Gemini 4 Neon", 3.00, 15.00),
    ("GPT-6.2 Sol", 2.00, 10.00),
    ("Claude Sonnet 5.5", 2.00, 10.00),
    ("Gemini 4 Hydrogen", 1.50, 7.50),
    ("GPT-6.1 Terra", 1.00, 5.00),
    ("Gemini 3.8 Flash", 0.75, 3.75),
    ("GPT-6 Luna", 0.10, 0.50),
    ("Claude Haiku 5.5", 0.10, 0.50),
]


def weighted_quantiles(
    values: np.ndarray,
    weights: np.ndarray | None = None,
    qs: tuple[float, ...] = (0.05, 0.50, 0.95),
) -> np.ndarray:
    """Compute weighted (or unweighted) quantiles with mid-bin CDF interpolation."""
    if weights is None:
        return np.quantile(values, qs)
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    total_w = np.sum(w)
    cdf = (np.cumsum(w) - 0.5 * w) / total_w
    return np.interp(qs, cdf, v)


def weighted_percentile_rank(
    values: np.ndarray,
    threshold: float,
    weights: np.ndarray | None = None,
) -> float:
    """Return P(X <= threshold) in percent under unweighted or weighted draws."""
    mask = (values <= threshold).astype(float)
    if weights is None:
        return float(100.0 * np.mean(mask))
    return float(100.0 * np.sum(mask * weights) / np.sum(weights))


def run_model() -> None:
    rng = np.random.default_rng(SEED)
    out_dir = Path(__file__).resolve().parent

    # -------------------------------------------------------------------------
    # 1. Macro Price-Chain Prior for Fleet-Average API Spend (Wh per $)
    # -------------------------------------------------------------------------
    # u in [0, 1]: latent vertical-integration index
    #   u = 0 -> pure CSP-rented GPU tenant (e.g. OpenAI on Azure/CoreWeave/GCP)
    #   u = 1 -> vertically integrated custom-ASIC owner-operator (e.g. Google TPU)
    u = rng.uniform(0.0, 1.0, size=N_DRAWS)

    # Delivered US large data-centre electricity price ($/kWh), blending
    # industrial retail tariffs and hyperscale PPAs + transmission/firming
    p_elec = np.exp(rng.normal(np.log(0.083), 0.18, size=N_DRAWS))

    # Non-electric serving cost per kWh of facility electricity ($/kWh):
    # higher under CSP GPU rental (Nvidia + CSP margin in denominator),
    # lower under owned custom-ASIC / amortized bare-metal TCO.
    mu_ln_h = np.log(2.05) - u * np.log(2.05 / 0.82)
    h_non_elec = np.exp(rng.normal(mu_ln_h, 0.30, size=N_DRAWS))

    # Structural electricity share of serving cost (positively coupled to p_elec)
    s_elec = p_elec / (h_non_elec + p_elec)

    # Direct compute serving-cost share of API list-price spend
    mu_ln_c = np.log(0.22) - u * np.log(0.22 / 0.115)
    c_serve = np.clip(np.exp(rng.normal(mu_ln_c, 0.24, size=N_DRAWS)), 0.05, 0.65)

    # Facility Wh per dollar of blended API list-price spend
    wh_per_dollar_avg = 1000.0 * c_serve * s_elec / p_elec

    # -------------------------------------------------------------------------
    # 2. Physical Token-Type Model & Fleet Energy Conservation
    # -------------------------------------------------------------------------
    # Ratios relative to short-context decode energy per output token (e_out_0):
    # - r_in: parallel GEMM prefill vs memory-bandwidth-bound sequential decode
    r_in = np.exp(rng.normal(np.log(0.12), 0.28, size=N_DRAWS))
    # - r_cw: 5-minute cache write = prefill + KV serialization & DRAM refresh
    alpha_store = np.exp(rng.normal(np.log(0.08), 0.35, size=N_DRAWS))
    r_cw = r_in * (1.0 + alpha_store)
    # - r_cr0: direct cached-read KV block reload & suffix cross-attention (pre-decode)
    r_cr0 = np.exp(rng.normal(np.log(0.0030), 0.40, size=N_DRAWS))
    # - l_double: context length (tokens) at which decode energy per output token
    #   doubles due to per-step HBM KV-cache streaming and attention FLOPs
    l_double = np.exp(rng.normal(np.log(120_000.0), 0.45, size=N_DRAWS))

    # Fleet-wide API revenue shares (output, uncached input, cache write, cached read)
    w_shares = rng.dirichlet(np.array([25.0, 12.5, 3.5, 9.0]), size=N_DRAWS)
    w_out, w_in, w_cw, w_cr = (
        w_shares[:, 0],
        w_shares[:, 1],
        w_shares[:, 2],
        w_shares[:, 3],
    )
    l_fleet = np.exp(rng.normal(np.log(22_000.0), 0.35, size=N_DRAWS))

    # Under standard 1:5 pricing (p_in = 0.20 p_out, p_cw = 0.25 p_out, p_cr = 0.02 p_out),
    # enforce exact fleet-wide conservation of facility Wh per blended API dollar:
    eta_fleet = (
        w_out * (1.0 + l_fleet / l_double)
        + w_in * (r_in / 0.20)
        + w_cw * (r_cw / 0.25)
        + w_cr * (r_cr0 / 0.02)
    )
    wh_per_dollar_out0 = wh_per_dollar_avg / eta_fleet
    wh_per_dollar_in = wh_per_dollar_out0 * (r_in / 0.20)
    wh_per_dollar_cw = wh_per_dollar_out0 * (r_cw / 0.25)
    wh_per_dollar_cr_direct = wh_per_dollar_out0 * (r_cr0 / 0.02)

    # Invariant Check 1: exact fleet energy conservation across token types
    reconstructed_avg = (
        w_out * wh_per_dollar_out0 * (1.0 + l_fleet / l_double)
        + w_in * wh_per_dollar_in
        + w_cw * wh_per_dollar_cw
        + w_cr * wh_per_dollar_cr_direct
    )
    max_rel_err = float(
        np.max(np.abs(reconstructed_avg - wh_per_dollar_avg) / wh_per_dollar_avg)
    )
    assert max_rel_err < 1e-10, f"Conservation check failed: {max_rel_err}"

    # Individual model margin/hardware dispersion around the price scaling line
    delta_model = np.exp(rng.normal(0.0, 0.18, size=N_DRAWS))

    # -------------------------------------------------------------------------
    # 3. OpenAI July 2026 Empirical Likelihood (Bayesian Importance Update)
    # -------------------------------------------------------------------------
    # OpenAI provider offset relative to industry mean log(Wh/$)
    delta_oai = rng.normal(0.0, 0.20, size=N_DRAWS)
    wh_per_dollar_oai = wh_per_dollar_avg * np.exp(delta_oai)

    # July 2026 OpenAI monthly recognized revenue ($B)
    rev_july_b = np.exp(rng.normal(np.log(2.85), 0.13, size=N_DRAWS))
    # API share of OpenAI July 2026 revenue (logit-normal, median 18%)
    logit_phi_api = rng.normal(np.log(0.18 / 0.82), 0.22, size=N_DRAWS)
    phi_rev_api = 1.0 / (1.0 + np.exp(-logit_phi_api))
    # Daily ChatGPT + Codex queries in July 2026 (billions/day; 31 days in July)
    q_day_b = np.exp(rng.normal(np.log(2.95), 0.15, size=N_DRAWS))
    # ChatGPT + Codex realized revenue per query ($)
    rev_per_query_app = ((1.0 - phi_rev_api) * rev_july_b) / (31.0 * q_day_b)

    # API-list-price compute value served per $ of ChatGPT+Codex revenue
    # (accounts for ~1/3 free-tier compute + flat-rate Pro/Codex usage wedge)
    lambda_app_api = np.exp(rng.normal(np.log(1.70), 0.22, size=N_DRAWS))

    # Predicted July 2026 mean facility Wh per ChatGPT/Codex query
    e_query_pred = wh_per_dollar_oai * rev_per_query_app * lambda_app_api

    # Likelihood against OpenAI measured mean = 2.9 Wh/query (Chun et al., Dec 2026)
    e_query_obs = 2.9
    sigma_obs = 0.12
    log_lik = -0.5 * ((np.log(e_query_obs) - np.log(e_query_pred)) / sigma_obs) ** 2
    weights = np.exp(log_lik - np.max(log_lik))

    # Invariant Check 2: Effective Sample Size (Kish ESS)
    ess = float((np.sum(weights) ** 2) / np.sum(weights**2))
    max_w_share = float(np.max(weights) / np.sum(weights))
    assert ess > 20_000, f"ESS too low: {ess}"
    assert max_w_share < 1e-3, f"Max importance weight too large: {max_w_share}"

    # -------------------------------------------------------------------------
    # 4. Agent Session Calculations (Claude Opus 5.5, $4/$20)
    # -------------------------------------------------------------------------
    n_cr = 20.7e6
    n_cw = 0.30e6
    n_in = 200.0
    n_out = 92_000.0

    p_in_opus = 4.00
    p_out_opus = 20.00
    p_cr_opus = 0.10 * p_in_opus   # $0.40 / M
    p_cw_opus = 1.25 * p_in_opus   # $5.00 / M

    bill_cr = (n_cr / 1e6) * p_cr_opus
    bill_cw = (n_cw / 1e6) * p_cw_opus
    bill_in = (n_in / 1e6) * p_in_opus
    bill_out = (n_out / 1e6) * p_out_opus
    total_session_bill = bill_cr + bill_cw + bill_in + bill_out
    assert abs(total_session_bill - 11.6208) < 1e-9

    # Way 1: Single blended Wh/$ applied to the $11.6208 session bill (with model dispersion)
    session_wh_flat = total_session_bill * wh_per_dollar_avg * delta_model

    # Way 2: Physical token-type model for Opus 5.5
    # Output-weighted effective cached context length across the session's turns
    l_eff_session = np.clip(
        np.exp(rng.normal(np.log(95_000.0), 0.25, size=N_DRAWS)),
        35_000.0,
        185_000.0,
    )
    # Short-context output energy per token for Opus 5.5 (Wh/token)
    e_out0_opus_wh = (p_out_opus * wh_per_dollar_out0 * delta_model) / 1e6

    e_sess_in = n_in * r_in * e_out0_opus_wh
    e_sess_cw = n_cw * r_cw * e_out0_opus_wh
    e_sess_cr_direct = n_cr * r_cr0 * e_out0_opus_wh
    e_sess_out_base = n_out * e_out0_opus_wh
    e_sess_out_kv_att = n_out * (l_eff_session / l_double) * e_out0_opus_wh

    session_wh_token_model = (
        e_sess_in
        + e_sess_cw
        + e_sess_cr_direct
        + e_sess_out_base
        + e_sess_out_kv_att
    )

    # Effective Wh per cached-read dollar when attributing the session's decode KV
    # streaming energy to the cached prefix that caused it (without delta_model noise
    # for the macro token-type comparison row):
    e_out0_macro_per_pout = wh_per_dollar_out0 / 1e6
    wh_per_dollar_cr_with_session_decode = (
        (n_cr * r_cr0 + n_out * (l_eff_session / l_double))
        * (p_out_opus * e_out0_macro_per_pout)
        / bill_cr
    )

    # -------------------------------------------------------------------------
    # 5. Assemble results.csv
    # -------------------------------------------------------------------------
    rows: list[dict[str, str]] = []

    def add_row(
        category: str,
        metric: str,
        model_name: str,
        unit: str,
        p_in_val: str,
        p_out_val: str,
        samples: np.ndarray,
        decimals: int = 4,
    ) -> tuple[np.ndarray, np.ndarray]:
        pr = weighted_quantiles(samples, None)
        po = weighted_quantiles(samples, weights)
        fmt = f"{{:.{decimals}f}}"
        rows.append(
            {
                "category": category,
                "metric": metric,
                "model": model_name,
                "unit": unit,
                "input_price_per_m": p_in_val,
                "output_price_per_m": p_out_val,
                "prior_p05": fmt.format(pr[0]),
                "prior_p50": fmt.format(pr[1]),
                "prior_p95": fmt.format(pr[2]),
                "posterior_p05": fmt.format(po[0]),
                "posterior_p50": fmt.format(po[1]),
                "posterior_p95": fmt.format(po[2]),
            }
        )
        return pr, po

    # Headline Wh per dollar + token-type Wh per dollar
    pr_whd, po_whd = add_row(
        "wh_per_dollar",
        "Wh per dollar of API spend (blended fleet average)",
        "All models",
        "Wh/$",
        "",
        "",
        wh_per_dollar_avg,
        decimals=2,
    )
    add_row(
        "wh_per_dollar_token_type",
        "Wh per output dollar (short context)",
        "All models (1:5 pricing)",
        "Wh/$",
        "",
        "",
        wh_per_dollar_out0,
        decimals=2,
    )
    add_row(
        "wh_per_dollar_token_type",
        "Wh per uncached input dollar",
        "All models (1:5 pricing)",
        "Wh/$",
        "",
        "",
        wh_per_dollar_in,
        decimals=2,
    )
    add_row(
        "wh_per_dollar_token_type",
        "Wh per 5m cache-write dollar",
        "All models (1.25x input)",
        "Wh/$",
        "",
        "",
        wh_per_dollar_cw,
        decimals=2,
    )
    add_row(
        "wh_per_dollar_token_type",
        "Wh per cached-read dollar (direct KV reload only)",
        "All models (0.1x input)",
        "Wh/$",
        "",
        "",
        wh_per_dollar_cr_direct,
        decimals=2,
    )
    add_row(
        "wh_per_dollar_token_type",
        "Wh per cached-read dollar (incl. session decode KV streaming)",
        "Claude Opus 5.5 session mix",
        "Wh/$",
        "0.40",
        "20.00",
        wh_per_dollar_cr_with_session_decode,
        decimals=2,
    )

    # Per-model kWh per million output tokens (at reference 2k prompt context)
    opus_kwh_stats = None
    for name, p_in_m, p_out_m in MODELS:
        p_anchor = 0.65 * p_out_m + 0.35 * (5.0 * p_in_m)
        kwh_per_m_out = (
            p_anchor
            * wh_per_dollar_out0
            * (1.0 + 2_000.0 / l_double)
            * delta_model
            / 1000.0
        )
        pr_m, po_m = add_row(
            "kwh_per_million_output_tokens",
            "kWh per million output tokens",
            name,
            "kWh/1M_output_tokens",
            f"{p_in_m:.2f}",
            f"{p_out_m:.2f}",
            kwh_per_m_out,
            decimals=4,
        )
        if name == "Claude Opus 5.5":
            opus_kwh_stats = (pr_m, po_m, kwh_per_m_out)

    # Per-model Wh for a query of 1,000 uncached input + 500 output tokens
    # (average KV context during the 500 decode steps is 1,000 + 250 = 1,250 tokens)
    for name, p_in_m, p_out_m in MODELS:
        p_anchor = 0.65 * p_out_m + 0.35 * (5.0 * p_in_m)
        e_out0_wh_tok = (p_anchor * wh_per_dollar_out0 * delta_model) / 1e6
        query_wh = e_out0_wh_tok * (
            1_000.0 * r_in + 500.0 * (1.0 + 1_250.0 / l_double)
        )
        add_row(
            "query_1000in_500out_wh",
            "Wh for query of 1000 uncached input + 500 output tokens",
            name,
            "Wh",
            f"{p_in_m:.2f}",
            f"{p_out_m:.2f}",
            query_wh,
            decimals=4,
        )

    # Agent session rows (both ways)
    pr_sess_flat, po_sess_flat = add_row(
        "agent_session_wh",
        "Wh for Opus 5.5 agent session (single Wh/$ applied to $11.62 bill)",
        "Claude Opus 5.5",
        "Wh",
        "4.00",
        "20.00",
        session_wh_flat,
        decimals=1,
    )
    pr_sess_tok, po_sess_tok = add_row(
        "agent_session_wh",
        "Wh for Opus 5.5 agent session (token-type physical model)",
        "Claude Opus 5.5",
        "Wh",
        "4.00",
        "20.00",
        session_wh_token_model,
        decimals=1,
    )

    csv_path = out_dir / "results.csv"
    fieldnames = [
        "category",
        "metric",
        "model",
        "unit",
        "input_price_per_m",
        "output_price_per_m",
        "prior_p05",
        "prior_p50",
        "prior_p95",
        "posterior_p05",
        "posterior_p50",
        "posterior_p95",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # -------------------------------------------------------------------------
    # 6. Print Summary & Diagnostics
    # -------------------------------------------------------------------------
    assert opus_kwh_stats is not None
    pr_opus, po_opus, opus_samples = opus_kwh_stats
    rank_prior_421 = weighted_percentile_rank(opus_samples, 4.21, None)
    rank_post_421 = weighted_percentile_rank(opus_samples, 4.21, weights)
    rank_prior_210 = weighted_percentile_rank(wh_per_dollar_avg, 210.53, None)
    rank_post_210 = weighted_percentile_rank(wh_per_dollar_avg, 210.53, weights)

    ratio_tok_to_flat = weighted_quantiles(
        session_wh_token_model / session_wh_flat, weights
    )

    # Out-of-sample micro-prompt checks (500 in + 250 out on Flash $0.75/$3.75 and Terra $1/$5)
    flash_med_prompt = (
        (3.75 * wh_per_dollar_out0 * delta_model / 1e6)
        * (500.0 * r_in + 250.0 * (1.0 + 625.0 / l_double))
    )
    terra_med_prompt = (
        (5.00 * wh_per_dollar_out0 * delta_model / 1e6)
        * (500.0 * r_in + 250.0 * (1.0 + 625.0 / l_double))
    )

    print(f"Monte Carlo complete: N={N_DRAWS:,}, SEED={SEED}, Kish ESS={ess:,.0f}")
    print(f"Conservation max rel err: {max_rel_err:.2e}")
    print(
        f"Price-chain priors -> c_serve p50={np.median(c_serve):.3f} "
        f"[{np.quantile(c_serve,0.05):.3f}, {np.quantile(c_serve,0.95):.3f}], "
        f"s_elec p50={np.median(s_elec):.3f} "
        f"[{np.quantile(s_elec,0.05):.3f}, {np.quantile(s_elec,0.95):.3f}], "
        f"p_elec p50=${np.median(p_elec):.3f}/kWh"
    )
    print(
        f"Posterior macro -> c_serve p50={weighted_quantiles(c_serve, weights)[1]:.3f}, "
        f"s_elec p50={weighted_quantiles(s_elec, weights)[1]:.3f}, "
        f"p_elec p50=${weighted_quantiles(p_elec, weights)[1]:.3f}/kWh"
    )
    print(
        f"Wh per $ (blended): Prior {pr_whd[1]:.1f} [{pr_whd[0]:.1f}, {pr_whd[2]:.1f}] | "
        f"Posterior {po_whd[1]:.1f} [{po_whd[0]:.1f}, {po_whd[2]:.1f}]"
    )
    print(
        f"Opus 5.5 kWh / 1M output: Prior {pr_opus[1]:.2f} [{pr_opus[0]:.2f}, {pr_opus[2]:.2f}] | "
        f"Posterior {po_opus[1]:.2f} [{po_opus[0]:.2f}, {po_opus[2]:.2f}]"
    )
    print(
        f"2 Dec hypothesis (4.21 kWh / 1M out; 210.5 Wh/$): "
        f"Opus prior pct={rank_prior_421:.1f}%, post pct={rank_post_421:.1f}% | "
        f"Wh/$ prior pct={rank_prior_210:.1f}%, post pct={rank_post_210:.1f}%"
    )
    print(
        f"Agent session ($11.6208 bill) flat Wh/$: "
        f"Prior {pr_sess_flat[1]:.0f} [{pr_sess_flat[0]:.0f}, {pr_sess_flat[2]:.0f}] Wh | "
        f"Posterior {po_sess_flat[1]:.0f} [{po_sess_flat[0]:.0f}, {po_sess_flat[2]:.0f}] Wh"
    )
    print(
        f"Agent session ($11.6208 bill) token-type: "
        f"Prior {pr_sess_tok[1]:.0f} [{pr_sess_tok[0]:.0f}, {pr_sess_tok[2]:.0f}] Wh | "
        f"Posterior {po_sess_tok[1]:.0f} [{po_sess_tok[0]:.0f}, {po_sess_tok[2]:.0f}] Wh "
        f"(ratio={ratio_tok_to_flat[1]:.2f} [{ratio_tok_to_flat[0]:.2f}, {ratio_tok_to_flat[2]:.2f}])"
    )
    print(
        "Posterior session component medians (Wh): "
        f"out_base={weighted_quantiles(e_sess_out_base, weights)[1]:.1f}, "
        f"out_kv_att={weighted_quantiles(e_sess_out_kv_att, weights)[1]:.1f}, "
        f"cache_write={weighted_quantiles(e_sess_cw, weights)[1]:.1f}, "
        f"cache_read_reload={weighted_quantiles(e_sess_cr_direct, weights)[1]:.1f}, "
        f"uncached_in={weighted_quantiles(e_sess_in, weights)[1]:.3f}"
    )
    print(
        "Out-of-sample micro-prompt check (500 in + 250 out, posterior Wh): "
        f"Gemini 3.8 Flash={weighted_quantiles(flash_med_prompt, weights)[1]:.2f} "
        f"[{weighted_quantiles(flash_med_prompt, weights)[0]:.2f}, {weighted_quantiles(flash_med_prompt, weights)[2]:.2f}] "
        f"(cf. Google 0.24 Wh), "
        f"GPT-6.1 Terra={weighted_quantiles(terra_med_prompt, weights)[1]:.2f} "
        f"[{weighted_quantiles(terra_med_prompt, weights)[0]:.2f}, {weighted_quantiles(terra_med_prompt, weights)[2]:.2f}] "
        f"(cf. OpenAI median 0.33 Wh)"
    )


if __name__ == "__main__":
    run_model()
