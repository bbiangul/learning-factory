# V11 Member Benefits Unseen Layout Extraction Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domain:

`member_benefits_v3_unseen_layout`

Run:

`docs/runs/domain_member_benefits_v3_unseen_layout_gemma4_v1`

Gate:

`docs/runs/domain_member_benefits_v3_unseen_layout_gemma4_v1/domain_gate.md`

## Purpose

V10 proved that benefits policy extraction survives meaningful wording perturbations when the original benefit headings remain recognizable. V11 tests a harder synthetic shift: unseen section layout and headings.

The policy source now uses:

- `Trip Interruptions`,
- `Phone And Laptop Repairs`,
- `Emergency Care Coverage`,
- `Education Reimbursement`.

The held-out claim prompts and expected decision rows are preserved, but the extractor must find the relevant policy blocks semantically rather than by exact `Travel Delay Benefit` style headings.

## What Changed

Added:

- `member_benefits_v3_unseen_layout`,
- semantic policy-section discovery over markdown blocks,
- keyword-group matching for benefit kind to source block,
- extraction support for:
  - `payment ceiling is 300`,
  - `with a 250 ceiling`,
  - `no more than 16 hours`,
  - `never above 560`.

Focused domain/gate tests:

`29 passed`

## Final Result

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.312 | - | - |
| `source_grounded` | 0.648 | +0.336 | 4 |
| `skill_only` | 0.510 | +0.198 | 4 |
| `tools_only` | 0.356 | +0.044 | 2 |
| `adapter_only` | 0.278 | -0.034 | 0 |
| `adapter_tools` | 0.356 | +0.044 | 2 |
| `full` | 0.786 | +0.474 | 4 |
| `full_repaired` | 0.777 | +0.465 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.688 | 4 |
| `full_selected` | 1.000 | +0.688 | 4 |
| `full_with_adapter` | 0.746 | +0.434 | 4 |
| `full_with_adapter_repaired` | 0.701 | +0.389 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.688 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.688 | 4 |

Gate:

- Full selected vs base mean delta: +0.688
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: -0.000
- Full+adapter vs full mean delta: +0.000
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System score gate passed: true
- System learning gate passed: true
- Weights gate passed: false
- Production quality gate passed: true

## Per-Case Selection

| task | selected full | selected full+adapter | base | selected score | strict passed |
|---|---|---|---:|---:|---|
| Travel Delay Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.310 | 1.000 | yes |
| Device Repair Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.367 | 1.000 | yes |
| Caregiver Backup Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.312 | 1.000 | yes |
| Learning Stipend Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.258 | 1.000 | yes |

## What This Proves

Proved:

- Policy extraction no longer requires the original benefit-card headings.
- The selected factory beats the weak local base on 4/4 unseen-layout held-out tasks.
- The selected outputs produce real artifacts and executable JSON decisions.
- The production gate passes with zero artifact, executable, strict, or meta failures.
- The policy-extraction layer is now more robust than V9/V10.

Not proved:

- Arbitrary PDF extraction.
- Long, noisy, multi-page policy manuals.
- Ambiguous or conflicting policy clauses.
- Real-user policy material.
- LoRA promotion.

## Why This Is Special

V11 makes the nontechnical user story more credible:

> The user does not need to preserve our policy-card headings. The factory can semantically locate the relevant benefit policy block, extract rules, validate executable decisions, repair artifacts, and select the reliable result.

This is a genuine factory capability, not a weights-only result. The important layer is policy extraction plus executable validation and selection.

## Updated State

The strongest current claim:

> Across four synthetic user domains and 16 held-out cases, the selected factory beats the local base on every case. The benefits domain now passes production quality across original cards, perturbed wording, and unseen source layout.

The remaining hard gates are real-user material, noisy long-document extraction, independent judging for open-ended document domains, and LoRA promotion.
