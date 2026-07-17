# Learning Factory Proof Audit

- Status: `synthetic_system_proof_verified`
- Passed checks: `9/9`
- Focused verification suite: `115 passed`
- Completion assessment: Goal is still not fully complete because the proof remains synthetic, not blind human/expert-reviewed, and not weights-positive.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `coverage_5_domains_20_cases` | `True` | `{"n_cases": 20, "n_runs": 5}` |  |
| `base_is_weaker_than_factory` | `True` | `{"base_mean": 0.367, "cases": 20, "delta": 0.633, "user_selected_mean": 1.0, "wins": 20}` |  |
| `production_clean_all_current_synthetic_cases` | `True` | `{"n_cases": 20, "n_runs": 5, "production_clean_cases": 20, "production_clean_runs": 5}` | Local validator-clean does not equal human/expert-certified quality. |
| `weights_exercised_but_not_promoted` | `True` | `{"runs_with_adapter_only": 5, "runs_with_adapter_tools": 5, "weights_promoted_runs": 0}` | This proves measured rejection, not weights-positive learning. |
| `source_rag_layer_exercised` | `True` | `{"n_runs": 5, "runs_with_source_grounded": 5}` |  |
| `tools_layer_exercised` | `True` | `{"runs_with_tools_only": 5}` |  |
| `repair_selection_layers_drive_production_route` | `True` | `{"selected_leaf_sources": ["full_constrained_repaired", "full_extracted_decision_tool", "full_sql_tool", "full_with_adapter_constrained_repaired", "full_with_adapter_sql_tool"]}` |  |
| `heldout_split_hygiene` | `True` | `[{"gdp_style_surface_failures": [], "heldout_tasks": 4, "missing_record_tasks": [], "pack_dir": "docs/domain_packs/architect_studio_v1", "passed": true, "record_tasks": 4, "training_leaks": [], "unknown_record_tasks": []}, {"gdp_style_su...` | Exact prompt/title/task-id leakage check; it does not prove absence of all semantic overlap. |
| `no_production_gate_failure_counts` | `True` | `{}` |  |

## Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_expert_review_for_open_ended_quality`
- `weights_positive_result_or_explicit_product_claim_that_weights_are_not_required`
