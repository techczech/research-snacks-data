"""Shareable charts: PNG, CSV (exactly the plotted data) and Vega-Lite spec for each, plus an HTML
infographic with a PNG for the headline card. Needs matplotlib. Reads expected/ and data/.

Usage: python3 -I charts.py ENTRY_DIR      (writes ENTRY_DIR/charts/)
Run scripts/stamp-charts.py in the site repo afterwards to add the attribution strip to each PNG.
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
SNACK = HERE.parent
EXP, DATA = SNACK / "expected", SNACK / "data"
OUT = Path(sys.argv[1]) / "charts"
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*"):
    old.unlink()

SURF, INK, INK2, GRID, CARD = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#f1f0ec"
BLUE, ORANGE, AMBER, GREY, DARK, LBLUE, GREEN = "#2a78d6", "#eb6834", "#e3b341", "#a9a8a2", "#1d2433", "#a9c9ee", "#2e8b57"
PROV = {"Anthropic": ORANGE, "Google": BLUE, "OpenAI": DARK}
plt.rcParams.update({"font.family": ["Arial", "Helvetica Neue", "DejaVu Sans"], "font.size": 13, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})
BASE = {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container",
        "config": {"font": "Inter, system-ui, sans-serif", "view": {"stroke": None},
                   "axis": {"labelColor": "#52514e", "titleColor": "#52514e", "gridColor": "#e4e3df", "domainColor": "#e4e3df"},
                   "legend": {"orient": "top", "title": None, "labelFontSize": 13, "symbolSize": 160},
                   "title": {"anchor": "start", "fontSize": 17, "subtitleColor": "#52514e", "subtitleFontSize": 13}}}
SRC = ("Sources: API list prices, 10 Dec 2026; OpenAI, Inference Water and Energy Use (9 Dec 2026); "
       "Anthropic prospectus; US EIA. Model: research-snacks-data.")


def rd(name, base=EXP):
    with open(base / name, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name, fields, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_spec(name, spec):
    with open(OUT / f"{name}.vl.json", "w") as f:
        json.dump({**BASE, **spec, "data": {"url": f"charts/{name}.csv"}}, f, indent=1, ensure_ascii=False)


def frame(fig, title, subtitle, foot=SRC):
    fig.patch.set_facecolor(SURF)
    fig.text(0.04, 0.955, title, fontsize=20, fontweight="bold", va="top")
    fig.text(0.04, 0.885, subtitle, fontsize=12.5, color=INK2, va="top", linespacing=1.4)
    fig.text(0.04, 0.02, foot, fontsize=9, color=INK2)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=150, facecolor=SURF)
    plt.close(fig)


def style(ax, grid="x"):
    ax.set_facecolor(SURF)
    ax.grid(axis=grid, color=GRID, lw=0.8, which="both")
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)


def fmt(x):
    return f"{x:.2g}" if x < 1 else f"{x:.1f}" if x < 10 else f"{x:.0f}"


models = rd("model-estimates.csv")
epd = {r["quantity"]: r for r in rd("energy-per-dollar.csv")}
summ = {r["name"]: r["value"] for r in rd("summary.csv")}
opus = next(r for r in models if r["model"] == "Claude Opus 5.5")
k = epd["energy_per_usd_kwh"]
F = float

# ---------- 1. Headline card: the council's adopted figures ----------
ad = {r["quantity"]: r for r in rd("council-adopted.csv")}
def adp(q):
    r = ad[q]
    return F(r["adopted_central"]), F(r["adopted_p05"]), F(r["adopted_p95"])
d_c, d_lo, d_hi = adp("wh_per_api_usd_blended")
o_c, o_lo, o_hi = adp("opus_kwh_per_m_out_output_only")
a_c, a_lo, a_hi = adp("opus_agent_call_wh")
q_c = F(ad["chatgpt_codex_mean_query_wh"]["adopted_central"])
SRC_C = ("Sources: four independent estimates and a council of three models, 10 Dec 2026; OpenAI, Inference Water and "
         "Energy Use (9 Dec 2026); API list prices. Data: research-snacks-data.")
ev = {r["item"]: r for r in rd("everyday-equivalents.csv")}


def everyday(item):
    """Mugs of tea and streaming time for one row of expected/everyday-equivalents.csv."""
    r = ev[item]
    mugs, mins = F(r["mugs_of_tea"]), F(r["minutes_of_streaming"])
    m = f"{mugs:g} mugs of tea" if mugs >= 1 else f"1/{round(1 / mugs)} of a mug of tea"
    s = f"{round(mins / 60):g} hours of streaming" if mins >= 120 else f"{round(mins):g} minutes of streaming"
    return f"≈ {m} ≈ {s}"


tiles = [
    ("Any model, per dollar", f"{d_c:g} Wh", BLUE, "of electricity per US dollar of API spend",
     everyday("wh_per_api_usd_adopted"), f"90% interval {d_lo:g} to {d_hi:g} Wh"),
    ("Claude Opus 5.5", f"{o_c:g} kWh", ORANGE, "per million output tokens, output price only",
     everyday("opus_per_m_output_tokens_adopted"), f"90% interval {o_lo:g} to {o_hi:g} kWh"),
    ("One Opus 5.5 agent call", f"{a_c:g} Wh", DARK, "per call from a coding agent",
     everyday("opus_agent_call_adopted"), f"90% interval {a_lo:g} to {a_hi:g} Wh. OpenAI's mean ChatGPT query: {q_c:g} Wh"),
]
write_csv("1-headline", ["label", "big", "line", "everyday", "detail"],
          [{"label": a, "big": b, "line": d, "everyday": e, "detail": f} for a, b, _, d, e, f in tiles])
fig = plt.figure(figsize=(12, 6.4))
fig.patch.set_facecolor(SURF)
fig.text(0.05, 0.94, "How much electricity does an AI model use? Estimated from its price", fontsize=22, fontweight="bold", va="top")
fig.text(0.05, 0.875, "Figures agreed by a council of three models after four independent estimates,\nchecked against OpenAI's measured electricity for ChatGPT and Codex in July 2026", fontsize=13, color=INK2, va="top", linespacing=1.4)
for i, (label, big, colour, line, every, detail) in enumerate(tiles):
    ax = fig.add_axes([0.05 + i * 0.31, 0.12, 0.29, 0.62]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.04", fc=CARD, ec="none", transform=ax.transAxes))
    ax.text(0.07, 0.9, label, fontsize=13, color=INK2, va="center", transform=ax.transAxes)
    ax.text(0.07, 0.72, big, fontsize=36, fontweight="bold", color=colour, va="center", transform=ax.transAxes)
    ax.text(0.07, 0.53, line, fontsize=12, color=INK, va="center", transform=ax.transAxes)
    ax.text(0.07, 0.36, every.replace(" ≈ ", "\n≈ ").lstrip("\n"), fontsize=12.5, fontweight="bold", color=INK, va="center", transform=ax.transAxes, linespacing=1.35)
    ax.text(0.07, 0.12, detail.replace(". ", ".\n"), fontsize=11, color=INK2, va="center", transform=ax.transAxes, linespacing=1.35)
fig.text(0.05, 0.03, SRC_C, fontsize=9, color=INK2)
save(fig, "1-headline")
(OUT / "1-headline.html").write_text(
    '<p class="ig-kicker">How much electricity does an AI model use? Estimated from its price'
    "<span>Figures agreed by a council of three models after four independent estimates, "
    "checked against OpenAI's measured electricity for ChatGPT and Codex in July 2026</span></p>\n<div class=\"ig-cols\">\n"
    + "".join(f'<div class="{c}"><b>{b}</b>{l}. <strong>{e}.</strong> {d}.</div>\n'
              for (a, b, _, l, e, d), c in zip(tiles, ("new", "shrank", "lost")))
    + "</div>\n<p class=\"ig-src\">" + SRC_C + "</p>\n")

# ---------- 2. Prior and posterior for energy per dollar ----------
dist = rd("energy-per-dollar-distribution.csv")
rows2 = []
for r in dist:
    rows2.append({"kwh_per_usd": F(r["kwh_per_usd_bin_mid"]), "distribution": "Before calibration (prior)", "share_of_draws_pct": F(r["prior_pct"])})
    rows2.append({"kwh_per_usd": F(r["kwh_per_usd_bin_mid"]), "distribution": "After calibration (posterior)", "share_of_draws_pct": F(r["posterior_pct"])})
write_csv("2-prior-posterior", ["kwh_per_usd", "distribution", "share_of_draws_pct"], rows2)
OLD_K = 0.20 * 0.10 / 0.095
fig = plt.figure(figsize=(11, 6.4))
frame(fig, "First estimate: OpenAI's measurements narrow it without moving it",
      f'Electricity per US dollar of API spend, kWh, log scale. Prior median {F(k["prior_median"]):.2f} (90%: {F(k["prior_p05"]):.2f} to {F(k["prior_p95"]):.2f});\n'
      f'posterior median {F(k["posterior_median"]):.2f} (90%: {F(k["posterior_p05"]):.2f} to {F(k["posterior_p95"]):.2f}). The 2 December chain assumed {OLD_K:.2f}.')
ax = fig.add_axes([0.08, 0.14, 0.88, 0.6]); style(ax, grid="y")
xs = [F(r["kwh_per_usd_bin_mid"]) for r in dist]
ax.fill_between(xs, [F(r["prior_pct"]) for r in dist], color=GREY, alpha=0.45, step="mid", label="Before calibration (prior)")
ax.fill_between(xs, [F(r["posterior_pct"]) for r in dist], color=BLUE, alpha=0.75, step="mid", label="After calibration (posterior)")
ax.axvline(OLD_K, color=ORANGE, lw=2.5)
ax.text(OLD_K * 1.06, ax.get_ylim()[1] * 0.92, "2 December\nassumption", color=ORANGE, fontsize=12, fontweight="bold", va="top")
ax.set_xscale("log"); ax.set_xlim(0.006, 1.6)
ax.set_xticks([0.01, 0.03, 0.1, 0.3, 1]); ax.set_xticklabels(["0.01", "0.03", "0.1", "0.3", "1"])
ax.set_xlabel("kWh of electricity per US dollar of API spend"); ax.set_ylabel("Share of model draws, %")
ax.legend(frameon=False, loc="upper left")
save(fig, "2-prior-posterior")
write_spec("2-prior-posterior", {
    "title": {"text": "First estimate: OpenAI's measurements narrow it without moving it",
              "subtitle": "Electricity per US dollar of API spend (kWh, log scale): share of model draws before and after calibration."},
    "height": 300,
    "layer": [
        {"mark": {"type": "area", "interpolate": "step", "opacity": 0.6},
         "encoding": {"x": {"field": "kwh_per_usd", "type": "quantitative", "scale": {"type": "log", "domain": [0.006, 1.6]}, "title": "kWh per US dollar of API spend"},
                      "y": {"field": "share_of_draws_pct", "type": "quantitative", "stack": None, "title": "Share of model draws, %"},
                      "color": {"field": "distribution", "type": "nominal", "scale": {"domain": ["Before calibration (prior)", "After calibration (posterior)"], "range": [GREY, BLUE]}},
                      "tooltip": [{"field": "distribution"}, {"field": "kwh_per_usd", "title": "kWh per $"}, {"field": "share_of_draws_pct", "title": "% of draws"}]}},
        {"mark": {"type": "rule", "color": ORANGE, "strokeWidth": 2.5}, "encoding": {"x": {"datum": round(OLD_K, 3)}}},
    ]})

# ---------- 3. Per-model estimates, kWh per million output tokens ----------
order = sorted(models, key=lambda r: F(r["post_kwh_per_m_out_median"]))
rows3 = [{"model": r["model"], "provider": r["provider"], "output_usd_per_million": F(r["output_usd_per_million"]),
          "kwh_per_m_out_median": F(r["post_kwh_per_m_out_median"]), "p05": F(r["post_kwh_per_m_out_p05"]),
          "p95": F(r["post_kwh_per_m_out_p95"])} for r in order]
write_csv("3-models", list(rows3[0]), rows3)
fig = plt.figure(figsize=(11.5, 8.2))
frame(fig, "First estimate: electricity per million output tokens, by model",
      "Posterior median and 90% interval, kWh per million output tokens, log scale. Counts only the output price,\n"
      "as the 2 December estimate did. A model's estimate scales with its price, so models at the same price match.")
ax = fig.add_axes([0.27, 0.1, 0.68, 0.66]); style(ax)
for y, r in enumerate(rows3):
    c = PROV[r["provider"]]
    ax.plot([r["p05"], r["p95"]], [y, y], color=c, lw=4, alpha=0.45, solid_capstyle="round")
    ax.plot(r["kwh_per_m_out_median"], y, "o", color=c, ms=9)
    ax.text(r["p95"] * 1.12, y, fmt(r["kwh_per_m_out_median"]), va="center", fontsize=11.5, fontweight="bold", color=c)
ax.plot(4.21, [y for y, r in enumerate(rows3) if r["model"] == "Claude Opus 5.5"][0], "D", color=INK, ms=8)
ax.text(4.21, [y for y, r in enumerate(rows3) if r["model"] == "Claude Opus 5.5"][0] + 0.42, "2 Dec: 4.21", ha="center", fontsize=10.5)
ax.set_yticks(range(len(rows3))); ax.set_yticklabels([f'{r["model"]}  (${r["output_usd_per_million"]:g})' for r in rows3], fontsize=11.5)
ax.set_xscale("log"); ax.set_xlim(0.01, 40)
ax.set_xticks([0.01, 0.1, 1, 10]); ax.set_xticklabels(["0.01", "0.1", "1", "10"])
ax.set_xlabel("kWh per million output tokens (output price per million in brackets)")
for i, (p, c) in enumerate(PROV.items()):
    fig.text(0.27 + i * 0.12, 0.785, "● " + p, color=c, fontsize=12.5, fontweight="bold")
save(fig, "3-models")
write_spec("3-models", {
    "title": {"text": "First estimate: electricity per million output tokens, by model",
              "subtitle": "Posterior median and 90% interval, kWh per million output tokens (log scale)."},
    "height": 420,
    "encoding": {"y": {"field": "model", "type": "nominal", "sort": [r["model"] for r in rows3][::-1], "title": None},
                 "color": {"field": "provider", "type": "nominal", "scale": {"domain": list(PROV), "range": list(PROV.values())}}},
    "layer": [
        {"mark": {"type": "rule", "strokeWidth": 4, "opacity": 0.45},
         "encoding": {"x": {"field": "p05", "type": "quantitative", "scale": {"type": "log", "domain": [0.01, 40]}, "title": "kWh per million output tokens"}, "x2": {"field": "p95"}}},
        {"mark": {"type": "point", "filled": True, "size": 110},
         "encoding": {"x": {"field": "kwh_per_m_out_median", "type": "quantitative"},
                      "tooltip": [{"field": "model"}, {"field": "output_usd_per_million", "title": "Output $ per million"},
                                  {"field": "kwh_per_m_out_median", "title": "Median kWh"}, {"field": "p05", "title": "5th percentile"}, {"field": "p95", "title": "95th percentile"}]}},
    ]})

# ---------- 5. Comparison of four independent models (written by compare.py) ----------
cmp_path = EXP / "four-models.csv"
if cmp_path.exists():
    cmp = rd("four-models.csv")
    write_csv("5-four-models", list(cmp[0]), cmp)
    mods = []
    for r in cmp:
        if r["model"] not in mods:
            mods.append(r["model"])
    builders = []
    for r in cmp:
        if r["modeller"] not in builders:
            builders.append(r["modeller"])
    BC = dict(zip(builders, [BLUE, ORANGE, DARK, AMBER]))
    fig = plt.figure(figsize=(11.5, 7.6))
    frame(fig, "Four independent estimates of the same question",
          "Median and 90% interval, kWh per million output tokens, log scale, output price only. Each modeller\n"
          "chose its own assumptions and check against OpenAI's figures without seeing the others.", SRC_C)
    ax = fig.add_axes([0.24, 0.1, 0.71, 0.64]); style(ax)
    off = {b: (i - (len(builders) - 1) / 2) * 0.22 for i, b in enumerate(builders)}
    for y, m in enumerate(mods):
        for r in (r for r in cmp if r["model"] == m):
            yy = y + off[r["modeller"]]
            c = BC[r["modeller"]]
            ax.plot([F(r["p05"]), F(r["p95"])], [yy, yy], color=c, lw=3.5, alpha=0.5, solid_capstyle="round")
            ax.plot(F(r["median"]), yy, "o", color=c, ms=7)
    ax.set_yticks(range(len(mods))); ax.set_yticklabels(mods, fontsize=11.5)
    ax.set_xscale("log"); ax.set_xlim(0.003, 100)
    ax.set_xticks([0.01, 0.1, 1, 10, 100]); ax.set_xticklabels(["0.01", "0.1", "1", "10", "100"])
    ax.set_xlabel("kWh per million output tokens")
    for i, b in enumerate(builders):
        fig.text(0.04 + i * 0.235, 0.775, "● " + b, color=BC[b], fontsize=12, fontweight="bold")
    save(fig, "5-four-models")
    write_spec("5-four-models", {
        "title": {"text": "Four independent estimates of the same question",
                  "subtitle": "Median and 90% interval, kWh per million output tokens (log scale)."},
        "height": 380,
        "encoding": {"y": {"field": "model", "type": "nominal", "sort": mods, "title": None},
                     "yOffset": {"field": "modeller"},
                     "color": {"field": "modeller", "type": "nominal", "scale": {"domain": builders, "range": [BC[b] for b in builders]}}},
        "layer": [
            {"mark": {"type": "rule", "strokeWidth": 3.5, "opacity": 0.5},
             "encoding": {"x": {"field": "p05", "type": "quantitative", "scale": {"type": "log", "domain": [0.003, 100]}, "title": "kWh per million output tokens"}, "x2": {"field": "p95"}}},
            {"mark": {"type": "point", "filled": True, "size": 80},
             "encoding": {"x": {"field": "median", "type": "quantitative"},
                          "tooltip": [{"field": "modeller"}, {"field": "model"}, {"field": "median"}, {"field": "p05"}, {"field": "p95"}]}},
        ]})
# ---------- 6. Council: round 1 to round 2 ----------
mv = rd("council-movement.csv")
QL = {"wh_per_api_usd_blended": "Wh per dollar of API spend",
      "opus_kwh_per_m_out_output_only": "Claude Opus 5.5, kWh per million output tokens",
      "session_kwh": "The 93-call Opus 5.5 session, kWh"}
MC = {"Astra": DARK, "Fable": ORANGE, "Carbon": AMBER}
MN = {"Astra": "GPT-6.2 Astra", "Fable": "Claude Fable 5.2", "Carbon": "Gemini 4 Carbon"}
rows6 = [{"quantity": QL[r["quantity"]], "member": MN.get(r["member"], "Adopted"),
          "round": "Adopted" if r["member"] == "Adopted" else f'Round {r["round"]}',
          "central": F(r["central"]), "p05": F(r["p05"]), "p95": F(r["p95"])}
         for r in mv if r["quantity"] in QL]
write_csv("6-council-rounds", ["quantity", "member", "round", "central", "p05", "p95"], rows6)
fig = plt.figure(figsize=(12, 6.6))
frame(fig, "The council converged in two rounds",
      "Central estimates of each council member in round 1 (open circle) and round 2 (filled), linear scale.\n"
      "The green line is the adopted figure; its 90% interval is in each panel's title.", SRC_C)
members = ["Fable", "Astra", "Carbon"]
for j, q in enumerate(QL):
    ax = fig.add_axes([0.15 + j * 0.285, 0.13, 0.245, 0.58]); style(ax)
    adr = next(r for r in mv if r["quantity"] == q and r["member"] == "Adopted")
    ax.axvline(F(adr["central"]), color=GREEN, lw=2)
    for y, m in enumerate(members):
        r1 = next(r for r in mv if r["quantity"] == q and r["member"] == m and r["round"] == "1")
        r2 = next(r for r in mv if r["quantity"] == q and r["member"] == m and r["round"] == "2")
        ax.annotate("", xy=(F(r2["central"]), y), xytext=(F(r1["central"]), y),
                    arrowprops=dict(arrowstyle="->", color=MC[m], lw=1.8))
        ax.plot(F(r1["central"]), y, "o", mfc=SURF, mec=MC[m], mew=2, ms=10)
        ax.plot(F(r2["central"]), y, "o", color=MC[m], ms=10)
    vals = [F(r["central"]) for r in mv if r["quantity"] == q]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.35
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(-0.6, len(members) - 0.4)
    ax.set_yticks(range(len(members))); ax.set_yticklabels([MN[m] for m in members] if j == 0 else [""] * 3, fontsize=11.5)
    ax.set_title(QL[q].replace(", ", ",\n", 1) + f'\nadopted {F(adr["central"]):g} ({F(adr["p05"]):g} to {F(adr["p95"]):g})', fontsize=11.5, loc="left", color=INK)
save(fig, "6-council-rounds")
write_spec("6-council-rounds", {
    "title": {"text": "The council converged in two rounds",
              "subtitle": "Each member's central estimate in round 1 and round 2, with the adopted figure."},
    "facet": {"column": {"field": "quantity", "type": "nominal", "title": None, "sort": list(QL.values())}},
    "resolve": {"scale": {"x": "independent"}},
    "spec": {"width": 220, "height": 160,
             "mark": {"type": "point", "filled": True, "size": 120},
             "encoding": {"y": {"field": "member", "type": "nominal", "title": None,
                                "sort": ["Claude Fable 5.2", "GPT-6.2 Astra", "Gemini 4 Carbon", "Adopted"]},
                          "x": {"field": "central", "type": "quantitative", "title": None, "scale": {"zero": False}},
                          "shape": {"field": "round", "type": "nominal", "scale": {"domain": ["Round 1", "Round 2", "Adopted"], "range": ["circle", "circle", "diamond"]}},
                          "color": {"field": "round", "type": "nominal", "scale": {"domain": ["Round 1", "Round 2", "Adopted"], "range": [GREY, BLUE, GREEN]}},
                          "tooltip": [{"field": "member"}, {"field": "round"}, {"field": "central"}, {"field": "p05", "title": "5th percentile"}, {"field": "p95", "title": "95th percentile"}]}}})

# ---------- 7. The session priced by token type ----------
ses = {r["item"]: r for r in rd("session-by-token-type.csv")}
s_bill = F(ses["bill_usd"]["usd"])
meth = [("Output price only", F(ses["output_price_only_wh"]["wh"]), GREY),
        ("By token type (council rates)", F(ses["by_token_type_wh"]["wh"]), GREEN),
        ("Flat 45 Wh per dollar (Anthropic)", F(ses["flat_anthropic_45_wh_per_usd"]["wh"]), AMBER),
        ("Flat 99.5 Wh per dollar (first estimate)", F(ses["flat_first_estimate_99_5_wh_per_usd"]["wh"]), ORANGE)]
write_csv("7-session-methods", ["method", "wh"], [{"method": m, "wh": round(w)} for m, w, _ in meth])
fig = plt.figure(figsize=(11.5, 5.6))
frame(fig, f"One ${s_bill:.2f} agent session, four ways",
      "Electricity for one Claude Opus 5.5 coding session of 93 calls, watt-hours. 71% of the bill is cached reads,\n"
      "which carry about 0.15 of an output dollar's electricity directly.", SRC_C)
ax = fig.add_axes([0.33, 0.14, 0.6, 0.56]); style(ax)
for y, (m, w, c) in enumerate(meth):
    ax.barh(y, w, color=c, height=0.6)
    ax.text(w + 15, y, f"{w:,.0f} Wh", va="center", fontsize=12, fontweight="bold", color=INK)
ax.set_yticks(range(len(meth))); ax.set_yticklabels([m for m, _, _ in meth], fontsize=12)
ax.invert_yaxis(); ax.set_xlim(0, 1400); ax.set_xlabel("Watt-hours")
save(fig, "7-session-methods")
write_spec("7-session-methods", {
    "title": {"text": f"One ${s_bill:.2f} agent session, four ways",
              "subtitle": "Electricity for one Claude Opus 5.5 coding session of 93 calls, Wh."},
    "height": 200,
    "mark": {"type": "bar"},
    "encoding": {"y": {"field": "method", "type": "nominal", "sort": [m for m, _, _ in meth], "title": None},
                 "x": {"field": "wh", "type": "quantitative", "title": "Watt-hours"},
                 "color": {"field": "method", "type": "nominal", "legend": None,
                           "scale": {"domain": [m for m, _, _ in meth], "range": [c for _, _, c in meth]}},
                 "tooltip": [{"field": "method"}, {"field": "wh", "title": "Wh"}]}})
# ---------- 8. A cross-check from the cost side (written by cost_check.py) ----------
cad = {r["quantity"]: r for r in rd("council-adopted.csv")}
cs = rd("cost-check-wh-per-usd.csv")
env = rd("cost-check-envelope.csv")
SHORT = {"0.5": "Cost side, 50% margin", "0.7": "Cost side, 70% margin (OpenAI, reported)", "0.855": "Cost side, 85.5% margin (Anthropic, filed)"}
rows8 = [{"estimate": "Council, all providers", "kind": "Council (10 Dec)", "median": cad["wh_per_api_usd_blended"]["adopted_central"],
          "p05": cad["wh_per_api_usd_blended"]["adopted_p05"], "p95": cad["wh_per_api_usd_blended"]["adopted_p95"]},
         {"estimate": "Council, Anthropic", "kind": "Council (10 Dec)", "median": cad["wh_per_usd_anthropic"]["adopted_central"],
          "p05": cad["wh_per_usd_anthropic"]["adopted_p05"], "p95": cad["wh_per_usd_anthropic"]["adopted_p95"]}]
for r in reversed(cs):
    rows8.append({"estimate": SHORT[r["gross_margin_median"]], "kind": "Cost side (11 Dec)", "median": r["wh_per_usd_median"],
                  "p05": r["wh_per_usd_p05"], "p95": r["wh_per_usd_p95"]})
rows8.append({"estimate": "Back-of-envelope, 50% margin", "kind": "Back-of-envelope", "median": "",
              "p05": min(e["wh_per_usd"] for e in env), "p95": max(e["wh_per_usd"] for e in env)})
write_csv("8-cost-check", ["estimate", "kind", "median", "p05", "p95"], rows8)
KC = {"Council (10 Dec)": DARK, "Cost side (11 Dec)": BLUE, "Back-of-envelope": AMBER}
SRC_8 = ("Sources: NVIDIA DGX specifications; Google, Meta and Microsoft PUE; Silicon Data GPU rental index and cloud price lists;\n"
         "Anthropic prospectus; OpenAI compute margin as reported by The Information. Model: research-snacks-data.")
fig = plt.figure(figsize=(11.5, 6.6))
frame(fig, "A cross-check from the cost side",
      "Wh of electricity per dollar of API revenue, median and 90% interval, log scale. The cost side works up from\n"
      "GPU-hours, server power and gross margin; the margin carries most of the difference.", SRC_8)
ax = fig.add_axes([0.36, 0.13, 0.59, 0.6]); style(ax)
for y, r in enumerate(rows8):
    c = KC[r["kind"]]
    ax.plot([F(r["p05"]), F(r["p95"])], [y, y], color=c, lw=5, alpha=0.45, solid_capstyle="round")
    if r["median"] != "":
        ax.plot(F(r["median"]), y, "o", color=c, ms=9)
        ax.text(F(r["median"]), y - 0.3, f"{F(r['median']):.0f}", ha="center", fontsize=11, fontweight="bold", color=c)
    else:
        ax.text(F(r["p95"]) * 1.12, y, f"{F(r['p05']):.0f}–{F(r['p95']):.0f}", va="center", fontsize=11, fontweight="bold", color=c)
ax.set_yticks(range(len(rows8))); ax.set_yticklabels([r["estimate"] for r in rows8], fontsize=11.5)
ax.invert_yaxis(); ax.set_xscale("log"); ax.set_xlim(8, 800)
ax.set_xticks([10, 30, 100, 300]); ax.set_xticklabels(["10", "30", "100", "300"])
ax.set_xlabel("Wh per dollar of API revenue")
save(fig, "8-cost-check")
write_spec("8-cost-check", {
    "title": {"text": "A cross-check from the cost side",
              "subtitle": "Wh of electricity per dollar of API revenue, median and 90% interval (log scale)."},
    "height": 260,
    "encoding": {"y": {"field": "estimate", "type": "nominal", "sort": [r["estimate"] for r in rows8], "title": None},
                 "color": {"field": "kind", "type": "nominal", "scale": {"domain": list(KC), "range": list(KC.values())}}},
    "layer": [
        {"mark": {"type": "rule", "strokeWidth": 5, "opacity": 0.45},
         "encoding": {"x": {"field": "p05", "type": "quantitative", "scale": {"type": "log", "domain": [8, 800]}, "title": "Wh per dollar of API revenue"},
                      "x2": {"field": "p95"},
                      "tooltip": [{"field": "estimate"}, {"field": "median"}, {"field": "p05"}, {"field": "p95"}]}},
        {"mark": {"type": "point", "filled": True, "size": 100},
         "transform": [{"filter": "isValid(datum.median) && datum.median !== ''"}],
         "encoding": {"x": {"field": "median", "type": "quantitative"},
                      "tooltip": [{"field": "estimate"}, {"field": "median"}, {"field": "p05"}, {"field": "p95"}]}},
    ]})
print("charts written to", OUT)
