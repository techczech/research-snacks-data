"""Shareable charts for the search smuggling snack: PNG, CSV and Vega-Lite spec for each, plus two HTML
infographics. Needs matplotlib. Reads the tables that reproduce.py writes (expected/) and data/.

Usage: python3 -I charts.py ENTRY_DIR      (writes ENTRY_DIR/charts/)
Run scripts/stamp-charts.py in the site repo afterwards to add the attribution strip to each PNG.
"""
import csv, json, os, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SNACK = HERE.parent
EXP = SNACK / "expected"
OUT = Path(sys.argv[1]) / "charts"
OUT.mkdir(parents=True, exist_ok=True)

SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE, AMBER, GREY, LIGHT, DARK = "#2a78d6", "#eb6834", "#e3b341", "#a9a8a2", "#dddcd6", "#1d2433"
plt.rcParams.update({"font.family": ["Arial", "Helvetica Neue", "DejaVu Sans"], "font.size": 13,
                     "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})
SRC = "Source: Research Snacks build sessions, 16 Nov to 9 Dec 2026, searches judged by one agent; Shapiro, 8 Dec 2026."


def rd(name):
    return list(csv.DictReader(open(EXP / name)))


def write_csv(name, fields, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader(); w.writerows(rows)


BASE = {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container", "autosize": {"type": "fit", "contains": "padding"},
        "config": {"font": "Inter, system-ui, sans-serif", "view": {"stroke": None},
                   "axis": {"labelColor": "#52514e", "titleColor": "#52514e", "gridColor": "#e4e3df", "domainColor": "#e4e3df"},
                   "legend": {"orient": "top", "title": None, "labelFontSize": 13, "symbolSize": 160},
                   "title": {"anchor": "start", "fontSize": 17, "subtitleColor": "#52514e", "subtitleFontSize": 13}}}


def write_spec(name, spec):
    json.dump({**BASE, **spec, "data": {"url": f"charts/{name}.csv"}}, open(OUT / f"{name}.vl.json", "w"), indent=1, ensure_ascii=False)


def frame(fig, title, subtitle, foot=SRC):
    fig.patch.set_facecolor(SURF)
    fig.text(0.04, 0.955, title, fontsize=21, fontweight="bold", va="top")
    fig.text(0.04, 0.885, subtitle, fontsize=13, color=INK2, va="top", linespacing=1.35)
    fig.text(0.04, 0.025, foot, fontsize=9.5, color=INK2)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, facecolor=SURF)
    plt.close(fig)


head = {r["measure"]: r for r in rd("headline.csv")}
n, sm = int(head["searches"]["ours"]), int(head["searches that smuggled"]["ours"])
runs, sruns = int(head["runs (ours: sessions)"]["ours"]), int(head["runs with at least one smuggled search"]["ours"])
shn, shsm = int(head["searches"]["shapiro"]), int(head["searches that smuggled"]["shapiro"])
shruns, shsr = int(head["runs (ours: sessions)"]["shapiro"]), int(head["runs with at least one smuggled search"]["shapiro"])
p_ours, p_sh = float(head["share of searches that smuggled, %"]["ours"]), float(head["share of searches that smuggled, %"]["shapiro"])
r_ours, r_sh = float(head["share of runs, %"]["ours"]), float(head["share of runs, %"]["shapiro"])
bord = sum(int(r["borderline"]) for r in rd("by-group.csv"))

# ---------- 1. Headline card (PNG + HTML snippet) ----------
fig = plt.figure(figsize=(12, 6.75)); fig.patch.set_facecolor(SURF)
fig.text(0.06, 0.93, "Research Snacks agents: how often was a guessed value in the query?", fontsize=20, fontweight="bold", va="top")
fig.text(0.06, 0.865, "Share of web searches in the snacks' own build sessions that put a value nobody had supplied in the query", fontsize=13.5, color=INK2, va="top")
fig.text(0.06, 0.78, f"{p_ours:g}%", fontsize=96, fontweight="bold", color=BLUE, va="top")
fig.text(0.40, 0.745, f"{sm} of {n:,} searches in 38 sessions that built or revised\nResearch Snacks, 16 Nov to 9 Dec 2026, judged by one agent.\nThe value had not been given in the brief or found in\nearlier evidence. Repeat calls count separately.\n{sruns} of {runs} sessions had at least one.", fontsize=14.5, va="top", linespacing=1.4)
fig.patches.append(plt.Rectangle((0.06, 0.10), 0.88, 0.30, transform=fig.transFigure, facecolor="#f1f0ec", edgecolor="none"))
fig.text(0.08, 0.375, "A different measure, for context", fontsize=13, fontweight="bold", color=ORANGE, va="top")
fig.text(0.08, 0.33, f"Dan Shapiro's test of 11 models (8 Dec 2026) counted a price in a search, on one question whose\ntarget number does not appear in search: {shsm:,} of {shn:,} searches (~{round(p_sh):g}%); {shsr} of {shruns:,} runs.\nDifferent task, counting and unit (a session is not a run): not like for like.", fontsize=12.5, va="top", linespacing=1.4)
fig.text(0.06, 0.03, "Smuggling: guess an answer, then search for pages that agree (Shapiro, 8 Dec 2026). The audit could not see whether a guess steered which source was chosen.", fontsize=9.5, color=INK2)
save(fig, "1-headline-rate")
(OUT / "1-headline-rate.html").write_text(f"""<p class="ig-kicker">Research Snacks audit: how often did build agents search for a value they had guessed?<span>Share of web searches in the snacks' own build sessions that put a value nobody had supplied in the query</span></p>
<div class="ig-cols">
<div class="new"><b>{p_ours:g}%</b>{sm} of {n:,} searches in 38 sessions that built or revised Research Snacks, 16 November to 9 December 2026, judged by one agent: a value not given in the brief or found in earlier evidence. Repeat calls count separately. {sruns} of {runs} sessions had at least one.</div>
<div class="shrank"><b>A different measure, for context</b>Dan Shapiro's test of 11 models (8 December 2026) counted a price in a search on one question whose target number does not appear in search: {shsm:,} of {shn:,} searches (~{round(p_sh):g}%); {shsr} of {shruns:,} runs.</div>
<div class="lost"><b>Not like for like</b>Different task, counting and unit: a session is not a run.</div>
</div>
<p class="ig-src">Sources: Research Snacks audit of its own build sessions; Shapiro, "Search smuggling", 8 December 2026. The audit cannot show whether a guess steered which source was chosen.</p>
""")

# ---------- 2. By snack ----------
groups = rd("by-group.csv")
groups.sort(key=lambda r: (-int(r["searches"]), r["group"]))
data = []
for r in groups:
    for status, key in (("Smuggling", "smuggling"), ("Borderline", "borderline"), ("Not flagged", "not_flagged")):
        data.append({"group": r["group"], "status": status, "searches": int(r[key]), "total_searches": int(r["searches"])})
write_csv("2-by-snack", ["group", "status", "searches", "total_searches"], data)
order = [r["group"] for r in groups]
write_spec("2-by-snack", {
    "title": {"text": "Smuggling appeared in four of 13 groups of sessions",
              "subtitle": f"Web searches by snack: {sm} smuggling and {bord} borderline of {n:,}. Six unpublished snacks are pooled. Hover a bar for counts."},
    "height": {"step": 26}, "mark": {"type": "bar"},
    "params": [{"name": "pick", "select": {"type": "point", "fields": ["status"]}, "bind": "legend"}],
    "encoding": {"y": {"field": "group", "type": "nominal", "sort": order, "title": None, "axis": {"labelLimit": 300}},
                 "x": {"field": "searches", "type": "quantitative", "title": "Web searches", "stack": "zero"},
                 "color": {"field": "status", "type": "nominal", "scale": {"domain": ["Smuggling", "Borderline", "Not flagged"], "range": [ORANGE, AMBER, LIGHT]}},
                 "order": {"field": "status", "type": "nominal", "sort": "descending"},
                 "opacity": {"condition": {"param": "pick", "value": 1}, "value": 0.2},
                 "tooltip": [{"field": "group", "title": "Snack"}, {"field": "status", "title": "Judged"},
                             {"field": "searches", "title": "Searches"}, {"field": "total_searches", "title": "All searches for this snack"}]}})
fig = plt.figure(figsize=(12, 7.5))
frame(fig, "Smuggling appeared in four of 13 groups of sessions",
      f"Web searches by snack, 16 November to 9 December 2026: {sm} smuggling and {bord} borderline of {n:,}")
ax = fig.add_axes([0.34, 0.12, 0.62, 0.69])
ys = list(range(len(groups)))[::-1]
for y, r in zip(ys, groups):
    a, b, c = int(r["smuggling"]), int(r["borderline"]), int(r["not_flagged"])
    ax.barh(y, a, color=ORANGE, height=0.72); ax.barh(y, b, left=a, color=AMBER, height=0.72); ax.barh(y, c, left=a + b, color=LIGHT, height=0.72)
    ax.text(a + b + c + 3, y, f"{r['searches']}" + (f"  ({a} smuggling)" if a else ""), va="center", fontsize=10.5, color=INK2)
ax.set_yticks(ys); ax.set_yticklabels([r["group"] for r in groups], fontsize=11)
ax.set_xlim(0, 320); ax.set_xlabel("Web searches", fontsize=11)
ax.set_facecolor(SURF)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(left=False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=ORANGE, label="Smuggling"), Patch(color=AMBER, label="Borderline"), Patch(color=LIGHT, label="Not flagged")],
          loc="lower right", frameon=False, fontsize=11)
save(fig, "2-by-snack")

# ---------- 3. By model ----------
models = rd("by-model.csv")
rows3 = []
for r in models:
    s, a, b = int(r["searches"]), int(r["smuggling"]), int(r["borderline"])
    rows3.append({"model": r["model"], "harness": r["harness"], "searches": s, "smuggling": a, "borderline": b,
                  "smuggling_share_pct": round(100 * a / s, 1), "borderline_share_pct": round(100 * b / s, 1)})
for r in rows3:
    r["label"] = f"{r['model']}: {r['smuggling']} + {r['borderline']} of {r['searches']}"
write_csv("3-by-model", list(rows3[0]), rows3)
_order = [r["label"] for r in rows3]
write_spec("3-by-model", {
    "title": {"text": "GPT-6.1 Sol made 20 of the 22, and 78% of all searches",
              "subtitle": "Share of each model's searches judged smuggling or borderline; label = smuggling + borderline of all searches. Seven of the eight made under 80 searches."},
    "height": {"step": 30}, "mark": {"type": "bar"},
    "transform": [{"fold": ["smuggling_share_pct", "borderline_share_pct"], "as": ["kind", "pct"]},
                  {"calculate": "datum.kind == 'smuggling_share_pct' ? 'Smuggling' : 'Borderline'", "as": "status"},
                  {"filter": "datum.pct > 0"}],
    "params": [{"name": "pick", "select": {"type": "point", "fields": ["status"]}, "bind": "legend"}],
    "encoding": {"y": {"field": "label", "type": "nominal", "sort": _order, "scale": {"domain": _order}, "title": None, "axis": {"labelLimit": 190}},
                 "x": {"field": "pct", "type": "quantitative", "title": "% of the model's searches", "stack": "zero"},
                 "color": {"field": "status", "type": "nominal", "scale": {"domain": ["Smuggling", "Borderline"], "range": [ORANGE, AMBER]}},
                 "opacity": {"condition": {"param": "pick", "value": 1}, "value": 0.2},
                 "tooltip": [{"field": "model", "title": "Model"}, {"field": "harness", "title": "Harness"},
                             {"field": "searches", "title": "All searches"}, {"field": "smuggling", "title": "Smuggling"},
                             {"field": "borderline", "title": "Borderline"}]}})
fig = plt.figure(figsize=(12, 6.5))
frame(fig, "GPT-6.1 Sol made 20 of the 22, and 78% of all searches",
      "Share of each model's web searches judged smuggling (orange) or borderline (amber). Counts beside each bar.")
ax = fig.add_axes([0.24, 0.12, 0.7, 0.68])
ys = list(range(len(rows3)))[::-1]
for y, r in zip(ys, rows3):
    ax.barh(y, r["smuggling_share_pct"], color=ORANGE, height=0.62)
    ax.barh(y, r["borderline_share_pct"], left=r["smuggling_share_pct"], color=AMBER, height=0.62)
    tot = r["smuggling_share_pct"] + r["borderline_share_pct"]
    ax.text(tot + 0.5, y, f"{r['smuggling']} smuggling, {r['borderline']} borderline of {r['searches']}", va="center", fontsize=10.5, color=INK2)
ax.set_yticks(ys); ax.set_yticklabels([f"{r['model']}" for r in rows3], fontsize=12)
ax.set_xlim(0, 40); ax.set_xlabel("% of the model's searches", fontsize=11)
ax.set_facecolor(SURF)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(left=False)
ax.legend(handles=[Patch(color=ORANGE, label="Smuggling"), Patch(color=AMBER, label="Borderline")], loc="lower right", frameon=False, fontsize=11)
save(fig, "3-by-model")

# ---------- 4. A guess in the query, and the figure later calculated (HTML + PNG) ----------
g = {r["quantity"] + r["guessed"]: r for r in rd("guess-vs-published.csv")}
us = g["US railroad investment around 18802.5"]
(OUT / "4-guess-then-calculation.html").write_text(f"""<p class="ig-kicker">A guess in the query, and the figure later calculated<span>US railroad investment as a share of GDP around 1880, from one real build session (19 November 2026)</span></p>
<div class="ig-cols">
<div class="shrank"><b>What the query did</b>The agent typed "{us['guessed']} percent" into the query, before the data had been read: <i>US railroads 1880 1882 investment GDP {us['guessed']} percent historical</i></div>
<div class="new"><b>What the page used</b>The session later read 450 (railroad investment) and 11,902 (GDP), both in millions of dollars, from two published tables: 450 ÷ 11,902 × 100 = <i>{us['published']}% for 1881</i></div>
<div class="lost"><b>What the log shows</b>The typed figure was {abs(int(us['difference_%']))}% below the later published one (relative to the published figure; the query covered c.1880 to 1882, the published figure is for 1881). The page printed {us['published']}%. Only the query log shows that a number was typed before the data was read.</div>
</div>
<p class="ig-src">Source: Research Snacks audit of its build sessions; NBER railroad investment series and MeasuringWorth GDP, as used in the AI spending and historical booms snack.</p>
""")
fig = plt.figure(figsize=(12, 6.75)); fig.patch.set_facecolor(SURF)
fig.text(0.05, 0.93, "A guess in the query, and the figure later calculated", fontsize=22, fontweight="bold", va="top")
fig.text(0.05, 0.855, "US railroad investment as a share of GDP around 1880, from one real build session (19 November 2026)", fontsize=13.5, color=INK2, va="top")
cols = [("What the query did", ORANGE, f"The agent typed “{us['guessed']} percent” into the query, before the data had been read:\n\n“US railroads 1880 1882 investment GDP {us['guessed']} percent historical”"),
        ("What the page used", BLUE, f"The session later read 450 (railroad investment) and 11,902 (GDP), both in millions of dollars, from two published tables:\n\n450 ÷ 11,902 × 100 = {us['published']}% for 1881"),
        ("What the log shows", DARK, f"The typed figure was {abs(int(us['difference_%']))}% below the later published one. The query covered c.1880 to 1882; the published {us['published']}% is for 1881.\n\nOnly the query log shows that a number was typed before the data was read.")]
import textwrap
for i, (h, c, body) in enumerate(cols):
    x = 0.05 + i * 0.315
    fig.patches.append(plt.Rectangle((x, 0.24), 0.295, 0.52, transform=fig.transFigure, facecolor="#f1f0ec", edgecolor="none"))
    fig.text(x + 0.015, 0.735, h, fontsize=21, fontweight="bold", color=c, va="top")
    wrapped = "\n".join("\n".join(textwrap.wrap(p, 33)) if p else "" for p in body.split("\n"))
    fig.text(x + 0.015, 0.65, wrapped, fontsize=13.5, va="top", linespacing=1.4)
fig.text(0.05, 0.14, "Source: Research Snacks audit of its build sessions; NBER railroad investment series and MeasuringWorth GDP.", fontsize=9.5, color=INK2)
save(fig, "4-guess-then-calculation")

# ---------- 5. Guess against published ----------
rows5 = []
for r in rd("guess-vs-published.csv"):
    rows5.append({"quantity": r["quantity"], "unit": r["unit"], "guessed": float(r["guessed"]), "published": float(r["published"]),
                  "guessed_over_published": float(r["guessed_over_published"]), "difference_pct": int(r["difference_%"]), "period_note": r["period_note"]})
rows5.sort(key=lambda r: r["guessed_over_published"])
for i, r in enumerate(rows5):
    short = {"UK railway investment in 1847": "UK railways 1847", "US railroad investment around 1880": "US railroads c.1880",
             "Apollo programme at its peak": "Apollo peak", "Manhattan Project spending in 1944": "Manhattan Project 1944"}[r["quantity"]]
    r["label"] = f"{short}: {r['guessed']:g} vs {r['published']:g}"
write_csv("5-guess-vs-published", ["label", "quantity", "unit", "guessed", "published", "guessed_over_published", "difference_pct", "period_note"],
          [{k: r[k] for k in ("label", "quantity", "unit", "guessed", "published", "guessed_over_published", "difference_pct", "period_note")} for r in rows5])
write_spec("5-guess-vs-published", {
    "title": {"text": "Six typed values, 34% below to 59% above the published figure",
              "subtitle": "Each value is a multiple of the figure the snack later published for the same quantity (1 = same); differences are relative to that later figure and include differences of year. Units and years in the tooltip."},
    "height": {"step": 34},
    "layer": [{"mark": {"type": "rule", "color": INK2, "strokeDash": [4, 3]}, "encoding": {"x": {"datum": 1}}},
              {"mark": {"type": "point", "filled": True, "size": 160, "color": ORANGE},
               "encoding": {"y": {"field": "label", "type": "nominal", "sort": [r["label"] for r in rows5], "title": None, "axis": {"labelLimit": 190}},
                            "x": {"field": "guessed_over_published", "type": "quantitative", "title": "Guessed value ÷ published figure", "scale": {"domain": [0, 2]}},
                            "tooltip": [{"field": "quantity", "title": "Quantity"}, {"field": "guessed", "title": "Guessed"},
                                        {"field": "published", "title": "Published"}, {"field": "difference_pct", "title": "Difference %"}, {"field": "period_note", "title": "Years"}]}}]})
fig = plt.figure(figsize=(12, 6.2))
frame(fig, "Six typed values, 34% below to 59% above the published figure",
      "Each value divided by the figure the snack later published for the same quantity (1 = same), from one build session.\nDifferences are relative to the later figure and include differences of year (shown under each label).")
ax = fig.add_axes([0.45, 0.15, 0.51, 0.62])
ys = list(range(len(rows5)))[::-1]
ax.axvline(1, color=INK2, lw=1, ls=(0, (4, 3)))
for y, r in zip(ys, rows5):
    ax.scatter(r["guessed_over_published"], y, s=170, color=ORANGE, zorder=3)
    ax.text(r["guessed_over_published"] + 0.06, y, f"{r['guessed_over_published']:g}×", fontsize=10.5, color=INK2, ha="left", va="center")
ax.set_yticks(ys); ax.set_yticklabels([f"{r['quantity']}\ntyped {r['guessed']:g}, published {r['published']:g} ({r['unit']})\n{r['period_note']}" for r in rows5], fontsize=9.5)
ax.set_xlim(0, 2); ax.set_ylim(-0.6, len(rows5) - 0.4); ax.set_facecolor(SURF); ax.tick_params(left=False)
ax.set_xlabel("Guessed value ÷ published figure", fontsize=11)
ax.set_facecolor(SURF)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
save(fig, "5-guess-vs-published")
print("charts written to", OUT)
