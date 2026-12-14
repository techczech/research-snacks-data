"""Chart for the page: the week's electricity by token type (PNG, CSV, Vega-Lite).

  uv run python snacks/2026-12-10-ai-electricity-calculator/code/chart.py OUT_DIR

Reads expected/week-by-token-type.csv (written by reproduce.py).
"""
import csv, json, sys
from pathlib import Path
import vl_convert as vlc

HERE = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NAME = "1-week-by-token-type"
rows = list(csv.DictReader(open(HERE / "expected/week-by-token-type.csv")))
MUG_WH = next(float(u["wh"]) for u in csv.DictReader(open(HERE / "data/everyday-units.csv")) if u["key"] == "mug")
precise = json.loads((HERE / "data/claude-code-week-aggregates.json").read_text())["kwh_by_token_type"]
KEY = {"Cache read": "cache_read", "Cache write": "cache_write", "Output": "output", "Uncached input": "input"}
data = [{"token_type": r["token_type"], "kwh": float(r["kwh"]), "kwh_low": float(r["kwh_low"]), "kwh_high": float(r["kwh_high"]),
         "mugs_of_tea": round(precise[KEY[r["token_type"]]] * 1000 / MUG_WH), "share_pct": float(r["share_of_kwh_pct"])} for r in rows]
with open(OUT / f"{NAME}.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(data[0]), lineterminator="\n"); w.writeheader(); w.writerows(data)
order = [d["token_type"] for d in data]
colours = ["#1f5f8b", "#3e9c9a", "#e0a030", "#8b95a7"]
spec = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "width": "container", "autosize": {"type": "fit", "contains": "padding"},
    "config": {"font": "Inter, system-ui, sans-serif", "view": {"stroke": None},
               "axis": {"labelColor": "#52514e", "titleColor": "#52514e", "gridColor": "#e4e3df", "domainColor": "#e4e3df", "labelFontSize": 13},
               "title": {"anchor": "start", "fontSize": 17, "subtitleColor": "#52514e", "subtitleFontSize": 13}},
    "title": {"text": "One week of coding agents: 85.5 kWh, mostly re-reading context",
              "subtitle": ["Data-centre electricity by token type (central estimate)", "One week of Dominik's Claude Code use, December 2026"]},
    "height": 200,
    "data": {"url": f"charts/{NAME}.csv"},
    "encoding": {"y": {"field": "token_type", "type": "nominal", "sort": order, "title": None},
                 "x": {"field": "kwh", "type": "quantitative", "title": "kWh", "scale": {"domain": [0, 60]}}},
    "layer": [
        {"mark": {"type": "bar", "cornerRadiusEnd": 3},
         "encoding": {"color": {"field": "token_type", "type": "nominal", "sort": order, "scale": {"domain": order, "range": colours}, "legend": None},
                      "tooltip": [{"field": "token_type", "title": "Token type"}, {"field": "kwh", "title": "kWh"},
                                  {"field": "kwh_low", "title": "90% low"}, {"field": "kwh_high", "title": "90% high"},
                                  {"field": "mugs_of_tea", "title": "Mugs of tea"}, {"field": "share_pct", "title": "Share (%)"}]}},
        {"mark": {"type": "text", "align": "left", "dx": 6, "fontSize": 13, "color": "#1d2433"},
         "encoding": {"text": {"field": "label", "type": "nominal"}},
         "transform": [{"calculate": "format(datum.kwh, '.1f') + ' kWh · ' + format(datum.mugs_of_tea, ',') + ' mugs'", "as": "label"}]},
    ],
}
(OUT / f"{NAME}.vl.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
png_spec = json.loads(json.dumps(spec)); png_spec["width"] = 640; png_spec["data"] = {"values": data}
(OUT / f"{NAME}.png").write_bytes(vlc.vegalite_to_png(png_spec, scale=2))
print("wrote", NAME)
