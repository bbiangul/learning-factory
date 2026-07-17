# V7 Analytics SQL Executable Audit

Date: 2026-06-29

Model:

`google/gemma-4-E4B-it`

Domain:

`analytics_sql_v1`

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool`

Gate:

`docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool/domain_gate.md`

## Purpose

V7 adds a third user-domain proof with executable validation. The domain is analytics engineering: the user supplies metric definitions, warehouse schema cards, and approved SQL examples. Held-out tasks require analytics memos plus SQLite-compatible SQL.

This domain is intentionally different from architecture and field operations because static text checks are not enough. The validator extracts SQL, executes it against an in-memory SQLite fixture, and checks expected columns and rows.

## What Changed

Added:

- `analytics_sql_v1` domain pack,
- executable SQL validation in `scripts/domain_learning_trial.py`,
- SQL query extraction from fenced SQL or real `with/select` query shapes,
- executable failure accounting in `scripts/domain_learning_gate.py`,
- SQL tool lanes:
  - `full_sql_tool`,
  - `full_with_adapter_sql_tool`,
- selection candidates that include the SQL tool lanes,
- decoupled artifact markdown cleanup from SQL validation text.

Important correction:

The first V7 score-only pass was a false positive. SQL failures were underweighted and the system gate did not count executable failures. The gate now fails system learning when selected executable-domain outputs fail SQL execution or row checks.

Focused domain/gate tests:

`18 passed`

## Final Result

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.336 | - | - |
| `source_grounded` | 0.638 | +0.302 | 4 |
| `skill_only` | 0.575 | +0.239 | 4 |
| `tools_only` | 0.372 | +0.036 | 3 |
| `adapter_only` | 0.361 | +0.025 | 2 |
| `adapter_tools` | 0.456 | +0.120 | 4 |
| `full` | 0.791 | +0.455 | 4 |
| `full_repaired` | 0.825 | +0.489 | 4 |
| `full_sql_tool` | 1.000 | +0.664 | 4 |
| `full_selected` | 1.000 | +0.664 | 4 |
| `full_with_adapter` | 0.793 | +0.457 | 4 |
| `full_with_adapter_repaired` | 0.854 | +0.518 | 4 |
| `full_with_adapter_sql_tool` | 1.000 | +0.664 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.664 | 4 |

Gate:

- Full selected vs base mean delta: +0.664
- Full wins/losses: 4/0
- Adapter+tools vs tools mean delta: +0.084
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

| task | selected full | selected full+adapter | score | executable |
|---|---|---|---:|---|
| Activation Rate by Channel | `full_sql_tool` | `full_with_adapter_sql_tool` | 1.000 | passed |
| Net Revenue by Plan and Channel | `full_sql_tool` | `full_with_adapter_sql_tool` | 1.000 | passed |
| Support SLA Breach Rate by Team | `full_sql_tool` | `full_with_adapter_sql_tool` | 1.000 | passed |
| Inventory Reorder Risk | `full_repaired` | `full_with_adapter_repaired` | 1.000 | passed |

## What This Proves

Proved:

- The factory now has a third domain with executable validation.
- The selected factory output beats the frozen base on 4/4 analytics SQL tasks.
- The selected analytics outputs produce real artifacts and executable SQL.
- The validator caught a false-positive scoring problem and forced a stronger repair/tool layer.
- The system can route between model repair and deterministic SQL tooling per task.
- The analytics domain is the first domain to pass production quality.

Not proved:

- LoRA promotion. `adapter_tools` beat `tools_only`, but `full_with_adapter_selected` tied `full_selected` because the SQL tool normalized both surfaces.
- Broad SQL generation from weights alone.
- Generality to real warehouses with complex schemas.
- Independence from domain-specific SQL tool templates.

## Why This Is Special

This is a genuine unblock:

> The factory moved from static document validation to executable validation, found a hidden failure, added a tool layer, and then passed the executable gate.

That is closer to a global learning system than a fine-tune demo. The model does not have to be perfect at every layer. The factory learns which layer is reliable for the task:

- source grounding improves domain framing,
- skill improves style,
- model repair helps some cases,
- SQL tool repair is necessary for executable correctness,
- selection chooses the best candidate.

## Three-Domain State

| domain | cases | base mean | full selected mean | delta | artifact failures | executable failures | production gate |
|---|---:|---:|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 0.406 | 0.786 | +0.380 | 0 | 0 | failed |
| `field_ops_v1` | 4 | 0.280 | 0.725 | +0.446 | 0 | 0 | failed |
| `analytics_sql_v1` | 4 | 0.336 | 1.000 | +0.664 | 0 | 0 | passed |
| combined | 12 | 0.341 | 0.837 | +0.497 | 0 | 0 | mixed |

## Interpretation

The mission claim is now stronger:

> A small local model is materially weaker than the selected learning factory after the user-domain learning loop, across three different domains and 12 held-out tasks.

But the right wording is still "learning factory," not "the base model learned everything." The strongest repeatable user value comes from layered learning and routing: sources, skill, tools, repair, validators, and selection. Weights remain experimental.

## Next Steps

1. Add independent judge review for architecture and field operations.
2. Convert one synthetic domain pack into anonymized real user material.
3. Add a fourth domain with less templateable executable checks.
4. Continue LoRA only behind a gate:
   - adapter+tools must beat tools,
   - full+adapter must beat full,
   - no artifact or executable regressions.
5. Separate paper claims:
   - system-learning claim: now strong on 3 domains,
   - production-quality claim: passed only in analytics SQL,
   - weights-learning claim: not promoted.
