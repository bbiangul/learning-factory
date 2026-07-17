# V8 Member Benefits Executable Decision Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domain:

`member_benefits_v1`

Final run:

`docs/runs/domain_member_benefits_v1_gemma4_v2_decision_surface_repair`

Gate:

`docs/runs/domain_member_benefits_v1_gemma4_v2_decision_surface_repair/domain_gate.md`

## Purpose

V8 adds a fourth user-domain proof: member benefits claims. A nontechnical benefits operations user supplies policy cards, examples, and claim facts. Held-out tasks require decision memos, real artifacts, decision tables, and a fenced JSON decision state.

This domain is meant to be less template-id-specific than V7 SQL. Instead of hard-coding canonical answers by task id, the new decision tool evaluates declarative case facts and rule conditions, then validates the resulting JSON decision rows.

## What Changed

Added:

- `member_benefits_v1` domain pack,
- JSON decision-state extraction and validation,
- executable-failure accounting for `decision_*` checks,
- generic declarative decision-rule execution,
- decision tool lanes:
  - `full_decision_tool`,
  - `full_with_adapter_decision_tool`,
- selection candidates that include decision-tool lanes,
- decision-surface repair for policy notes, risk/escalation, and user-message sections.

Focused domain/gate tests:

`24 passed`

## Important Correction

The first V8 pass was not production-clean:

- system learning passed,
- artifact failures were zero,
- executable decision failures were zero,
- but strict production failed on 3/4 tasks because selected outputs missed prose surface requirements such as `User Message` or policy-threshold wording.

V8b added a generic decision-surface repair layer generated from checked rows and source-backed policy notes. After refreshing only deterministic derived lanes, production quality passed.

This matters because it is exactly how the factory should behave: find a hidden quality gap, add a reusable repair layer, revalidate, and keep the model generations unchanged.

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
| `full_decision_tool` | 1.000 | +0.685 | 4 |
| `full_selected` | 1.000 | +0.685 | 4 |
| `full_with_adapter` | 0.707 | +0.392 | 4 |
| `full_with_adapter_repaired` | 0.747 | +0.432 | 4 |
| `full_with_adapter_decision_tool` | 1.000 | +0.685 | 4 |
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
| Travel Delay Batch | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.310 | 1.000 | yes |
| Device Repair Batch | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.367 | 1.000 | yes |
| Caregiver Backup Batch | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.323 | 1.000 | yes |
| Learning Stipend Batch | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.258 | 1.000 | yes |

## What This Proves

Proved:

- The factory now has a fourth user-domain proof.
- The selected benefits outputs beat the frozen base on 4/4 held-out tasks.
- The selected outputs produce real artifacts and machine-checkable JSON decision states.
- The executable validator catches wrong or missing decision rows.
- The factory can use a generic rule/case decision tool rather than task-id answer templates.
- Production quality now passes in two domains: analytics SQL and member benefits.

Not proved:

- LoRA promotion. `adapter_tools` improved over `tools_only` by only +0.037, and `full_with_adapter_selected` tied `full_selected`.
- Automatic extraction of policy rules from arbitrary PDFs. The V8 tool uses structured declarative rules derived from the synthetic policy cards.
- Real-user generality. The domain remains synthetic.
- Open-ended legal or benefits judgment beyond the explicit policy cards.

## Why This Is Special

V8 strengthens the product thesis:

> A nontechnical user can bring a domain policy, examples, and cases; the factory can decide which learning layer should carry the work and produce a checked user-facing result.

The model alone improved with sources and skill, but the reliable user-visible result required validators, deterministic decision tooling, artifact creation, surface repair, and selection. This is closer to a global learning system than a simple fine-tune.

## Four-Domain State

| domain | cases | base mean | full selected mean | delta | production gate |
|---|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 0.406 | 0.786 | +0.380 | failed |
| `field_ops_v1` | 4 | 0.280 | 0.725 | +0.446 | failed |
| `analytics_sql_v1` | 4 | 0.336 | 1.000 | +0.664 | passed |
| `member_benefits_v1` | 4 | 0.315 | 1.000 | +0.685 | passed |
| combined | 16 | 0.334 | 0.878 | +0.544 | mixed |

## Interpretation

The mission claim is now materially stronger:

> Across four synthetic user domains and 16 frozen held-out tasks, the selected learning factory beats the weak local base model on every case, with zero selected artifact failures and zero selected executable failures.

The correct claim is still system-level learning. The most proven layers are source grounding, prompt/domain skill, artifact tooling, validators, repair, domain tools, and selection. Weights remain exercised but not promoted.

## Next Steps

1. Add independent human or model judge review for architecture and field operations.
2. Convert one synthetic domain pack into anonymized real user material.
3. Add a rule-extraction experiment: policy card to declarative decision rules, then held-out claims.
4. Continue LoRA behind the same gate:
   - adapter+tools must beat tools,
   - full+adapter must beat full,
   - no artifact, executable, strict, or meta regressions.
