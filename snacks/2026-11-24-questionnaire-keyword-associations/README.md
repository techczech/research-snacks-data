---
title: Questionnaire keyword associations — approved first-pass workspace
date: 2026-11-24
register: FOR AGENTS
status: local-private-preview-only
provenance: Approved Research Snacks brief; first group authorised on 24 November 2026.
---

Only the industriousness/hard-work group has been run. This folder is a local working package, not a published Research Snack or an open-data release. The source scripts can be reviewed separately; all corpus responses, passage records, provisional readings, preview sources and usage are in the Git-ignored `private/2026-11-24-first-pass/` directory. Do not force-add that directory or push this study before the author's review and a separate source-sharing decision.

The approved sample has Czech, Slovak, Polish and German, one questionnaire noun and one hard-work phrase in each language. Responsibility and duty/obligation remain future work after this first slice is inspectable. Official EU translations, TIMSS, more distant languages and consistency across waves remain possible later investigations.

Local evidence reconstruction uses saved responses, not a fresh random draw:

```sh
python3 -I code/normalise_first_pass.py
python3 -I code/check_first_pass.py
node code/build_preview.mjs /path/to/research-snacks
```

Run from this snack folder, except the Python scripts resolve their data location relative to themselves. The renderer uses the existing site checkout's pinned `micromark`, GFM, YAML and LinkeDOM packages; no new installation is needed. Open the packaged `private/2026-11-24-first-pass/preview-questionnaire-keywords.html`. The adjacent `.md` is canonical authored content; the CSS and build code are separate. The `.site.html` is the normal rendering with a relative CSS reference. The packaged HTML needs no runtime network access.

Fresh retrieval uses `code/query_first_pass.py` through the existing secrets manager, injecting only the selected Sketch Engine credential into that process as `SKETCH_ENGINE_API_KEY`. Never store a credential or use a shared-project environment dump. Existing responses are not overwritten. A repeated random draw need not return the same passages.

The complete 240-row provisional reading ledger is `private/2026-11-24-first-pass/readings.tsv`. Each ID joins exactly one saved passage with original URL, token position, corpus candidate and response hash. The preview's 20 examples are a selection for inspection, not another random sample. Source-wording checks belong to the site's existing `research/2026-11-24-translation-consistency/` scoping record.
