# V16 Domain Pairwise Semantic Judge Audit

Date: 2026-06-29

## Purpose

V16 adds an independent semantic/professional judging view for user-domain
learning runs. Static validators are good at exact facts, artifacts, JSON rows,
and meta language, but they do not fully judge professional usefulness. This
audit uses a separate 12B judge model in dual-order pairwise mode to compare the
selected factory answer against the base answer.

The judge is position-debiased:

- order 1: selected factory as A, base as B,
- order 2: base as A, selected factory as B,
- any order disagreement is demoted to tie.

## Judge

Judge model:

`unsloth/gemma-3-12b-it`

Script:

`scripts/domain_learning_pairwise.py`

The script stores raw judge prompts and responses for both orders in the JSONL
records.

## Runs Judged

### Scanned/OCR Field Ops

Source run:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_gemma4_v1`

Pairwise records:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_pairwise_full_selected_vs_base_20260629.jsonl`

Summary:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_pairwise_full_selected_vs_base_20260629.summary.md`

Result:

| lane | n | selected wins | base wins | ties | win fraction | agreement |
|---|---:|---:|---:|---:|---:|---:|
| `full_selected` | 4 | 4 | 0 | 0 | 1.000 | 1.000 |

### Architect Studio

Source run:

`docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

Pairwise records:

`docs/runs/domain_architect_studio_v1_pairwise_full_selected_vs_base_20260629.jsonl`

Summary:

`docs/runs/domain_architect_studio_v1_pairwise_full_selected_vs_base_20260629.summary.md`

Result:

| lane | n | selected wins | base wins | ties | win fraction | agreement |
|---|---:|---:|---:|---:|---:|---:|
| `full_selected` | 4 | 4 | 0 | 0 | 1.000 | 1.000 |

## Combined Result

- Judged cases: 8
- Selected factory wins: 8
- Base wins: 0
- Ties: 0
- Position agreement: 8/8

## Interpretation

V16 corroborates the core system-learning claim with an independent semantic
judge: on two document-heavy domains, the selected factory output is preferred
over the weak base output in every held-out case.

This is especially useful for architecture, where the static validator still
fails production quality. The pairwise judge says the selected factory output is
semantically better than base, but the strict validator still says it is not
production-ready. Both facts should stand.

## What This Proves

- The factory improvement is visible to an independent 12B pairwise judge, not
  only to static validators.
- Dual-order judging showed no position flips in these 8 cases.
- The selected lane is consistently preferred over base in both:
  - a production-passing executable OCR field-ops domain,
  - a production-failing but semantically improved architecture domain.

## What This Does Not Prove

- This is not human expert grading.
- The judge is still a local model, not an official GDPval evaluator.
- It does not make architecture production-ready; static production quality
  still fails there.
- It does not promote LoRA/weights.
- It does not prove real-user material.

## Next Gate

- Add real or anonymized user material.
- Add human or blind expert review for one domain.
- Add adversarial OCR/noisy scans.
- Continue keeping LoRA behind a promotion gate.
