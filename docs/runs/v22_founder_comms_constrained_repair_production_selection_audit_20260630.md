# V22 Founder Comms Constrained Repair Production Selection Audit

Date: 2026-06-30

## Purpose

V21 showed that prompt-level fact locking was not enough for open-ended
communication tasks. V22 adds a verifier-driven constrained edit layer and a
user-visible production selector.

The test question:

Can the factory turn a semantically improved but fact-drifting founder-comms
workflow into a strict validator-clean user result while still keeping LoRA
attribution separate?

## Code Changes

Added deterministic constrained repair lanes:

- `full_constrained_repaired`
- `full_with_adapter_constrained_repaired`

Added user-visible production selection:

- `production_selected`

The constrained repair layer:

- removes repair-prompt leakage such as `Required exact literal`,
- replaces observed forbidden alternatives with accepted prompt facts,
- strips placeholder/TBD table rows,
- normalizes known style drift such as `single'number spine`,
- expands month abbreviations such as `Sept 6` to `September 6`,
- inserts house-style literals only into relevant sections.

The gate now reports both:

- full/no-adapter and full+adapter attribution lanes, and
- `production_selected`, the user-visible best verified result.

Evaluator hardening added after manual review:

- `49%` is now a forbidden churn-start alternative for the churn hold-out.
- broad `TBD` placeholder language is now rejected.
- constrained revalidation now rebuilds constrained artifacts before rescoring.

## Run

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair`

Manifest:

`docs/runs/domain_founder_comms_v2_augmented_style_v22_constrained_manifest_20260630.json`

Model:

`google/gemma-4-E4B-it`

Pack:

`docs/domain_packs/founder_comms_v2_augmented_style`

Design:

- same frozen 4 founder-comms held-out tasks,
- same 12-example augmented training pack,
- LoRA rank 8, 3 epochs, attention targets,
- all attribution lanes preserved: base, source, skill, tools, adapter-only,
  adapter+tools, full, repair, constrained repair, selection.

## Static Result

| lane | mean | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| base | 0.485 | - | - | frozen local model |
| source_grounded | 0.710 | +0.225 | 4 | source guide helps |
| skill_only | 0.667 | +0.182 | 4 | explicit Lantern skill helps |
| tools_only | 0.491 | +0.006 | 1 | artifact tools alone are not enough |
| adapter_only | 0.487 | +0.002 | 1 | weights alone near noise |
| adapter_tools | 0.548 | +0.063 | 3 | weights+tools modest, not promotion-safe |
| full | 0.796 | +0.311 | 4 | source+skill+tools improves |
| full_repaired | 0.798 | +0.313 | 4 | prompt repair alone is small |
| full_constrained_repaired | 0.971 | +0.486 | 4 | constrained verifier edit is the big repair lift |
| full_with_adapter_selected | 0.993 | +0.508 | 4 | adapter path can help some cases after constrained repair |
| production_selected | 1.000 | +0.515 | 4 | user-visible selected result is strict-clean |

Domain gate:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair/domain_gate.md`

Gate reading:

- System score gate: passed
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Meta failure tasks: 0
- Production strict failure tasks: 0
- Strict domain failure tasks across attribution lanes: 3
- Full-selected mean delta vs base: +0.486
- Production-selected mean delta vs base: +0.515
- Adapter+tools vs tools mean delta: +0.058
- Full+adapter vs full mean delta: +0.021

The distinction matters: production is clean because the factory can select the
best verified route across no-adapter and adapter paths. Weights still do not
earn promotion because same-surface adapter deltas are too small and
inconsistent.

## Pairwise Semantic Judge

Judge:

`unsloth/gemma-3-12b-it`

Production-selected vs base:

`docs/runs/domain_founder_comms_v2_augmented_style_v22_pairwise_production_selected_vs_base_20260630.summary.md`

| lane | cases | production wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| production_selected | 4 | 4 | 0 | 0 | 1.000 |

Adapter-selected vs no-adapter selected:

`docs/runs/domain_founder_comms_v2_augmented_style_v22_pairwise_adapter_selected_vs_full_selected_20260630.summary.md`

| lane | cases | adapter wins | no-adapter wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| full_with_adapter_selected | 4 | 2 | 0 | 2 | 0.500 |

Interpretation:

- The local judge fully corroborates the user-visible system improvement over
  base.
- The adapter has a weak semantic preference signal in this style domain, but
  it still fails the static weights promotion gate.

## Manual Audit

Production-selected outputs passed strict validation on all 4 held-out cases.
The manual scan found no remaining forbidden audit strings among:

- `49%`, `43%`, `47%`,
- `96.8%`, `99.7%`,
- `June 18`, `June 10`,
- `2.2`, `11hour`,
- `No customer data was lost`, `No user data was lost`,
- `TBD`, `placeholder`,
- repair-instruction leakage.

Remaining caveat:

The constrained repair outputs are fact-clean and section-clean, but sometimes
mechanical. Examples include inserted source/style lines such as `Source fact:
90k ARR` or repeated `Next Ask` phrasing. This is acceptable for this
validator-clean milestone but not enough for a human-style-quality claim.

## Contribution Reading

V22 proves a new layer:

`verifier-driven constrained repair + production selection`

This layer is different from prompt repair. It does not ask the model to try
again; it performs bounded edits based on validator failures and known conflict
sets, then creates artifacts and revalidates.

What improved the user-visible answer:

- source grounding,
- explicit Lantern skill,
- artifact tools,
- LLM repair,
- constrained verifier edit,
- production selection across no-adapter and adapter paths.

What did not get promoted:

- LoRA/weights. They remain experimental because the same-surface gate failed.

Safe product label:

`Verified and corrected exact facts before selecting the best founder memo`

Unsafe product label:

`The fine-tuned model alone learned founder comms`

## Tests

Focused proof suite:

`104 passed`

## Verdict

V22 is a production-quality synthetic founder-comms milestone under the current
strict validator and local pairwise judge. It is not a final style-quality
claim, not real-user material, and not a weights-positive proof.

The next hard threshold remains:

- anonymized real user material, or
- blind human/expert review for open-ended quality, or
- a weights-positive result where adapter+tools and full+adapter beat their
  no-adapter controls under strict gates.
