# V5 User-Domain Learning Proof Plan

Date: 2026-06-29

## Mission

Prove the user promise:

> A nontechnical user starts with a small model, teaches it a domain through examples, files, corrections, and desired outputs, and gets a model/system that performs better on new work in that domain.

The first user story is an architect:

> "I am an architect. I upload my studio handbook, constraint cards, and approved deliverables. The factory learns my way of working and improves on new concept memos, area schedules, feasibility notes, and presentation PDFs."

## Why GDPval Is Not Enough

GDPval is valuable because it tests economically useful deliverables across occupations. It remains our external anchor.

But GDPval alone is not the mission proof because:

- it is mostly one-shot,
- it does not model a user teaching a domain over time,
- the local slice does not include a clean architect occupation,
- it does not directly evaluate personal style, studio standards, or user-specific validators.

V5 complements GDPval with a frozen user-domain benchmark.

## V5 Assets

Domain pack:

`docs/domain_packs/architect_studio_v1`

Runner:

`scripts/domain_learning_trial.py`

Validator:

`architect_studio_static_v1`

Held-out tasks:

- Rowhouse Arts Annex concept memo
- Riverside Micro-Clinic feasibility memo and area schedule
- Warehouse Coworking Conversion constraint matrix
- Youth Library Wing client presentation

## Learning Layers

V5 measures these lanes:

| lane | user meaning |
|---|---|
| `base` | the small model before learning |
| `source_grounded` | the model using uploaded studio documents |
| `skill_only` | distilled studio instructions/memory |
| `tools_only` | artifact creation without learned weights |
| `adapter_only` | learned weights without tools |
| `adapter_tools` | learned weights plus artifact tools |
| `full` | sources plus skill plus tools |
| `full_with_adapter` | full factory plus learned weights |

## What Counts As Proof

Minimum proof:

- `full` beats `base` on mean domain score.
- `full` wins on at least 3/4 held-out tasks.
- Artifact validation has zero failures.
- Domain validator score improves without meta/refusal language.

Weights proof:

- `adapter_tools` beats `tools_only` by at least +0.05 mean.
- `full_with_adapter` beats `full` by at least +0.05 mean.
- No held-out task has a large regression.

User proof:

- The output uses the studio's domain vocabulary correctly.
- It follows requested deliverable formats.
- It cites the user's source documents.
- It names risks and next decisions.
- It avoids generic AI/refusal language.

## First Run

Recommended smoke:

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py \
  --make-manifest \
  --manifest docs/runs/domain_architect_studio_v1_manifest_20260629.json

PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py \
  --manifest docs/runs/domain_architect_studio_v1_manifest_20260629.json \
  --out-dir docs/runs/domain_architect_studio_v1_gemma4_v1 \
  --model google/gemma-4-E4B-it \
  --epochs 1 --rank 4 --case-limit 1 --no-resume
```

Then scale to all four held-out tasks and judge manually/with a rubric judge.

## Expected Critiques

- The domain pack is artificial.
- Static validators can over-reward keyword inclusion.
- Architecture quality is more than text compliance.
- Real code/zoning requirements need jurisdiction-specific sources.

Response:

This is a first proof of user-domain learning mechanics, not a licensed architecture benchmark. The next step is to replace artificial constraints with a real user's anonymized work samples and external review.
