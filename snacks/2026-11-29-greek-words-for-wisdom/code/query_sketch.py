"""Read-only Sketch Engine retrieval. Keep raw JSON and licensed concordances private."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
TERMS = json.loads((ROOT / "code/forms.json").read_text())
CORPORA = {"web": "preloaded/eltenten19_tt3", "drama": "preloaded/drama_el"}
BASE_URL = "https://api.sketchengine.eu/bonito/run.cgi/"


def fold(text):
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if not unicodedata.combining(c)).casefold()


def surface_pattern(forms):
    """Match spellings with and without Greek diacritics, compacting shared prefixes."""
    forms = sorted({fold(form) for form in forms})
    alphabet = [chr(value) for lo, hi in [(0x370, 0x400), (0x1F00, 0x2000)]
                for value in range(lo, hi) if chr(value).islower()]
    alternatives = {}
    for letter in set("".join(forms)):
        equivalents = sorted({c for c in alphabet if fold(c) == letter} | {letter})
        alternatives[letter] = equivalents[0] if len(equivalents) == 1 else "[" + "".join(equivalents) + "]"

    def emit(suffixes):
        branches = {}
        for suffix in suffixes:
            if suffix:
                branches.setdefault(suffix[0], []).append(suffix[1:])
        options = [alternatives[letter] + emit(rest) for letter, rest in branches.items()]
        if not options:
            return ""
        if "" in suffixes:
            return "(" + "|".join(options) + ")?"
        return "(" + "|".join(options) + ")" if len(options) > 1 else options[0]

    return emit(forms)


def get(endpoint, params, destination):
    if destination.exists():
        return
    query = urlencode({**params, "format": "json"}, doseq=True)
    headers = {"Accept": "application/json",
               "Authorization": "Bearer " + os.environ["SKETCH_ENGINE_API_KEY"]}
    start = datetime.now(timezone.utc).isoformat()
    request = Request(BASE_URL + endpoint + "?" + query, headers=headers)
    try:
        with urlopen(request, timeout=35) as response:
            raw = response.read()
            status = response.status
    except HTTPError as error:
        status = error.code
        raw = error.read()
    except (URLError, TimeoutError) as error:
        status = None
        raw = json.dumps({"error": type(error).__name__}).encode()
    try:
        payload = json.loads(raw)
    except (UnicodeError, ValueError):
        payload = {"error": "Non-JSON response"}
    if not isinstance(payload, dict):
        payload = {"error": "Unexpected response shape"}
    receipt = {"at_utc": start, "endpoint": endpoint, "parameters": params, "status": status,
               "response_sha256": hashlib.sha256(raw).hexdigest(), "response": payload}
    destination.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(destination.stem, status, payload.get("error"), payload.get("concsize"),
          payload.get("freq"), len(payload.get("Items", [])), len(payload.get("Gramrels", [])),
          flush=True)
    time.sleep(1.2)
    if status in {401, 403, 429}:
        raise SystemExit("Sketch Engine returned " + str(status))


def queries(group, phase):
    corp = CORPORA[group]
    web = group == "web"
    base = {"corpname": corp}
    if phase == "counts":
        yield "info", "corp_info", base
    for key, item in TERMS.items():
        target = item["modern"]
        forms = item["forms"].split()
        if web and key != "metis":
            cql = f'[lemma="{target}"]'
        elif web:
            cql = '[lc="μήτις|μῆτις|μήτιν|μῆτιν|μήτιος|μῆτιος|μητις|μητιν|μητιος"]'
        else:
            # One broad hit for φρονήσει in this drama build is the future verb.
            # The two confirmed noun hits are φρόνησιν. Keep the broader query
            # available in the first-pass receipts.
            if key == "phronesis":
                forms.remove("φρονησει")
            pattern = "|".join([surface_pattern(forms), *item.get("accented_forms", "").split()]).rstrip("|")
            cql = f'[lc="{pattern}"]'
        if phase == "counts":
            params = {**base, "q": "q" + cql, "pagesize": 1, "asyn": 0, "attrs": "word,lemma,tag",
                      "refs": "doc.website" if web else "doc.title"}
            yield f"count-{key}", "view", params
        elif phase == "samples":
            params = {**base, "q": ["q" + cql, "r25"] if web else ["q" + cql, "r15"],
                      "pagesize": 25 if web else 15, "asyn": 0, "attrs": "word,lemma,tag",
                      "refs": "doc.url" if web else "doc.title,doc.author", "viewmode": "sen"}
            yield f"sample-{key}", "view", params
        elif phase == "profiles":
            yield f"sketch-{key}", "wsketch", {
                **base, "lemma": target if web else item["ancient"], "lpos": "-n",
                "maxitems": 12, "minfreq": 3 if web else 2}
        elif phase == "collocates":
            yield f"colloc-{key}", "collx", {
                **base, "q": "q" + cql, "cattr": "lemma" if web else "lc", "cfromw": -5,
                "ctow": 5, "cminfreq": 3 if web else 2, "cminbgr": 3 if web else 2,
                "cmaxitems": 25, "csortfn": "d"}
    if web and phase == "counts":
        for label, cql in {
                "phronesis-learned": '[lc="φρόνησις|φρόνησιν|φρονήσεως|φρονήσει|φρόνησίν"]',
                "sophia-capital-lemma": '[lemma="Σοφία"]',
                "metis-exact-sketch-lemma": '[lemma="μήτις"]',
                "sophia-noun": '[lemma="σοφία" & tag="NoCm.*"]'
        }.items():
            yield f"count-{label}", "view", {**base, "q": "q" + cql, "pagesize": 1, "asyn": 0,
                                             "attrs": "word,lemma,tag", "refs": "doc.website"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("counts", "samples", "profiles", "collocates", "all"))
    p.add_argument("--group", choices=CORPORA)
    p.add_argument("--raw-dir", type=Path, default=ROOT / "private/sketch-engine-final")
    a = p.parse_args()
    phases = ("counts", "samples", "profiles", "collocates") if a.phase == "all" else (a.phase,)
    raw = a.raw_dir
    raw.mkdir(parents=True, exist_ok=True)
    for phase in phases:
        for group in [a.group] if a.group else CORPORA:
            for label, endpoint, parameters in queries(group, phase):
                get(endpoint, parameters, raw / f"{group}-{label}.json")


if __name__ == "__main__":
    main()
