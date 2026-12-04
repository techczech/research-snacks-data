---
title: NLM Dataset Catalog scouting: lab work and patient interviews
date: 2026-12-04
source: https://datasetcatalog.nlm.nih.gov/ (public search endpoint POST https://xvonuqz0ik.execute-api.us-east-1.amazonaws.com/prod/search, body {"query","page","size","sort":"rel","filters":{}})
method: 24 keyword queries (query.py), top 25 hits each (search-hits.json); 19 candidates checked against Figshare/Zenodo APIs for licence and files (checked-candidates.json)
status: scouting only; no files downloaded, no transcripts read
---

Catalogue size on 4 Dec 2026: 3,366,513 records, mostly Figshare (2.4M) and Zenodo (0.56M), then Mendeley Data, Dataverses, ClinicalTrials.gov, Dryad, Vivli, dbGaP.

Lab work: no meeting recordings or videos of lab work found. Usable: open ELNs (Todd group library, UCL RDR 29046848, 562 MB, CC BY; Melechov PhD ELN Open Source Mycetoma, UCL RDR 28360370, 506 MB, CC BY); interview transcripts with scientists (ocean modelling, Zenodo, CC BY; 7 German interviews on research metadata, Zenodo, CC BY); Blood Fusion orchid-lab notebook scans (Zenodo, CC BY-NC-ND, artistic project).

Patient interviews with open transcripts: endometriosis (Figshare 25867030, 14 docx); IPF coping (Zenodo, one PDF, CC BY); rare-disease patients US, 21 transcripts (Sheffield ORDA 29503808, description says CC BY-NC, metadata says CC BY); PANACEA heart-failure caregivers (Figshare 10317692, 8 docx); older male carers Portugal (Figshare 29487878, 3 docx); clinicians South Africa (Pretoria 24613593, CC BY); Chinese diabetes telemedicine dialogues, 19,000 threads (Zenodo, CC BY). Not checked: Reproductive Bodylore (OU ORDO 26197199, 46 interviews), haemophilia transition (Newcastle 16918357).
Excluded: PCC Patient Consultation Corpus (simulated, restricted); AntEngage empathy conversations (AI-generated).
