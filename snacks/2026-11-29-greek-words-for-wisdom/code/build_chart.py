"""Build the page's Book VI concentration chart from the checked count CSV."""
import csv
from html import escape
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
NAMES = json.loads((ROOT / "code/forms.json").read_text())
SLUG = "1-book-vi-concentration"
COLOUR = "#007879"


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    with (ROOT / "data/aristotle-counts.csv").open() as stream:
        counts = {r["work"]: r for r in csv.DictReader(stream)}
    vi = counts["EN-VI"]
    total = counts["unmarked-total"]
    reference = 100 * int(vi["greek_words"]) / int(total["greek_words"])
    rows = [(rec["ancient"], int(vi[key]), int(total[key]), round(100 * int(vi[key]) / int(total[key]), 2),
             round(reference, 2)) for key, rec in NAMES.items()]
    with (output / (SLUG + ".csv")).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("Greek noun", "In Book VI", "In unmarked works", "Share (%)", "Book VI word share (%)"))
        writer.writerows(rows)
    x = {"field": "Share (%)", "type": "quantitative", "scale": {"domain": [0, 40]},
         "axis": {"title": "Share of occurrences in Book VI (%)", "tickCount": 5}}
    y = {"field": "Greek noun", "type": "nominal", "sort": [row[0] for row in rows], "axis": {"title": None}}
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "description": "Book VI contains 0.52% of the Greek running words in 30 unmarked works. It contains 34.27% of the matches for phronēsis.",
        "width": "container", "height": {"step": 35},
        "data": {"url": f"charts/{SLUG}.csv", "format": {"type": "csv",
                  "parse": {"Share (%)": "number", "In Book VI": "number", "In unmarked works": "number",
                            "Book VI word share (%)": "number"}}},
        "layer": [
            {"mark": {"type": "bar", "color": COLOUR, "cornerRadiusEnd": 3},
             "encoding": {"x": x, "y": y, "tooltip": [
                 {"field": "Greek noun", "type": "nominal"}, {"field": "In Book VI", "type": "quantitative"},
                 {"field": "In unmarked works", "type": "quantitative"},
                 {"field": "Share (%)", "type": "quantitative", "format": ".2f"}]}},
            {"transform": [{"aggregate": [{"op": "max", "field": "Book VI word share (%)", "as": "wordShare"}]}],
             "mark": {"type": "rule", "strokeDash": [4, 4], "strokeWidth": 2, "color": "#a45810"},
             "encoding": {"x": {"field": "wordShare", "type": "quantitative"},
                          "tooltip": {"field": "wordShare", "title": "Book VI share of running words (%)", "format": ".2f"}}}
        ],
        "config": {"view": {"stroke": None}, "axis": {"labelFontSize": 13, "titleFontSize": 13}}
    }
    (output / (SLUG + ".vl.json")).write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n")

    # Use the same numeric rows for the print/social fallback.
    height = 492
    left, width = 176, 650
    scale = width / 40
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}">',
           '<rect width="960" height="100%" fill="#f8faf8"/>',
           '<g font-family="Helvetica, Arial, sans-serif" fill="#142e32">',
           '<text x="28" y="43" font-size="27" font-weight="bold">How much of each noun falls in Book VI?</text>',
           '<text x="28" y="73" font-size="17">Share of noun matches in 30 works of the Aristotle Parallel Reader</text>',
           '<text x="28" y="104" font-size="15" fill="#8f4600">Dashed line shows Book VI’s 0.52% share of running words</text>']
    for tick in range(0, 41, 10):
        x_at = left + tick * scale
        svg.extend([f'<line x1="{x_at}" y1="122" x2="{x_at}" y2="422" stroke="#cedbd8"/>',
                    f'<text x="{x_at}" y="448" text-anchor="middle" font-size="15">{tick}%</text>'])
    for index, (name, n, all_n, share, _) in enumerate(rows):
        y_at = 133 + 41 * index
        svg.extend([f'<text x="155" y="{y_at + 18}" text-anchor="end" font-size="19">{escape(name)}</text>',
                    f'<rect x="{left}" y="{y_at}" width="{share * scale:.2f}" height="25" rx="3" fill="{COLOUR}"/>',
                    f'<text x="{left + share * scale + 20:.2f}" y="{y_at + 18}" font-size="16">{share:.1f}%</text>'])
    benchmark = left + reference * scale
    svg.append(f'<line x1="{benchmark:.2f}" y1="122" x2="{benchmark:.2f}" y2="422" stroke="#a45810" stroke-width="2" stroke-dasharray="4 4"/>')
    svg.append('<text x="28" y="477" font-size="13">Nicomachean Ethics VI (1138b18–1145a11) · finite-form queries at reader commit 19ac26c</text>')
    svg.append('</g></svg>')
    subprocess.run(["rsvg-convert", "--zoom", "1.5", "--output", output / (SLUG + ".png")],
                   input="".join(svg).encode(), check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
