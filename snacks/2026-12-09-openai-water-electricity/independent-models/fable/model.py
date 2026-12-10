#!/usr/bin/env python3
"""Electricity from API prices: prior -> posterior by importance sampling.

Fable run, 10 Dec 2026. Run: python3 model.py   (numpy only; seeded; ~30 s)
Writes results.csv, summary.json and sensitivity.csv next to this file.

Quantity: kappa = facility Wh per US dollar of list-price API revenue.
  kappa(model) = c_provider * tilt(price) * model_noise * g * phi_provider * drift
  Wh per million output tokens = kappa * output price * attribution_noise
Calibration (OpenAI, July 2026) enters as a likelihood; see method.md.
"""
import csv
import json
import os

import numpy as np

SEED = 20261210
N = 600_000
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(SEED)


def ln(median, gsd, n=N):
    return median * np.exp(rng.normal(0.0, np.log(gsd), n))


def wq(x, w, qs):
    """Weighted quantiles."""
    o = np.argsort(x)
    cw = np.cumsum(w[o])
    cw /= cw[-1]
    return [float(x[o][np.searchsorted(cw, q)]) for q in qs]


QS = [0.05, 0.25, 0.5, 0.75, 0.95]

# ---------------------------------------------------------------- priors
# phi: facility Wh per dollar of serving compute. Equal-weight mixture of two chains.
s_elec = ln(0.05, 1.8)                      # electricity share of serving compute cost
tariff = ln(0.09, 1.35)                     # $/kWh
phi_A = 1000.0 * s_elec / tariff
kw_gpu = rng.uniform(1.3, 1.8, N)           # kW per GPU incl. host (H100..B200 servers)
load = rng.beta(6.5, 3.5, N)                # average draw / rated draw
pue = ln(1.15, 1.07)
gpu_price = ln(3.5, 1.6)                    # $ per GPU-hour actually paid
phi_B = 1000.0 * kw_gpu * load * pue / gpu_price
chain = rng.random(N) < 0.5
phi_pop = np.where(chain, phi_A, phi_B)     # population-typical renter

tau = np.abs(rng.normal(0.0, 0.4, N))       # between-provider SD of log phi
PROVIDERS = ["Anthropic", "OpenAI", "Google", "xAI", "Mistral", "DeepSeek", "Together (host)"]
delta = {p: rng.normal(0.0, 1.0, N) * tau for p in PROVIDERS}
extra_phi = {p: np.ones(N) for p in PROVIDERS}
extra_phi["Google"] = ln(1.5, 1.4)          # owns chips: no cloud margin inside its cost
extra_phi["DeepSeek"] = ln(1.3, 1.6)        # other hardware and grid
phi = {p: phi_pop * np.exp(delta[p]) * extra_phi[p] for p in PROVIDERS}

g = rng.beta(18, 2, N)                      # compute share of cost of revenue

# c: cost of revenue / API revenue at the $10 reference price
eta = rng.normal(0.0, 0.4, N)               # shared error for labs with no filed margin
C_PRIOR = {  # median, total GSD, loads on eta?
    "Anthropic": (0.12, 1.5, False),
    "OpenAI": (0.25, 1.7, True),
    "Google": (0.25, 2.0, True),
    "xAI": (0.40, 2.0, True),
    "Mistral": (0.35, 2.0, True),
    "DeepSeek": (0.60, 1.6, False),
    "Together (host)": (0.55, 1.5, False),
}
c = {}
for p, (med, gsd, shared) in C_PRIOR.items():
    sd = np.log(gsd)
    if shared:
        own = np.sqrt(max(sd**2 - 0.4**2, 1e-6))
        x = med * np.exp(eta + rng.normal(0.0, own, N))
    else:
        x = med * np.exp(rng.normal(0.0, sd, N))
    c[p] = np.minimum(x, 1.5)

beta_tilt = rng.normal(-0.15, 0.15, N)      # cost fraction rises as price falls
P_REF = 10.0

kappa_ref = {p: c[p] * g * phi[p] for p in PROVIDERS}   # Wh per $ at reference price

# ---------------------------------------------------------------- calibration data
# OpenAI paper, July 2026: mean 2.9 Wh facility electricity per ChatGPT/Codex query.
M = 400_000
r2 = np.random.default_rng(SEED + 1)


def ln2(median, gsd):
    return median * np.exp(r2.normal(0.0, np.log(gsd), M))


OBS_INPUTS = {
    "queries_per_day": ln2(4.0e9, 1.3),
    "sample_representativeness": ln2(1.0, 1.15),
    "api_token_share": 0.03 + 0.07 * r2.beta(3, 1.5, M),
    "api_vs_chat_energy_per_token": ln2(1.0, 1.5),
    "july_revenue_usd": ln2(3.4e9, 1.12),
    "api_revenue_share": ln2(0.22, 1.35),
    "july_inference_spend_usd": ln2(1.3e9, 1.35),
}
MEAN_WH = 2.9


def observations(inp):
    e_chat = inp["queries_per_day"] * 31 * MEAN_WH * inp["sample_representativeness"]
    e_total = e_chat / (1.0 - inp["api_token_share"])
    phi_obs = e_total / inp["july_inference_spend_usd"]
    r_api = inp["july_revenue_usd"] * inp["api_revenue_share"]
    kappa_api = inp["api_token_share"] * e_total * inp["api_vs_chat_energy_per_token"] / r_api
    kappa_blend = e_total / inp["july_revenue_usd"]
    return e_total, phi_obs, kappa_api, kappa_blend


e_total, phi_obs, kappa_api_obs, kappa_blend_obs = observations(OBS_INPUTS)
Y = np.vstack([np.log(phi_obs), np.log(kappa_api_obs)])
y_bar = np.median(Y, axis=1)
Sigma = np.cov(Y)
Sigma_inv = np.linalg.inv(Sigma)

# Open-weight host anchor: ML.ENERGY GPU-only J/token for a 32B model on a B200,
# scaled to facility, divided by a host's output price for a ~30B model.
j_tok = np.exp(r2.uniform(np.log(0.151), np.log(0.312), M))
fac_mult = ln2(2.2, 1.4)
host_price = ln2(1.0, 1.6)                  # $/M output; listed 0.47-1.50
kappa_host_obs = j_tok / 3.6 * fac_mult / host_price * 1000.0   # J/token -> Wh/M: /3.6*1000
y_host = float(np.median(np.log(kappa_host_obs)))
sd_host = float(np.std(np.log(kappa_host_obs)))

# ---------------------------------------------------------------- likelihood
x1 = np.log(phi["OpenAI"])
x2 = np.log(kappa_ref["OpenAI"])
d = np.vstack([x1 - y_bar[0], x2 - y_bar[1]])
ll_oai = -0.5 * np.einsum("in,ij,jn->n", d, Sigma_inv, d)
host_tilt = np.exp(beta_tilt * np.log(1.0 / P_REF))     # host anchor sits at ~$1 output
x3 = np.log(kappa_ref["Together (host)"] * host_tilt)
ll_host = -0.5 * ((x3 - y_host) / sd_host) ** 2
ll = ll_oai + ll_host
w_post = np.exp(ll - ll.max())
w_post /= w_post.sum()
w_prior = np.full(N, 1.0 / N)
ess = 1.0 / np.sum(w_post**2)

# ---------------------------------------------------------------- models
# provider, model, input $/M, output $/M, drift (median, gsd) since calibration period
MODELS = [
    ("Anthropic", "Claude Fable 5.2", 8.0, 40.0, (1.1, 1.25)),
    ("Anthropic", "Claude Opus 5.5", 4.0, 20.0, (1.1, 1.25)),
    ("Anthropic", "Claude Sonnet 5.5", 2.0, 10.0, (1.1, 1.25)),
    ("Anthropic", "Claude Haiku 5.5", 0.10, 0.50, (1.1, 1.25)),
    ("OpenAI", "GPT-5.6 Sol (July 2026 price)", 5.0, 30.0, None),
    ("OpenAI", "GPT-5.6 Terra (30 July 2026 price)", 2.0, 12.0, None),
    ("OpenAI", "GPT-5.6 Luna (30 July 2026 price)", 0.20, 1.20, None),
    ("OpenAI", "GPT-6.2 Astra", 8.0, 40.0, (1.3, 1.5)),
    ("OpenAI", "GPT-6.2 Sol", 2.0, 10.0, (1.3, 1.5)),
    ("OpenAI", "GPT-6.1 Terra (Flex)", 0.50, 2.50, (1.3, 1.5)),
    ("OpenAI", "GPT-6 Luna (Flex)", 0.05, 0.25, (1.3, 1.5)),
    ("Google", "Gemini 4 Carbon", 4.0, 20.0, None),
    ("Google", "Gemini 4 Neon", 3.0, 15.0, None),
    ("Google", "Gemini 4 Hydrogen", 1.5, 7.5, None),
    ("Google", "Gemini 3.8 Flash", 0.75, 3.75, None),
    ("Google", "Gemini 3.5 Flash-Lite", 0.30, 2.50, None),
    ("xAI", "Grok 4.7", 2.0, 6.0, None),
    ("Mistral", "Mistral Large", 0.50, 1.50, None),
    ("DeepSeek", "DeepSeek V4 Pro (peak)", 1.32, 3.96, None),
    ("DeepSeek", "DeepSeek Flash (peak)", 0.30, 1.20, None),
    ("Together (host)", "Kimi K3.1 Pro", 2.0, 10.0, None),
    ("Together (host)", "Qwen4 Max", 1.5, 4.5, None),
    ("Together (host)", "Muse Glimmer 30B", 0.35, 1.50, None),
]

model_noise = {m[1]: ln(1.0, 1.6) for m in MODELS}      # model-level margin spread
attr_noise = {m[1]: ln(1.0, 1.3) for m in MODELS}       # output vs input cross-subsidy
drift = {m[1]: (ln(*m[4]) if m[4] else np.ones(N)) for m in MODELS}


def kappa_model(prov, name, p_out, parts=None):
    """Wh per $ for one model. parts: dict of component arrays to override (sensitivity)."""
    P = dict(c=c[prov], g=g, phi=phi[prov], beta=beta_tilt,
             mn=model_noise[name], dr=drift[name])
    if parts:
        P.update(parts)
    tilt = np.exp(P["beta"] * np.log(p_out / P_REF))
    return P["c"] * tilt * P["mn"] * P["g"] * P["phi"] * P["dr"]


rows = []
for prov, name, p_in, p_out, _ in MODELS:
    k = kappa_model(prov, name, p_out)
    wh_m_out = k * p_out * attr_noise[name]              # Wh per million output tokens
    wh_500 = wh_m_out * 500 / 1e6
    wh_500_in = wh_500 + k * p_in * 1000 / 1e6           # + 1,000 uncached input tokens
    row = {"provider": prov, "model": name, "price_in_usd_per_M": p_in,
           "price_out_usd_per_M": p_out}
    for label, x in [("wh_per_M_output", wh_m_out), ("wh_per_500_token_answer", wh_500),
                     ("wh_per_500_out_plus_1000_in", wh_500_in), ("wh_per_usd", k)]:
        for tag, w in [("post", w_post), ("prior", w_prior)]:
            q = wq(x, w, QS)
            for qq, v in zip(["p05", "p25", "median", "p75", "p95"], q):
                row[f"{label}_{tag}_{qq}"] = float(f"{v:.4g}")
    rows.append(row)

with open(os.path.join(HERE, "results.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wr.writeheader()
    wr.writerows(rows)

# ---------------------------------------------------------------- summary
def both(x):
    return {"prior": [round(v, 4) for v in wq(x, w_prior, QS)],
            "posterior": [round(v, 4) for v in wq(x, w_post, QS)]}


def width(x, w):
    q = wq(x, w, [0.05, 0.95])
    return q[1] / q[0]


summary = {
    "seed": SEED, "draws": N, "effective_sample_size": round(float(ess)),
    "quantiles": QS,
    "observations": {
        "e_total_july_GWh": [round(v / 1e9, 1) for v in wq(e_total, np.full(M, 1 / M), QS)],
        "phi_obs_wh_per_usd_compute": [round(v, 1) for v in wq(phi_obs, np.full(M, 1 / M), QS)],
        "kappa_api_obs_wh_per_usd": [round(v, 1) for v in wq(kappa_api_obs, np.full(M, 1 / M), QS)],
        "kappa_blended_obs_wh_per_usd_all_revenue": [round(v, 1) for v in wq(kappa_blend_obs, np.full(M, 1 / M), QS)],
        "kappa_host_obs_wh_per_usd": [round(v, 1) for v in wq(kappa_host_obs, np.full(M, 1 / M), QS)],
        "log_cov_phi_kappa": Sigma.round(4).tolist(), "host_log_sd": round(sd_host, 3),
    },
    "phi_population_wh_per_usd_compute": both(phi_pop),
    "phi_chain_A_prior": [round(v, 1) for v in wq(phi_A, w_prior, QS)],
    "phi_chain_B_prior": [round(v, 1) for v in wq(phi_B, w_prior, QS)],
    "posterior_weight_on_chain_A": round(float(w_post[chain].sum()), 3),
    "tau": both(tau), "beta_tilt": both(beta_tilt), "eta_shared_margin": both(eta),
    "phi_by_provider": {p: both(phi[p]) for p in PROVIDERS},
    "cost_fraction_by_provider": {p: both(c[p]) for p in PROVIDERS},
    "kappa_ref_wh_per_usd_api_revenue_at_10usd": {p: both(kappa_ref[p]) for p in PROVIDERS},
    "ratio_p95_p05": {p: {"prior": round(width(kappa_ref[p], w_prior), 1),
                          "posterior": round(width(kappa_ref[p], w_post), 1)} for p in PROVIDERS},
    "implied_electricity_share_of_list_price_at_9.77c": {
        p: [round(v * 0.0977 / 1000 * 100, 2) for v in wq(kappa_ref[p], w_post, QS)] for p in PROVIDERS},
}

_k = kappa_model("Anthropic", "Claude Opus 5.5", 20.0) * 20.0 * attr_noise["Claude Opus 5.5"]
summary["opus_5_5_vs_2_dec_point_estimate_4210_wh_per_M"] = {
    "prior_prob_above": round(float(np.sum(w_prior[_k > 4210.5])), 4),
    "posterior_prob_above": round(float(np.sum(w_post[_k > 4210.5])), 4)}

# ---------------------------------------------------------------- sensitivity
# (a) Which component drives the posterior interval for a model's Wh per M output tokens?
#     Freeze one component at its posterior median; report the drop in posterior variance of the log.
sens = []


def wvar(x, w):
    m = np.sum(w * x)
    return float(np.sum(w * (x - m) ** 2))


for prov, name, p_in, p_out, _ in [m for m in MODELS if m[1] in
                                   ("Claude Opus 5.5", "GPT-6.2 Sol", "Gemini 4 Carbon", "Claude Haiku 5.5")]:
    base = np.log(kappa_model(prov, name, p_out) * attr_noise[name])
    v0 = wvar(base, w_post)
    comps = {"cost fraction c (provider margin)": "c", "phi (Wh per $ of compute)": "phi",
             "model-level margin spread": "mn", "price tilt beta": "beta",
             "price drift since calibration": "dr", "compute share g": "g"}
    for label, key in comps.items():
        full = dict(c=c[prov], g=g, phi=phi[prov], beta=beta_tilt, mn=model_noise[name], dr=drift[name])[key]
        med = wq(full, w_post, [0.5])[0]
        v = wvar(np.log(kappa_model(prov, name, p_out, {key: np.full(N, med)}) * attr_noise[name]), w_post)
        sens.append({"target": name, "analysis": "posterior variance share (freeze one)",
                     "input": label, "value": round(1 - v / v0, 3)})
    v = wvar(np.log(kappa_model(prov, name, p_out)), w_post)
    sens.append({"target": name, "analysis": "posterior variance share (freeze one)",
                 "input": "output-vs-input attribution", "value": round(1 - v / v0, 3)})
    sens.append({"target": name, "analysis": "posterior log-SD", "input": "all", "value": round(v0 ** 0.5, 3)})

# (b) Which data input drives the uncertainty of the OpenAI observations?
for target, idx in [("phi_obs", 1), ("kappa_api_obs", 2)]:
    v0 = np.var(np.log(observations(OBS_INPUTS)[idx]))
    for key in OBS_INPUTS:
        frozen = dict(OBS_INPUTS)
        frozen[key] = np.full(M, np.median(OBS_INPUTS[key]))
        v = np.var(np.log(observations(frozen)[idx]))
        sens.append({"target": target, "analysis": "observation variance share (freeze one)",
                     "input": key, "value": round(float(1 - v / v0), 3)})

# (c) Leave-one-datum-out posteriors for kappa at the reference price
for label, llx in [("OpenAI data only", ll_oai), ("host anchor only", ll_host)]:
    w = np.exp(llx - llx.max())
    w /= w.sum()
    for p in ["Anthropic", "OpenAI", "Google"]:
        q = wq(kappa_ref[p], w, [0.05, 0.5, 0.95])
        sens.append({"target": f"kappa_ref {p}", "analysis": label, "input": "p05|median|p95",
                     "value": "|".join(f"{v:.3g}" for v in q)})

# (d) Shift each observation input to a different median, re-fit, report Opus 5.5 and Sol medians
def refit(**shift):
    inp = dict(OBS_INPUTS)
    for k_, f_ in shift.items():
        inp[k_] = inp[k_] * f_
    _, po, ko, _ = observations(inp)
    yb = np.array([np.median(np.log(po)), np.median(np.log(ko))])
    dd = np.vstack([x1 - yb[0], x2 - yb[1]])
    l = -0.5 * np.einsum("in,ij,jn->n", dd, Sigma_inv, dd) + ll_host
    w = np.exp(l - l.max())
    return w / w.sum()


for label, shift in [("queries 2.6bn/day (x0.65)", {"queries_per_day": 0.65}),
                     ("queries 6bn/day (x1.5)", {"queries_per_day": 1.5}),
                     ("API revenue share 0.15", {"api_revenue_share": 0.15 / 0.22}),
                     ("API revenue share 0.32", {"api_revenue_share": 0.32 / 0.22}),
                     ("inference spend $1.0bn", {"july_inference_spend_usd": 1.0 / 1.3}),
                     ("inference spend $1.8bn", {"july_inference_spend_usd": 1.8 / 1.3})]:
    w = refit(**shift)
    for prov, name, p_out in [("Anthropic", "Claude Opus 5.5", 20.0), ("OpenAI", "GPT-6.2 Sol", 10.0)]:
        x = kappa_model(prov, name, p_out) * p_out * attr_noise[name]
        q = wq(x, w, [0.05, 0.5, 0.95])
        sens.append({"target": name + " Wh per M output", "analysis": "shift data input", "input": label,
                     "value": "|".join(f"{v:.3g}" for v in q)})

with open(os.path.join(HERE, "sensitivity.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=["target", "analysis", "input", "value"])
    wr.writeheader()
    wr.writerows(sens)

with open(os.path.join(HERE, "summary.json"), "w") as f:
    json.dump(summary, f, indent=1)

if __name__ == "__main__":
    print("ESS", round(ess), "of", N)
    for k_ in ["observations", "phi_population_wh_per_usd_compute", "posterior_weight_on_chain_A",
               "kappa_ref_wh_per_usd_api_revenue_at_10usd", "ratio_p95_p05", "cost_fraction_by_provider"]:
        print(k_, json.dumps(summary[k_]))
    for r in rows:
        print(f"{r['model']:36s} ${r['price_out_usd_per_M']:<6} Wh/M out post "
              f"{r['wh_per_M_output_post_median']:>8} [{r['wh_per_M_output_post_p05']}-{r['wh_per_M_output_post_p95']}]"
              f"  prior {r['wh_per_M_output_prior_median']:>8} [{r['wh_per_M_output_prior_p05']}-{r['wh_per_M_output_prior_p95']}]"
              f"  500tok {r['wh_per_500_token_answer_post_median']}")
