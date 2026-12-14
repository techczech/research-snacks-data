"""Estimate the electricity of one person's Claude Code use over a recent period.

Reads only the `usage` counts, model names and timestamps from Claude Code
session logs (~/.claude*/projects/**/*.jsonl). Never reads, prints or stores
message content. Nothing leaves the machine. Prints aggregate numbers only.

  python3 -I claude_code_week.py [--days 7] [--end 2026-12-10T22:50:00Z] [--gap 5] [--json OUT]

The JSON output (aggregates only) is the input of reproduce.py.

Method: METHOD-PROMPT.md in this package (the same steps an agent follows).
"""
import argparse, glob, json, os, sys, time
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
ROOTS = [os.path.join(HOME, d, "projects") for d in (".claude", ".claude_personal", ".claude_enterprise")]

# List prices, USD per million tokens, checked 10 Dec 2026 (platform.claude.com pricing page).
PRICES = {  # model-id prefix: (input, output)
    "claude-fable-5-2": (8, 40), "claude-opus-5-5": (4, 20),
    "claude-sonnet-5-5": (2, 10), "claude-haiku-5-5": (0.10, 0.50),
}
CACHE_READ, WRITE_5M, WRITE_1H = 0.10, 1.25, 2.0  # multiples of the input price

# Facility Wh per list-price dollar, Anthropic column, central (low, high), 90% interval.
# Model council round 2, adopted in council/SYNTHESIS.md, 10 Dec 2026.
WH_PER_DOLLAR = {
    "output": (55, 20, 150), "input": (38, 12, 110),
    "cache_write": (33, 10, 100), "cache_read": (20, 6, 65),  # cache_read includes long-context attention
}
MUG_WH, TV_MIN_WH = 26.5, 1.28  # units of 14 Dec 2026 (data/everyday-units.csv); the stored aggregate file was written with 26 and 1.3


def price_for(model):
    for k, v in PRICES.items():
        if model.startswith(k):
            return v
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--gap", type=float, default=5, help="minutes; a longer pause ends an active stretch")
    ap.add_argument("--end", help="ISO time the period ends (default: now)")
    ap.add_argument("--json")
    a = ap.parse_args()
    now = datetime.fromisoformat(a.end.replace("Z", "+00:00")).timestamp() if a.end else time.time()
    since = now - a.days * 86400
    gap = a.gap * 60

    seen = set()
    calls = []  # (ts, session_file, model, input, cache_read, write5, write1h, output)
    files = 0
    for root in ROOTS:
        for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
            try:
                if os.path.getmtime(f) < since:
                    continue
            except OSError:
                continue
            files += 1
            with open(f, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"usage"' not in line:
                        continue
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    m = d.get("message")
                    if d.get("type") != "assistant" or not isinstance(m, dict) or not m.get("usage"):
                        continue
                    model = m.get("model") or ""
                    if model == "<synthetic>" or not model:
                        continue
                    key = (m.get("id"), d.get("requestId"))
                    if m.get("id") and key in seen:
                        continue
                    seen.add(key)
                    try:
                        ts = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
                    except (KeyError, ValueError):
                        continue
                    if ts < since or ts >= now:
                        continue
                    u = m["usage"]
                    cc = u.get("cache_creation") or {}
                    w5 = cc.get("ephemeral_5m_input_tokens")
                    w1 = cc.get("ephemeral_1h_input_tokens")
                    total_w = u.get("cache_creation_input_tokens") or 0
                    if w5 is None and w1 is None:
                        w5, w1 = total_w, 0
                    calls.append((ts, f, model, u.get("input_tokens") or 0, u.get("cache_read_input_tokens") or 0,
                                  w5 or 0, w1 or 0, u.get("output_tokens") or 0))

    if not calls:
        sys.exit("No Claude Code calls found in the period.")

    # Active time: per session, sum gaps between consecutive calls that are <= gap (agent time);
    # and across all sessions merged (wall-clock time the person had any agent working).
    def active(ts_list):
        ts_list = sorted(ts_list)
        return sum(min(b - a, gap) if b - a <= gap else 0 for a, b in zip(ts_list, ts_list[1:]))

    by_session = {}
    for c in calls:
        by_session.setdefault(c[1], []).append(c[0])
    agent_seconds = sum(active(v) for v in by_session.values())
    wall_seconds = active([c[0] for c in calls])

    models, unpriced = {}, 0
    tot = {k: [0.0, 0.0, 0.0] for k in WH_PER_DOLLAR}
    tokens = {"input": 0, "cache_read": 0, "cache_write": 0, "output": 0}
    dollars = {"input": 0.0, "cache_read": 0.0, "cache_write": 0.0, "output": 0.0}
    for ts, f, model, inp, cr, w5, w1, out in calls:
        p = price_for(model)
        if not p:
            unpriced += 1
            continue
        pin, pout = p
        usd = {"input": inp * pin / 1e6, "cache_read": cr * pin * CACHE_READ / 1e6,
               "cache_write": (w5 * WRITE_5M + w1 * WRITE_1H) * pin / 1e6, "output": out * pout / 1e6}
        # Energy: every cache write at the 5-minute rate. The 2x price of a 1-hour write pays for keeping
        # the cache longer, not for more compute (decision of 11 Dec 2026, after the first run).
        energy_usd = {**usd, "cache_write": (w5 + w1) * WRITE_5M * pin / 1e6}
        r = models.setdefault(model, {"calls": 0, "input": 0, "cache_read": 0, "cache_write": 0, "output": 0,
                                      "cache_write_5m": 0, "cache_write_1h": 0, "usd": 0.0, "wh": 0.0})
        r["calls"] += 1
        r["cache_write_5m"] += w5
        r["cache_write_1h"] += w1
        for k, n in (("input", inp), ("cache_read", cr), ("cache_write", w5 + w1), ("output", out)):
            r[k] += n
            tokens[k] += n
        for k, v in usd.items():
            dollars[k] += v
            r["usd"] += v
        for k, v in energy_usd.items():
            for i in range(3):
                tot[k][i] += v * WH_PER_DOLLAR[k][i]
            r["wh"] += v * WH_PER_DOLLAR[k][0]

    wh = [sum(tot[k][i] for k in tot) for i in range(3)]
    sensitivity = []
    for g in (2, 5, 10, 15):
        gs = g * 60
        def act(ts_list):
            ts_list = sorted(ts_list)
            return sum(b - a for a, b in zip(ts_list, ts_list[1:]) if b - a <= gs)
        ah = sum(act(v) for v in by_session.values()) / 3600
        wl = act([c[0] for c in calls]) / 3600
        sensitivity.append({"gap_minutes": g, "agent_hours": round(ah, 2), "wall_hours": round(wl, 2)})
    n = sum(r["calls"] for r in models.values())
    agent_h, wall_h = agent_seconds / 3600, wall_seconds / 3600
    days = a.days
    out = {
        "period_end_utc": datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="minutes"),
        "period_days": days, "gap_minutes": a.gap, "session_files": files, "sessions_with_calls": len(by_session),
        "calls_priced": n, "calls_unpriced": unpriced,
        "agent_active_hours": round(agent_h, 2), "wall_active_hours": round(wall_h, 2),
        "calls_per_agent_hour": round(n / agent_h, 1) if agent_h else None,
        "calls_per_wall_hour": round(n / wall_h, 1) if wall_h else None,
        "tokens": tokens, "list_price_usd": {k: round(v, 2) for k, v in dollars.items()},
        "list_price_usd_total": round(sum(dollars.values()), 2),
        "kwh": {"central": round(wh[0] / 1000, 2), "low": round(wh[1] / 1000, 2), "high": round(wh[2] / 1000, 2)},
        "kwh_by_token_type": {k: round(v[0] / 1000, 3) for k, v in tot.items()},
        "wh_per_call": round(wh[0] / n, 2),
        "wh_per_agent_hour": round(wh[0] / agent_h, 0) if agent_h else None,
        "wh_per_wall_hour": round(wh[0] / wall_h, 0) if wall_h else None,
        "wh_per_day": round(wh[0] / days, 0),
        "mugs_of_tea": round(wh[0] / MUG_WH), "tv_hours": round(wh[0] / TV_MIN_WH / 60, 1),
        "gap_sensitivity": sensitivity,
        "by_model": {m: {**r, "usd": round(r["usd"], 2), "kwh": round(r["wh"] / 1000, 3)}
                     for m, r in sorted(models.items(), key=lambda x: -x[1]["wh"])},
    }
    print(json.dumps(out, indent=2))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=2)


if __name__ == "__main__":
    main()
