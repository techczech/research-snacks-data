"""Flag common data-handling traps in CSV files before analysis.

Usage: uv run tools/hygiene.py data/table.csv [more.csv ...]

Reports, per file: exact duplicate rows; per column, blank cells next to zeros
(a blank may be missing, not zero), numbers stored with thousands separators,
percent signs or currency symbols, columns that mix numbers and text, category
labels that differ only in case or spacing, and negative values in columns whose
name suggests a count. It lists suspicions for a person to decide on; it never
changes the data. Exit code is 0 when nothing was flagged, 1 otherwise.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

COUNT_WORDS = re.compile(r"(^|_|\b)(n|count|counts|freq|frequency|total|number|num|pop|population|employed|workers)(\b|_|$)", re.I)
FORMATTED_NUMBER = re.compile(r"^\s*[-+]?[£$€]?\s*\d{1,3}(,\d{3})+(\.\d+)?\s*%?\s*$|^\s*[-+]?[£$€]\s*\d+(\.\d+)?\s*$|^\s*[-+]?\d+(\.\d+)?\s*%\s*$")
MISSING_MARKERS = {"na", "n/a", "nan", "null", "none", "-", "–", "—", ".", "..", "?", "missing"}


def as_number(value: str) -> float | None:
    try:
        return float(value.strip())
    except ValueError:
        return None


def check_file(path: Path) -> list[str]:
    flags: list[str] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            return ["file is empty"]
        rows = list(reader)

    widths = Counter(len(r) for r in rows)
    bad = sum(n for w, n in widths.items() if w != len(header))
    if bad:
        flags.append(f"{bad} row(s) have a different number of fields from the header ({len(header)})")

    dupes = [(r, n) for r, n in Counter(tuple(r) for r in rows).items() if n > 1]
    if dupes:
        extra = sum(n - 1 for _, n in dupes)
        flags.append(f"{extra} exact duplicate row(s); first: {list(dupes[0][0])[:6]}")

    seen_names = Counter(h.strip().lower() for h in header)
    for name, n in seen_names.items():
        if n > 1:
            flags.append(f"column name '{name}' appears {n} times")

    for i, name in enumerate(header):
        values = [r[i] if i < len(r) else "" for r in rows]
        blanks = sum(1 for v in values if v.strip() == "")
        markers = Counter(v.strip() for v in values if v.strip().lower() in MISSING_MARKERS)
        filled = [v for v in values if v.strip() and v.strip().lower() not in MISSING_MARKERS]
        numbers = [as_number(v) for v in filled]
        numeric = [x for x in numbers if x is not None]
        text = [v for v, x in zip(filled, numbers) if x is None]
        formatted = [v for v in text if FORMATTED_NUMBER.match(v)]
        label = f"column '{name}'"

        if numeric and (blanks or markers):
            zeros = sum(1 for x in numeric if x == 0)
            parts = []
            if blanks:
                parts.append(f"{blanks} blank")
            if markers:
                parts.append("markers " + ", ".join(f"'{m}'×{n}" for m, n in markers.most_common()))
            flags.append(f"{label}: {', '.join(parts)} alongside {zeros} zero(s): is missing kept apart from zero?")
        if formatted:
            flags.append(f"{label}: {len(formatted)} number(s) stored as formatted text, e.g. '{formatted[0]}'")
        other_text = [v for v in text if v not in formatted]
        if numeric and other_text and len(numeric) >= len(other_text):
            examples = ", ".join(f"'{v}'" for v in list(dict.fromkeys(other_text))[:3])
            flags.append(f"{label}: mostly numbers but {len(other_text)} text value(s): {examples}")
        if COUNT_WORDS.search(name) and any(x < 0 for x in numeric):
            flags.append(f"{label}: looks like a count but has {sum(1 for x in numeric if x < 0)} negative value(s)")

        if text and len(numeric) < len(text):
            groups: dict[str, set[str]] = defaultdict(set)
            for v in text:
                groups[re.sub(r"\s+", " ", v).strip().lower()].add(v)
            clashes = [sorted(g) for g in groups.values() if len(g) > 1]
            if clashes:
                shown = "; ".join(" / ".join(f"'{v}'" for v in g) for g in clashes[:3])
                flags.append(f"{label}: {len(clashes)} label(s) differ only in case or spacing: {shown}")
    return flags


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip())
        return 2
    flagged = False
    for arg in argv:
        path = Path(arg)
        flags = check_file(path)
        print(f"{path}: {'no flags' if not flags else f'{len(flags)} flag(s)'}")
        for f in flags:
            print(f"  - {f}")
        flagged = flagged or bool(flags)
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
