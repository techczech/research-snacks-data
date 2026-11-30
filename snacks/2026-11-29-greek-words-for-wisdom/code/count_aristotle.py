"""Count a declared set of Ancient Greek noun forms in pinned reader editions."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import subprocess
import unicodedata
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
REVISION = "19ac26c00348b4dd38f295add7d30cd3cb80fb99"
TERMS = json.loads((ROOT / "code/forms.json").read_text())
GREEK_LETTERS = "".join(chr(cp) for low, high in ((0x0370, 0x0400), (0x1F00, 0x2000))
                        for cp in range(low, high) if chr(cp).isalpha())
GREEK = re.compile(f"[{GREEK_LETTERS}][{GREEK_LETTERS}\u0300-\u036f]*")
STOP = set("""ο η το οι αι τα του τησ των τω τη τοισ ταισ τον την τουσ τασ
και δε μεν γαρ ου ουκ ουχ μη τε γε ουν ωσ εστι εστιν ει εαν αν οτι προ εισ εν
επι περι δια εκ εξ προσ απο παρα κατα υπερ μετα αντι αλλ αλλα τοι δι δ οσ ησ
α αμα αρα αυ αυτω αυτο αυτοσ αυτη τισ τι τινα τινοσ τινεσ ετι μεντοι ηδη
περ ουδε μηδε ουτε μητε παν παντα ον οντα ειναι οπωσ τινων οσα οσον""".split())
XML_SOURCES = {"Plant": "plant-greek/bekker-lines.xml",
               "RhetAl": "rhetal-greek/rhetal-bekker-grc.xml"}


def fold(text):
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


FORMS = {fold(form): key for key, record in TERMS.items() for form in record["forms"].split()}
ACCENTED = {unicodedata.normalize("NFC", form): key for key, record in TERMS.items()
            for form in record.get("accented_forms", "").split()}


def target(word):
    return FORMS.get(fold(word)) or ACCENTED.get(unicodedata.normalize("NFC", word.lower()))
STEMS = re.compile(r"^(φρονησ|σοφι|επιστημ|τεχν|γνωμ|μητι|ματι|νου|νοο)")


@dataclass(frozen=True)
class SourceLine:
    locator: str
    text: str
    vi: bool = False


def quote_field(manifest, field):
    pattern = rf'^  {field}: "([^"]+)"'
    return re.search(pattern, manifest, re.MULTILINE).group(1)


def bekker_key(column, line):
    return int(column[:-1]), column[-1], int(re.match(r"\d+", line).group())


def tsv_lines(source, work):
    lines = []
    for row in source.read_text().splitlines():
        if not row or row.startswith("#"):
            continue
        *prefix, number, text = row.split("\t")
        if not text or "t" in number or prefix[0] == "t":
            continue
        column = prefix[0]
        if work in {"APr", "APo"} and (int(column[:-1]) < 71) != (work == "APr"):
            continue
        vi = (work == "EN" and number and
              (1138, "b", 18) <= bekker_key(column, number) <= (1145, "a", 11))
        locator = column + number if len(prefix) == 1 else ".".join([*prefix, number])
        lines.append(SourceLine(locator, text, bool(vi)))
    return lines


def xml_lines(source):
    namespaces = {"t": "http://www.tei-c.org/ns/1.0"}
    root = ElementTree.parse(source)
    return [SourceLine(page.get("n") + line.get("n"), "".join(line.itertext()))
            for page in root.findall(".//t:div[@type='Bekker-page']", namespaces)
            for line in page.findall("t:l", namespaces) if line.get("n").isdigit()]


def tokenize(lines):
    tokens = []
    join_next = False
    for line in lines:
        # A bare pipe is an edition line marker. Embedded square/angle brackets
        # mark editorial letters. Preserve the supplied letters inside them.
        text = unicodedata.normalize("NFC", line.text.translate(str.maketrans("", "", "|[]<>")))
        words = [match.group() for match in GREEK.finditer(text)
                 if any(char.isalpha() for char in match.group())]
        if not words:
            continue
        if join_next and tokens[-1][2] == line.vi:
            previous, origin, same_book = tokens.pop()
            tokens.append((previous + words.pop(0), origin, same_book))
        tokens.extend((word, line.locator, line.vi) for word in words)
        join_next = bool(re.search(r"[^\W\d_][\-‐­]\s*$", text))
    return tokens


def write_csv(path, header, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def count_rows(tokens, region):
    frequencies = Counter()
    hits = Counter()
    neighbors = defaultdict(Counter)
    contexts = []
    unmatched = Counter()
    for index, (word, location, _) in enumerate(tokens):
        normalized = fold(word)
        key = target(word)
        frequencies[key or normalized] += 1
        if key is None:
            if STEMS.match(normalized):
                unmatched[word] += 1
            continue
        hits[key] += 1
        left = tokens[max(0, index - 5):index]
        right = tokens[index + 1:index + 6]
        for neighbor, _, _ in left + right:
            folded = fold(neighbor)
            if folded not in STOP and len(folded) > 1:
                neighbors[key][target(neighbor) or folded] += 1
        contexts.append((region, key, location, word,
                         " ".join(w for w, _, _ in left), " ".join(w for w, _, _ in right)))
    return frequencies, hits, neighbors, contexts, unmatched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reader", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "data")
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    reader = args.reader
    commit = subprocess.check_output(["git", "-C", reader, "rev-parse", "HEAD"], text=True).strip()
    if commit != REVISION:
        raise SystemExit(f"Expected reader {REVISION}, got {commit}")
    args.out.mkdir(parents=True, exist_ok=True)
    sources = {p.stem: p for p in (reader / "corpus/greek").glob("*.tsv") if p.stem != "Isa"}
    sources.update({key: reader / "sources" / name for key, name in XML_SOURCES.items()})
    assert len(sources) == 46, len(sources)
    totals, total_hits, corpus_words = Counter(), Counter(), 0
    total_neighbors = defaultdict(Counter)
    corpus_contexts = []
    counts, source_rows = [], []
    untreated = Counter()
    subsets = {}
    for work, source in sorted(sources.items()):
        manifest = (reader / "manifests" / f"{work}.yaml").read_text()
        status = re.search(r"^  authenticity: (\w+)", manifest, re.MULTILINE)
        status = status.group(1) if status else "unmarked"
        name = quote_field(manifest, "title")
        lines = xml_lines(source) if work in XML_SOURCES else tsv_lines(source, work)
        tokens = tokenize(lines)
        freq, hits, neighbors, contexts, unmatched = count_rows(tokens, work)
        corpus_contexts.extend(contexts)
        untreated.update(unmatched)
        counts.append((work, name, status, len(tokens), *(hits[key] for key in TERMS)))
        source_rows.append((work, str(source.relative_to(reader)), sha256(source.read_bytes()).hexdigest(),
                            quote_field(manifest, "greek_edition")))
        if status == "unmarked":
            totals.update(freq)
            total_hits.update(hits)
            corpus_words += len(tokens)
            for key in TERMS:
                total_neighbors[key].update(neighbors[key])
        if work == "EN":
            for region, selected in {"EN-VI": [t for t in tokens if t[2]],
                                     "EN-other": [t for t in tokens if not t[2]]}.items():
                f, h, n, _, _ = count_rows(selected, region)
                counts.append((region, name + (" VI" if region == "EN-VI" else " outside VI"),
                               "subset", len(selected), *(h[key] for key in TERMS)))
                subsets[region] = f, h, n
            assert subsets["EN-VI"][1] + subsets["EN-other"][1] == hits
            opening = {target(w) for w, location, _ in tokens
                       if re.fullmatch(r"1139b1[5-7]", location)}
            assert {"phronesis", "sophia", "episteme", "techne", "nous"} <= opening, opening
    counts.append(("unmarked-total", "Works without an authenticity flag", "aggregate",
                   corpus_words, *(total_hits[key] for key in TERMS)))
    write_csv(args.out / "aristotle-counts.csv",
              ("work", "title", "reader_authenticity", "greek_words", *TERMS), counts)
    write_csv(args.out / "aristotle-sources.csv", ("work", "path_in_reader", "sha256", "edition"),
              source_rows)
    rows = []
    for region, (freq, hits, neighbors) in {"unmarked-total": (totals, total_hits, total_neighbors),
                                          "EN-VI": subsets["EN-VI"]}.items():
        for key in TERMS:
            candidates = []
            for collocate, pairs in neighbors[key].items():
                if pairs < (3 if region == "EN-VI" else 5) or key == collocate:
                    continue
                score = 14 + math.log2(2 * pairs / (hits[key] + freq[collocate]))
                candidates.append((collocate, pairs, round(score, 3)))
            for collocate, pairs, score in sorted(candidates, key=lambda row: (-row[2], -row[1], row[0]))[:18]:
                rows.append((region, key, TERMS.get(collocate, {}).get("ancient", collocate),
                             pairs, hits[key], freq[collocate], score))
    write_csv(args.out / "aristotle-collocates.csv",
              ("region", "term", "collocate", "window_pairs", "term_count", "collocate_count",
               "logdice_style"), rows)
    if args.private:
        args.private.mkdir(parents=True, exist_ok=True)
        write_csv(args.private / "aristotle-kwic.csv", ("work", "term", "location", "match", "left", "right"),
                  corpus_contexts)
        write_csv(args.private / "aristotle-unmatched-stems.csv", ("surface", "count"), untreated.most_common())


if __name__ == "__main__":
    main()
