"""Four independent models side by side: kWh per million output tokens for the models all three priced.

Reads expected/model-estimates.csv (this model, built by Claude Opus 5.5) and the results files of the two
independent models in independent-models/ (Claude Fable 5.2, GPT-6.2 Astra and Gemini 4 Carbon), which were
built without seeing this one or each other. Fable's and Astra's Wh figures are converted to kWh; Carbon reports kWh.
"""
import csv
from pathlib import Path

SNACK = Path(__file__).resolve().parent.parent
COMMON = ["Claude Fable 5.2", "GPT-6.2 Astra", "GPT-5.6 Sol", "Claude Opus 5.5", "Gemini 4 Carbon",
          "GPT-6.2 Sol", "Claude Haiku 5.5"]


def rd(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def norm(name):
    return name.replace(" (July 2026 price)", "").replace(" (July 2026)", "")


def sig(x):
    return f"{x:.3g}"


def table(own_rows):
    own = {norm(r[1]): r for r in own_rows}
    fable = {norm(r["model"]): r for r in rd(SNACK / "independent-models/fable/results.csv")}
    astra = {norm(r["model"]): r for r in rd(SNACK / "independent-models/astra/results.csv")}
    carbon = {norm(r["model"]): r for r in rd(SNACK / "independent-models/carbon/results.csv")
              if r["category"] == "kwh_per_million_output_tokens"}
    rows = []
    for m in COMMON:
        o = own[m]
        rows.append([m, "Claude Opus 5.5 (this page)", o[3], o[7], o[8], o[9]])
        f = fable[m]
        rows.append([m, "Claude Fable 5.2", o[3],
                     *(sig(float(f[f"wh_per_M_output_post_{q}"]) / 1000) for q in ("p05", "median", "p95"))])
        a = astra[m]
        rows.append([m, "GPT-6.2 Astra", o[3],
                     *(sig(float(a[f"posterior_wh_per_million_output_only_{q}"]) / 1000) for q in ("p05", "p50", "p95"))])
        c = carbon[m]
        rows.append([m, "Gemini 4 Carbon", o[3],
                     *(sig(float(c[f"posterior_{q}"])) for q in ("p05", "p50", "p95"))])
    return (["model", "modeller", "output_usd_per_million", "p05", "median", "p95"], rows)
