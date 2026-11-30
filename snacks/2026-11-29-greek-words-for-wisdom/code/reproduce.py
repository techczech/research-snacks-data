"""Recount the pinned Aristotle reader and check the reported Sketch Engine snapshot."""
import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
REVISION = "19ac26c00348b4dd38f295add7d30cd3cb80fb99"
REPO = "https://github.com/johnhboyer-sys/aristotle-reader.git"


def run(*args):
    subprocess.run(args, check=True)


def checkout_to(reader):
    reader.mkdir()
    run("git", "-C", str(reader), "init", "-q")
    run("git", "-C", str(reader), "remote", "add", "origin", REPO)
    run("git", "-C", str(reader), "sparse-checkout", "set", "corpus/greek", "manifests",
        "sources/plant-greek", "sources/rhetal-greek")
    run("git", "-C", str(reader), "fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", REVISION)
    run("git", "-C", str(reader), "checkout", "--quiet", "--detach", "FETCH_HEAD")


def reproduce(destination, reader):
    run(sys.executable, "-I", str(ROOT / "code/count_aristotle.py"), str(reader), "--out", str(destination))
    with (ROOT / "data/sketch-counts.csv").open() as stream:
        queries = list(csv.DictReader(stream))
    assert len(queries) == 18
    assert len({(r["group"], r["term"]) for r in queries}) == 18
    for row in queries:
        rate = int(row["matches"]) * 1_000_000 / int(row["corpus_words"])
        assert abs(rate - float(row["per_million_words"])) < .000051
    shutil.copyfile(ROOT / "data/sketch-counts.csv", destination / "sketch-counts.csv")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    cached = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "private/aristotle-reader"
    if cached.is_dir():
        reproduce(out, cached)
    else:
        with tempfile.TemporaryDirectory(prefix="aristotle-reader-", dir=out) as folder:
            reader = Path(folder) / "upstream"
            checkout_to(reader)
            reproduce(out, reader)
