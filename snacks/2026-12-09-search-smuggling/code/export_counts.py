"""Turn the local, classified search list of the audit into the public per-session counts.

The classified list (queries.jsonl in the site repo's audit folder) is withheld: it holds every search
text from the build sessions, and some of those texts come from unpublished work. This script keeps
only counts. Usage: python3 -I export_counts.py CLASSIFIED.jsonl [EXTRA.jsonl ...] > ../data/audit-sessions.csv
Each EXTRA file is classified the same way (one row per search: session, snack, harness, model, label,
unseen). Sessions are numbered by time of first search so no session id is published.
"""
import csv, json, sys
from collections import OrderedDict

GROUP = {  # published snacks by name; everything not yet on the site is one group
    "decipherment-methods-and-agents": "Decipherment methods and agents",
    "medicine-training-routes": "Medicine training routes",
    "ai-capex-historical-booms": "AI spending and historical booms",
    "revolution-speed-2011-redo": "Revolution speed",
    "hawks-and-doves": "Hawks and doves",
    "canals-nuclear-investment-booms": "Canals and nuclear investment booms",
    "roman-numerals-across-periods": "Roman numerals across periods",
    "ai-wealth-control-2035": "AI wealth control by 2035",
    "greek-words-for-wisdom": "Greek words for wisdom",
    "one-in-270-jobs": "Is only 1 of 270 jobs obsolete?",
    "literally-pet-peeve-redo": "Literally",
    "infrastructure": "Skill, site and infrastructure sessions",
    "scoping": "Skill, site and infrastructure sessions",
}
UNPUBLISHED = "Snacks not yet on the site (six)"
MODEL = {"gpt-6.1-sol": "GPT-6.1 Sol", "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6.2-astra": "GPT-6.2 Astra",
         "gpt-6-astra": "GPT-6 Astra", "claude-opus-5-5": "Claude Opus 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5",
         "claude-fable-5-2": "Claude Fable 5.2", "claude-haiku-5-5": "Claude Haiku 5.5"}
HARNESS = {"codex": "Codex", "claude-code": "Claude Code"}

rows = []
for path in sys.argv[1:]:
    rows += [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
rows.sort(key=lambda r: r["ts"])
ses = OrderedDict()
for r in rows:
    s = ses.setdefault(r["session"], dict(group=GROUP.get(r["snack"], UNPUBLISHED), harness=HARNESS[r["harness"]],
                                          model=MODEL.get(r["model"], r["model"]), searches=0, smuggling=0,
                                          borderline=0, unseen_number=0))
    s["searches"] += 1
    s["smuggling"] += r["label"] == "smuggling"
    s["borderline"] += r["label"] == "borderline"
    s["unseen_number"] += bool(r.get("unseen"))
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(["session", "group", "harness", "model", "searches", "smuggling", "borderline", "unseen_number"])
for i, s in enumerate(ses.values(), 1):
    w.writerow([f"S{i:02d}", s["group"], s["harness"], s["model"], s["searches"], s["smuggling"], s["borderline"], s["unseen_number"]])
