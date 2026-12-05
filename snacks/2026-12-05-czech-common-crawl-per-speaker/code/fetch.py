"""Download the public sources and write the small tidy extracts in data/. Network needed; the analysis runs offline from data/.
Usage: python3 -I fetch.py SNACK_DIR"""
import csv, hashlib, html, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

D = Path(sys.argv[1]) / "data"; D.mkdir(exist_ok=True)
UA = {"User-Agent": "research-snack-bot/1.0 (language footprint check)"}
CLDR_TAG = "release-49"
sums = []


def get(url, params=None, headers=None):
    if params: url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    for attempt in range(4):
        try: b = urllib.request.urlopen(req, timeout=120).read(); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 3: raise
            time.sleep(70)
    sums.append((url, hashlib.sha256(b).hexdigest(), len(b), time.strftime("%Y-%m-%d")))
    return b


def write(name, fields, rows):
    with open(D / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(fields); w.writerows(rows)


# 1. Common Crawl language statistics (all crawls; primary language per page, CLD2)
b = get("https://commoncrawl.github.io/cc-crawl-statistics/plots/languages.csv")
(D / "cc-languages.csv").write_bytes(b)

# 2. CLDR territory data: population, GDP, literacy, language-use percentages
x = ET.fromstring(get(f"https://raw.githubusercontent.com/unicode-org/cldr/{CLDR_TAG}/common/supplemental/supplementalData.xml"))
terr, lp = [], []
for t in x.find("territoryInfo"):
    terr.append((t.get("type"), t.get("population"), t.get("gdp"), t.get("literacyPercent")))
    for l in t:
        lp.append((t.get("type"), l.get("type"), l.get("populationPercent"), l.get("officialStatus") or ""))
write("cldr49-territories.csv", ["territory", "population", "gdp_usd_ppp", "literacy_pct"], terr)
write("cldr49-language-population.csv", ["territory", "language", "population_pct", "official_status"], lp)

# 3. World Bank indicators: latest non-empty value 2015-2024 per country
for ind, name in [("IT.NET.USER.ZS", "internet-users-pct"), ("SE.TER.ENRR", "tertiary-enrolment-pct")]:
    j = json.loads(get(f"https://api.worldbank.org/v2/country/all/indicator/{ind}", {"format": "json", "per_page": 20000, "date": "2015:2024"}))[1]
    best = {}
    for r in j:
        if r["value"] is None or len(r["countryiso3code"]) != 3: continue
        if r["countryiso3code"] not in best or r["date"] > best[r["countryiso3code"]][0]:
            best[r["countryiso3code"]] = (r["date"], r["value"], r["country"]["id"])
    write(f"worldbank-{name}.csv", ["iso3", "iso2", "year", "value"], [(k, v[2], v[0], v[1]) for k, v in sorted(best.items())])

# 4. Wikidata: language code map (ISO 639-3, ISO 639-1, Wikimedia code)
q = "SELECT ?c3 ?c1 ?wm ?lab WHERE { ?l wdt:P220 ?c3 . OPTIONAL{?l wdt:P218 ?c1} OPTIONAL{?l wdt:P424 ?wm} OPTIONAL{?l rdfs:label ?lab FILTER(lang(?lab)='en')} }"
j = json.loads(get("https://query.wikidata.org/sparql", {"query": q}, {"Accept": "application/sparql-results+json"}))["results"]["bindings"]
seen = {}
for r in j:
    k = r["c3"]["value"]
    row = (k, r.get("c1", {}).get("value", ""), r.get("wm", {}).get("value", ""), r.get("lab", {}).get("value", ""))
    if k not in seen or (row[1] and not seen[k][1]): seen[k] = row
write("wikidata-language-codes.csv", ["iso3", "iso1", "wikimedia_code", "name"], sorted(seen.values()))

# 5. Wikipedia editions: article counts (English Wikipedia's List of Wikipedias, rendered)
h = json.loads(get("https://en.wikipedia.org/w/api.php", {"action": "parse", "page": "List_of_Wikipedias", "prop": "text", "format": "json", "formatversion": 2}))["parse"]["text"]
rows = []
for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S):
    cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
    if len(cells) >= 6 and re.fullmatch(r"[a-z\-]{2,12}", cells[4]) and re.fullmatch(r"[\d,]+", cells[5]):
        rows.append((cells[4], cells[2], int(cells[5].replace(",", ""))))
write("wikipedia-article-counts.csv", ["wikimedia_code", "language", "articles"], rows)

# 6. FineWeb-2 language distribution (filtered training split per language-script subset; built from Common Crawl, identified with GlotLID)
rd = csv.DictReader(get("https://raw.githubusercontent.com/huggingface/fineweb-2/main/fineweb2-language-distribution.csv").decode().splitlines())
rows = [(r["subset"], r["code"], r["script"], r["name"], r["family"], r["words"], r["documents"], r["bible_ratio"], r["wiki_ratio"])
        for r in rd if r["split"] == "train" and not r["subset"].endswith("_removed")]
write("fineweb2-languages.csv", ["subset", "iso3", "script", "name", "family", "words", "documents", "bible_ratio", "wiki_ratio"], rows)

# 7. Ethnologue 2026 totals as tabulated by English Wikipedia (largest languages only; used as a cross-check on CLDR speaker counts)
wt = json.loads(get("https://en.wikipedia.org/w/api.php", {"action": "parse", "page": "List_of_languages_by_total_number_of_speakers", "prop": "wikitext", "format": "json", "formatversion": 2}))["parse"]["wikitext"]
t0 = wt.index("{|"); table = wt[t0:wt.index("|}", t0)]
rows = []
for blk in table.split("\n|-")[1:]:
    cells = [l[1:] for l in blk.split("\n") if l.startswith("|") and not l.startswith("|-") and not l.startswith("|+")]
    if len(cells) < 6: continue
    m = re.search(r"ISO 639:(\w+)\|([^\]]+)\]\]", cells[0])
    if not m: continue
    def num(c):
        c = c.split("{{")[0].split("|")[-1]
        v = re.sub(r"[^\d.]", "", c)
        return v
    rows.append((m[1], m[2], num(cells[3]), num(cells[4]), num(cells[5])))
write("ethnologue2026-via-wikipedia.csv", ["code", "name", "l1_millions", "l2_millions", "total_millions"], rows)

# 8. Common Crawl top-level domains, latest crawl (the page lists the larger TLDs only)
th = get("https://commoncrawl.github.io/cc-crawl-statistics/plots/tld/latestcrawl.html").decode()
crawl = re.search(r"latest monthly crawl \((CC-MAIN-[\d-]+)\)", th)[1]
rows = []
for name, body in re.findall(r"<tr>\s*<th>([^<]*)</th>((?:\s*<td>[^<]*</td>){7})", th):
    c = [x.replace(",", "") for x in re.findall(r"<td>([^<]*)</td>", body)]
    rows.append((crawl, name, c[0], c[1], c[2], c[3]))
write("cc-tlds-latest.csv", ["crawl", "tld", "pages", "urls", "hosts", "domains"], rows)

write("source-checksums.csv", ["url", "sha256", "bytes", "retrieved"], sums)
print("done", len(rows), "FineWeb-2 rows")
