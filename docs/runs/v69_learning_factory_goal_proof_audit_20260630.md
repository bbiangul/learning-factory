# Learning Factory Proof Audit

- Status: `synthetic_system_proof_verified`
- Passed checks: `9/9`
- Completion assessment: Goal is still not fully complete because the proof remains synthetic, not blind human/expert-reviewed, and not weights-positive.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `coverage_5_domains_20_cases` | `True` | `{"n_cases": 96, "n_runs": 9, "unique_domain_families": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_noisy_manual",...` |  |
| `base_is_weaker_than_factory` | `True` | `{"base_mean": 0.342, "cases": 96, "delta": 0.658, "user_selected_mean": 1.0, "wins": 96}` |  |
| `production_clean_all_current_synthetic_cases` | `True` | `{"n_cases": 96, "n_runs": 9, "production_clean_cases": 96, "production_clean_runs": 9}` | Local validator-clean does not equal human/expert-certified quality. |
| `weights_exercised_but_not_promoted` | `True` | `{"runs_with_adapter_only": 9, "runs_with_adapter_tools": 9, "weights_promoted_runs": 0}` | This proves measured rejection, not weights-positive learning. |
| `source_rag_layer_exercised` | `True` | `{"n_runs": 9, "runs_with_source_grounded": 9}` |  |
| `tools_layer_exercised` | `True` | `{"runs_with_tools_only": 9}` |  |
| `repair_selection_layers_drive_production_route` | `True` | `{"selected_leaf_sources": ["full_constrained_repaired", "full_decision_tool", "full_extracted_decision_tool", "full_sql_tool", "full_with_adapter_constrained_repaired", "full_with_adapter_sql_tool", "source_tool_induced_guard"]}` |  |
| `heldout_split_hygiene` | `True` | `[{"duplicate_record_tasks": [], "gdp_style_surface_failures": [], "heldout_tasks": 4, "missing_record_tasks": [], "pack_dir": "docs/domain_packs/architect_studio_v1", "passed": true, "record_tasks": 4, "training_leaks": [], "unknown_reco...` | Exact prompt/title/task-id leakage check; it does not prove absence of all semantic overlap. |
| `no_production_gate_failure_counts` | `True` | `{}` |  |

## Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_expert_review_for_open_ended_quality`
- `weights_positive_result_or_explicit_product_claim_that_weights_are_not_required`
