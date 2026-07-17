# GDPval Batch Diagnostic

Date: 2026-06-27
Model: `google/gemma-4-E4B-it`
Judge: `unsloth/gemma-3-12b-it`

## Why This Run Exists

The first two GDPval proof cases showed a positive local signal, but they were
too narrow to rule out overfit. This diagnostic batch started the broader
anti-overfit plan: freeze held-out cases, split lanes, and judge whether
weights-only and full-factory behavior actually improve.

## New Harness

- Frozen 12-case manifest:
  `docs/runs/gdpval_batch_manifest_20260627.json`
- Clean next-eval manifest excluding today's diagnostic occupations:
  `docs/runs/gdpval_batch_manifest_20260627_clean_v2.json`
- Batch lane runner:
  `scripts/gdpval_factory_batch.py`
- Batch lane judge:
  `scripts/gdpval_factory_batch_judge.py`

Lanes:

- `base`: raw model.
- `skill_only`: prompt skill only.
- `adapter_only`: LoRA adapter only; this is the weights-only check.
- `retrieval_only`: answer-time grounding only.
- `adapter_retrieval`: adapter plus grounding.
- `full`: adapter, grounding, skill text, and requested file artifacts.

## Diagnostic Results

Critical lanes judged so far: `base`, `adapter_only`, `full`.

| Shard | Cases | Base judge | Adapter-only judge | Full judge | Adapter delta | Full delta |
|---|---:|---:|---:|---:|---:|---:|
| Concierges | 2 | 0.456 | 0.205 | 0.297 | -0.251 | -0.159 |
| Financial and Investment Analysts | 2 | 0.309 | 0.257 | 0.334 | -0.052 | +0.025 |
| Combined diagnostic | 4 | 0.383 | 0.231 | 0.316 | -0.152 | -0.067 |

Case-level 12B judge deltas:

| Occupation | Task | Adapter delta | Full delta |
|---|---|---:|---:|
| Concierges | `f5d428fd-b38e-41f0-8783-35423dab80f6` | -0.094 | -0.094 |
| Concierges | `fccaa4a1-1c39-49ac-b701-55361a19966b` | -0.407 | -0.222 |
| Financial and Investment Analysts | `c7d83f01-2874-4876-b7fd-52582ec99e1a` | -0.132 | -0.132 |
| Financial and Investment Analysts | `e21cd746-404d-4602-b9d2-01d2812c5b87` | +0.026 | +0.180 |

## What We Learned

- The broad-batch evidence does not yet prove robust learning.
- The current LoRA recipe is not a reliable weights-only improvement path. It
  was negative on three of four diagnostic cases and only slightly positive on
  one Financial Analyst case.
- The full system can improve structural artifact checks after creating real
  PDF/PPTX/DOCX files, but the 12B rubric judge still prefers the base output on
  most diagnostic cases.
- The first Concierge shard exposed a real tool mismatch: the full lane created
  `.docx` while the tasks requested PDFs. The harness now creates PDF, DOCX,
  XLSX, and PPTX artifacts according to the prompt.
- The model still tends to include "I cannot create a PDF/file" meta-commentary.
  The generic artifact skill was tightened after this diagnostic finding.

## Status

These four cases are now dev/diagnostic evidence, not final proof cases. The
clean proof target is `docs/runs/gdpval_batch_manifest_20260627_clean_v2.json`.
No promotion claim should be made until that clean manifest is run without
per-case repairs.

## Next Steps

1. Use the automatic artifact validator in clean evaluation:
   no refusal/meta-commentary, requested file exists, and required artifact type
   matches the prompt.
2. Improve adapter training before the clean run:
   use the stricter artifact skill during sibling distillation, test more
   siblings, and compare attention-only LoRA with attention+MLP LoRA.
3. Run the clean 12-case manifest with at least `base`, `adapter_only`, and
   `full`, then judge all critical lanes with the 12B rubric judge.
4. Only after a positive clean run, integrate the same gates into
   `Engine.learn()` promotion and rollback.
