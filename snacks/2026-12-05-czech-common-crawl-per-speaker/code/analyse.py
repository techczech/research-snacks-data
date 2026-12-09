"""Offline analysis: Common Crawl language share per speaker, a simple model, and cross-checks.
Usage: python3 -I analyse.py SNACK_DIR OUT_DIR   (reads data/, writes the tables the page quotes)
Judgement steps are marked JUDGEMENT and listed in METHOD.md."""
import csv, math, sys
from collections import defaultdict
from pathlib import Path

SNACK, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
D = SNACK / "data"
rd = lambda n: list(csv.DictReader((D / n).open(newline="")))


def wr(name, fields, rows):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f); w.writerow(fields)
        for r in rows: w.writerow([r.get(k, "") if isinstance(r, dict) else r[i] for i, k in enumerate(fields)] if isinstance(r, dict) else r)



def corr(x, y):
    n = len(x); mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y)); sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def ols(X, y):
    """Least squares through the normal equations (Gaussian elimination); X rows include the intercept column."""
    k = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda r: abs(A[r][i])); A[i], A[p] = A[p], A[i]
        for r in range(k):
            if r != i:
                f = A[r][i] / A[i][i]; A[r] = [a - f * b for a, b in zip(A[r], A[i])]
    return [A[i][k] / A[i][i] for i in range(k)]


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
    for pos, i in enumerate(o): r[i] = pos
    return r

LATEST = "CC-MAIN-2026-47"
MIN_SPEAKERS = 1_000_000          # JUDGEMENT: ranking threshold (varied in the multiverse)

# ---- Common Crawl (CLD2 primary language of each page) ----
cc = defaultdict(dict); total = {}
for r in rd("cc-languages.csv"):
    if r["primary_language"] == "<unknown>": total[r["crawl"]] = float(r["pages"]) / float(r["%pages/crawl"]) * 100 if float(r["%pages/crawl"]) else 0
    cc[r["crawl"]][r["primary_language"]] = float(r["pages"])
for c in cc: total[c] = sum(cc[c].values())
# JUDGEMENT: Common Crawl reports Norwegian Nynorsk (nno) apart from Norwegian (nor); CLDR counts Norwegian users once, so merge the pages
for c in cc:
    if "nno" in cc[c]: cc[c]["nor"] = cc[c].get("nor", 0) + cc[c].pop("nno")
modern = sorted(c for c in cc if c >= "CC-MAIN-2018-34")
cur = cc[LATEST]

# ---- code maps ----
wd = {r["iso3"]: r for r in rd("wikidata-language-codes.csv")}
iso1_to_3 = {r["iso1"]: r["iso3"] for r in wd.values() if r["iso1"]}
wm_to_3 = {r["wikimedia_code"]: r["iso3"] for r in wd.values() if r["wikimedia_code"]}
NAME = {k: v["name"] for k, v in wd.items()}
# JUDGEMENT: CLDR codes that need a manual match to the Common Crawl (ISO 639-3) code
CLDR_FIX = {"nb": "nor", "nn": "nor", "no": "nor", "fil": "tgl", "mo": "ron", "sh": "hrv", "zh": "zho", "ar": "ara", "ms": "msa", "fa": "fas", "sq": "sqi", "et": "est", "lv": "lav", "uz": "uzb", "az": "aze", "mn": "mon", "sw": "swa", "ku": "kur", "ps": "pus", "or": "ori", "he": "heb", "yi": "yid"}
# JUDGEMENT: FineWeb-2 / Wikipedia codes that name a language CC reports under another code
ALIAS = {"cmn": "zho", "arb": "ara", "pes": "fas", "prs": "fas", "zsm": "msa", "nob": "nor", "nno": "nor", "fil": "tgl", "ekk": "est", "lvs": "lav", "swh": "swa", "uzn": "uzb", "azj": "aze", "khk": "mon", "als": "sqi", "ory": "ori", "pbt": "pus", "kmr": "kur", "ckb": "kur", "gug": "grn", "plt": "mlg", "npi": "nep", "gaz": "orm", "gax": "orm", "hae": "orm", "quy": "que", "quz": "que", "azb": "aze", "uzs": "uzb", "ayr": "aym", "ayc": "aym", "swc": "swa", "ydd": "yid", "knc": "kau", "lvs": "lav", "yue": "yue"}


def to3(code):
    base = code.split("_")[0].split("-")[0]
    if base in CLDR_FIX: return CLDR_FIX[base]
    if base in iso1_to_3: return iso1_to_3[base]
    return base if len(base) == 3 else None


# JUDGEMENT: Wikimedia codes that differ from ISO 639 (als is Alemannic German there, not Tosk Albanian)
WM_FIX = {"als": "gsw", "zh-yue": "yue", "zh-min-nan": "nan", "zh-classical": "lzh", "bat-smg": "sgs", "roa-tara": "nap", "be-tarask": "bel"}
ALIAS_WM = {k: v for k, v in ALIAS.items() if k != "als"}

# ---- speakers and covariates (CLDR release 49 + World Bank) ----
terr = {r["territory"]: r for r in rd("cldr49-territories.csv")}
wb_int = {r["iso2"]: float(r["value"]) for r in rd("worldbank-internet-users-pct.csv")}
wb_ter = {r["iso2"]: float(r["value"]) for r in rd("worldbank-tertiary-enrolment-pct.csv")}
spk = defaultdict(float); by_terr = defaultdict(lambda: defaultdict(float)); unmatched = defaultdict(float)
# CLDR lists script and standard variants (nb, no, nn; bs, bs_Cyrl; yue, yue_Hans) as separate rows for the same people.
# JUDGEMENT: within one territory, variants that map to the same language code count once, at the largest percentage.
pct = defaultdict(float)
for r in rd("cldr49-language-population.csv"):
    l = to3(r["language"])
    if not l: unmatched[r["language"]] += float(terr[r["territory"]]["population"]) * float(r["population_pct"]) / 100; continue
    pct[l, r["territory"]] = max(pct[l, r["territory"]], float(r["population_pct"]))
for (l, tcode), pc in pct.items():
    n = float(terr[tcode]["population"]) * pc / 100
    spk[l] += n; by_terr[l][tcode] += n


def wmean(l, f):
    num = den = 0
    for t, n in by_terr.get(l, {}).items():
        v = f(t)
        if v is not None: num += n * v; den += n
    return (num / den) if den else None, (den / spk[l]) if spk.get(l) else 0


gdppc = lambda t: (float(terr[t]["gdp_usd_ppp"]) / float(terr[t]["population"])) if terr[t]["gdp_usd_ppp"] and float(terr[t]["population"]) else None
lit = lambda t: float(terr[t]["literacy_pct"]) if terr[t]["literacy_pct"] else None

official = set(to3(r["language"]) for r in rd("cldr49-language-population.csv") if r["official_status"] in ("official", "de_facto_official"))
official_any = official | set(to3(r["language"]) for r in rd("cldr49-language-population.csv") if r["official_status"] == "official_regional")
# ---- other footprints ----
wiki = defaultdict(int)
for r in rd("wikipedia-article-counts.csv"):
    l = WM_FIX.get(r["wikimedia_code"]) or wm_to_3.get(r["wikimedia_code"]) or to3(r["wikimedia_code"])
    if r["wikimedia_code"] not in WM_FIX: l = ALIAS_WM.get(l, l)
    if l: wiki[l] += int(r["articles"])
fw = defaultdict(lambda: [0, 0]); bible = defaultdict(list)
for r in rd("fineweb2-languages.csv"):
    if r["bible_ratio"] != "-": bible[ALIAS.get(r["iso3"], r["iso3"])].append((float(r["bible_ratio"]), int(r["words"].replace("-", "0"))))
for r in rd("fineweb2-languages.csv"):
    l = ALIAS.get(r["iso3"], r["iso3"]); fw[l][0] += int(r["words"].replace("-", "0")); fw[l][1] += int(r["documents"].replace("-", "0"))

# ---- main table, latest crawl ----
rows = []
for l in sorted(set(cur) | set(spk)):
    if l == "<unknown>": continue
    s = spk.get(l, 0); pages = cur.get(l, 0)
    gp, _ = wmean(l, gdppc); it, itcov = wmean(l, wb_int.get); te, _ = wmean(l, wb_ter.get); li, _ = wmean(l, lit)
    top = max(by_terr[l], key=by_terr[l].get) if l in by_terr else ""
    rows.append(dict(iso3=l, name=NAME.get(l, l), cc_pages=int(pages), cc_share_pct=round(pages / total[LATEST] * 100, 4),
                     speakers_m=round(s / 1e6, 3), internet_pct=round(it, 1) if it is not None else "",
                     internet_speakers_m=round(s * it / 100 / 1e6, 3) if it is not None else "",
                     gdp_pc_ppp=round(gp) if gp else "", tertiary_pct=round(te, 1) if te is not None else "",
                     literacy_pct=round(li, 1) if li is not None else "", main_territory=top,
                     main_territory_share_pct=round(by_terr[l][top] / s * 100, 1) if s else "",
                     pages_per_speaker=float(f"{pages / s:.4g}") if s and pages else "",
                     pages_per_internet_speaker=float(f"{pages / (s * it / 100):.4g}") if s and it and pages else "",
                     wikipedia_articles=wiki.get(l, ""), wikipedia_per_million=round(wiki[l] / s * 1e6, 1) if s and l in wiki else "",
                     fw2_documents=fw[l][1] if l in fw else "", fw2_words=fw[l][0] if l in fw else "",
                     fw2_words_per_speaker=round(fw[l][0] / s, 1) if s and l in fw else ""))
for r in rows:
    b = bible.get(r["iso3"]); w = sum(x[1] for x in b) if b else 0
    r["fw2_bible_ratio"] = round(sum(x[0] * x[1] for x in b) / w, 3) if b and w else ""
    r["official_somewhere"] = 1 if r["iso3"] in official else 0
    r["official_incl_regional"] = 1 if r["iso3"] in official_any else 0
sig = lambda x, n=3: float(f"{x:.{n}g}")
F = list(rows[0])
wr("languages-latest.csv", F, rows)
by = {r["iso3"]: r for r in rows}

# ---- pages per speaker for every language with a CLDR speaker count and at least one page, any size (chart 6) ----
allsz = sorted((r for r in rows if r["speakers_m"] and r["speakers_m"] > 0 and r["cc_pages"] > 0), key=lambda r: -r["pages_per_speaker"])
wr("pages-per-speaker-all-sizes.csv", ["rank", "iso3", "name", "speakers_m", "cc_pages", "pages_per_speaker", "size_group"],
   [[i + 1, r["iso3"], r["name"], r["speakers_m"], r["cc_pages"], r["pages_per_speaker"], "1M+" if r["speakers_m"] >= 1 else "under 1M"] for i, r in enumerate(allsz)])

# ---- ranking of Czech, and the multiverse ----
def rank_of(metric, minspk=MIN_SPEAKERS, data=None):
    pool = [r for r in (data or rows) if r["speakers_m"] * 1e6 >= minspk and r[metric] != "" and r["cc_pages"] > 0]
    pool.sort(key=lambda r: -float(r[metric]))
    names = [r["iso3"] for r in pool]
    return (names.index("ces") + 1 if "ces" in names else None), len(pool), pool[:3]


mv = []
def add(label, metric, minspk=MIN_SPEAKERS, data=None):
    k, n, top = rank_of(metric, minspk, data)
    mv.append([label, k, n, " > ".join(r["name"] for r in top)])
add("Baseline: pages per speaker, latest crawl, 1M+ speakers", "pages_per_speaker")
add("Threshold 0.5M+ speakers", "pages_per_speaker", 500_000)
add("Threshold 2M+ speakers", "pages_per_speaker", 2_000_000)
add("Threshold 5M+ speakers", "pages_per_speaker", 5_000_000)
add("Per internet-using speaker (World Bank)", "pages_per_internet_speaker")
# averaged over the last 4 crawls
avg = {l: sum(cc[c].get(l, 0) for c in modern[-4:]) / 4 for l in cur}
alt = [dict(r, pages_avg4=avg.get(r["iso3"], 0), cc_pages=avg.get(r["iso3"], 0),
            pages_per_speaker_avg4=(avg.get(r["iso3"], 0) / (r["speakers_m"] * 1e6)) if r["speakers_m"] else "") for r in rows]
add("Mean of the last four crawls", "pages_per_speaker_avg4", data=alt)
# Ethnologue totals for the largest languages
eth = {ALIAS.get(r["code"], r["code"]): float(r["total_millions"]) for r in rd("ethnologue2026-via-wikipedia.csv") if r["total_millions"]}
# JUDGEMENT: country view: languages with 60%+ of CLDR speakers in one territory; pages per capita of that territory
cty = []
for r in rows:
    if r["speakers_m"] and r["main_territory"] and float(r["main_territory_share_pct"]) >= 60 and r["cc_pages"] > 0:
        pop = float(terr[r["main_territory"]]["population"])
        if pop >= 1_000_000: cty.append(dict(r, ppc=round(r["cc_pages"] / pop, 4)))
cty.sort(key=lambda r: -r["ppc"])
mv.append(["Country view: pages per resident of the main territory (60%+ of speakers there, 1M+ residents)",
           [r["iso3"] for r in cty].index("ces") + 1, len(cty), " > ".join(r["name"] for r in cty[:3])])
wr("multiverse-czech-rank.csv", ["choice", "czech_rank", "languages_ranked", "top_three"], mv)

# ---- country-code TLD view: pages per resident, no language detection involved ----
TLD_FIX = {"uk": "GB"}   # JUDGEMENT: TLD to CLDR territory; everything else is the upper-case two-letter code
# JUDGEMENT: ccTLDs sold and used mainly as generic domains are left out; territories under 300,000 residents are left out
GENERIC_CCTLD = {"ai", "io", "tv", "cc", "nu", "me", "co", "ly", "fm", "to", "ws", "la", "gg", "sh", "ac", "vc", "tk", "ml", "ga", "cf", "gq", "pw", "st", "gl"}
MIN_RES = 300_000
tl = []
for r in rd("cc-tlds-latest.csv"):
    t = TLD_FIX.get(r["tld"], r["tld"].upper())
    if len(r["tld"]) == 2 and r["tld"] not in GENERIC_CCTLD and t in terr and float(terr[t]["population"]) >= MIN_RES:
        pop = float(terr[t]["population"])
        tl.append([r["tld"], t, int(r["pages"]), int(pop), round(int(r["pages"]) / pop, 3), int(r["domains"]), round(int(r["domains"]) / pop * 1000, 2)])
tl.sort(key=lambda x: -x[4])
wr("cctld-pages-per-resident.csv", ["tld", "territory", "pages", "population", "pages_per_resident", "domains", "domains_per_1000_residents"], [x + [i + 1] if False else x for x in tl])
tld_rank = [x[0] for x in tl].index("cz") + 1
tld_top = " > ".join(f"{x[0]} {x[4]}" for x in tl[:5])

# ---- source number check: CLDR speakers against Ethnologue totals ----
chk = []
for l, e in sorted(eth.items(), key=lambda kv: -kv[1]):
    if l in by and by[l]["speakers_m"]:
        chk.append([l, NAME.get(l, l), e, by[l]["speakers_m"], round(by[l]["speakers_m"] / e, 2)])
wr("cldr-vs-ethnologue.csv", ["iso3", "name", "ethnologue_total_m", "cldr_speakers_m", "ratio"], chk)
corr_el = corr([math.log10(r[2]) for r in chk], [math.log10(r[3]) for r in chk])

# ---- model: log pages ~ log online speakers (+ GDP per head, tertiary) ----
def fit(pool, cols):
    y = [math.log10(float(r["cc_pages"])) for r in pool]
    X = [[1.0] + [f(r) for f in cols] for r in pool]
    b = ols(X, y); pred = [sum(c * v for c, v in zip(b, row)) for row in X]; res = [a - p for a, p in zip(y, pred)]
    my = sum(y) / len(y); r2 = 1 - sum(e * e for e in res) / sum((a - my) ** 2 for a in y)
    return b, res, r2, pred


pool = [r for r in rows if r["speakers_m"] and r["speakers_m"] * 1e6 >= 500_000 and r["cc_pages"] > 0 and r["internet_speakers_m"] != "" and r["gdp_pc_ppp"] != "" and r["tertiary_pct"] != ""]
m_a = lambda r: math.log10(float(r["internet_speakers_m"]) * 1e6)
m_g = lambda r: math.log10(float(r["gdp_pc_ppp"]))
m_t = lambda r: float(r["tertiary_pct"]) / 100
models = {"A: online speakers": [m_a], "B: A + GDP per head": [m_a, m_g], "C: B + tertiary enrolment": [m_a, m_g, m_t]}
mrows, resid = [], {}
for k, cols in models.items():
    b, res, r2, pred = fit(pool, cols)
    mrows.append([k, len(pool), round(r2, 3), "; ".join(f"{x:.3f}" for x in b)])
    resid[k] = (res, pred)
m_o = lambda r: float(r["official_somewhere"])
b, res, r2, pred = fit(pool, [m_a, m_g, m_t, m_o]); mrows.append(["D: C + national official status", len(pool), round(r2, 3), "; ".join(f"{x:.3f}" for x in b)]); resid["D: C + national official status"] = (res, pred)
m_o2 = lambda r: float(r["official_incl_regional"])
b2, res2, r22, _ = fit(pool, [m_a, m_g, m_t, m_o2]); mrows.append(["D2: C + official status incl. regional", len(pool), round(r22, 3), "; ".join(f"{x:.3f}" for x in b2)])
wr("models.csv", ["model", "languages", "r_squared", "coefficients (intercept; then in order)"], mrows)
# H: does missionary-type text push a language above expectation? (FineWeb-2 Bible ratio, languages that have it)
pairs_b = [(float(r["fw2_bible_ratio"]), resid["B: A + GDP per head"][0][i]) for i, r in enumerate(pool) if r["fw2_bible_ratio"] != ""]
bib_n = len(pairs_b); bib_r = corr([p[0] for p in pairs_b], [p[1] for p in pairs_b]) if bib_n > 3 else float("nan")
out = []
for i, r in enumerate(pool):
    out.append(dict(iso3=r["iso3"], name=r["name"], cc_pages=r["cc_pages"], internet_speakers_m=r["internet_speakers_m"], speakers_m=r["speakers_m"],
                    gdp_pc_ppp=r["gdp_pc_ppp"], pages_per_speaker=r["pages_per_speaker"],
                    expected_pages_A=int(10 ** resid["A: online speakers"][1][i]), factor_vs_A=sig(10 ** resid["A: online speakers"][0][i]),
                    expected_pages_B=int(10 ** resid["B: A + GDP per head"][1][i]), factor_vs_B=sig(10 ** resid["B: A + GDP per head"][0][i]),
                    factor_vs_D=sig(10 ** resid["D: C + national official status"][0][i]), official_somewhere=r["official_somewhere"], fw2_bible_ratio=r["fw2_bible_ratio"]))
out.sort(key=lambda r: -float(r["factor_vs_B"]))
_big = [r for r in out if float(r["speakers_m"]) >= 1]
for r in out: r["rank_vs_B_among_1m"] = (_big.index(r) + 1) if r in _big else ""
r_of = len(_big)
for r in out: r["of_1m_languages"] = r_of if r["rank_vs_B_among_1m"] != "" else ""
wr("residuals.csv", list(out[0]), out)

# ---- Czech and neighbours across crawls ----
pairs = []
sel = ["ces", "est", "dan", "nld", "swe", "pol", "slk", "isl", "eng", "deu", "fra", "spa", "rus", "jpn", "zho"]
for c in modern:
    pool_c = [l for l in cc[c] if l in spk and spk[l] >= MIN_SPEAKERS]
    order = sorted(pool_c, key=lambda l: -cc[c][l] / spk[l])
    for l in sel:
        pairs.append(dict(crawl=c, iso3=l, name=NAME.get(l, l), share_pct=round(cc[c].get(l, 0) / total[c] * 100, 4), pages=int(cc[c].get(l, 0)),
                          pages_per_speaker=round(cc[c].get(l, 0) / spk[l], 4), rank_per_speaker=order.index(l) + 1 if l in order else ""))
wr("czech-and-peers-by-crawl.csv", list(pairs[0]), pairs)

# ---- low footprint: speakers in CLDR, not a CLD2 category, and what FineWeb-2 / Wikipedia hold ----
low = []
for r in rows:
    if r["speakers_m"] and r["speakers_m"] * 1e6 >= 1_000_000 and r["cc_pages"] == 0:
        low.append(dict(iso3=r["iso3"], name=r["name"], speakers_m=r["speakers_m"], fw2_documents=r["fw2_documents"], fw2_words=r["fw2_words"],
                        fw2_words_per_speaker=r["fw2_words_per_speaker"], wikipedia_articles=r["wikipedia_articles"]))
low.sort(key=lambda r: -r["speakers_m"])
wr("no-cld2-category-1m-speakers.csv", list(low[0]), low)

# ---- three footprints for the 1M+ languages with all three ----
tri = [r for r in rows if r["speakers_m"] and r["speakers_m"] >= 1 and r["cc_pages"] > 0 and r["fw2_words"] != "" and r["wikipedia_articles"] != ""]
def rk(key):
    o = sorted(tri, key=lambda r: -float(r[key])); return {r["iso3"]: i + 1 for i, r in enumerate(o)}
a, b, c = rk("pages_per_speaker"), rk("fw2_words_per_speaker"), rk("wikipedia_per_million")
trows = [[r["iso3"], r["name"], r["speakers_m"], r["pages_per_speaker"], a[r["iso3"]], r["fw2_words_per_speaker"], b[r["iso3"]], r["wikipedia_per_million"], c[r["iso3"]]] for r in tri]
trows.sort(key=lambda t: t[4])
wr("three-footprints.csv", ["iso3", "name", "speakers_m", "cc_pages_per_speaker", "cc_rank", "fw2_words_per_speaker", "fw2_rank", "wikipedia_articles_per_million", "wikipedia_rank"], trows)
gap = sorted(([r[0], r[1], r[4], r[6], r[4] - r[6]] for r in trows), key=lambda t: t[4])
wr("cc-vs-fineweb2-rank-gaps.csv", ["iso3", "name", "cc_rank", "fw2_rank", "cc_rank_minus_fw2_rank"], gap[:8] + gap[-8:])
def spearman(x, y):
    return corr(ranks(x), ranks(y))
sp_cf = spearman([r[4] for r in trows], [r[6] for r in trows]); sp_cw = spearman([r[4] for r in trows], [r[8] for r in trows])

# ---- summary numbers quoted on the page ----
ces = by["ces"]; eng = by["eng"]
cl = [r for r in rows if r["speakers_m"] and r["speakers_m"] * 1e6 >= MIN_SPEAKERS and r["cc_pages"] > 0]
cl.sort(key=lambda r: -float(r["pages_per_speaker"]))
summary = [
    ["latest crawl", LATEST], ["pages in latest crawl", int(total[LATEST])], ["languages with a CLD2 category (latest crawl, excl. unknown)", len([l for l in cur if l != "<unknown>"])],
    ["Czech pages", ces["cc_pages"]], ["Czech share of pages (%)", ces["cc_share_pct"]], ["Czech speakers, CLDR (m)", ces["speakers_m"]],
    ["Czech pages per speaker", ces["pages_per_speaker"]], ["English pages per speaker", eng["pages_per_speaker"]],
    ["languages with 1M+ speakers and pages", len(cl)], ["Czech rank among them", [r["iso3"] for r in cl].index("ces") + 1],
    ["top five by pages per speaker", " > ".join(f'{r["name"]} {r["pages_per_speaker"]}' for r in cl[:5])],
    ["CLDR vs Ethnologue: languages compared", len(chk)], ["CLDR vs Ethnologue: correlation of log10 totals", round(corr_el, 3)],
    ["unmatched CLDR language codes (speakers, m)", round(sum(unmatched.values()) / 1e6, 1)],
    ["Spearman: CC vs FineWeb-2 rank per speaker", round(sp_cf, 2)], ["Spearman: CC vs Wikipedia rank per speaker", round(sp_cw, 2)], ["languages in three-footprint table", len(trows)],
    ["languages with 1M+ speakers and no CLD2 category", len(low)],
    ["ccTLDs with 300k+ residents, generic-use ccTLDs removed", len(tl)], ["rank of .cz by pages per resident", tld_rank], ["top five ccTLDs by pages per resident", tld_top],
    ["crawls from 2018-34 on", len(modern)], ["crawls where Czech ranks first (1M+ speakers)", sum(1 for p in pairs if p["iso3"] == "ces" and p["rank_per_speaker"] == 1)],
    ["worst Czech rank in any of those crawls", max(p["rank_per_speaker"] for p in pairs if p["iso3"] == "ces")],
    ["crawls where Estonian pages per speaker exceed Czech", sum(1 for c in modern if cc[c].get("est", 0) / spk["est"] > cc[c].get("ces", 0) / spk["ces"])],
    ["Estonian pages per speaker (latest)", by["est"]["pages_per_speaker"]], ["Estonian speakers, CLDR (m)", by["est"]["speakers_m"]],
    ["residual (model B) vs FineWeb-2 Bible ratio: languages", bib_n], ["residual (model B) vs FineWeb-2 Bible ratio: Pearson r", round(bib_r, 2)],
    ["model D official-status coefficient (log10 units)", mrows[-2][3].split("; ")[-1]],
    ["model D2 official-status coefficient incl. regional (log10 units)", mrows[-1][3].split("; ")[-1]],
]
wr("summary.csv", ["measure", "value"], summary)
print("ok")
