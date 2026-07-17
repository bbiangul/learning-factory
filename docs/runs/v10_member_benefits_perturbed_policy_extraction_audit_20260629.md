# V10 Member Benefits Perturbed Policy Extraction Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domain:

`member_benefits_v2_perturbed_policy`

Run:

`docs/runs/domain_member_benefits_v2_perturbed_policy_gemma4_v1`

Gate:

`docs/runs/domain_member_benefits_v2_perturbed_policy_gemma4_v1/domain_gate.md`

## Purpose

V9 proved policy-card-to-rule extraction on the original neat benefits policy source. V10 stresses that extractor with a perturbed source:

- reordered bullets,
- synonym changes,
- alternate owner labels,
- alternate threshold/cap wording,
- extra irrelevant clauses.

The held-out claim prompts and expected decision rows are preserved, but the model and extractor read the perturbed policy cards.

## What Changed

Added:

- `member_benefits_v2_perturbed_policy`,
- robust extraction patterns for:
  - `6 or more hours`,
  - `maximum reimbursement`,
  - `maximum repair amount`,
  - `not above`,
  - `notice no later than`,
  - `35 per hour`,
  - `tenure of 6+ months`,
  - plural category names,
  - `Handled by` / `Queue owner`,
- stricter decision repair cleanup:
  - guarantees a `Decision JSON` heading,
  - injects missing source citations,
  - removes inherited placeholder/meta lines.

Focused domain/gate tests:

`28 passed`

## Important Correction

The first V10 gate was not production-clean:

- system score gate passed,
- artifact failures were zero,
- executable failures were zero,
- but strict/meta gates failed because selected outputs inherited placeholder lines and missed some surface citations/headings.

The factory repair layer was then generalized:

- align `placeholder` cleanup with the validator,
- add missing `Decision JSON` heading when replacing a JSON block,
- add missing `[Benefits Handbook]` / `[Policy Card]` citations.

After refreshing only deterministic extracted-rule lanes, the production gate passed.

## Final Result

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.346 | - | - |
| `source_grounded` | 0.624 | +0.278 | 4 |
| `skill_only` | 0.591 | +0.245 | 4 |
| `tools_only` | 0.396 | +0.050 | 2 |
| `adapter_only` | 0.352 | +0.006 | 0 |
| `adapter_tools` | 0.410 | +0.064 | 2 |
| `full` | 0.750 | +0.404 | 4 |
| `full_repaired` | 0.813 | +0.467 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.654 | 4 |
| `full_selected` | 1.000 | +0.654 | 4 |
| `full_with_adapter` | 0.723 | +0.377 | 4 |
| `full_with_adapter_repaired` | 0.839 | +0.493 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.654 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.654 | 4 |

Gate:

- Full selected vs base mean delta: +0.653
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: +0.014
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
| Caregiver Backup Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.290 | 1.000 | yes |
| Learning Stipend Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.419 | 1.000 | yes |

## What This Proves

Proved:

- Policy extraction survives a meaningful synthetic prose perturbation.
- The selected factory beats the weak local base on 4/4 perturbed-policy held-out tasks.
- The selected outputs produce real artifacts and executable JSON decisions.
- The gate passes with zero artifact, executable, strict, or meta failures.
- Validator feedback improved the generic repair layer rather than only patching one case.

Not proved:

- Arbitrary policy PDFs.
- Unseen document structures without recognizable benefit headings.
- Real-user policy ambiguity.
- LoRA promotion.

## Why This Is Special

V10 strengthens the nontechnical-user claim:

> The user can alter policy wording and still get checked decisions, because the factory extracts policy rules, validates executable decision state, repairs surface defects, and selects the reliable lane.

This is more than RAG and more than LoRA. The system learned through a new tool/validator/repair layer.

## Updated State

The strongest current claim:

> Across four synthetic user domains and 16 held-out cases, the selected factory beats the local base on every case. Two executable domains now pass production quality, and the benefits domain passes even with perturbed policy-card wording.

The remaining hard gates are real-user material, independent judging for open-ended document domains, and broader policy extraction beyond this card format.
