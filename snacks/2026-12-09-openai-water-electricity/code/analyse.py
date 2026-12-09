"""Every table the page quotes, rebuilt from data/ (offline, standard library only).

The inputs are transcriptions of published figures (paper-table1.csv, api-prices.csv, tariffs.csv,
anthropic-financials.csv), the assumptions of the 2 December note (old-estimate-inputs.csv), the engineering
assumptions of the server model (server-scenarios.csv, server-constants.csv) and our own local measurements.
Nothing here is a measurement of a production system.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parent.parent / "data"
STATS = ("median", "p90", "mean")


def rd(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def num(x, sig=6):
    """Round to sig significant figures so the expected CSVs are stable across platforms."""
    if x == 0:
        return 0
    return float(f"{x:.{sig - 1}e}")


def load():
    t1 = {r["measure"]: r for r in rd("paper-table1.csv")}
    wh = {s: float(t1["Facility electricity"][s]) for s in STATS}
    const = {r["name"]: float(r["value"]) for r in rd("server-constants.csv")}
    tariff = {r["location"]: float(r["usd_per_kwh"]) for r in rd("tariffs.csv")}
    prices = [(r["rate"], float(r["input_usd_per_million"]), float(r["output_usd_per_million"])) for r in rd("api-prices.csv")]
    old = [(r["case"], float(r["output_price_usd_per_million"]), float(r["gross_margin"]),
            float(r["electricity_share_of_cost"]), float(r["usd_per_kwh"])) for r in rd("old-estimate-inputs.csv")]
    scen = [(r["case"], float(r["server_price_usd"]), float(r["life_years"]), float(r["productive_fraction"]),
             float(r["pue"]), r["tariff_location"]) for r in rd("server-scenarios.csv")]
    return wh, const, tariff, prices, old, scen


def proxy(price, margin, share, usd_kwh):
    """The 2 December chain: price x (1 - gross margin) x electricity share of cost / electricity price."""
    return price * (1 - margin) * share / usd_kwh


def kwh_per_million(wh_query, output_tokens):
    return wh_query * (1_000_000 / output_tokens) / 1000


def tables():
    wh, const, tariff, prices, old, scen = load()
    out_tok = const["assumed_output_tokens_per_query"]
    in_tok = const["assumed_input_tokens_per_query"]
    T = {}

    # 1. The 2 December proxy, recreated
    central = old[1]
    rows = []
    for case, price, margin, share, usd in old:
        k = proxy(price, margin, share, usd)
        rows.append([case, price, margin, share, usd, num(k), num(k / 1000 * 1000), num(proxy(const["coding_task_cost_usd"], margin, share, usd)), ""])
    filed = rd("anthropic-financials.csv")[2]
    filed_margin = (float(filed["revenue_musd"]) - float(filed["cost_of_revenue_musd"])) / float(filed["revenue_musd"])
    k = proxy(central[1], filed_margin, central[3], central[4])
    rows.append(["Central with the filed Anthropic margin", central[1], num(filed_margin), central[3], central[4], num(k), num(k), "", ""])
    sol_out = prices[0][2]
    k = proxy(sol_out, central[2], central[3], central[4])
    rows.append(["Same chain at GPT-5.6 Sol output price", sol_out, central[2], central[3], central[4], num(k), num(k), "",
                 num(k / kwh_per_million(wh["median"], out_tok))])
    T["old-proxy.csv"] = (["case", "output_price_usd_per_million", "gross_margin", "electricity_share_of_cost", "usd_per_kwh",
                           "kwh_per_million_output_tokens", "wh_per_thousand_output_tokens", "kwh_per_coding_task_at_12.61_usd",
                           "ratio_to_paper_median_at_500_output_tokens"], rows)

    # 2. Old central proxy against the paper, at three assumed output lengths
    k_central = proxy(*central[1:])
    rows = []
    for n in (250, 500, 1000):
        old_wh = k_central * n / 1000
        rows.append([n, num(old_wh), num(kwh_per_million(wh["median"], n)), num(kwh_per_million(wh["p90"], n)), num(kwh_per_million(wh["mean"], n)),
                     num(old_wh / wh["median"]), num(old_wh / wh["p90"]), num(old_wh / wh["mean"])])
    T["old-vs-paper.csv"] = (["assumed_output_tokens_per_query", "old_estimate_wh_per_query", "paper_median_kwh_per_million_output",
                              "paper_p90_kwh_per_million_output", "paper_mean_kwh_per_million_output",
                              "old_over_paper_median", "old_over_paper_p90", "old_over_paper_mean"], rows)

    # 3. Output length at which the old estimate would equal each paper statistic
    T["break-even.csv"] = (["paper_statistic", "paper_wh_per_query", "output_tokens_at_which_old_estimate_equals_it"],
                           [[s, wh[s], num(wh[s] * 1000 / k_central)] for s in STATS])

    # 4. Electricity cost per query
    rows = []
    for loc, usd in tariff.items():
        for s in STATS:
            rows.append([loc, num(usd * 100, 4), s, wh[s], num(wh[s] / 1000 * usd, 4)])
    T["electricity-cost.csv"] = (["tariff", "us_cents_per_kwh", "paper_statistic", "wh_per_query", "usd_per_query"], rows)

    # 5. Electricity as a share of an illustrative API list-price bill
    rows, bills = [], []
    for rate, p_in, p_out in prices:
        bill = (in_tok * p_in + out_tok * p_out) / 1_000_000
        bills.append((rate, bill, bill * 1_000_000 / out_tok))
        share = lambda s, loc: 100 * wh[s] / 1000 * tariff[loc] / bill
        rows.append([rate, p_in, p_out, num(bill, 4), num(share("median", "US July")), num(share("mean", "US July")),
                     num(share("median", "Tennessee September")), num(share("median", "California September")),
                     num(share("mean", "California September"))])
    T["electricity-share-of-bill.csv"] = (["rate", "input_usd_per_million", "output_usd_per_million", "bill_usd_500_in_500_out",
                                           "electricity_pct_of_bill_median_us_july", "electricity_pct_of_bill_mean_us_july",
                                           "electricity_pct_of_bill_median_tennessee", "electricity_pct_of_bill_median_california",
                                           "electricity_pct_of_bill_mean_california"], rows)

    # 6. Server model: depreciation + power (+ colocation and maintenance) per million output tokens
    busy_kw = const["dgx_b200_max_ac_input_kw"] * const["busy_fraction_of_max"]
    idle_kw = const["dgx_b200_max_ac_input_kw"] * const["idle_fraction_of_max"]
    ref = scen[1]
    ref_kw = ref[3] * busy_kw + (1 - ref[3]) * idle_kw
    ref_kwh_m = kwh_per_million(wh["median"], out_tok)
    busy_tokens_h = ref_kw * ref[4] * 1_000_000 / ref_kwh_m / ref[3]
    rows, cases = [], []
    for name, capex, life, util, pue, loc in scen:
        m_tokens_h = busy_tokens_h * util / 1_000_000
        fac_kw = (util * busy_kw + (1 - util) * idle_kw) * pue
        dep = capex / (life * const["hours_per_year"] * m_tokens_h)
        fac_kwh = fac_kw / m_tokens_h
        power = fac_kwh * tariff[loc]
        core = dep + power
        burdened = core + (const["maintenance_usd_per_node_hour"] + const["colocation_usd_per_node_hour"]) / m_tokens_h
        cases.append((name, core, burdened))
        rows.append([name, capex, life, util, pue, num(tariff[loc] * 100, 4), num(fac_kwh), num(dep, 4), num(power, 4), num(core, 4),
                     num(burdened, 4), num(100 * power / core, 4), num(100 * power / burdened, 4), num(core / 2, 4), num(burdened / 2, 4)])
    T["server-scenarios.csv"] = (["case", "server_price_usd", "life_years", "productive_fraction", "pue", "us_cents_per_kwh",
                                  "facility_kwh_per_million_output", "depreciation_usd_per_million_output", "power_usd_per_million_output",
                                  "depreciation_plus_power_usd_per_million_output", "with_colocation_and_maintenance_usd_per_million_output",
                                  "power_pct_of_depreciation_plus_power", "power_pct_of_full_cost",
                                  "depreciation_plus_power_usd_per_million_all_tokens_1to1", "with_colo_maintenance_usd_per_million_all_tokens_1to1"], rows)

    # 7. What is left of an illustrative list-price bill after the modelled cost (a toy, not a margin)
    rows = []
    for name, core, burdened in cases:
        for rate, bill, per_m_out in bills:
            rows.append([name, rate, num(per_m_out, 4), num(100 * (1 - core / per_m_out), 4), num(100 * (1 - burdened / per_m_out), 4)])
    T["left-after-modelled-cost.csv"] = (["scenario", "rate", "illustrative_bill_usd_per_million_output", "pct_left_after_depreciation_and_power",
                                          "pct_left_after_colocation_and_maintenance_too"], rows)

    # 8. Filed accounts
    rows = []
    for r in rd("anthropic-financials.csv"):
        rev, cor, ci = float(r["revenue_musd"]), float(r["cost_of_revenue_musd"]), float(r["compute_and_infrastructure_all_functions_musd"])
        rows.append([r["period"], rev, cor, num(100 * (rev - cor) / rev, 4), ci, num(100 * ci / rev, 4)])
    T["anthropic-margin.csv"] = (["period", "revenue_musd", "cost_of_revenue_musd", "derived_gross_margin_pct",
                                  "compute_and_infrastructure_all_functions_musd", "compute_and_infrastructure_pct_of_revenue"], rows)

    # 9. Our own local measurements (all cells)
    cells = defaultdict(list)
    for device, fname in (("MacBook Pro", "local-benchmark-macbook.jsonl"), ("DGX Spark", "local-benchmark-spark.jsonl")):
        for line in (DATA / fname).read_text().splitlines():
            r = json.loads(line)
            assert r["completion_tokens"] > 0 and r["energy_j"] > 0
            assert math.isclose(r["energy_j"] / 3600, r["wh_per_answer"])
            cells[(device, r["label"], r["ctx_target"])].append(r)
    rows = []
    for (device, label, ctx), rs in sorted(cells.items()):
        assert sorted(r["rep"] for r in rs) == [0, 1]
        j = sum(r["energy_j"] for r in rs)
        toks = sum(r["completion_tokens"] for r in rs)
        rows.append([device, label, ctx, len(rs), num(mean(r["prompt_tokens"] for r in rs)), num(toks / len(rs)),
                     num(j / len(rs) / 3600, 4), num(mean(r["energy_above_idle_j"] for r in rs) / 3600, 4), num(j / toks / 3600 * 1000, 4)])
    T["local-benchmark.csv"] = (["device", "setting", "context_target_tokens", "completed_runs", "mean_input_tokens", "mean_output_tokens",
                                 "gross_wh_per_answer", "wh_per_answer_above_sampled_idle", "gross_kwh_per_million_output"], rows)

    # 10. A few derived numbers the page quotes
    T["summary.csv"] = (["quantity", "value", "unit"], [
        ["old chain: implied electricity share of price (cost of revenue 20% x electricity 10%)", num((1 - central[2]) * central[3] * 100), "% of price"],
        ["busy output throughput implied by the median at 500 output tokens (reference case)", num(busy_tokens_h / 3600, 4), "tokens per second per node"],
        ["median facility electricity per million output tokens at 500 output tokens", num(ref_kwh_m), "kWh"],
        ["median electricity per query at the US July industrial rate", num(wh["median"] / 1000 * tariff["US July"], 4), "USD"],
        ["median electricity per million output tokens at the US July industrial rate", num(ref_kwh_m * tariff["US July"], 4), "USD"],
        ["mean over median", num(wh["mean"] / wh["median"]), "ratio"],
        ["mean over 90th percentile", num(wh["mean"] / wh["p90"]), "ratio"],
    ])
    return T
