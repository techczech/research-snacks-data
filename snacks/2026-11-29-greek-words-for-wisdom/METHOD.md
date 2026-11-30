---
title: Method and verification for the Greek wisdom analysis
date: 2026-11-29
register: FOR AGENTS
provenance: Saved local API receipts and pinned Aristotle line files
---

# Method

## Count the Aristotle nouns

`code/forms.json` gives the seven noun families and exact accented exceptions. Match complete Greek words, ignoring letter case, normalising Unicode and generally removing diacritics. Require exact accents for selected ambiguous forms. E.g. the genitive plural ἐπιστημῶν differs from the adjective ἐπιστήμων, and γνωμῶν differs from the noun γνώμων. Distinguish νόων, if present, from the participle νοῶν. Match νῷ with its iota subscript to avoid the dual pronoun νώ. The raw spellings are inspected with their contexts. A finite form list does not guarantee complete dialect or orthographic recall.

Use the printed lines in order and join clear terminal hyphenation. Strip inline editorial brackets while retaining their content and strip editorial line markers. Exclude rows marked as headings. Count only Greek letter sequences as words and record exact source file hashes. Treat single Greek letters as words, including syllogistic variables. Prior and Posterior Analytics share a text. Stop Prior Analytics at 70b and start Posterior Analytics at 71a. Exclude Porphyry’s *Isagoge*. Include the two separate Aristotle-attributed XML texts with their manifest’s spurious mark. Use manifest authenticity tags and take the aggregate across the 30 unmarked works. This aggregate records the reader’s classification and involves no independent authenticity judgement.

Bywater’s *Nicomachean Ethics* VI is 1138b18 through 1145a11 inclusive. Score within-work five-word windows. A pair is one collocate token at one neighbouring position for one target hit. Ignore a small set of frequent grammatical forms and single-letter tokens for collocates. Combine target noun forms. Keep the other collocates as accent-folded forms, not morphologically analysed lemmata. Scores use 14 + log2(2 × pair count / (target and collocate frequencies summed)). Because multiple neighbour hits can occur in a window, the score is described as logDice-style. Record the top 18 over minimum 3 pairs in Book VI, or 5 pairs across the unmarked works.

## Query Sketch Engine

Use completed read-only `view` CQL counts with `asyn=0`; require `finished=1` and cross-check `fullsize` and `collx` totals. The first asynchronous Modern Greek requests reported partially built concordances. The complete query counts superseded them. See [provider API documentation](https://www.sketchengine.eu/documentation/methods-documentation/).

- elTenTen19 counts six exact TreeTagger lemma strings. For the μῆτις comparator, a separate lowercased spelling query covers the nine listed variants. The diagnostic `wsketch` lemma is μήτις-n. Its counts describe that tagger lemma, distinct from the broad surface search. The learned φρόνησις spelling count is a separate probe that can overlap with modern φρόνηση. Use corpus word count as the rate denominator.
- Greek Drama runs each Ancient Greek inventory as a lowercased regex on surface forms. Compact shared prefixes to fit the HTTP length limit. Read the very small φρόνησις, ἐπιστήμη and μῆτις sets. One broad φρονήσει hit is the future verb in *Ecclesiazusae*. Omit that form in the final Drama query. Requiring accents rejects the negative μήτιν from *Trachiniae*. Add the Attic μῆτις inflections from the intermediate lexicon. One of the five final μῆτις matches is a disputed reading, capitalised Μήτιδος in *Suppliants* 61.
- In `collx`, use ±5 corpus positions with `lemma` for elTenTen19 and `lc` for Greek Drama. Minimum window and corpus counts are 3 (web) or 2 (drama). Save logDice and the first 25 rows.
- In `wsketch`, use `lpos=-n`, `maxitems=12` and `minfreq=3` (web) or 2 (drama). This uses the hosted Greek INTERA sketch grammar. Meaning analyses rely on read passages, especially where Ancient Greek forms or name fragments give unreliable annotation.
- Ask for a random 25-line sample via `r25` per Modern Greek query. Read every saved line and code its evident use or an error. One agent coded the 175 lines. `data/web-reading-totals.csv` gives the aggregate judgements and `data/sketch-receipts.csv` records the sample requests and response hashes. Raw contexts and individual judgements remain private.

## Verification

The count program checks that the five expected nouns occur together in the Book VI list and that the Book VI and rest-of-book counts reconcile. Audit the broad hits for φρονήσει/φρονήσεις in Aristotle by context and inspect the accented alternatives and unmatched stems. Retain both the broad and final query receipts locally. `uv run check.py 2026-11-29-greek-words-for-wisdom` independently re-executes the pinned Aristotle count and compares the four expected CSVs. For hosted corpora it checks the saved snapshot, rather than silently substituting a fresh run. The Greek Drama and elTenTen19 copyright and query limits preclude redistributing the full response cache.

The page reports corpus matches. Corpora from different periods and genres cannot establish which part of a difference is historical change.
