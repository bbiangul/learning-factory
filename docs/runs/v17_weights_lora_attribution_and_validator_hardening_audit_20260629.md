# V17 Weights/LoRA Attribution and Validator Hardening Audit

Date: 2026-06-29

## Purpose

V17 exercises the weights lane directly and separates four questions:

1. Did a real LoRA train and run on this machine?
2. Did weights alone improve held-out user-domain tasks?
3. Did weights plus tools improve the same surface over tools alone?
4. Did manual review find false positives in the static eval?

The answer is mixed and important: LoRA is mechanically working, but it is not
production-promotable yet. Manual review also found a real static-validator
false positive around placeholder table values, and the validator was hardened.

## Fresh Weights Run

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v4_mlp_weights`

Model:

`google/gemma-4-E4B-it`

Recipe:

- PEFT LoRA
- rank 8
- alpha 16
- 2 epochs
- attention plus MLP target modules
- 258 text-decoder target modules
- adapter size: 67 MB

Held-out domain:

`docs/domain_packs/analytics_sql_v1`

### Static Scores After Hardened Revalidation

| lane | mean | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| `base` | 0.309 | - | - | weak local model before learning |
| `tools_only` | 0.408 | +0.099 | 4 | artifacts/tools help a little |
| `adapter_only` | 0.326 | +0.017 | 1 | weights alone are near noise |
| `adapter_tools` | 0.383 | +0.074 | 3 | below tools-only after direct comparison |
| `full` | 0.714 | +0.405 | 4 | source+skill+model helps |
| `full_repaired` | 0.815 | +0.506 | 4 | repair helps |
| `full_sql_tool` | 0.976 | +0.667 | 4 | deterministic SQL tool dominates correctness |
| `full_selected` | 0.976 | +0.667 | 4 | selected non-adapter path |
| `full_with_adapter` | 0.712 | +0.403 | 4 | adapter does not improve full path |
| `full_with_adapter_repaired` | 0.727 | +0.418 | 4 | adapter repair remains weaker |
| `full_with_adapter_sql_tool` | 0.940 | +0.631 | 4 | adapter+SQL tool trails non-adapter SQL tool |
| `full_with_adapter_selected` | 0.940 | +0.631 | 4 | selected adapter path trails selected non-adapter path |

Gate:

- System score gate: passed
- System learning gate: failed after placeholder hardening
- Production quality gate: failed
- Weights gate: failed
- Adapter+tools vs tools mean delta: -0.025
- Full+adapter vs full mean delta: -0.036
- Strict domain failure tasks: 4
- Meta/placeholder failure tasks: 2

## Comparison to Earlier Analytics Weights Run

Earlier run:

`docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool`

After hardened revalidation:

- Adapter+tools vs tools mean delta: +0.084
- Full+adapter vs full mean delta: -0.008
- System learning gate: failed
- Production quality gate: failed
- Weights gate: failed
- Strict domain failure tasks: 1
- Meta/placeholder failure tasks: 1

Interpretation:

The earlier attention-only adapter gave a small upstream lift on
`adapter_tools`, but it did not improve the selected production surface. The
fresh stronger MLP adapter made the adapter surface worse. In analytics, the
correct product behavior is to keep SQL-tool repair and selection in charge and
not promote the weights.

## Cross-Domain Revalidation Snapshot

The stricter validator was rerun against the current proof-frontier domain
runs.

| run | system learning | production quality | weights gate | adapter+tools vs tools | full+adapter vs full | strict failures | meta failures |
|---|---|---|---|---:|---:|---:|---:|
| `domain_field_ops_v2_extracted_constraints_gemma4_v1` | pass | pass | fail | -0.030 | +0.000 | 0 | 0 |
| `domain_field_ops_v3_pdf_sources_gemma4_v1` | pass | pass | fail | -0.030 | +0.000 | 0 | 0 |
| `domain_field_ops_v4_scanned_pdf_sources_gemma4_v1` | pass | pass | fail | -0.030 | +0.000 | 0 | 0 |
| `domain_member_benefits_v4_noisy_manual_gemma4_v1` | pass | pass | fail | +0.016 | +0.000 | 0 | 0 |
| `domain_architect_studio_v1_gemma4_v2_repair` | pass | fail | fail | -0.067 | -0.013 | 4 | 0 |
| `domain_analytics_sql_v1_gemma4_v3_sql_tool` | fail | fail | fail | +0.084 | -0.008 | 1 | 1 |
| `domain_analytics_sql_v1_gemma4_v4_mlp_weights` | fail | fail | fail | -0.025 | -0.036 | 4 | 2 |

## Manual Review Finding

Manual inspection of analytics inventory outputs found user-visible placeholder
table values such as:

- `[Value]`
- `[SKU_1]`
- `[SKU-XXX]`
- `[Category]`
- `[Int]`
- `[Float]`

These are not acceptable production artifacts. The previous validator caught
the word "placeholder" but did not catch bracketed table placeholders. V17 adds
a regex guard in `scripts/domain_learning_trial.py` and a regression test in
`tests/test_domain_learning_trial.py`.

Focused tests:

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_domain_learning_trial.py tests/test_domain_learning_gate.py tests/test_domain_learning_pairwise.py -q`

Result:

36 passed.

Broader focused proof suite:

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_domain_learning_pairwise.py tests/test_domain_learning_trial.py tests/test_domain_learning_gate.py tests/test_gdpval_task_validators.py tests/test_gdpval_weights_gate.py tests/test_gdpval_factory_batch.py tests/test_gdpval_fileaware_batch.py -q`

Result:

98 passed.

## What This Proves

- Real LoRA adapters are training and being used in held-out domain lanes.
- The factory can isolate weights-only, weights+tools, full, and full+adapter
  behavior on the same cases.
- The promotion gate is doing useful work: it blocks adapters when their lift is
  absent, noisy, or harmful.
- Manual review improved the eval by finding and closing a static false
  positive.

## What This Does Not Prove

- It does not prove useful weights internalization yet.
- It does not prove that larger MLP LoRA is better; in this run it was worse.
- It does not prove weights should be the primary layer for factual or
  executable correctness.
- It does not replace human expert review.

## Current Weights Reading

The current best reading is:

`Use LoRA as a candidate learning layer, but keep it behind promotion gates. For these domains, source extraction, deterministic tools, repair, validation, and selection are carrying the production gains.`

For a nontechnical user, the honest product view is:

- Safe: `The system tested a weights update and rejected it because it did not improve the verified answer.`
- Unsafe: `The model learned this domain into its weights and is now better because of LoRA.`

## Next Gate

- Test LoRA on behavior/style tasks where deterministic tools do not saturate
  correctness.
- Add more training-example variation before expecting internalization.
- Pair any weights run with a no-adapter selected surface, an adapter selected
  surface, and manual review of all adapter wins.
- Keep fact/execution-heavy domains primarily routed through source/RAG, tools,
  validators, repair, and selection until weights earn promotion.
