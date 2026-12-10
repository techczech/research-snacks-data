"""Estimate AI models' electricity from API prices: prior, calibration, posterior.

Energy per dollar of API revenue (kWh/$) = (1 - gross margin) x electricity share
of serving cost / electricity price. Priors on the three links give a prior for
energy per dollar. OpenAI's measured mean (2.9 Wh per ChatGPT or Codex query,
July 2026) calibrates it: every prior draw predicts that mean through OpenAI's
revenue per query, and is weighted by how well it reproduces 2.9 Wh
(importance sampling). Each model's energy is then energy per dollar x its own
between-model factor x its price.

Standard library only; seeded, so every run gives the same numbers.
"""
import csv
import math
import sys
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
sys.path.insert(0, str(Path(__file__).resolve().parent))
SEED = 20261210
N = 400_000
OBSERVED_MEAN_WH = 2.9  # OpenAI paper, Table 1, mean facility electricity per query
DAYS_JULY = 31
OLD_OPUS_KWH_PER_M = 20 * 0.20 * 0.10 / 0.095  # the 2 December estimate, 4.21
REF_IN, REF_OUT = 1000, 500  # reference query, uncached input and output tokens
CAPACITY_BOUND_KWH_PER_USD = 1.9e6 * 8760 / 20e9  # 1.9 GW all year over $20bn


def logit(x):
    return math.log(x / (1 - x))


def expit(x):
    return 1 / (1 + math.exp(-x))


def priors():
    with open(DATA / "priors.csv") as f:
        return {r["name"]: r for r in csv.DictReader(f)}


def prices():
    with open(DATA / "model-prices.csv") as f:
        return list(csv.DictReader(f))


def sd_from(row, log=True):
    """Log (or logit) standard deviation from the 5th and 95th percentiles."""
    t = math.log if log else logit
    med, lo, hi = (float(row[k]) for k in ("median", "p05", "p95"))
    return ((t(hi) - t(med)) + (t(med) - t(lo))) / 2 / 1.6449


def run(ratio_median=None, tau=None, q_median=None, meas_sd=None, n=N, seed=SEED):
    """Draw n worlds from the priors; return draws and importance weights."""
    P = priors()
    rng = random.Random(seed)
    g = rng.gauss
    m_mu, m_sd = logit(float(P["gross_margin"]["median"])), sd_from(P["gross_margin"], log=False)
    s_mu, s_sd = math.log(float(P["electricity_share"]["median"])), sd_from(P["electricity_share"])
    p_mu, p_sd = math.log(float(P["usd_per_kwh"]["median"])), sd_from(P["usd_per_kwh"])
    q_row = P["queries_per_day"]
    q_mu, q_sd = math.log(q_median or float(q_row["median"])), sd_from(q_row)
    r_mu, r_sd = math.log(float(P["openai_revenue_july_usd"]["median"])), sd_from(P["openai_revenue_july_usd"])
    a_mu, a_sd = logit(float(P["api_share_of_revenue"]["median"])), sd_from(P["api_share_of_revenue"], log=False)
    c_row = P["consumer_to_api_ratio"]
    c_mu, c_sd = math.log(ratio_median or float(c_row["median"])), sd_from(c_row)
    tau = tau if tau is not None else sd_from(P["between_model_factor"])
    meas_sd = meas_sd if meas_sd is not None else sd_from(P["measurement_error"])
    log_obs = math.log(OBSERVED_MEAN_WH)
    draws = []
    for _ in range(n):
        margin = expit(m_mu + m_sd * g(0, 1))
        share = math.exp(s_mu + s_sd * g(0, 1))
        tariff = math.exp(p_mu + p_sd * g(0, 1))
        k = (1 - margin) * share / tariff  # kWh per $ of API revenue, generic
        queries = math.exp(q_mu + q_sd * g(0, 1))
        revenue = math.exp(r_mu + r_sd * g(0, 1))
        api_share = expit(a_mu + a_sd * g(0, 1))
        ratio = math.exp(c_mu + c_sd * g(0, 1))
        openai_factor = math.exp(tau * g(0, 1))
        usd_per_query = revenue * (1 - api_share) / (DAYS_JULY * queries)
        k_consumer = k * openai_factor * ratio  # ChatGPT/Codex kWh per $
        predicted_wh = k_consumer * usd_per_query * 1000
        z = (math.log(predicted_wh) - log_obs) / meas_sd
        w = math.exp(-0.5 * z * z)
        draws.append((k, w, margin, share, tariff, queries, ratio, k_consumer))
    return draws, tau, rng


def wquant(values, weights, qs):
    pairs = sorted(zip(values, weights))
    total = sum(weights)
    out, acc, i = [], 0.0, 0
    targets = [q * total for q in qs]
    for v, w in pairs:
        acc += w
        while i < len(targets) and acc >= targets[i]:
            out.append(v)
            i += 1
    while len(out) < len(qs):
        out.append(pairs[-1][0])
    return out


QS = (0.05, 0.5, 0.95)


def summarise(values, weights=None):
    w = weights or [1.0] * len(values)
    return wquant(values, w, QS)


def ess(weights):
    s = sum(weights)
    return s * s / sum(w * w for w in weights)


def model_tables(draws, tau, rng):
    """Per-model prior and posterior predictive estimates."""
    ks = [d[0] for d in draws]
    ws = [d[1] for d in draws]
    flat = [1.0] * len(ks)
    rows = []
    for p in prices():
        pin, pout = float(p["input_usd_per_million"]), float(p["output_usd_per_million"])
        factors = [math.exp(tau * rng.gauss(0, 1)) for _ in ks]
        per_m = [k * f * pout for k, f in zip(ks, factors)]  # kWh per million output tokens
        ref_usd = (REF_IN * pin + REF_OUT * pout) / 1e6
        per_q = [k * f * ref_usd * 1000 for k, f in zip(ks, factors)]  # Wh per reference query
        rows.append((p, wquant(per_m, flat, QS), wquant(per_m, ws, QS),
                     wquant(per_q, flat, QS), wquant(per_q, ws, QS), per_m, ws))
    return rows


def sig(x, n=3):
    if x == 0:
        return "0"
    return f"{x:.{n}g}" if abs(x) >= 1e-4 else f"{x:.{n}e}"


def width(q):
    return q[2] / q[0]


def server_share():
    """Electricity as a share of an owned eight-B200 server's hourly cost (prior basis)."""
    with open(DATA / "server-constants.csv") as f:
        c = {r["name"]: float(r["value"]) for r in csv.DictReader(f)}
    with open(DATA / "tariffs.csv") as f:
        tariff = {r["location"]: float(r["usd_per_kwh"]) for r in csv.DictReader(f)}
    busy = c["dgx_b200_max_ac_input_kw"] * c["busy_fraction_of_max"]
    idle = c["dgx_b200_max_ac_input_kw"] * c["idle_fraction_of_max"]
    colo = c["maintenance_usd_per_node_hour"] + c["colocation_usd_per_node_hour"]
    rows = []
    with open(DATA / "server-scenarios.csv") as f:
        for s in csv.DictReader(f):
            fr, pue = float(s["productive_fraction"]), float(s["pue"])
            usd = tariff[s["tariff_location"]]
            elec = pue * (busy * fr + idle * (1 - fr)) * usd
            hw = float(s["server_price_usd"]) / (float(s["life_years"]) * c["hours_per_year"])
            rows.append([s["case"], sig(usd), sig(elec), sig(hw), sig(colo),
                         sig(100 * elec / (hw + elec + colo)), sig(elec / (hw + elec + colo) / usd)])
    return (["case", "usd_per_kwh", "electricity_usd_per_hour", "hardware_usd_per_hour",
             "colocation_maintenance_usd_per_hour", "electricity_pct_of_cost", "kwh_per_usd_of_cost"], rows)


def tables():
    draws, tau, rng = run()
    ks = [d[0] for d in draws]
    ws = [d[1] for d in draws]
    out = {"electricity-share-basis.csv": server_share()}

    # 1. Energy per dollar: prior and posterior, plus what moved
    rows = []
    labels = [("energy_per_usd_kwh", 0), ("gross_margin", 2), ("electricity_share", 3),
              ("usd_per_kwh", 4), ("queries_per_day_billion", 5), ("consumer_to_api_ratio", 6),
              ("chatgpt_codex_energy_per_usd_kwh", 7)]
    for name, i in labels:
        vals = [d[i] / 1e9 if i == 5 else d[i] for d in draws]
        pr, po = summarise(vals), summarise(vals, ws)
        rows.append([name] + [sig(x) for x in pr + po] + [sig(width(pr)), sig(width(po))])
    out["energy-per-dollar.csv"] = (["quantity", "prior_p05", "prior_median", "prior_p95",
                                     "posterior_p05", "posterior_median", "posterior_p95",
                                     "prior_p95_over_p05", "posterior_p95_over_p05"], rows)

    # 1b. Distribution of energy per dollar on log-spaced bins (for the chart)
    lo, hi, nb = math.log(0.005), math.log(2.0), 48
    step = (hi - lo) / nb
    prior_c, post_c = [0.0] * nb, [0.0] * nb
    for k, w in zip(ks, ws):
        b = int((math.log(k) - lo) / step)
        if 0 <= b < nb:
            prior_c[b] += 1
            post_c[b] += w
    tw = sum(ws)
    drows = []
    for b in range(nb):
        mid = math.exp(lo + (b + 0.5) * step)
        drows.append([sig(mid), sig(100 * prior_c[b] / N), sig(100 * post_c[b] / tw)])
    out["energy-per-dollar-distribution.csv"] = (["kwh_per_usd_bin_mid", "prior_pct", "posterior_pct"], drows)

    # 2. Per-model estimates
    mrows = []
    opus = None
    for p, prm, pom, prq, poq, per_m, w in model_tables(draws, tau, rng):
        mrows.append([p["provider"], p["model"], p["input_usd_per_million"], p["output_usd_per_million"]]
                     + [sig(x) for x in prm + pom + prq + poq])
        if p["model"] == "Claude Opus 5.5":
            opus = (per_m, w, prm, pom)
    import compare  # noqa: E402  (same folder)
    out["four-models.csv"] = compare.table(mrows)
    import council  # noqa: E402  (same folder)
    out.update(council.tables())
    out["model-estimates.csv"] = (["provider", "model", "input_usd_per_million", "output_usd_per_million",
                                   "prior_kwh_per_m_out_p05", "prior_kwh_per_m_out_median", "prior_kwh_per_m_out_p95",
                                   "post_kwh_per_m_out_p05", "post_kwh_per_m_out_median", "post_kwh_per_m_out_p95",
                                   "prior_wh_ref_query_p05", "prior_wh_ref_query_median", "prior_wh_ref_query_p95",
                                   "post_wh_ref_query_p05", "post_wh_ref_query_median", "post_wh_ref_query_p95"], mrows)

    # 3. Summary numbers
    per_m, w, prm, pom = opus
    tot = sum(w)
    below_post = sum(wi for v, wi in zip(per_m, w) if v < OLD_OPUS_KWH_PER_M) / tot
    below_prior = sum(1 for v in per_m if v < OLD_OPUS_KWH_PER_M) / len(per_m)
    kc_post = summarise([d[7] for d in draws], ws)
    srows = [
        ["draws", str(N)],
        ["seed", str(SEED)],
        ["effective_sample_size", str(round(ess(ws)))],
        ["between_model_log_sd", sig(tau)],
        ["old_opus_kwh_per_m_out", sig(OLD_OPUS_KWH_PER_M)],
        ["old_opus_percentile_in_prior", sig(100 * below_prior)],
        ["old_opus_percentile_in_posterior", sig(100 * below_post)],
        ["energy_per_usd_interval_narrowing", sig(math.log(width(summarise(ks))) / math.log(width(summarise(ks, ws))))],
        ["opus_interval_narrowing", sig(math.log(width(prm)) / math.log(width(pom)))],
        ["capacity_bound_kwh_per_usd", sig(CAPACITY_BOUND_KWH_PER_USD)],
        ["chatgpt_codex_kwh_per_usd_posterior_p95_over_bound", sig(kc_post[2] / CAPACITY_BOUND_KWH_PER_USD)],
    ]
    out["summary.csv"] = (["name", "value"], srows)

    # 4. Multiverse, one choice at a time; Opus posterior kWh per million output tokens
    variants = [("as fixed", {}),
                ("consumer-to-API ratio median 1", {"ratio_median": 1.0}),
                ("consumer-to-API ratio median 3", {"ratio_median": 3.0}),
                ("between-model log sd 0.25", {"tau": 0.25}),
                ("between-model log sd 0.6", {"tau": 0.6}),
                ("queries per day median 3.6 billion", {"q_median": 3.6e9}),
                ("queries per day median 7 billion", {"q_median": 7e9}),
                ("measurement log sd 0.25", {"meas_sd": 0.25})]
    vrows = []
    for label, kw in variants:
        d2, t2, r2 = run(n=100_000, **kw)
        k2 = [d[0] for d in d2]
        w2 = [d[1] for d in d2]
        kq = summarise(k2, w2)
        f = [math.exp(t2 * r2.gauss(0, 1)) for _ in k2]
        oq = wquant([k * fi * 20 for k, fi in zip(k2, f)], w2, QS)
        vrows.append([label] + [sig(x) for x in kq + oq])
    out["multiverse.csv"] = (["choice", "energy_per_usd_p05", "energy_per_usd_median", "energy_per_usd_p95",
                              "opus_kwh_per_m_out_p05", "opus_kwh_per_m_out_median", "opus_kwh_per_m_out_p95"], vrows)
    return out


if __name__ == "__main__":
    import sys
    for name, (h, rows) in tables().items():
        print("==", name)
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(h)
        w.writerows(rows)
