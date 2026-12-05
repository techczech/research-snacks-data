"""Tweet-sized card (1600x900) from expected/languages-latest.csv."""
import csv, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
root = pathlib.Path(__file__).resolve().parents[1]
rows = {r["name"]: r for r in csv.DictReader(open(root / "expected/languages-latest.csv"))}
groups = [("Under 1M speakers", ["Estonian", "Icelandic"]),
          ("Top 6 of the 120 languages with 1M+ speakers", ["Czech", "Latvian", "Slovene", "Lithuanian", "Danish", "Norwegian"]),
          ("World languages", ["Russian", "English", "French", "Spanish", "Chinese", "Arabic", "Hindi"])]
labels, vals, cols, ypos, heads = [], [], [], [], []
y = 0
for g, names in groups:
    heads.append((y, g)); y += 1
    for n in names:
        labels.append(n); vals.append(float(rows[n]["pages_per_speaker"]))
        cols.append("#E8692F" if n == "Czech" else ("#8A9BB0" if g.startswith("Under") else "#2A78D6"))
        ypos.append(y); y += 1
    y += 0.4
fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor("#FBFAF7"); ax.set_facecolor("#FBFAF7")
ax.barh(ypos, vals, color=cols, height=0.78)
for yy, v in zip(ypos, vals):
    ax.text(v + 0.03, yy, f"{v:.2f}" if v >= 0.1 else f"{v:.3f}", va="center", fontsize=15, color="#333")
for yy, g in heads:
    ax.text(0.0, yy, g, va="center", ha="left", fontsize=15, fontweight="bold", color="#555", transform=ax.get_yaxis_transform())
ax.set_yticks(ypos, labels, fontsize=16); ax.invert_yaxis()
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelsize=13)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.set_xlim(0, 4.4); ax.grid(axis="x", color="#ddd"); ax.set_axisbelow(True)
ax.set_xlabel("Common Crawl pages per speaker (first- and second-language speakers)", fontsize=14, color="#444")
fig.text(0.02, 0.94, "Czech leads web pages per speaker among languages with 1M+ speakers",
         fontsize=24, fontweight="bold", color="#111")
fig.text(0.02, 0.895, "Only Estonian and Icelandic (both under 1M speakers) have more. Estonian: 3.88 per speaker, nearly twice Czech's 1.98",
         fontsize=17, color="#444")
fig.text(0.02, 0.025, "Data: Common Crawl CC-MAIN-2026-47 language statistics (CLD2); Unicode CLDR 49 speaker estimates.   "
         "researchsnacks.semanticmachines.fyi", fontsize=12, color="#666")
plt.subplots_adjust(left=0.13, right=0.97, top=0.85, bottom=0.12)
fig.savefig(root / "social/czech-common-crawl-card.png")
