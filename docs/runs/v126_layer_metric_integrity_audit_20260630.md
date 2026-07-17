# Layer Metric Integrity Audit

- Status: `layer_metric_integrity_verified`
- Passed: `True`
- Safe claim: Layer-isolation metrics are reproducible from raw records and proof-critical layer deltas use complete paired denominators over the same matrix cases.

## Summary

- Runs: `9`
- Cases: `96`
- Aggregate diff count: `0`
- Run diff count: `0`
- Denominator issues: `[]`

## Proof-Critical Metrics

| metric | present | positive | negative | zeroish | mean delta |
|---|---:|---:|---:|---:|---:|
| `source_rag_vs_base` | 96 | 88 | 4 | 4 | 0.403 |
| `tools_vs_base` | 96 | 84 | 2 | 10 | 0.51 |
| `adapter_only_vs_base` | 96 | 45 | 13 | 38 | 0.111 |
| `adapter_tools_vs_tools` | 96 | 3 | 4 | 89 | -0.003 |
| `repair_vs_full` | 96 | 45 | 1 | 50 | 0.184 |
| `selected_vs_base` | 96 | 96 | 0 | 0 | 0.658 |
| `selected_vs_full` | 96 | 38 | 0 | 58 | 0.106 |
| `adapter_selected_vs_selected` | 96 | 0 | 1 | 95 | -0.001 |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `layer_audit_passed_before_integrity_check` | `True` | `{"passed": true, "status": "layer_isolation_verified"}` |  |
| `raw_recompute_layer_audit_passes` | `True` | `{"failed_checks": [], "status": "layer_isolation_verified"}` |  |
| `recomputed_aggregate_matches_recorded_layer_audit` | `True` | `{"diff_count": 0, "diffs": []}` | Guards against stale or hand-edited aggregate metrics. |
| `recomputed_runs_match_recorded_layer_audit` | `True` | `{"diff_count": 0, "diffs": []}` | Guards against stale or hand-edited per-run metrics. |
| `proof_critical_metrics_have_complete_paired_denominators` | `True` | `{"denominator_issues": [], "expected_cases": 96, "missing_metrics": [], "required_metrics": ["source_rag_vs_base", "tools_vs_base", "adapter_only_vs_base", "adapter_tools_vs_tools", "repair_vs_full", "selected_vs_base", "selected_vs_full", "adapter_selected_vs_selected"]}` | Skill-only is intentionally excluded because tool-contract seed runs do not have a skill-only lane. |
| `matrix_and_layer_case_counts_match` | `True` | `{"layer_cases": 96, "layer_runs": 9, "matrix_cases": 96, "matrix_runs": 9, "recomputed_cases": 96, "recomputed_runs": 9}` |  |
