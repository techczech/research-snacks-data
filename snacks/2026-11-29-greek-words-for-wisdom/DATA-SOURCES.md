---
title: Greek wisdom corpus sources and rights
date: 2026-11-29
register: FOR AGENTS
provenance: Provider pages, licences and manifests checked 29 November 2026
---

# Sources and rights

## Aristotle Parallel Reader

[Commit 19ac26c00348b4dd38f295add7d30cd3cb80fb99](https://github.com/johnhboyer-sys/aristotle-reader/tree/19ac26c00348b4dd38f295add7d30cd3cb80fb99). The [line-folder notice](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/corpus/greek/README.md#licence) states verbatim:

> These files are released under CC0 1.0 Universal
> (https://creativecommons.org/publicdomain/zero/1.0/). The texts are
> ancient; the files add no claim of their own.

The repository’s [MIT licence](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/LICENSE) covers the software and its documentation. The Greek source is a collection of distinct editions. The [project README](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/README.md) identifies TLG and Diogenes as the main export route. The line-folder notice does not establish the rights status of every underlying editorial addition. [Per-work source hashes and editions](data/aristotle-sources.csv) are available.

- The [Ethics manifest](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/manifests/EN.yaml) identifies Bywater’s 1894 edition. The [Political](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/manifests/Pol.yaml) and [Posterior Analytics](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/manifests/APo.yaml) manifests distinguish their TLG text from Perseus and First1KGreek chapter alignments.
- [De Plantis](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/sources/plant-greek/bekker-lines.xml) states CC BY-SA 4.0 in the XML header. It identifies First1KGreek/Open Greek and Latin, `tlg0086.tlg039.1st1K-grc1`, Bekker Oxford 1837, relined to Bekker Berlin 1831.
- The [Rhetorica ad Alexandrum](https://github.com/johnhboyer-sys/aristotle-reader/blob/19ac26c00348b4dd38f295add7d30cd3cb80fb99/manifests/RhetAl.yaml) manifest identifies TLG 0547.001, Fuhrmann 1966, relined to Bekker Berlin 1831. The XML header identifies the source and has no separate explicit licence statement. The [reader's attribution page](https://aristotle.johnhboyer.com/attribution/) lists this work under its public-domain Greek texts. The folder's CC0 notice addresses files in `corpus/greek/`.

Local analysis uses the openly accessible pinned files. The public concordance adds short Ancient Greek passages and excerpts from published English translations. Each English row names the translator and links to the source and its licence. The package shares no complete edition or copy of the raw TLG database.

## Sketch Engine

The [service terms](https://www.sketchengine.eu/terms-of-use/) apply to hosted access. The public elTenTen19 files contain queries, receipts, aggregate frequencies, collocates and sample totals. The provider’s published terms and corpus page give no express public redistribution permission for the short web contexts. The private samples and row-level downloads are excluded. Use your own access to rerun the requests. [elTenTen corpus description](https://www.sketchengine.eu/eltenten-greek-corpus/).

- [Greek Web 2019 (elTenTen19)](https://www.sketchengine.eu/eltenten-greek-corpus/), version 1, May 2022, build `preloaded/eltenten19_tt3`. Provider citation for the TenTen family: “Jakubíček, M., Kilgarriff, A., Kovář, V., Rychlý, P., & Suchomel, V. (2013, July). The TenTen corpus family. In 7th International Corpus Linguistics Conference CL (pp. 125-127).”
- [Greek Drama Corpus](https://www.sketchengine.eu/dracor-drama-corpora/), build `preloaded/drama_el`, compiled 14 November 2023. [DraCor’s catalogue](https://dracor.org/doc/corpora) identifies the Perseus compilation as CC BY-SA 3.0 US, with Menander’s *Dyskolos* sourced separately from Wikisource under CC BY-SA 3.0. The current DraCor web corpus is a different snapshot. DraCor’s preferred citation: “Fischer, Frank, et al. (2019). Programmable Corpora: Introducing DraCor, an Infrastructure for the Research on European Drama. In Proceedings of DH2019: “Complexities”, Utrecht University, doi:10.5281/zenodo.4284002.” The study shares no extracted plays.

## Concordance translations and glosses

The English excerpts retain their source terms. For Perseus texts carried by the [Aristotle Reader](https://aristotle.johnhboyer.com/attribution/), the TEI licence clause reads “Available under a Creative Commons Attribution-ShareAlike 4.0 International License”. The [Greek Drama Reader](https://greekdrama.johnhboyer.com/attribution/) supplies the source and licence for each edition. Other historical English editions are public domain. The [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) terms follow licensed excerpts into the JSON, concordance and CSVs. The Greek drama excerpts retain their DraCor source terms. The study added excerpt boundaries, highlights, alignment judgements and optional AI lexical glosses. The glosses draw on the [Source Library lemma table](https://doi.org/10.5281/zenodo.21884913) and [Söderholm’s LSJ-based dictionary](https://doi.org/10.5281/zenodo.15251724).

English collocations from the [British National Corpus](https://www.natcorp.ox.ac.uk/) are aggregate counts and scores. No BNC concordance text is distributed.

## Original claim and dictionary checks

[Lukeš, Dominik (2020). Potemkin wisdoms, phronesis and Pixar: How wise sayings protect us from meaning. Metaphor Hacker.](https://metaphorhacker.net/2020/01/potemkin-wisdoms-phronesis-and-pixar-how-wise-sayings-protect-us-from-meaning/)

Centre for the Greek Language, [Dictionary of Standard Modern Greek](https://www.greek-language.gr/greekLang/modern_greek/tools/lexica/triantafyllides/) for modern φρόνηση and σοφία. [Liddell and Scott intermediate lexicon](https://www.greek-language.gr/digitalResources/ancient_greek/tools/liddel-scott/) for ancient νόος and μῆτις. The dictionaries support senses and inflection decisions. They do not supply corpus counts.
