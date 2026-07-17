# V25 Architect Constrained Production Selection Audit

Date: 2026-06-30

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v3_constrained_production_selection`

Gate:

`docs/runs/domain_architect_studio_v1_gemma4_v3_constrained_production_selection/domain_gate.json`

Updated matrix:

`docs/runs/v25_domain_learning_proof_matrix_20260630.json`

Readable matrix:

`docs/runs/v25_domain_learning_proof_matrix_20260630.md`

## Purpose

V25 targets the final non-production-clean synthetic domain from V24:
`architect_studio_v1`. The goal is to make the architect user-visible output
strict-clean without hiding a checklist-style repair or promoting weights.

## What Changed

- Added architect constrained completion repair inside
  `constrained_fact_repair_deliverable`.
- Corrected the rowhouse parcel conflict from `28 ft ... by 97 ft` to the
  source-backed `24 ft by 92 ft`.
- Inserted missing architect requirements into normal client sections such as
  `Program Fit`, `Site Logic`, `Material Palette`, and `Decisions Needed`,
  instead of leaving a visible verifier checklist.
- Hardened the architect evaluator after manual review caught false positives:
  - micro-clinic `4 x 120 NSF = 4,800 NSF`,
  - youth library `Reading Room | 1,000`,
  - youth library `Story Room | 500`.
- Preserved selection attribution: architect production output traces to
  `full_constrained_repaired`.

## Architect Result

| metric | value |
|---|---:|
| cases | 4 |
| base mean | 0.410 |
| production-selected mean | 1.000 |
| production delta vs base | +0.590 |
| wins vs base | 4/4 |
| artifact failure tasks | 0 |
| executable failure tasks | 0 |
| strict domain failure tasks | 0 |
| production strict failure tasks | 0 |
| meta failure tasks | 0 |
| production quality gate | passed |
| weights gate | failed |

## Updated Cross-Domain Matrix

| metric | V24 | V25 |
|---|---:|---:|
| runs | 5 | 5 |
| held-out cases | 20 | 20 |
| base mean | 0.358 | 0.359 |
| user-selected mean | 0.957 | 1.000 |
| user-selected delta vs base | +0.599 | +0.641 |
| user-selected wins vs base | 20/20 | 20/20 |
| production-clean runs | 4/5 | 5/5 |
| production-clean cases | 16/20 | 20/20 |
| weights-promoted runs | 0/5 | 0/5 |

## Layer Attribution

The V25 matrix attributes the user-visible selected route as:

- architect: `full_constrained_repaired` on 4/4 cases,
- analytics SQL: `full_sql_tool` on 4/4 cases,
- member benefits: `full_extracted_decision_tool` on 4/4 cases,
- field ops adversarial OCR: `full_extracted_decision_tool` on 4/4 cases,
- founder comms: `full_selected` on 2/4 and `full_with_adapter_selected` on
  2/4 cases.

Weights remain rejected:

- weights-promoted runs: 0/5,
- architect adapter+tools vs tools: -0.064,
- architect full+adapter vs full: +0.000.

Focused verification suite: 111 passed.

## What This Proves

V25 proves the strongest synthetic system-level result so far: across the latest
five user-domain packs and 20 frozen held-out cases, the weak local base is
materially weaker than the factory-selected user route, and every current
synthetic case is strict production-clean under the local validators after
manual false-positive hardening.

It also proves the learning system can turn manual critique into evaluator and
repair changes: the architect claim was not accepted after the first static
pass; contradictory area numbers were found, validator checks were added, and
the run was revalidated under the harder evaluator.

## What This Does Not Prove

- It does not prove real-user-domain generalization.
- It does not prove human/expert architectural quality.
- It does not prove broad design reasoning beyond these synthetic packs.
- It does not prove weights-only or weights-positive learning.
- The architect repair is validator-driven constrained completion, not evidence
  that the base model internalized architectural judgment.

## Safe Claim After V25

The learning factory has a complete synthetic production-clean system proof
across five domains: a weak local base model becomes much stronger after source
grounding, skills, tools, executable validators, constrained repair, and
selection. The system can also reject LoRA/weights while still improving the
user-visible route.

Unsafe claims:

- The weights learned the domains.
- The factory is proven on real user material.
- Expert humans would prefer every repaired architect/founder output.
- The current validators cover all semantic quality and factual errors.

## Next Gate

The proof now needs a non-synthetic milestone:

- anonymized real user domain material, or
- blind human/expert review, or
- a weights-positive result that passes same-surface controls and human/blind
  review.
