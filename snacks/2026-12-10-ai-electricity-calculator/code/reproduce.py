"""Rebuild the page's tables from the aggregate inputs in data/.

  python3 code/reproduce.py OUT_DIR

Inputs: data/claude-code-week-aggregates.json (output of claude_code_week.py,
aggregates only), data/subscription-sources.csv and data/subscription-multipliers.csv.
Writes the CSVs that expected/ holds.
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

PRICES = {"claude-fable-5-2": (8, 40), "claude-opus-5-5": (4, 20), "claude-sonnet-5-5": (2, 10), "claude-haiku-5-5": (0.10, 0.50)}
NAMES = {"claude-fable-5-2": "Claude Fable 5.2", "claude-opus-5-5": "Claude Opus 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5", "claude-haiku-5-5": "Claude Haiku 5.5"}
CACHE_READ, WRITE_5M, WRITE_1H = 0.10, 1.25, 2.0
# Wh per list-price dollar (central, low, high), model council round 2, 10 Dec 2026.
RATES = {
    "anthropic": {"output": (55, 20, 150), "input": (38, 12, 110), "cache_write": (33, 10, 100), "cache_read": (20, 6, 65), "agent_usd": (25, 8, 80)},
    "openai": {"output": (88, 32, 240), "input": (61, 19, 176), "cache_write": (53, 16, 160), "cache_read": (32, 10, 104), "agent_usd": (40, 13, 128)},
}
# Everyday units: data/everyday-units.csv, the same values as the calculator's src/lib/aie/data.ts (site repo).
UNIT = {u["key"]: float(u["wh"]) for u in csv.DictReader(open(HERE / "data/everyday-units.csv"))}
MUG_WH, TOAST_WH, STREAM_WH_PER_MIN = UNIT["mug"], UNIT["toast"], UNIT["stream"]
WASH_WH, HEATER_WH, EV_MILE_WH, EV_CHARGE_WH, COMMUTE_WH = UNIT["wash"], UNIT["heater"], UNIT["evMile"], UNIT["evCharge"], UNIT["commute"]
UTILISATION = 0.8
WEEKS_PER_MONTH = 52 / 12
TYPES = ["cache_read", "cache_write", "output", "input"]


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def r(x, n=2):
    return f"{x:.{n}f}"


d = json.loads((HERE / "data/claude-code-week-aggregates.json").read_text())
A = RATES["anthropic"]

# Dollars and Wh by model and token type, from token counts.
usd_type = {t: 0.0 for t in TYPES}
wh_type = {t: [0.0, 0.0, 0.0] for t in TYPES}
model_rows = []
for m, x in d["by_model"].items():
    pin, pout = PRICES[m]
    usd = {"input": x["input"] * pin / 1e6, "cache_read": x["cache_read"] * pin * CACHE_READ / 1e6,
           "cache_write": (x["cache_write_5m"] * WRITE_5M + x["cache_write_1h"] * WRITE_1H) * pin / 1e6,
           "output": x["output"] * pout / 1e6}
    # Energy: every cache write at the 5-minute rate (the 1-hour premium buys storage time, not compute).
    energy_usd = {**usd, "cache_write": x["cache_write"] * WRITE_5M * pin / 1e6}
    wh = 0.0
    for t, v in usd.items():
        usd_type[t] += v
    for t, v in energy_usd.items():
        for i in range(3):
            wh_type[t][i] += v * A[t][i]
        wh += v * A[t][0]
    model_rows.append([NAMES[m], x["calls"], r(sum(usd.values())), r(wh / 1000, 2)])
write("week-by-model.csv", ["model", "calls", "list_price_usd", "kwh"], sorted(model_rows, key=lambda z: -float(z[3])))

wh = [sum(v[i] for v in wh_type.values()) for i in range(3)]
LABEL = {"cache_read": "Cache read", "cache_write": "Cache write", "output": "Output", "input": "Uncached input"}
write("week-by-token-type.csv", ["token_type", "tokens_millions", "list_price_usd", "kwh", "kwh_low", "kwh_high", "share_of_kwh_pct"],
      [[LABEL[t], r(d["tokens"][t] / 1e6, 1), r(usd_type[t]), r(wh_type[t][0] / 1000, 1), r(wh_type[t][1] / 1000, 1),
        r(wh_type[t][2] / 1000, 1), r(100 * wh_type[t][0] / wh[0], 1)] for t in TYPES])

calls, ah, wl = d["calls_priced"], d["agent_active_hours"], d["wall_active_hours"]
usd_total = sum(usd_type.values())
summary = [
    ("calls", calls), ("agent_hours", r(ah, 1)), ("wall_clock_hours", r(wl, 1)),
    ("calls_per_agent_hour", round(calls / ah)), ("calls_per_wall_clock_hour", round(calls / wl)),
    ("list_price_usd", r(usd_total)),
    ("kwh", r(wh[0] / 1000, 1)), ("kwh_low", r(wh[1] / 1000, 1)), ("kwh_high", r(wh[2] / 1000, 1)),
    ("wh_per_call", r(wh[0] / calls)), ("wh_per_call_low", r(wh[1] / calls)), ("wh_per_call_high", r(wh[2] / calls)),
    ("wh_per_agent_hour", round(wh[0] / ah)), ("wh_per_agent_hour_low", round(wh[1] / ah)), ("wh_per_agent_hour_high", round(wh[2] / ah)),
    ("kwh_per_day", r(wh[0] / 1000 / d["period_days"], 1)),
    ("wh_per_list_price_usd", r(wh[0] / usd_total, 1)),
    ("mugs_of_tea", round(wh[0] / MUG_WH)), ("slices_of_toast", round(wh[0] / TOAST_WH)),
    ("streaming_hours", round(wh[0] / STREAM_WH_PER_MIN / 60)),
    ("washes_at_40c", r(wh[0] / WASH_WH, 1)), ("heater_hours_2kw", r(wh[0] / HEATER_WH, 1)),
    ("ev_miles", round(wh[0] / EV_MILE_WH)), ("ev_full_charges", r(wh[0] / EV_CHARGE_WH, 2)),
    ("commute_weeks", r(wh[0] / COMMUTE_WH, 1)),
    ("mugs_per_agent_hour", r(wh[0] / ah / MUG_WH, 1)), ("streaming_minutes_per_call", r(wh[0] / calls / STREAM_WH_PER_MIN, 1)),
]
write("week-summary.csv", ["measure", "value"], summary)

write("gap-sensitivity.csv", ["gap_minutes", "agent_hours", "calls_per_agent_hour", "wh_per_agent_hour", "mugs_per_agent_hour"],
      [[g["gap_minutes"], r(g["agent_hours"], 1), round(calls / g["agent_hours"]), round(wh[0] / g["agent_hours"]),
        r(wh[0] / g["agent_hours"] / MUG_WH, 1)] for g in d["gap_sensitivity"]])

# Subscriptions: each source as a monthly API-equivalent value and a multiple of its plan's price.
PRICE = {"Claude Pro ($20)": 20, "Claude Max ($100)": 100, "Claude Max 20x ($200; now Ultra)": 200,
         "ChatGPT Plus ($20)": 20, "ChatGPT Pro ($100)": 100, "ChatGPT Pro ($200)": 200}
rows = []
for s in csv.DictReader(open(HERE / "data/subscription-sources.csv")):
    if not s["figure_usd"]:
        continue
    f = float(s["figure_usd"])
    month = f * WEEKS_PER_MONTH if s["figure_per"] == "week" else f * 365 / 12 / 30 if s["figure_per"] == "30 days" else f
    rows.append([s["id"], s["plan"], s["kind"], r(month, 0), r(month / PRICE[s["plan"]], 1)])
rows.append(["ml0x-max20x-adjusted", "Claude Ultra ($200)", "measurement, adjusted",
             r(26187 / 2 / 1.5, 0), r(26187 / 2 / 1.5 / 200, 1)])
write("subscription-source-multiples.csv", ["source", "plan", "kind", "api_usd_per_month", "multiple_of_price"], rows)

# Worked examples: each plan at 80% use, agent profile.
ex = []
for p in csv.DictReader(open(HERE / "data/subscription-multipliers.csv")):
    price, mult, lo, hi = float(p["price_usd_month"]), float(p["multiplier"]), float(p["low"]), float(p["high"])
    api = price * mult * UTILISATION
    rate = RATES[p["provider"]]["agent_usd"]
    c, l, h = (api * k for k in rate)
    ex.append([p["plan"], r(price, 0), r(mult, 0), r(UTILISATION * 100, 0), r(api, 0), r(c / 1000, 1), r(l / 1000, 1), r(h / 1000, 1),
               r(price * lo * UTILISATION * rate[0] / 1000, 1), r(price * hi * UTILISATION * rate[0] / 1000, 1),
               round(c / MUG_WH), round(c / STREAM_WH_PER_MIN / 60)])
write("subscription-examples.csv", ["plan", "price_usd_month", "multiplier", "utilisation_pct", "api_usd_equivalent",
                                    "kwh_month", "kwh_low", "kwh_high", "kwh_at_plan_low", "kwh_at_plan_high", "mugs_of_tea", "streaming_hours"], ex)
print("wrote", len(list(OUT.glob("*.csv"))), "tables to", OUT)
