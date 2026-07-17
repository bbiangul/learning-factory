# Proof Matrix Integrity Audit

- Status: `matrix_integrity_verified`
- Passed: `True`
- Safe claim: The formal proof matrix is reproducible from raw run records and its weak-base, material-lift, production-clean, and weights-gating claims hold at aggregate and run level.

## Summary

- Runs: `9`
- Cases: `96`
- Aggregate diff count: `0`
- Run diff count: `0`
- Input issues: `[]`
- Proof-critical issues: `[]`

## Proof-Critical Aggregate

| field | value |
|---|---:|
| `n_runs` | `9` |
| `n_cases` | `96` |
| `base_mean` | `0.342` |
| `user_selected_mean` | `1.0` |
| `user_selected_delta_vs_base` | `0.658` |
| `user_selected_wins_vs_base` | `96` |
| `production_clean_runs` | `9` |
| `production_clean_cases` | `96` |
| `production_clean_delta_vs_base` | `0.658` |
| `weights_promoted_runs` | `0` |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `matrix_run_inputs_exist` | `True` | `{"issues": [], "runs": 9}` |  |
| `recomputed_aggregate_matches_recorded_matrix` | `True` | `{"diff_count": 0, "diffs": []}` | Guards against stale or hand-edited top-level matrix totals. |
| `recomputed_runs_match_recorded_matrix` | `True` | `{"diff_count": 0, "diffs": []}` | Guards against stale or hand-edited per-run matrix summaries. |
| `proof_critical_matrix_claims_hold` | `True` | `{"issues": []}` | Checks the weak-base, material-lift, production-clean, and no-global-weights-promotion claims. |
