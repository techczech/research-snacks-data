"""Select completed API receipts and export aggregate evidence without concordance text."""
from collections import Counter
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = {"web": ROOT / "private/sketch-engine-completed",
       "drama": ROOT / "private/sketch-engine-final"}
TERMS = json.loads((ROOT / "code/forms.json").read_text())
READINGS_FILE = ROOT / "private/sketch_readings.json"
READINGS = json.loads(READINGS_FILE.read_text()) if READINGS_FILE.is_file() else {}
OUT = ROOT / "data"


def receipt(group, operation, term=""):
    name = "-".join(part for part in (group, operation, term) if part)
    item = json.loads((RAW[group] / (name + ".json")).read_text())
    assert item["status"] == 200, name
    return item


def write(name, header, rows):
    with (OUT / (name + ".csv")).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def describe_query(item):
    params = item["parameters"]
    return params.get("q", f'lemma={params.get("lemma", "")} lpos={params.get("lpos", "")}')


def main():
    versions = {"web": "elTenTen19 v1 (2022-05)", "drama": "DraCor (compiled 2023-11-14)"}
    counts, windows, sketches, sample_summary, receipts = [], [], [], [], []
    for group in RAW:
        info = receipt(group, "info")
        words = info["response"]["sizes"]["wordcount"]
        version = versions[group]
        for term in TERMS:
            count, collocates, sketch, sample = [
                receipt(group, operation, term) for operation in ("count", "colloc", "sketch", "sample")]
            corpus = count["parameters"]["corpname"]
            frequency = count["response"]["concsize"]
            assert count["response"]["finished"] == 1, (group, term)
            assert count["response"]["fullsize"] == frequency == collocates["response"]["concsize"]
            assert sample["response"]["finished"] == 1, (group, term)
            counts.append((group, corpus, version, term, words, frequency,
                           round(1_000_000 * frequency / words, 4), describe_query(count)[1:]))
            for rank, row in enumerate(collocates["response"]["Items"], 1):
                logdice = next((s["s"] for s in row["Stats"] if s["n"] == "d"), "")
                windows.append((group, corpus, version, term, rank, row["str"],
                                row["freq"], row["coll_freq"], logdice))
            entry = sketch["response"]
            for relation in entry.get("Gramrels", []):
                for rank, row in enumerate(relation["Words"], 1):
                    sketches.append((group, corpus, version, term, sketch["parameters"]["lemma"],
                                     entry.get("freq"), relation["name"], rank,
                                     row["word"], row["count"], row["score"]))
            if not any(relation["Words"] for relation in entry.get("Gramrels", [])):
                sketches.append((group, corpus, version, term, sketch["parameters"]["lemma"],
                                 entry.get("freq"), entry.get("error", "No returned collocates"), "", "", "", ""))
            for item in (count, collocates, sketch, sample):
                receipts.append((group, corpus, version, term, item["endpoint"],
                                 item["at_utc"], item["response_sha256"],
                                 json.dumps(item["parameters"], ensure_ascii=False, sort_keys=True)))
            if group == "web" and term in READINGS:
                judgements = READINGS[term]
                assert len(sample["response"]["Lines"]) == len(judgements) == 25
                sample_summary.extend((term, category, count) for category, count in sorted(Counter(judgements).items()))
    for name in ("phronesis-learned", "sophia-capital-lemma", "metis-exact-sketch-lemma", "sophia-noun"):
        item = receipt("web", "count", name)
        d = item["response"]
        assert d["finished"] == 1
        words = receipt("web", "info")["response"]["sizes"]["wordcount"]
        corpus = item["parameters"]["corpname"]
        counts.append(("web", corpus, versions["web"], name, words, d["concsize"],
                       round(d["concsize"] / words * 1_000_000, 4), describe_query(item)[1:]))
        receipts.append(("web", corpus, versions["web"], name, item["endpoint"], item["at_utc"],
                         item["response_sha256"], json.dumps(item["parameters"], ensure_ascii=False, sort_keys=True)))
    write("sketch-counts", ("group", "corpus", "build", "term", "corpus_words", "matches", "per_million_words", "cql"), counts)
    write("sketch-collocates", ("group", "corpus", "build", "term", "rank", "collocate", "matches",
                               "corpus_frequency", "logdice"), windows)
    write("sketch-word-sketches", ("group", "corpus", "build", "term", "lemma", "node_frequency",
                                  "relation", "rank", "collocate", "matches", "score"), sketches)
    write("sketch-receipts", ("group", "corpus", "build", "term", "endpoint", "retrieved_utc",
                             "verbatim_response_sha256", "query_parameters"), receipts)
    if sample_summary:
        write("web-reading-totals", ("term", "agent_reading", "sample_matches"), sample_summary)


if __name__ == "__main__":
    main()
