# Selection Integrity Audit

- Status: `selection_integrity_verified`
- Passed: `True`
- Safe claim: Selected proof-matrix outputs resolve through transparent selection wrappers to generated candidate lanes in the same record; no dangling, cyclic, or unapproved selection references were admitted.

## Summary

- Runs: `9/9`
- Records: `96/96`
- Selected lanes: `{"full_selected": 8, "production_selected": 16, "source_tool_induced_guard": 72}`
- Terminal leaves: `{"full_constrained_repaired": 6, "full_decision_tool": 4, "full_extracted_decision_tool": 8, "full_sql_tool": 3, "full_with_adapter_constrained_repaired": 2, "full_with_adapter_sql_tool": 1, "source_tool_induced_guard": 72}`
- Issue counts: `{}`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `all_record_files_present` | `True` | `{"missing_record_files": []}` |  |
| `selected_lanes_cover_matrix_cases` | `True` | `{"audited_records": 96, "matrix_cases": 96, "matrix_runs": 9, "runs": 9}` |  |
| `selection_references_resolve_without_cycles` | `True` | `{"issue_counts": {}}` |  |
| `selection_aliases_use_allowed_candidate_sources` | `True` | `{"issue_counts": {}}` |  |
| `selection_wrappers_match_referenced_lanes` | `True` | `{"issue_counts": {}}` |  |
| `selected_terminal_leaf_is_generated_lane` | `True` | `{"issue_counts": {}, "records": 96, "terminal_leaf_count": 96}` |  |
| `selected_outputs_remain_clean_and_stronger` | `True` | `{"matrix_cases": 96, "production_clean_cases": 96, "selected_delta_vs_base": 0.658, "selected_passed_records": 96, "selected_wins_vs_base": 96}` |  |
