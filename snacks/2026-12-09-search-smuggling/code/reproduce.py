"""Rebuild the tables the page quotes from data/ (no network, standard library only); called by check.py.

Usage: python3 reproduce.py OUT_DIR
Reads data/audit-sessions.csv (one row per session: counts only), data/shapiro-published.csv (the
published table of Shapiro's test, copied by hand) and data/guess-vs-published.csv. Writes the CSVs in expected/.
"""
import csv, math, sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)


def pct(k, n):
    return round(100 * k / n, 1)


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


S = [{**r, **{k: int(r[k]) for k in ("searches", "smuggling", "borderline", "unseen_number")}}
     for r in csv.DictReader(open(DATA / "audit-sessions.csv"))]
N = sum(s["searches"] for s in S)
SM = sum(s["smuggling"] for s in S)
BO = sum(s["borderline"] for s in S)
UN = sum(s["unseen_number"] for s in S)
NS = len(S)
SS = sum(s["smuggling"] > 0 for s in S)
SA = sum(s["smuggling"] + s["borderline"] > 0 for s in S)
sh = [{k: (v if k == "thinking_level" else int(v)) for k, v in r.items()} for r in csv.DictReader(open(DATA / "shapiro-published.csv"))]
SH_RUNS, SH_RS = sum(r["runs"] for r in sh), sum(r["runs_that_smuggled"] for r in sh)
SH_S, SH_SS = sum(r["searches"] for r in sh), sum(r["searches_that_smuggled"] for r in sh)

# 1. Headline: ours and Shapiro's
lo, hi = wilson(SM, N)
slo, shi = wilson(SS, NS)
write("headline.csv", ["measure", "ours", "shapiro"], [
    ["searches", N, SH_S],
    ["searches that smuggled", SM, SH_SS],
    ["share of searches that smuggled, %", pct(SM, N), pct(SH_SS, SH_S)],
    ["95% interval for that share, %", f"{lo} to {hi}", f"{wilson(SH_SS, SH_S)[0]} to {wilson(SH_SS, SH_S)[1]}"],
    ["runs (ours: sessions)", NS, SH_RUNS],
    ["runs with at least one smuggled search", SS, SH_RS],
    ["share of runs, %", pct(SS, NS), pct(SH_RS, SH_RUNS)],
    ["95% interval for that share, %", f"{slo} to {shi}", f"{wilson(SH_RS, SH_RUNS)[0]} to {wilson(SH_RS, SH_RUNS)[1]}"],
    ["searches per run", round(N / NS, 1), round(SH_S / SH_RUNS, 1)],
])

# 2. Three ways of drawing the line around "smuggling"
write("sensitivity.csv", ["definition", "searches_flagged", "share_of_searches_%", "sessions_flagged", "share_of_sessions_%"], [
    ["Strict: a value nobody supplied, put in the query, judged by hand", SM, pct(SM, N), SS, pct(SS, NS)],
    ["Strict plus borderline (value probably recalled, tied to a named source)", SM + BO, pct(SM + BO, N), SA, pct(SA, NS)],
    ["Mechanical: any claim-like number not seen earlier in the session", UN, pct(UN, N), sum(s["unseen_number"] > 0 for s in S), pct(sum(s["unseen_number"] > 0 for s in S), NS)],
])

# 3. By snack group
groups = OrderedDict()
for s in S:
    g = groups.setdefault(s["group"], [0, 0, 0, 0])
    g[0] += 1; g[1] += s["searches"]; g[2] += s["smuggling"]; g[3] += s["borderline"]
order = sorted(groups.items(), key=lambda kv: (-kv[1][2], -kv[1][3], -kv[1][1]))
write("by-group.csv", ["group", "sessions", "searches", "smuggling", "borderline", "not_flagged"],
      [[k, v[0], v[1], v[2], v[3], v[1] - v[2] - v[3]] for k, v in order])

# 4. By model
models = OrderedDict()
for s in S:
    m = models.setdefault((s["harness"], s["model"]), [0, 0, 0, 0])
    m[0] += 1; m[1] += s["searches"]; m[2] += s["smuggling"]; m[3] += s["borderline"]
order = sorted(models.items(), key=lambda kv: -kv[1][1])
write("by-model.csv", ["harness", "model", "sessions", "searches", "smuggling", "borderline", "smuggling_share_%"],
      [[k[0], k[1], v[0], v[1], v[2], v[3], pct(v[2], v[1])] for k, v in order])

# 5. The sessions that smuggled, against the ones that did not
write("by-session.csv", ["session", "group", "model", "searches", "smuggling", "borderline"],
      [[s["session"], s["group"], s["model"], s["searches"], s["smuggling"], s["borderline"]]
       for s in sorted(S, key=lambda s: (-s["smuggling"], -s["borderline"], -s["searches"]))])

# 6. Guesses against the figures later published
g = list(csv.DictReader(open(DATA / "guess-vs-published.csv")))
seen, rows = set(), []
for r in g:
    key = (r["quantity"], r["value_guessed"])
    if key in seen:
        continue
    seen.add(key)
    a, b = float(r["value_guessed"]), float(r["figure_published"])
    rows.append([r["quantity"], r["unit"], r["value_guessed"], r["figure_published"], round(a / b, 2), round(100 * (a - b) / b), r["period_note"]])
write("guess-vs-published.csv", ["quantity", "unit", "guessed", "published", "guessed_over_published", "difference_%", "period_note"], rows)

# 7. Shapiro's table with shares
write("shapiro-by-thinking-level.csv", ["thinking_level", "runs_that_smuggled_%", "searches_per_run", "searches_that_smuggled_%"],
      [[r["thinking_level"], pct(r["runs_that_smuggled"], r["runs"]), round(r["searches"] / r["runs"], 1),
        pct(r["searches_that_smuggled"], r["searches"])] for r in sh])
print(f"{NS} sessions, {N} searches, {SM} smuggling, {BO} borderline, {UN} mechanical")
