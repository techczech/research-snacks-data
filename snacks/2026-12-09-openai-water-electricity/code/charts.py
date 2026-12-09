"""Shareable charts for the OpenAI electricity snack: PNG, CSV (exactly the plotted data) and Vega-Lite spec for each,
and an HTML infographic with a PNG for the headline card. Needs matplotlib. Reads expected/ and data/.

Usage: python3 -I charts.py ENTRY_DIR      (writes ENTRY_DIR/charts/)
Run scripts/stamp-charts.py in the site repo afterwards to add the attribution strip to each PNG.
"""
import csv
import json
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

SURF, INK, INK2, GRID, CARD = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#f1f0ec"
BLUE, ORANGE, AMBER, GREY, DARK, LBLUE = "#2a78d6", "#eb6834", "#e3b341", "#a9a8a2", "#1d2433", "#a9c9ee"
plt.rcParams.update({"font.family": ["Arial", "Helvetica Neue", "DejaVu Sans"], "font.size": 13, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})
BASE = {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container",
        "config": {"font": "Inter, system-ui, sans-serif", "view": {"stroke": None},
                   "axis": {"labelColor": "#52514e", "titleColor": "#52514e", "gridColor": "#e4e3df", "domainColor": "#e4e3df"},
                   "legend": {"orient": "top", "title": None, "labelFontSize": 13, "symbolSize": 160},
                   "title": {"anchor": "start", "fontSize": 17, "subtitleColor": "#52514e", "subtitleFontSize": 13}}}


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


def frame(fig, title, subtitle, foot):
    fig.patch.set_facecolor(SURF)
    fig.text(0.04, 0.955, title, fontsize=20, fontweight="bold", va="top")
    fig.text(0.04, 0.885, subtitle, fontsize=12.5, color=INK2, va="top", linespacing=1.4)
    fig.text(0.04, 0.02, foot, fontsize=9, color=INK2)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=150, facecolor=SURF)
    plt.close(fig)


def style(ax, grid="x"):
    ax.set_facecolor(SURF)
    ax.grid(axis=grid, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0)


paper = {r["measure"]: r for r in rd("paper-table1.csv", DATA)}
E, W, GW = paper["Facility electricity"], paper["Onsite water consumption"], paper["Electricity-generation water consumption"]
GW0 = paper["Electricity-generation water consumption excluding hydropower"]
SRC_PAPER = "Source: OpenAI, Inference Water and Energy Use (Chun, Donnelly, Mohammad and Gaubert, 9 Dec 2026), Table 1; ChatGPT and Codex queries, July 2026."

# ---------- 1. Headline card: PNG + HTML infographic + CSV ----------
write_csv("1-headline", ["measure", "median", "p90", "mean", "unit", "scope"],
          [{k: r[k] for k in ("measure", "median", "p90", "mean", "unit", "scope")} for r in (E, W, GW, GW0)])
fig = plt.figure(figsize=(12, 7.2))
fig.patch.set_facecolor(SURF)
fig.text(0.05, 0.94, "How much electricity does one AI query use?", fontsize=24, fontweight="bold", va="top")
fig.text(0.05, 0.875, "OpenAI's allocated estimates for ChatGPT and Codex queries in July 2026, including cooling and idle equipment", fontsize=13.5, color=INK2, va="top")
tiles = [
    (0.05, 0.50, "0.33 Wh", BLUE, "The median query: half use this\nor less. About 15 seconds of TV."),
    (0.37, 0.50, "2.7 Wh", DARK, "The 90th percentile: nine in ten\nqueries use this or less."),
    (0.69, 0.50, "2.9 Wh", ORANGE, "The mean: nearly 9 times the median,\nabove even the 90th percentile."),
    (0.05, 0.20, "0.002 mL", BLUE, "Estimated water consumed at the\ndata centre, median (mean: 0.97 mL)."),
    (0.37, 0.20, "0.91 mL", DARK, "Estimated water consumed generating\nthe electricity, US sites, median\n(0.55 mL if hydropower counts as zero)."),
    (0.69, 0.20, "Not additive", ORANGE, "Each median is a separate measure.\nDo not add them together."),
]
for x, y, big, colour, small in tiles:
    ax = fig.add_axes([x, y, 0.28, 0.25]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.04", fc=CARD, ec="none", transform=ax.transAxes))
    ax.text(0.07, 0.72, big, fontsize=34, fontweight="bold", color=colour, va="center", transform=ax.transAxes)
    ax.text(0.07, 0.30, small, fontsize=12.2, color=INK, va="center", linespacing=1.45, transform=ax.transAxes)
fig.text(0.05, 0.12, "Electricity is facility electricity: servers, cooling, electrical losses and idle equipment. Water at the grid is US sites only.", fontsize=11, color=INK2)
fig.text(0.05, 0.03, SRC_PAPER, fontsize=9, color=INK2)
save(fig, "1-headline")
(OUT / "1-headline.html").write_text(f"""<p class="ig-kicker">How much electricity does one AI query use?<span>OpenAI's allocated estimates for ChatGPT and Codex queries in July 2026, including cooling and idle equipment</span></p>
<div class="ig-cols">
<div class="new"><b>0.33 Wh</b>The median query: half use this or less. About 15 seconds of TV.</div>
<div class="lost"><b>2.7 Wh</b>The 90th percentile: nine in ten queries use this or less.</div>
<div class="shrank"><b>2.9 Wh</b>The mean: nearly 9 times the median, above even the 90th percentile.</div>
<div class="new"><b>0.002 mL</b>Estimated water consumed at the data centre, median (mean: 0.97 mL).</div>
<div class="lost"><b>0.91 mL</b>Estimated water consumed generating the electricity, US sites, median (mean: 11 mL; 0.55 mL if hydropower counts as zero).</div>
<div class="shrank"><b>Not additive</b>Each median is a separate measure. Do not add them together.</div>
</div>
<p class="ig-src">Source: OpenAI, Inference Water and Energy Use (Chun, Donnelly, Mohammad and Gaubert, 9 December 2026), Table 1; ChatGPT and Codex queries, July 2026.</p>
""")

# ---------- 2. The 2 December estimate against the paper ----------
ovp = {int(r["assumed_output_tokens_per_query"]): r for r in rd("old-vs-paper.csv")}
est, lo, hi = float(ovp[500]["old_estimate_wh_per_query"]), float(ovp[250]["old_estimate_wh_per_query"]), float(ovp[1000]["old_estimate_wh_per_query"])
EST = "Price-based estimate (500 output tokens)"
d2 = [
    {"label": "OpenAI median", "source": "OpenAI measurement", "wh_per_query": float(E["median"]), "low_250_tokens": "", "high_1000_tokens": ""},
    {"label": EST, "source": "Price-based estimate", "wh_per_query": round(est, 2), "low_250_tokens": round(lo, 2), "high_1000_tokens": round(hi, 2)},
    {"label": "OpenAI 90th percentile", "source": "OpenAI measurement", "wh_per_query": float(E["p90"]), "low_250_tokens": "", "high_1000_tokens": ""},
    {"label": "OpenAI mean", "source": "OpenAI measurement", "wh_per_query": float(E["mean"]), "low_250_tokens": "", "high_1000_tokens": ""},
]
write_csv("2-estimate-vs-paper", list(d2[0]), d2)
est, lo, hi = round(est, 2), round(lo, 2), round(hi, 2)  # plot the same values as the CSV and spec
fig = plt.figure(figsize=(11, 6.2))
frame(fig, "Claude-price estimate against OpenAI's median and mean per query",
      "Electricity per query in watt-hours. The 2 December estimate, made from Claude Opus 5.5's API price at a stipulated\n500 billable output tokens, is 6.4 times OpenAI's median and 0.73 times its mean; the line shows 250 to 1,000 tokens.\nOpenAI's bars are allocated July ChatGPT and Codex query electricity, all products pooled: not a matched comparison.",
      "Sources: OpenAI, Inference Water and Energy Use (9 Dec 2026), Table 1; the 2 December estimate (20 USD per million output tokens x 20% x 10% / 0.095 USD per kWh).")
ax = fig.add_axes([0.3, 0.16, 0.65, 0.58]); style(ax)
ys = list(range(len(d2)))[::-1]
cols = [BLUE if d["source"] == "OpenAI measurement" else ORANGE for d in d2]
ax.barh(ys, [d["wh_per_query"] for d in d2], color=cols, height=0.55)
ax.plot([lo, hi], [ys[1], ys[1]], color=INK, lw=2); ax.plot([lo, lo], [ys[1] - 0.12, ys[1] + 0.12], color=INK, lw=2); ax.plot([hi, hi], [ys[1] - 0.12, ys[1] + 0.12], color=INK, lw=2)
for y, d in zip(ys, d2):
    if d["low_250_tokens"] == "":
        ax.text(d["wh_per_query"] + 0.12, y, f'{d["wh_per_query"]:g} Wh', va="center", fontsize=12, fontweight="bold")
ax.text(hi + 0.15, ys[1], f"{est:.2f} Wh  (range {lo:.2f} to {hi:.2f})", va="center", fontsize=12, fontweight="bold")
ax.set_yticks(ys); ax.set_yticklabels([d["label"] for d in d2], fontsize=12); ax.set_xlim(0, 6.2); ax.set_xlabel("Watt-hours per query")
save(fig, "2-estimate-vs-paper")
write_spec("2-estimate-vs-paper", {
    "title": {"text": "Claude-price estimate against OpenAI's median and mean per query",
              "subtitle": "Wh per query. Claude Opus 5.5 price-based estimate at a stipulated 500 billable output tokens (line: 250 to 1,000) against OpenAI's pooled July ChatGPT and Codex query electricity. Not a matched comparison."},
    "height": 230,
    "encoding": {"y": {"field": "label", "type": "nominal", "sort": [d["label"] for d in d2], "title": None}},
    "layer": [
        {"mark": {"type": "bar", "height": 26},
         "encoding": {"x": {"field": "wh_per_query", "type": "quantitative", "title": "Watt-hours per query", "scale": {"domain": [0, 6.2]}},
                      "color": {"field": "source", "type": "nominal", "scale": {"domain": ["OpenAI measurement", "Price-based estimate"], "range": [BLUE, ORANGE]}},
                      "tooltip": [{"field": "label", "title": "Measure"}, {"field": "wh_per_query", "title": "Wh per query"},
                                  {"field": "low_250_tokens", "title": "At 250 tokens"}, {"field": "high_1000_tokens", "title": "At 1,000 tokens"}]}},
        {"transform": [{"filter": "datum.low_250_tokens != null && datum.low_250_tokens !== ''"}],
         "mark": {"type": "rule", "color": INK, "strokeWidth": 2},
         "encoding": {"x": {"field": "low_250_tokens", "type": "quantitative"}, "x2": {"field": "high_1000_tokens"}}}]})

# ---------- 3. Electricity as a share of an API bill ----------
S = rd("electricity-share-of-bill.csv")
d3 = []
for r in S:
    d3.append({"rate": r["rate"].replace(" from ", " from ").replace("9-29", "9 to 29"), "bill_usd": r["bill_usd_500_in_500_out"],
               "median_query_pct": round(float(r["electricity_pct_of_bill_median_us_july"]), 2),
               "mean_query_pct": round(float(r["electricity_pct_of_bill_mean_us_july"]), 2)})
fig = plt.figure(figsize=(11, 6.6))
frame(fig, "A median query's electricity would be 0.2% to 4.6% of an illustrative API bill",
      "Electricity at the US industrial rate (9.77 cents per kWh) as a share of a list-price bill for 500 input and 500 output tokens,\nat five OpenAI GPT-5.6 July prices. A calculation with a fixed example bill, not an observed share: the mean-query bars show\nwhat happens when the mean's electricity is divided by the same bill. OpenAI's queries are ChatGPT and Codex, not API traffic.",
      "Sources: OpenAI paper Table 1 (0.33 Wh median, 2.9 Wh mean); OpenAI GPT-5.6 launch and 30 July price update; US EIA Electric Power Monthly Table 5.3 (July 2026).")
ax = fig.add_axes([0.25, 0.12, 0.7, 0.62]); style(ax)
ys = list(range(len(d3)))[::-1]; h = 0.36
ax.barh([y + h / 2 for y in ys], [d["median_query_pct"] for d in d3], height=h, color=BLUE, label="Median query (0.33 Wh)")
ax.barh([y - h / 2 for y in ys], [d["mean_query_pct"] for d in d3], height=h, color=LBLUE, label="Mean query (2.9 Wh), same bill")
for y, d in zip(ys, d3):
    ax.text(d["median_query_pct"] + 0.5, y + h / 2, f'{d["median_query_pct"]:.2f}%', va="center", fontsize=11, fontweight="bold")
    ax.text(d["mean_query_pct"] + 0.5, y - h / 2, f'{d["mean_query_pct"]:.1f}%', va="center", fontsize=10.5, color=INK2)
ax.set_yticks(ys); ax.set_yticklabels([f'{d["rate"]}' for d in d3], fontsize=12); ax.set_xlim(0, 46)
ax.set_xlabel("Electricity cost as % of the list-price bill"); ax.legend(loc="upper right", frameon=False, fontsize=11)
save(fig, "3-electricity-share-of-bill")
long3 = [dict(rate=d["rate"], query="Median query (0.33 Wh)", share_pct=d["median_query_pct"], bill_usd=d["bill_usd"]) for d in d3] + \
        [dict(rate=d["rate"], query="Mean query (2.9 Wh), same bill", share_pct=d["mean_query_pct"], bill_usd=d["bill_usd"]) for d in d3]
write_csv("3-electricity-share-of-bill", list(long3[0]), long3)
write_spec("3-electricity-share-of-bill", {
    "title": {"text": "A median query's electricity would be 0.2% to 4.6% of an illustrative API bill",
              "subtitle": "ChatGPT and Codex energy priced at the US industrial rate against hypothetical GPT-5.6 API bills (500 input + 500 output tokens, July list prices); a calculation, not an observed share"},
    "height": {"step": 44},
    "mark": {"type": "bar"},
    "encoding": {"y": {"field": "rate", "type": "nominal", "sort": [d["rate"] for d in d3], "title": None},
                 "yOffset": {"field": "query", "type": "nominal", "sort": ["Median query (0.33 Wh)"]},
                 "x": {"field": "share_pct", "type": "quantitative", "title": "Electricity cost as % of the list-price bill"},
                 "color": {"field": "query", "type": "nominal", "scale": {"domain": ["Median query (0.33 Wh)", "Mean query (2.9 Wh), same bill"], "range": [BLUE, LBLUE]}},
                 "tooltip": [{"field": "rate", "title": "Rate"}, {"field": "query", "title": "Query"}, {"field": "share_pct", "title": "Share of bill (%)"},
                             {"field": "bill_usd", "title": "Bill (USD)"}]}})

# ---------- 4. Server cost scenarios ----------
SC = rd("server-scenarios.csv")
d4 = []
for r in SC:
    power, dep = float(r["power_usd_per_million_output"]), float(r["depreciation_usd_per_million_output"])
    full = float(r["with_colocation_and_maintenance_usd_per_million_output"])
    core = float(r["depreciation_plus_power_usd_per_million_output"])
    d4 += [dict(scenario=r["case"], component="Electricity", usd_per_million_answer_tokens=round(power, 3)),
           dict(scenario=r["case"], component="Server hardware (straight-line)", usd_per_million_answer_tokens=round(dep, 3)),
           dict(scenario=r["case"], component="Colocation and maintenance", usd_per_million_answer_tokens=round(full - core, 3))]
write_csv("4-server-cost-scenarios", list(d4[0]), d4)
order = ["Lower", "Reference", "Higher"]
comp = ["Electricity", "Server hardware (straight-line)", "Colocation and maintenance"]
ccol = {"Electricity": ORANGE, "Server hardware (straight-line)": BLUE, "Colocation and maintenance": GREY}
fig = plt.figure(figsize=(11, 6.6))
frame(fig, "In a modelled GPU server, electricity is the smallest of three expenses",
      "Modelled cost of generating one million answer tokens on an owned eight-GPU server, three sets of assumptions (US dollars).\nEngineering assumptions chosen to show the range, not anyone's actual cost; anchored to OpenAI's median energy per query.",
      "Sources: OpenAI paper Table 1 (energy anchor); Lenovo Press LP2368 (server price, maintenance, colocation); NVIDIA DGX B200 guide (14.3 kW); US EIA (electricity prices).")
ax = fig.add_axes([0.1, 0.12, 0.86, 0.62]); style(ax, "y")
for sp in ("left",): ax.spines[sp].set_visible(False)
bottoms = {s: 0.0 for s in order}
for c in comp:
    vals = [next(d["usd_per_million_answer_tokens"] for d in d4 if d["scenario"] == s and d["component"] == c) for s in order]
    ax.bar(order, vals, bottom=[bottoms[s] for s in order], color=ccol[c], width=0.55, label=c)
    for s, v in zip(order, vals):
        if c == "Electricity":
            total = sum(d["usd_per_million_answer_tokens"] for d in d4 if d["scenario"] == s)
            ax.text(order.index(s) + 0.3, 0.2, f"Electricity ${v:.2f}\n({100 * v / total:.1f}% of total)", ha="left", va="center", fontsize=10, fontweight="bold", color=ORANGE)
        bottoms[s] += v
for s in order:
    ax.text(s, bottoms[s] + 0.1, f"${bottoms[s]:.2f} modelled total", ha="center", va="bottom", fontsize=13, fontweight="bold")
ax.set_ylim(0, 4.1); ax.set_xlim(-0.5, 2.85); ax.set_ylabel("US dollars per million answer tokens"); ax.legend(loc="upper left", frameon=False, fontsize=11.5)
ax.set_xticks(range(3)); ax.set_xticklabels(["Lower: 5-year life, 85% busy,\ncheap power", "Reference: 4-year life, 65% busy,\nUS average power", "Higher: 3-year life, 40% busy,\nCalifornia power"], fontsize=11.5)
save(fig, "4-server-cost-scenarios")
write_spec("4-server-cost-scenarios", {
    "title": {"text": "In a modelled GPU server, electricity is the smallest of three expenses",
              "subtitle": "Modelled cost per million answer tokens on an owned eight-GPU server, three sets of assumptions, calibrated to OpenAI's median energy per query; not anyone's actual cost"},
    "height": 380, "mark": {"type": "bar", "width": 70},
    "encoding": {"x": {"field": "scenario", "type": "nominal", "sort": order, "title": None, "axis": {"labelAngle": 0}},
                 "y": {"field": "usd_per_million_answer_tokens", "type": "quantitative", "title": "US dollars per million answer tokens"},
                 "color": {"field": "component", "type": "nominal", "sort": comp, "scale": {"domain": comp, "range": [ccol[c] for c in comp]}},
                 "order": {"field": "component", "sort": "ascending"},
                 "tooltip": [{"field": "scenario"}, {"field": "component"}, {"field": "usd_per_million_answer_tokens", "title": "USD per million answer tokens"}]}})

# ---------- 5. Anthropic's filed gross margin ----------
A = rd("anthropic-margin.csv")
short = {"FY 2025": "2025 financial year", "9 months to September 2025 (interim)": "9 months to\nSeptember 2025", "9 months to September 2026 (interim)": "9 months to\nSeptember 2026"}
d5 = [dict(period=short[r["period"]].replace("\n", " "), derived_gross_margin_pct=round(float(r["derived_gross_margin_pct"]), 1),
           revenue_usd_bn=round(float(r["revenue_musd"]) / 1000, 3), cost_of_revenue_usd_bn=round(float(r["cost_of_revenue_musd"]) / 1000, 3)) for r in A]
write_csv("5-anthropic-gross-margin", list(d5[0]), d5)
fig = plt.figure(figsize=(11, 6.4))
frame(fig, "Anthropic's filing: 85.5% company-wide margin, 9 months to Sept 2026",
      "Calculated from filed figures: (revenue minus cost of revenue) divided by revenue; the two nine-month periods are unaudited.\nCost of revenue is substantially all compute and infrastructure for customer-serving workloads, plus some staff and overhead.\nEvery product together: not per model, not electricity.",
      "Source: Anthropic PBC final prospectus (424B4, filed 19 Nov 2026), Consolidated Statements of Operations p. F-8 and Note 8 p. F-41; margins calculated from the filed figures.")
ax = fig.add_axes([0.1, 0.12, 0.86, 0.62]); style(ax, "y")
names = [short[r["period"]] for r in A]
bars = ax.bar(names, [d["derived_gross_margin_pct"] for d in d5], color=[GREY, GREY, BLUE], width=0.5)
for b, d in zip(bars, d5):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f'{d["derived_gross_margin_pct"]:.1f}%', ha="center", fontsize=15, fontweight="bold")
    ax.text(b.get_x() + b.get_width() / 2, 4, f'revenue ${d["revenue_usd_bn"]:.1f}bn', ha="center", fontsize=11, color="white" if b.get_facecolor()[0] < 0.5 else INK)
ax.set_ylim(0, 100); ax.set_ylabel("Gross margin (%)"); ax.tick_params(axis="x", labelsize=12)
save(fig, "5-anthropic-gross-margin")
write_spec("5-anthropic-gross-margin", {
    "title": {"text": "Anthropic's filing: 85.5% company-wide margin, 9 months to Sept 2026",
              "subtitle": "Calculated from filed figures: (revenue minus cost of revenue) over revenue; the 2026 period is unaudited interim; every product together; not per model, not electricity"},
    "height": 340, "mark": {"type": "bar", "width": 90},
    "encoding": {"x": {"field": "period", "type": "nominal", "sort": [d["period"] for d in d5], "title": None, "axis": {"labelAngle": 0, "labelLimit": 200}},
                 "y": {"field": "derived_gross_margin_pct", "type": "quantitative", "title": "Gross margin (%)", "scale": {"domain": [0, 100]}},
                 "color": {"condition": {"test": "datum.derived_gross_margin_pct > 80", "value": BLUE}, "value": GREY},
                 "tooltip": [{"field": "period"}, {"field": "derived_gross_margin_pct", "title": "Gross margin (%)"},
                             {"field": "revenue_usd_bn", "title": "Revenue (USD bn)"}, {"field": "cost_of_revenue_usd_bn", "title": "Cost of revenue (USD bn)"}]}})
print("charts ok")
