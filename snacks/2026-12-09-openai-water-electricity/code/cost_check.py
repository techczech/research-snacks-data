"""A cross-check from the cost side: electricity per dollar of API revenue from GPU-hours.

Independent of the council and of the price-to-energy priors in model.py. Inputs are
published hardware power, facility overhead (PUE), cloud rental prices per GPU-hour and
reported gross margins (data/cost-inputs.csv, sources in data/cost-sources.csv).

    kWh per GPU-hour   = rated server power per GPU x average draw as a share of rated x PUE
    revenue per GPU-hour = cost per GPU-hour / (1 - gross margin)
    Wh per revenue $   = 1000 x kWh per GPU-hour / revenue per GPU-hour

The electricity price cancels: electricity's share of cost x (1 - margin) / price per kWh
is the same quantity. The price only matters for saying what share of the bill is
electricity, and for the cost lines (what an amount of electricity costs at a given rate).

Standard library only; seeded.
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SEED = 20261211
N = 200_000
Z95 = 1.6448536269514722
US_INDUSTRIAL = 0.0977  # US dollars per kWh, EIA July 2026 (data/tariffs.csv)


def inputs():
    with open(DATA / "cost-inputs.csv") as f:
        return {r["name"]: r for r in csv.DictReader(f)}


def rates():
    with open(DATA / "cost-rates.csv") as f:
        return list(csv.DictReader(f))


def draw(rng, row):
    """Lognormal (or logit-normal for fractions) through the median with the p05-p95 width."""
    med, lo, hi = float(row["median"]), float(row["p05"]), float(row["p95"])
    if row["distribution"] == "logit-normal":
        lg = lambda x: math.log(x / (1 - x))
        sd = (lg(hi) - lg(lo)) / (2 * Z95)
        return 1 / (1 + math.exp(-(lg(med) + rng.gauss(0, sd))))
    sd = (math.log(hi) - math.log(lo)) / (2 * Z95)
    return math.exp(math.log(med) + rng.gauss(0, sd))


def quant(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def sig(x, n=2):
    if x == 0:
        return 0
    if abs(x) >= 10:
        return int(float(f"{x:.{n}g}")) if abs(x) < 10 ** n else round(x)
    return float(f"{x:.{n}g}")


def simulate(margin_row, n=N, seed=SEED):
    p = inputs()
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        kw = draw(rng, p["rated_kw_per_gpu"])
        f = draw(rng, p["draw_share_of_rated"])
        pue = draw(rng, p["pue"])
        cost = draw(rng, p["cost_usd_per_gpu_hour"])
        m = draw(rng, margin_row)
        kwh = kw * f * pue
        out.append(1000 * kwh * (1 - m) / cost)
    return out


def scenarios():
    p = inputs()
    return [(name, p[name]) for name in p if name.startswith("margin_")]


def point(kw, f, pue, cost, m):
    return 1000 * kw * f * pue * (1 - m) / cost


def tables():
    p = inputs()
    med = {k: float(v["median"]) for k, v in p.items()}
    t = {}
    # 1. Wh per revenue dollar by margin scenario
    rows = []
    for name, row in scenarios():
        xs = simulate(row)
        mid = quant(xs, 0.5)
        rows.append([row["label"], row["median"], sig(mid), sig(quant(xs, 0.05)), sig(quant(xs, 0.95)),
                     round(100 * mid / 1000 * US_INDUSTRIAL, 2)])
    t["cost-check-wh-per-usd.csv"] = (["scenario", "gross_margin_median", "wh_per_usd_median", "wh_per_usd_p05", "wh_per_usd_p95",
                                        "electricity_pct_of_revenue_at_us_industrial"], rows)
    # 2. Dominik's back-of-envelope, recomputed and compared
    env = []
    node_kw, rent_lo, rent_hi, usd_kwh = 10.0, 16.0, 25.0, US_INDUSTRIAL
    for rent in (rent_lo, rent_hi):
        elec_per_h = node_kw * usd_kwh
        share = elec_per_h / rent
        for m in (0.5,):
            env.append([rent, round(elec_per_h, 2), round(100 * share, 1), round(100 * share * (1 - m), 2),
                        round(1000 * node_kw * (1 - m) / rent)])
    t["cost-check-envelope.csv"] = (["node_rent_usd_per_hour", "electricity_usd_per_hour_at_us_industrial", "electricity_pct_of_rent",
                                      "electricity_pct_of_revenue_at_50pct_margin", "wh_per_usd"], env)
    # 3. Which inputs drive it: one at a time from the central values, at the 70% margin scenario
    base_m = float(p["margin_reported_compute"]["median"])
    base = point(med["rated_kw_per_gpu"], med["draw_share_of_rated"], med["pue"], med["cost_usd_per_gpu_hour"], base_m)
    sens = []
    for name in ["rated_kw_per_gpu", "draw_share_of_rated", "pue", "cost_usd_per_gpu_hour"]:
        lo, hi = float(p[name]["p05"]), float(p[name]["p95"])
        vals = []
        for x in (lo, hi):
            a = dict(med)
            a[name] = x
            vals.append(point(a["rated_kw_per_gpu"], a["draw_share_of_rated"], a["pue"], a["cost_usd_per_gpu_hour"], base_m))
        sens.append([name, lo, hi, sig(min(vals)), sig(max(vals))])
    margins = [float(r["median"]) for _, r in scenarios()]
    vals = [point(med["rated_kw_per_gpu"], med["draw_share_of_rated"], med["pue"], med["cost_usd_per_gpu_hour"], m) for m in margins]
    sens.append(["gross_margin", min(margins), max(margins), sig(min(vals)), sig(max(vals))])
    t["cost-check-drivers.csv"] = (["input", "low_value", "high_value", "wh_per_usd_low", "wh_per_usd_high"],
                                   [["central (all inputs at median, margin " + str(base_m) + ")", "", "", sig(base), sig(base)]] + sens)
    # 4. Cost lines for a given amount of electricity (Dominik's week)
    kwh, list_usd = 85.5, 3392.08
    cl = []
    for r in rates():
        price = float(r["price_per_kwh"])
        cost = kwh * price
        cl.append([r["label"], r["currency"], price, round(cost, 2), r["usd_per_unit"] and round(100 * cost * float(r["usd_per_unit"]) / list_usd, 2)])
    t["cost-check-week-cost.csv"] = (["rate", "currency", "price_per_kwh", "cost_of_85_5_kwh", "pct_of_3392_usd_list_price"], cl)
    return t


if __name__ == "__main__":
    for name, (h, rows) in tables().items():
        print(name)
        print(",".join(h))
        for r in rows:
            print(",".join(map(str, r)))
