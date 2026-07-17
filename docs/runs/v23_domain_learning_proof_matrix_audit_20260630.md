# V23 Domain Learning Proof Matrix Audit

Date: 2026-06-30

Matrix:

`docs/runs/v23_domain_learning_proof_matrix_20260630.json`

Readable report:

`docs/runs/v23_domain_learning_proof_matrix_20260630.md`

## Purpose

V23 consolidates the latest authoritative user-domain runs into one executable
proof matrix. The goal is to separate the user-visible improvement from the
mechanism that produced it:

- base model only,
- source grounding,
- prompt/domain skill,
- tools,
- repair and selection,
- constrained verifier edits,
- LoRA/weights.

This is not a new capability run. It is a measurement and attribution milestone
that prevents us from overstating scattered results.

## Included Runs

| domain | run | cases |
|---|---|---:|
| `architect_studio_v1` | `docs/runs/domain_architect_studio_v1_gemma4_v2_repair` | 4 |
| `analytics_sql_v1` | `docs/runs/domain_analytics_sql_v1_gemma4_v4_mlp_weights` | 4 |
| `member_benefits_v4_noisy_manual` | `docs/runs/domain_member_benefits_v4_noisy_manual_gemma4_v1` | 4 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | `docs/runs/domain_field_ops_v5_adversarial_scanned_pdf_sources_gemma4_v1` | 4 |
| `founder_comms_v2_augmented_style` | `docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair` | 4 |

## Aggregate Result

| metric | value |
|---|---:|
| runs | 5 |
| held-out cases | 20 |
| base mean | 0.358 |
| user-selected mean | 0.952 |
| user-selected delta vs base | +0.595 |
| user-selected wins vs base | 20/20 |
| production-clean runs | 3/5 |
| production-clean cases | 12/20 |
| production-clean delta vs base | +0.642 |
| weights-promoted runs | 0/5 |

## What This Proves

The factory has a strong synthetic user-domain proof that the small local base
model is much weaker than the post-factory user-visible route. The measured
improvement appears across five different domain packs and all 20 frozen
held-out cases.

The production-clean subset is narrower but stronger: member benefits, field
ops with adversarial scanned/OCR sources, and founder-comms constrained repair
all pass strict production selection with zero lead artifact, executable, meta,
or production strict failures.

The matrix also proves that the factory is behaving like a gated learning
system, not a single fine-tune. It can route value through source grounding,
domain skills, artifact tools, extracted decision tools, repair, verifier edits,
and selection while rejecting weights when same-surface controls do not pass.

## Layer Attribution

Source grounding is consistently useful where source lanes exist:

- architect: +0.243 vs base,
- member benefits: +0.297 vs base,
- field ops adversarial OCR: +0.259 vs base,
- founder comms: +0.220 vs base.

Tools alone are not the main explanation:

- architect: +0.020 vs base,
- analytics SQL: +0.099 vs base,
- member benefits: +0.035 vs base,
- field ops adversarial OCR: +0.024 vs base,
- founder comms: +0.006 vs base.

The largest user-visible jumps come from combining layers and then selecting or
repairing the best verified candidate:

- analytics SQL: selection/tool route adds +0.262 over full, but the run remains
  not production-clean because meta/placeholder hardening catches failures.
- member benefits: extracted decision tool and selection add +0.240 over full.
- field ops adversarial OCR: extracted operational-state tool and selection add
  +0.409 over full.
- founder comms: constrained repair and production selection add +0.209 over
  full.

LoRA/weights were exercised but not promoted:

- architect: adapter+tools vs tools -0.067, full+adapter vs selected full -0.013.
- analytics SQL: adapter+tools vs tools -0.025, full+adapter vs selected full
  -0.036.
- member benefits: adapter+tools vs tools +0.016, full+adapter vs selected full
  +0.000.
- field ops adversarial OCR: adapter+tools vs tools -0.026, full+adapter vs
  selected full +0.000.
- founder comms: adapter+tools vs tools +0.057, full+adapter vs selected full
  +0.022.

The strongest weights hint remains founder-comms, but it still fails the strict
same-surface promotion gate and needs blind/human review before any product
claim.

## Critical Caveats

- All five domain packs are synthetic.
- Architect and analytics SQL improve substantially but are not production-clean.
- Analytics SQL in particular remains a useful capability signal but fails the
  current strict system-learning gate because meta/placeholder failures remain.
- Founder-comms is validator-clean after constrained repair, but not
  blind-human-style-certified.
- The matrix does not prove weights-only or weights-positive learning.
- The matrix does not prove real-user-domain generalization.

## Safe Claim After V23

The learning factory has proven synthetic cross-domain system learning: a weak
local base model becomes much stronger after the factory routes across source
grounding, skills, tools, validators, repair, verifier edits, and selection. It
has also proven that the gate can reject LoRA/weights even when the user-visible
system improves.

Unsafe claims:

- The base model itself is reliably stronger after LoRA.
- The system is production-ready across all tested domains.
- The result is proven on real user material.
- Founder-comms style quality is human-certified.

## Next Gate

V24 should add at least one of:

- one anonymized real user domain pack,
- blind human/expert review for founder-comms and architect quality,
- a production-clean rerun for architect and analytics SQL,
- a weights-positive result that passes same-surface controls and human/blind
  review.
