# V21 Founder Comms Fact-Lock Repair and Conflict Hardening Audit

Date: 2026-06-29

## Purpose

V20 showed that founder-comms outputs were semantically better than base but
not production-clean because exact user facts drifted. V21 tests whether a
fact-lock repair prompt can improve open-ended domain reliability, then hardens
the evaluator against false positives where an output contains a required
literal but also contradicts it elsewhere.

## Code and Pack Changes

Repair change:

- Added `fact_lock_repair_guidance` to `scripts/domain_learning_trial.py`.
- Failed literal checks are now promoted into a high-priority repair block:
  copy exact required literals and do not round, recalculate, paraphrase, or
  substitute owners, dates, percentages, counts, or source labels.

Evaluator hardening:

- Added `expected_facts` conflict checks to the generated
  `founder_comms_v2_augmented_style` held-out tasks.
- The checks catch observed wrong alternatives such as `43%`, `47%`, `96.8%`,
  `99.7%`, `June 18`, `11hour`, and `2.2x`.
- Regenerated `docs/domain_packs/founder_comms_v2_augmented_style`.

Tests added:

- `test_repair_prompt_fact_locks_missing_founder_literals`
- `test_founder_comms_validator_rejects_conflicting_fact_values`
- The augmented-pack leakage test now also verifies that conflict checks are
  emitted.

## Run

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v2_factlock_repair`

Manifest:

`docs/runs/domain_founder_comms_v2_augmented_style_v21_factlock_manifest_20260629.json`

Model:

`google/gemma-4-E4B-it`

Recipe:

- Same frozen 4 founder-comms held-out tasks.
- Same 12-example augmented training pack.
- LoRA rank 8, 3 epochs, attention targets.
- Run was revalidated after conflict checks were added.

## Static Result After Conflict Hardening

| lane | mean | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| base | 0.457 | - | - | frozen local model |
| source_grounded | 0.739 | +0.282 | 4 | source guide helps |
| skill_only | 0.685 | +0.228 | 4 | explicit Lantern skill helps |
| tools_only | 0.499 | +0.042 | 2 | artifact tools alone are weak |
| adapter_only | 0.530 | +0.073 | 3 | weights alone modest but not enough |
| adapter_tools | 0.521 | +0.064 | 2 | below weights promotion threshold |
| full_selected | 0.846 | +0.389 | 4 | no-adapter factory still improves |
| full_with_adapter_selected | 0.813 | +0.356 | 4 | adapter path trails no-adapter path |

Domain gate:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v2_factlock_repair/domain_gate.md`

Gate reading:

- System score gate: passed
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 4
- Meta failure tasks: 0
- Full-selected mean delta vs base: +0.389
- Adapter+tools vs tools mean delta: +0.022
- Full+adapter vs full mean delta: -0.033

## Pairwise Semantic Judge

Judge:

`unsloth/gemma-3-12b-it`

Selected factory vs base:

`docs/runs/domain_founder_comms_v2_augmented_style_v21_pairwise_full_selected_vs_base_20260629.summary.md`

| lane | cases | selected wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| full_selected | 4 | 4 | 0 | 0 | 1.000 |

Adapter-selected vs no-adapter selected:

`docs/runs/domain_founder_comms_v2_augmented_style_v21_pairwise_adapter_selected_vs_full_selected_20260629.summary.md`

| lane | cases | adapter wins | no-adapter wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| full_with_adapter_selected | 4 | 0 | 0 | 4 | 0.000 |

## Manual Audit

Fact-lock prompting helped some surface scores:

- Case 001 improved before conflict hardening, but still missed `42%` and
  sometimes contained wrong conversion alternatives.
- Case 002 improved to 0.971 after conflict hardening and mostly failed only on
  `blunt kindness`.

Fact-lock prompting was not sufficient:

- Case 001 wrote `43%` while still needing `42%`.
- Case 003 still wrote `96.8%` instead of `96.4%` and kept `June 18` instead of
  `June 14`.
- Case 004 still produced malformed `2.2x`/`3.0` fragments in one selected
  no-adapter path.
- Some repaired outputs exposed repair-prompt leakage, such as prose fragments
  like `[Required exact literal: 35%]`.

The conflict checks deliberately lowered scores after revalidation. That is the
right outcome: the validator now rejects outputs that include the right token
but also contradict it.

## Contribution Reading

V21 proves a useful negative:

- Prompt-level repair instructions are not enough for production-clean factual
  fidelity in open-ended communication tasks.
- The factory still improves a weak base model: static selected delta is +0.389
  and pairwise selected-vs-base is 4/4.
- The repair/evaluator loop got stricter after manual audit instead of chasing a
  flattering score.
- Weights remain unpromoted. Adapter+tools did not beat tools by the required
  margin, and full+adapter trailed no-adapter full.

Safe product label:

`The system found and rejected fact-drift in a style fine-tune workflow`

Unsafe product label:

`Fact-lock prompting made open-ended founder comms production-ready`

## Tests

Focused proof suite:

`103 passed`

## Verdict

V21 is not a production-quality founder-comms pass. It is an evaluator and
repair-hardening milestone.

The next repair frontier should not be more prompt pressure alone. It should be
a verifier-driven constrained edit path: extract required facts from the prompt,
detect contradictory spans in the draft, rewrite only the conflicting spans, and
revalidate before selection. Human/blind review is still needed before making a
style-quality claim.
