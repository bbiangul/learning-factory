# V9 Member Benefits Policy Extraction Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domain:

`member_benefits_v1`

Run:

`docs/runs/domain_member_benefits_v1_gemma4_v3_extracted_rules`

Gate:

`docs/runs/domain_member_benefits_v1_gemma4_v3_extracted_rules/domain_gate.md`

## Purpose

V8 proved that the factory can produce production-quality benefits decisions when a structured `decision_tool` exists. V9 tests the next harder layer: derive executable decision rules from prose policy cards and case facts, then use the same validation/gate path.

This is still a synthetic domain, but it removes the most important V8 weakness from the selected lane: the V9 selected outputs do not use the hand-authored held-out `decision_tool` lanes.

## What Changed

Added:

- extracted decision lanes:
  - `full_extracted_decision_tool`,
  - `full_with_adapter_extracted_decision_tool`,
- policy-card section parsing,
- claim-fact parsing from held-out prompts,
- threshold/cap/owner extraction from policy prose,
- gate candidate selection over extracted decision lanes.

The extracted lanes generate the same declarative rule format used by V8, but the rules are built from:

- `policy_cards.md`,
- held-out prompt case facts.

The V9 run directory was sanitized before gating:

- removed `full_decision_tool`,
- removed `full_with_adapter_decision_tool`,
- removed stale selected aliases,
- regenerated only extracted-rule lanes and selected aliases.

Focused domain/gate tests:

`27 passed`

## Final Result

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.315 | - | - |
| `source_grounded` | 0.587 | +0.272 | 4 |
| `skill_only` | 0.545 | +0.230 | 4 |
| `tools_only` | 0.348 | +0.033 | 2 |
| `adapter_only` | 0.272 | -0.043 | 0 |
| `adapter_tools` | 0.386 | +0.071 | 2 |
| `full` | 0.758 | +0.443 | 4 |
| `full_repaired` | 0.785 | +0.470 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.685 | 4 |
| `full_selected` | 1.000 | +0.685 | 4 |
| `full_with_adapter` | 0.707 | +0.392 | 4 |
| `full_with_adapter_repaired` | 0.747 | +0.432 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.685 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.685 | 4 |

Gate:

- Full selected vs base mean delta: +0.685
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: +0.037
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
| Caregiver Backup Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.323 | 1.000 | yes |
| Learning Stipend Batch | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.258 | 1.000 | yes |

## What This Proves

Proved:

- The factory can add a policy-extraction layer between user prose and executable decision tooling.
- The extracted-rule selected outputs beat the frozen base on 4/4 held-out benefits tasks.
- The selected outputs produce real artifacts and machine-checkable JSON decisions.
- The gate passes with zero artifact, executable, strict, or meta failures.
- The V9 selected lanes do not depend on the hand-authored `decision_tool` lanes.

Not proved:

- Arbitrary PDF policy extraction. The extractor is deterministic and tuned to this policy-card format.
- General legal/benefits reasoning beyond the explicit policy cards.
- LoRA promotion. Weights remain exercised but not promoted.
- Real-user generality. The pack is still synthetic.

## Why This Is Special

V9 is a meaningful unblock over V8:

> V8 showed that structured rules can make decisions reliable. V9 shows the factory can derive those rules from policy-card prose and prompt facts, then pass the same executable gate.

This moves the product closer to the nontechnical user story. The user should not need to know what LoRA, JSON validation, or rule execution means. They bring policy cards and cases; the factory chooses source grounding, model repair, extracted rules, artifact tools, validators, and selection.

## Four-Domain State

| domain | cases | base mean | full selected mean | delta | production gate |
|---|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 0.406 | 0.786 | +0.380 | failed |
| `field_ops_v1` | 4 | 0.280 | 0.725 | +0.446 | failed |
| `analytics_sql_v1` | 4 | 0.336 | 1.000 | +0.664 | passed |
| `member_benefits_v1` extracted rules | 4 | 0.315 | 1.000 | +0.685 | passed |
| combined | 16 | 0.334 | 0.878 | +0.544 | mixed |

## Next Steps

1. Stress the policy extractor with perturbed prose:
   - reordered bullets,
   - synonym changes,
   - extra irrelevant policy clauses,
   - missing owner/cap fields.
2. Add a held-out benefits pack where policy cards are not written in the current house template.
3. Add independent judge review for architecture and field operations.
4. Move one domain to anonymized real user material.
