"""Council tables: the four independent estimates, the council's round-1 and round-2 positions, the adopted
figures, the 93-call session by token type, and everyday equivalents.

Inputs (data/): council-positions.csv (transcribed from council/round*-*.md and council/SYNTHESIS.md),
token-type-rates.csv, session-tokens.csv, everyday-units.csv. Called by model.tables(); standard library only.
"""
import csv
from pathlib import Path

SNACK = Path(__file__).resolve().parent.parent
DATA = SNACK / "data"


def rd(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def sig(x, n=3):
    return f"{x:.0f}" if abs(x) >= 100 else f"{x:.{n}g}"


def positions():
    return rd(DATA / "council-positions.csv")


def adopted():
    """One row per quantity: adopted figure and the three members' round-2 centrals."""
    pos = positions()
    qs = []
    for r in pos:
        if r["quantity"] not in qs:
            qs.append(r["quantity"])
    rows = []
    for q in qs:
        a = next(r for r in pos if r["quantity"] == q and r["member"] == "Adopted")
        m = {r["member"]: r["central"] for r in pos if r["quantity"] == q and r["round"] == "2"}
        rows.append([q, a["central"], a["p05"], a["p95"], m.get("Astra", ""), m.get("Fable", ""), m.get("Carbon", "")])
    return (["quantity", "adopted_central", "adopted_p05", "adopted_p95", "astra_round2", "fable_round2", "carbon_round2"], rows)


def rd_adopted():
    h, rows = adopted()
    return [dict(zip(h, r)) for r in rows]


def movement():
    """Round 1 and round 2 for each member, with the adopted figure, for the quantities all three gave in both rounds."""
    pos = positions()
    keep = ["wh_per_api_usd_blended", "opus_kwh_per_m_out_output_only", "opus_kwh_per_m_out_agent_context",
            "opus_agent_call_wh", "session_kwh"]
    rows = []
    for q in keep:
        for r in pos:
            if r["quantity"] == q:
                rows.append([q, r["member"], r["round"], r["central"], r["p05"], r["p95"]])
    return (["quantity", "member", "round", "central", "p05", "p95"], rows)


def session():
    """The 93-call Opus 5.5 session priced by token type and turned into electricity three ways."""
    rates = {r["token_type"]: float(r["relative_to_output_dollar"]) for r in rd(DATA / "token-type-rates.csv")}
    toks = rd(DATA / "session-tokens.csv")
    pos = {(r["member"], r["quantity"]): r for r in positions()}
    out_kwh = float(pos[("Adopted", "opus_kwh_per_m_out_output_only")]["central"])
    w_out = out_kwh * 1000 / 20.0          # Wh per output dollar for Opus 5.5 at $20 per million output tokens
    anth = float(pos[("Adopted", "wh_per_usd_anthropic")]["central"])
    first = 99.5                            # first estimate, posterior median Wh per dollar (expected/energy-per-dollar.csv)
    usd = {r["token_type"]: int(r["tokens"]) * float(r["usd_per_million"]) / 1e6 for r in toks}
    bill = sum(usd.values())
    rel = {"cached_read": rates["cached_read_direct"], "cache_write_5min": rates["cache_write_5min"],
           "uncached_input": rates["uncached_input"], "output": rates["output"]}
    rows = []
    wh_direct = 0.0
    for r in toks:
        t = r["token_type"]
        wh = usd[t] * w_out * rel[t]
        wh_direct += wh
        rows.append(["token", t, r["tokens"], sig(usd[t], 4), sig(100 * usd[t] / bill), sig(rel[t], 2), sig(wh)])
    attention = usd["output"] * w_out * (rates["long_context_decode_multiplier"] - 1)
    rows.append(["token", "cached_read_attention_to_long_context", "", "", "", "", sig(attention)])
    by_type = wh_direct + attention
    rows += [
        ["total", "bill_usd", "", sig(bill, 4), "100", "", ""],
        ["method", "by_token_type_wh", "", "", "", "", sig(by_type)],
        ["method", "flat_first_estimate_99_5_wh_per_usd", "", "", "", "", sig(first * bill)],
        ["method", "flat_anthropic_45_wh_per_usd", "", "", "", "", sig(anth * bill)],
        ["method", "flat_output_rate_every_dollar_wh", "", "", "", "", sig(w_out * bill)],
        ["method", "output_price_only_wh", "", "", "", "", sig(usd["output"] * w_out)],
        ["ratio", "flat_first_estimate_over_by_token_type", "", "", "", "", sig(first * bill / by_type, 2)],
        ["ratio", "wh_per_output_usd_opus", "", "", "", "", sig(w_out, 2)],
    ]
    return (["kind", "item", "tokens", "usd", "share_of_bill_pct", "wh_per_usd_relative_to_output", "wh"], rows)


def everyday():
    units = {r["unit"]: float(r["wh"]) for r in rd(DATA / "everyday-units.csv")}
    mug, tv = units["mug_of_tea"], units["minute_of_streaming_video"]  # slice_of_toast is context only
    ad = {r["quantity"]: float(r["adopted_central"]) for r in rd_adopted()}
    items = [("wh_per_api_usd_adopted", ad["wh_per_api_usd_blended"]),
             ("opus_per_m_output_tokens_adopted", ad["opus_kwh_per_m_out_output_only"] * 1000),
             ("chatgpt_codex_query_mean", 2.9), ("chatgpt_codex_query_median", 0.33),
             ("opus_agent_call_adopted", ad["opus_agent_call_wh"]), ("session_93_calls_adopted", 400.0)]
    rows = []
    for name, wh in items:
        rows.append([name, sig(wh), sig(wh / mug, 2), sig(mug / wh, 2), sig(wh / tv, 2), sig(wh / tv / 60, 2)])
    return (["item", "wh", "mugs_of_tea", "items_per_mug", "minutes_of_streaming", "hours_of_streaming"], rows)


def tables():
    return {"council-adopted.csv": adopted(), "council-movement.csv": movement(),
            "session-by-token-type.csv": session(), "everyday-equivalents.csv": everyday()}


if __name__ == "__main__":
    import sys
    for name, (h, rows) in tables().items():
        print("==", name)
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(h)
        w.writerows(rows)
