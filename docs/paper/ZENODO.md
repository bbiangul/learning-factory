# Zenodo upload guide (v1)

Zenodo (zenodo.org, run by CERN) gives the paper a permanent DOI immediately —
no endorsement, no review. Upload takes ~10 minutes. This file contains the
exact values to paste into each form field.

## Files to upload (2)

1. `PAPER_SUBMISSION.pdf` — the manuscript (this directory)
2. `learning_factory_supplementary_v1.zip` — evidence package (paper of
   record, manuscript source, REPRODUCE.md, freeze history, audit reports and
   pre-registrations from `docs/paper/supplementary/`)

## Steps

1. Go to zenodo.org → Sign up (email or GitHub login) → "New upload".
2. Drag both files in.
3. Fill the form with the metadata below.
4. Publish. **The DOI is permanent — the files cannot be replaced after
   publishing (only new versions added), so check the PDF once more first.**

## Metadata (copy-paste)

| Field | Value |
|---|---|
| Resource type | Publication → Preprint |
| Title | The Learning Factory: Verified, Attributable Learning for Weak Local Language Models |
| Publication date | (today) |
| Creator | Biangulo, Bruno Cezario Santos |
| Affiliation | Independent Researcher |
| Description | (paste the Abstract from PAPER_SUBMISSION.md, "Frontier language models improve inside frontier labs…" through "…retrieval-based alternatives.") |
| License | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| Keywords | large language models; self-improving systems; weight internalization; LoRA; retrieval-augmented generation; evaluation; local models; continual learning; honest evaluation |
| Language | English |
| Version | 1.0 |

Notes on choices:
- **CC BY 4.0** is the standard open license for papers (the repo's MIT
  license covers the *code*; the paper text gets its own license and CC BY is
  what arXiv/journals expect for open papers).
- **Related identifiers**: once the GitHub repository is public, edit the
  Zenodo record and add its URL as "is supplemented by". The repo is
  currently local-only, which is why the supplementary zip carries the key
  evidence documents directly.
- When the paper later lands on arXiv, add the arXiv ID to this record as an
  alternate identifier ("is identical to").

## After publishing

Zenodo shows a DOI like `10.5281/zenodo.XXXXXXX`. Cite the paper as:

> Biangulo, B. C. S. (2026). The Learning Factory: Verified, Attributable
> Learning for Weak Local Language Models. Zenodo.
> https://doi.org/10.5281/zenodo.XXXXXXX

Add that DOI badge/line to the repository README when it goes public.
