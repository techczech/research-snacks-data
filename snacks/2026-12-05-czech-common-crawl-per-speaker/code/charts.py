"""Charts: PNG, CSV (exactly the plotted data) and Vega-Lite spec for each.
Usage: python3 -I charts.py TABLES_DIR ENTRY_CHARTS_DIR   (TABLES_DIR holds analyse.py output)"""
import csv, json, math, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

T, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
rd = lambda n: list(csv.DictReader((T / n).open(newline="")))
SURF, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
CZ, BLUE, GREY, TEAL = "#eb6834", "#2a78d6", "#a9a8a2", "#1f9d8a"
SRC = "Sources: Common Crawl crawl statistics (CLD2 primary language, CC-MAIN-2026-47); Unicode CLDR 49; World Bank."
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial Unicode MS", "DejaVu Sans"], "font.size": 12, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK, "axes.edgecolor": GRID})
BASE = {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "width": "container",
        "config": {"font": "Inter, system-ui, sans-serif", "view": {"stroke": None},
                   "axis": {"labelColor": "#52514e", "titleColor": "#52514e", "gridColor": "#e4e3df", "domainColor": "#e4e3df"},
                   "legend": {"orient": "top", "title": None, "labelFontSize": 13, "symbolSize": 160},
                   "title": {"anchor": "start", "fontSize": 17, "subtitleColor": "#52514e", "subtitleFontSize": 13}}}


def out(name, fields, data, spec):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(data)
    json.dump({**BASE, **spec, "data": {"url": f"charts/{name}.csv"}}, (OUT / f"{name}.vl.json").open("w"), indent=1, ensure_ascii=False)


def fig_frame(w=11, h=7, title="", sub="", src=None):
    fig = plt.figure(figsize=(w, h)); fig.patch.set_facecolor(SURF)
    fig.text(0.03, 0.965, title, fontsize=19, fontweight="bold", va="top"); fig.text(0.03, 0.915, sub, fontsize=12, color=INK2, va="top")
    fig.text(0.03, 0.012, src or SRC, fontsize=8.5, color=INK2)
    return fig


def style(ax):
    ax.set_facecolor(SURF); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)


L = rd("languages-latest.csv")
big = [r for r in L if r["speakers_m"] and float(r["speakers_m"]) >= 1 and int(r["cc_pages"]) > 0]

# 1. Pages per speaker, top 20 (1M+ speakers)
top = sorted(big, key=lambda r: -float(r["pages_per_speaker"]))[:20]
d1 = [dict(rank=i + 1, language=r["name"], pages_per_speaker=r["pages_per_speaker"], pages=r["cc_pages"], speakers_millions=r["speakers_m"],
           group="Czech" if r["iso3"] == "ces" else "Other") for i, r in enumerate(top)]
fig = fig_frame(11, 7.4, "Czech tops pages per speaker, among languages with 1M+ speakers", "Pages in the November 2026 crawl per speaker (languages with 1 million or more speakers)")
ax = fig.add_axes([0.2, 0.11, 0.74, 0.76]); style(ax)
ax.barh([d["language"] for d in d1][::-1], [float(d["pages_per_speaker"]) for d in d1][::-1], color=[CZ if d["group"] == "Czech" else BLUE for d in d1][::-1])
for i, d in enumerate(d1[::-1]): ax.text(float(d["pages_per_speaker"]) + 0.02, i, f'{float(d["pages_per_speaker"]):.2f}', va="center", fontsize=10.5, color=INK2)
ax.set_xlabel("Pages per speaker (speakers: CLDR language-use estimates, including second-language users)")
fig.savefig(OUT / "1-pages-per-speaker.png", dpi=150, facecolor=SURF); plt.close(fig)
out("1-pages-per-speaker", list(d1[0]), d1, {
    "title": {"text": "Czech tops pages per speaker, among languages with 1M+ speakers", "subtitle": "Pages in the November 2026 crawl per speaker; languages with 1 million or more speakers"},
    "height": {"step": 24}, "mark": {"type": "bar", "cornerRadiusEnd": 3},
    "encoding": {"y": {"field": "language", "type": "nominal", "sort": [d["language"] for d in d1], "title": None},
                 "x": {"field": "pages_per_speaker", "type": "quantitative", "title": "Pages per speaker"},
                 "color": {"field": "group", "type": "nominal", "scale": {"domain": ["Czech", "Other"], "range": [CZ, BLUE]}},
                 "tooltip": [{"field": "language"}, {"field": "pages_per_speaker", "title": "Pages per speaker"}, {"field": "pages", "title": "Pages", "format": ","},
                             {"field": "speakers_millions", "title": "Speakers (m)"}]}})

# 6. Pages per speaker, every size of language (top 20 of all languages with a CLDR speaker count and a page), under-1M marked
allsz = [r for r in rd("pages-per-speaker-all-sizes.csv")][:20]
CAP = 4.6
LIGHT = "#bcd6f5"
def grp(r): return "Czech" if r["iso3"] == "ces" else ("1M+ speakers" if r["size_group"] == "1M+" else "Under 1M speakers")
def fmt(v): return f"{v:,.0f}" if v >= 100 else f"{v:.2f}"
d6 = [dict(rank=int(r["rank"]), language=r["name"], pages_per_speaker=r["pages_per_speaker"], axis_value=min(float(r["pages_per_speaker"]), CAP),
           pages=r["cc_pages"], speakers_millions=r["speakers_m"], group=grp(r), label=fmt(float(r["pages_per_speaker"])) + (" (off the scale)" if float(r["pages_per_speaker"]) > CAP else ""))
      for r in allsz]
fig = fig_frame(11, 7.4, "With no minimum size, Czech is sixth per speaker",
                "Pages per speaker, November 2026 crawl. Top 20 of the 152 languages with a speaker count and a page.")
ax = fig.add_axes([0.2, 0.15, 0.74, 0.72]); style(ax); ax.set_xlim(0, 5.3)
for i, d in enumerate(d6[::-1]):
    v = d["axis_value"]; g = d["group"]
    ax.barh(i, v, color=CZ if g == "Czech" else (LIGHT if g == "Under 1M speakers" else BLUE),
            edgecolor=BLUE if g == "Under 1M speakers" else "none", linewidth=1.4 if g == "Under 1M speakers" else 0, hatch="////" if g == "Under 1M speakers" else None)
    ax.text(v + 0.04, i, d["label"], va="center", fontsize=10.5, color=INK2)
ax.text(5.25, 14.2, "Latin, Manx and Sanskrit have\n1,000 to 17,000 speakers in CLDR;\ntheir bars are cut at 4.6.", ha="right", va="center", fontsize=10.5, color=INK2)
ax.set_yticks(range(len(d6))); ax.set_yticklabels([d["language"] for d in d6][::-1])
ax.set_xlabel("Pages per speaker (speakers: CLDR language-use estimates, including second-language users)")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor=CZ, label="Czech"), Patch(facecolor=BLUE, label="1 million or more speakers"),
                   Patch(facecolor=LIGHT, edgecolor=BLUE, hatch="////", label="Under 1 million speakers")], loc="lower right", frameon=False, fontsize=11)
fig.savefig(OUT / "6-pages-per-speaker-all-sizes.png", dpi=150, facecolor=SURF); plt.close(fig)
out("6-pages-per-speaker-all-sizes", list(d6[0]), d6, {
    "title": {"text": "With no minimum size, Czech is sixth per speaker", "subtitle": "Pages per speaker, November 2026 crawl. Top 20 of the 152 languages with a speaker count and a page. Bars are cut at 4.6."},
    "height": {"step": 24}, "mark": {"type": "bar", "cornerRadiusEnd": 3, "clip": True},
    "encoding": {"y": {"field": "language", "type": "nominal", "sort": [d["language"] for d in d6], "title": None},
                 "x": {"field": "axis_value", "type": "quantitative", "title": "Pages per speaker (bars cut at 4.6)", "scale": {"domain": [0, 5.3]}},
                 "color": {"field": "group", "type": "nominal", "scale": {"domain": ["Czech", "1M+ speakers", "Under 1M speakers"], "range": [CZ, BLUE, LIGHT]}},
                 "stroke": {"field": "group", "type": "nominal", "scale": {"domain": ["Czech", "1M+ speakers", "Under 1M speakers"], "range": [CZ, BLUE, BLUE]}, "legend": None},
                 "strokeWidth": {"value": 1.4},
                 "tooltip": [{"field": "language"}, {"field": "label", "title": "Pages per speaker"}, {"field": "pages", "title": "Pages", "format": ","},
                             {"field": "speakers_millions", "title": "Speakers (m)"}, {"field": "group", "title": "Group"}]}})

# 2. Pages against online speakers, log-log, with model A fit
mods = rd("models.csv"); bA = [float(x) for x in mods[0]["coefficients (intercept; then in order)"].split("; ")]
res = rd("residuals.csv")
d2 = []
for r in res:
    x = float(r["internet_speakers_m"]) * 1e6
    d2.append(dict(language=r["name"], online_speakers=int(x), pages=int(r["cc_pages"]), fitted_pages=int(10 ** (bA[0] + bA[1] * math.log10(x))),
                   group="Czech" if r["iso3"] == "ces" else ("English" if r["iso3"] == "eng" else "Other")))
LAB = {"Czech", "English", "Chinese", "Hindi", "Estonian", "Spanish", "Arabic", "Javanese", "Punjabi", "Latvian", "Kashmiri"}
fig = fig_frame(11, 7.4, "More online speakers, more pages: the pattern is steep and noisy", "Each dot is a language with 0.5 million or more speakers. Both axes log scale. Line: best fit to all dots.")
ax = fig.add_axes([0.08, 0.1, 0.89, 0.76]); ax.set_facecolor(SURF); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.scatter([d["online_speakers"] for d in d2], [d["pages"] for d in d2], s=[70 if d["group"] != "Other" else 36 for d in d2],
           c=[CZ if d["group"] == "Czech" else (INK if d["group"] == "English" else BLUE) for d in d2], alpha=0.85, zorder=3)
xs = np.array(sorted(d["online_speakers"] for d in d2)); ax.plot(xs, 10 ** (bA[0] + bA[1] * np.log10(xs)), color=GREY, lw=2, zorder=2)
for d in d2:
    if d["language"] in LAB: ax.annotate(d["language"], (d["online_speakers"], d["pages"]), xytext=(5, 4), textcoords="offset points", fontsize=10.5, color=INK2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Online speakers (speakers × internet use in the countries where the language is spoken)"); ax.set_ylabel("Pages in the crawl")
fig.savefig(OUT / "2-pages-vs-online-speakers.png", dpi=150, facecolor=SURF); plt.close(fig)
d2.sort(key=lambda d: d["online_speakers"])
out("2-pages-vs-online-speakers", list(d2[0]), d2, {
    "title": {"text": "More online speakers, more pages: steep and noisy", "subtitle": "Languages with 0.5 million or more speakers; log scales; line is the best fit"},
    "height": 460, "encoding": {"x": {"field": "online_speakers", "type": "quantitative", "scale": {"type": "log"}, "title": "Online speakers", "axis": {"format": "~s"}}},
    "layer": [{"mark": {"type": "line", "color": GREY, "strokeWidth": 2}, "encoding": {"y": {"field": "fitted_pages", "type": "quantitative", "scale": {"type": "log"}, "title": "Pages in the crawl"}}},
              {"mark": {"type": "circle", "size": 70, "opacity": 0.85},
               "encoding": {"y": {"field": "pages", "type": "quantitative", "scale": {"type": "log"}},
                            "color": {"field": "group", "type": "nominal", "scale": {"domain": ["Czech", "English", "Other"], "range": [CZ, INK, BLUE]}},
                            "tooltip": [{"field": "language"}, {"field": "online_speakers", "title": "Online speakers", "format": ","}, {"field": "pages", "title": "Pages", "format": ","}]}}]})

# 3. Winners and losers against model B (online speakers + GDP per head), 1M+ speakers
cand = [r for r in res if float(r["speakers_m"]) >= 1]
cand.sort(key=lambda r: -float(r["factor_vs_B"]))
sel = cand[:12] + cand[-12:]
d3 = [dict(language=r["name"], times_expected=r["factor_vs_B"], baseline=1, pages=r["cc_pages"], expected_pages=r["expected_pages_B"], speakers_millions=r["speakers_m"],
           direction="Above expectation" if float(r["factor_vs_B"]) > 1 else "Below expectation") for r in sel]
fig = fig_frame(11, 8.2, "Biggest winners and losers against a simple expectation", "Pages as a multiple of what online speakers and GDP per head predict (log scale; 1 = as expected). 1 million or more speakers.")
ax = fig.add_axes([0.2, 0.1, 0.76, 0.76]); style(ax)
vals = [float(d["times_expected"]) for d in d3][::-1]
ax.barh([d["language"] for d in d3][::-1], [v - 1 for v in vals], left=1, color=[CZ if v > 1 else BLUE for v in vals])
ax.set_xscale("log"); ax.axvline(1, color=INK, lw=1)
for i, v in enumerate(vals): ax.text(v * (1.12 if v > 1 else 0.88), i, f"×{v:.3g}", va="center", ha="left" if v > 1 else "right", fontsize=10, color=INK2)
ax.set_xlim(0.0004, 60); ax.set_xlabel("Observed pages ÷ expected pages")
fig.savefig(OUT / "3-winners-losers.png", dpi=150, facecolor=SURF); plt.close(fig)
out("3-winners-losers", list(d3[0]), d3, {
    "title": {"text": "Biggest winners and losers against a simple expectation", "subtitle": "Observed pages ÷ pages expected from online speakers and GDP per head; log scale; 1 million or more speakers"},
    "height": {"step": 22}, "mark": {"type": "bar"},
    "encoding": {"y": {"field": "language", "type": "nominal", "sort": [d["language"] for d in d3], "title": None},
                 "x": {"field": "times_expected", "type": "quantitative", "scale": {"type": "log", "domain": [0.0004, 60]}, "title": "Observed ÷ expected pages (1 = as expected)"},
                 "x2": {"field": "baseline"},
                 "color": {"field": "direction", "type": "nominal", "scale": {"domain": ["Above expectation", "Below expectation"], "range": [CZ, BLUE]}},
                 "tooltip": [{"field": "language"}, {"field": "times_expected", "title": "Observed ÷ expected"}, {"field": "pages", "title": "Pages", "format": ","},
                             {"field": "expected_pages", "title": "Expected pages", "format": ","}, {"field": "speakers_millions", "title": "Speakers (m)"}]}})

# 4. Czech and peers across crawls
P = rd("czech-and-peers-by-crawl.csv")
SHOW = ["ces", "est", "dan", "nld", "pol", "deu", "eng"]
d4 = [dict(crawl=r["crawl"].replace("CC-MAIN-", ""), language=r["name"], pages_per_speaker=r["pages_per_speaker"], rank_per_speaker=r["rank_per_speaker"]) for r in P if r["iso3"] in SHOW]
colors = {"Czech": CZ, "Estonian": TEAL, "Danish": BLUE, "Dutch": "#c99a1d", "Polish": "#7a5c3e", "German": GREY, "English": INK}
fig = fig_frame(11, 6.8, "Czech is first to fourth by pages per speaker in every crawl", "Pages per speaker, 2018-34 to 2026-47. Estonian (under 1M speakers) is above Czech in every crawl.", src="Sources: Common Crawl crawl statistics (CLD2 primary language), 79 crawls CC-MAIN-2018-34 to CC-MAIN-2026-47; Unicode CLDR 49.")
ax = fig.add_axes([0.07, 0.12, 0.86, 0.73]); ax.set_facecolor(SURF); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
crawls = sorted({d["crawl"] for d in d4})
series = {}
for lg, c in colors.items():
    ys = [next(float(d["pages_per_speaker"]) for d in d4 if d["crawl"] == cr and d["language"] == lg) for cr in crawls]
    series[lg] = ys
    ax.plot(range(len(crawls)), ys, color=c, lw=3 if lg == "Czech" else 1.8)
# end labels, nudged apart so close lines (Polish, German) do not overlap
ymax = max(max(v) for v in series.values()); gap = 0.055 * ymax
pos = {}; last = None
for lg in sorted(series, key=lambda k: series[k][-1]):
    y = series[lg][-1]
    if last is not None and y < last + gap: y = last + gap
    pos[lg] = last = y
for lg, c in colors.items():
    ax.text(len(crawls) - 0.6, pos[lg], lg, color=c, va="center", fontsize=10.5)
ax.set_xticks(range(0, len(crawls), 6)); ax.set_xticklabels([crawls[i] for i in range(0, len(crawls), 6)], fontsize=9); ax.set_xlim(-0.5, len(crawls) + 3); ax.set_ylabel("Pages per speaker")
fig.savefig(OUT / "4-czech-over-crawls.png", dpi=150, facecolor=SURF); plt.close(fig)
out("4-czech-over-crawls", list(d4[0]), d4, {
    "title": {"text": "Czech is first to fourth by pages per speaker in every crawl", "subtitle": "Pages per speaker in each crawl; Estonian (under 1M speakers) is above Czech in every crawl"},
    "height": 420, "params": [{"name": "pick", "select": {"type": "point", "fields": ["language"]}, "bind": "legend"}],
    "mark": {"type": "line", "strokeWidth": 2.5},
    "encoding": {"x": {"field": "crawl", "type": "ordinal", "title": "Crawl", "axis": {"labelAngle": -60, "labelOverlap": True}},
                 "y": {"field": "pages_per_speaker", "type": "quantitative", "title": "Pages per speaker"},
                 "color": {"field": "language", "type": "nominal", "scale": {"domain": list(colors), "range": list(colors.values())}},
                 "opacity": {"condition": {"param": "pick", "value": 1}, "value": 0.2},
                 "tooltip": [{"field": "language"}, {"field": "crawl"}, {"field": "pages_per_speaker", "title": "Pages per speaker"}, {"field": "rank_per_speaker", "title": "Rank (1M+ speakers)"}]}})

# 5. Lowest pages per speaker among CLD2-recognised languages with 1M+ speakers
low = sorted(big, key=lambda r: float(r["pages_per_speaker"]))[:20]
d5 = [dict(language=r["name"], pages_per_speaker=r["pages_per_speaker"], pages=r["cc_pages"], speakers_millions=r["speakers_m"], fineweb2_words_per_speaker=r["fw2_words_per_speaker"]) for r in low]
fig = fig_frame(11, 7.2, "Languages the crawl barely holds, per speaker", "Lowest pages per speaker among detector-recognised languages with 1 million or more speakers. Log scale.")
ax = fig.add_axes([0.2, 0.11, 0.74, 0.75]); style(ax)
ax.barh([d["language"] for d in d5][::-1], [float(d["pages_per_speaker"]) for d in d5][::-1], color=BLUE); ax.set_xscale("log")
for i, d in enumerate(d5[::-1]): ax.text(float(d["pages_per_speaker"]) * 1.15, i, f'{float(d["pages_per_speaker"]):.3g}  ({int(d["pages"]):,} pages)', va="center", fontsize=9.5, color=INK2)
ax.set_xlim(1e-5, 1e-2); ax.set_xlabel("Pages per speaker (log scale)")
fig.savefig(OUT / "5-lowest-per-speaker.png", dpi=150, facecolor=SURF); plt.close(fig)
out("5-lowest-per-speaker", list(d5[0]), d5, {
    "title": {"text": "Languages the crawl barely holds, per speaker", "subtitle": "Lowest pages per speaker among recognised languages with 1 million or more speakers; log scale"},
    "height": {"step": 22}, "mark": {"type": "bar", "color": BLUE, "cornerRadiusEnd": 3},
    "encoding": {"y": {"field": "language", "type": "nominal", "sort": [d["language"] for d in d5], "title": None},
                 "x": {"field": "pages_per_speaker", "type": "quantitative", "scale": {"type": "log", "domain": [1e-5, 1e-2]}, "title": "Pages per speaker (log)"},
                 "tooltip": [{"field": "language"}, {"field": "pages_per_speaker", "title": "Pages per speaker"}, {"field": "pages", "title": "Pages", "format": ","},
                             {"field": "speakers_millions", "title": "Speakers (m)"}, {"field": "fineweb2_words_per_speaker", "title": "FineWeb-2 words per speaker"}]}})
print("charts ok")
