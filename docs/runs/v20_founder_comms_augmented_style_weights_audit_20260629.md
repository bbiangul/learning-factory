# V20 Founder Comms Augmented Style Weights Audit

Date: 2026-06-29

## Purpose

V18 found a weak semantic hint that LoRA might improve open-ended founder
communication style, even though strict static gates rejected weights
promotion. V20 tests that hypothesis with a cleaner and larger synthetic style
training pack.

The question is narrow:

Can a real LoRA adapter trained on more diverse Lantern Brief examples add
user-visible value beyond the no-adapter factory path?

## Pack

Pack:

`docs/domain_packs/founder_comms_v2_augmented_style`

Builder:

`scripts/make_founder_comms_augmented_pack.py`

Source pack:

`docs/domain_packs/founder_comms_v1`

Design:

- Held-out tasks are copied from V1 and remain frozen.
- Training examples are 12 synthetic Lantern Brief rows.
- V1 training rows are not copied, because manual review found overlapping
  held-out owner names in that older small training set.
- A regression test now checks the generated V2 training rows for held-out
  owner names, dates, and distinctive facts.

Leakage check:

- Exact held-out tokens scan: clean.
- Broad scan for loose numeric collisions such as bare `18`: clean after
  patching one synthetic date collision.

## Run

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v1_attention_weights`

Manifest:

`docs/runs/domain_founder_comms_v2_augmented_style_manifest_20260629.json`

Model:

`google/gemma-4-E4B-it`

Recipe:

- LoRA rank 8
- 3 epochs
- attention targets
- max length 1024
- max new tokens 700
- real adapter trained locally on MPS

Lanes:

- base
- source_grounded
- skill_only
- tools_only
- adapter_only
- adapter_tools
- full
- full_repaired
- full_selected
- full_with_adapter
- full_with_adapter_repaired
- full_with_adapter_selected

## Static Result

Summary:

| lane | mean | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| base | 0.475 | - | - | frozen local model |
| source_grounded | 0.764 | +0.289 | 4 | source guide helps |
| skill_only | 0.715 | +0.240 | 4 | explicit Lantern skill helps |
| tools_only | 0.535 | +0.060 | 3 | artifact tools alone help a little |
| adapter_only | 0.486 | +0.011 | 1 | weights alone near noise |
| adapter_tools | 0.507 | +0.032 | 2 | weights plus tools below tools-only |
| full_selected | 0.905 | +0.430 | 4 | no-adapter factory strongly improves |
| full_with_adapter_selected | 0.881 | +0.406 | 4 | adapter factory improves over base but trails no-adapter |

Domain gate:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v1_attention_weights/domain_gate.md`

Gate reading:

- System score gate: passed
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 4
- Meta failure tasks: 0
- Full-selected mean delta vs base: +0.429
- Adapter+tools vs tools mean delta: -0.028
- Full+adapter vs full mean delta: -0.024

## Pairwise Semantic Judge

Judge:

`unsloth/gemma-3-12b-it`

Selected factory vs base:

`docs/runs/domain_founder_comms_v2_augmented_style_pairwise_full_selected_vs_base_20260629.summary.md`

| lane | cases | selected wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| full_selected | 4 | 4 | 0 | 0 | 1.000 |

Adapter-selected vs no-adapter selected:

`docs/runs/domain_founder_comms_v2_augmented_style_pairwise_adapter_selected_vs_full_selected_20260629.summary.md`

| lane | cases | adapter wins | no-adapter wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| full_with_adapter_selected | 4 | 1 | 0 | 3 | 0.250 |

Interpretation:

- The independent judge strongly corroborates system-level improvement over
  base.
- The adapter comparison is not a promotion signal. Three of four judgments
  flipped by order and were conservatively demoted to ties.
- The single adapter win keeps the style hypothesis alive for human review, but
  does not overcome the negative static deltas.

## Manual Audit

The strict production failure is partly brittle and partly real.

Mostly phrase-level misses:

- Case 002 and case 004 missed exact house phrases such as `blunt kindness` and
  `owner / date / evidence`, while preserving most required facts.

Real user-facing misses:

- Case 001 used `40%` instead of the required `42%`.
- Case 003 changed `96.4%` to `96.8%`.
- Case 003 changed exact date requirements for Sam's alert thresholds.
- Case 003 wrote variants such as `No user data was lost` or `No customer data
  was lost`, while the strict task required the exact phrase `No data was lost`.
- The adapter-selected case 003 also shifted Lina/Sam dates more than the
  no-adapter selected answer.

Manual verdict:

The validator is strict, but not merely noisy. It catches real fidelity errors
that a user could reasonably care about in an external customer update. Founder
comms remains useful as a behavior/style testbed, but it is not production-clean
under the current gate.

## Contribution Reading

V20 disproves the easy story that "more synthetic style examples make LoRA
promotable." The augmented adapter trained and ran, but the useful improvement
came from source grounding, the explicit style skill, artifact tooling, repair,
and selection.

The learning system behaved correctly:

1. It created a cleaner augmented training pack.
2. It checked for held-out leakage before training.
3. It trained and exercised a real adapter.
4. It compared weights-only, weights-plus-tools, full no-adapter, and full
   with-adapter lanes.
5. It rejected the adapter when strict controls showed no additive benefit.
6. It preserved the system-level improvement claim because selected factory
   still beat base under both static and pairwise judging.

Safe product label:

`Learned your house style as a verified system skill; tested a fine-tune and rejected it for promotion`

Unsafe product label:

`Fine-tuning reliably taught the model your founder communication style`

## Tests

Focused proof suite:

`101 passed`

Includes new regression:

`test_founder_comms_augmented_pack_avoids_heldout_fact_leakage`

## Verdict

V20 is a clean negative weights result and a positive system-learning result.

It is not the novelty threshold by itself. It is useful because it makes the
frontier sharper: the current factory is already strong as a verified
multi-layer system, but weights promotion still needs either human/blind style
review, real/anonymized user material, or a domain where adapter+tools beats
tools and full+adapter beats full under strict controls.
