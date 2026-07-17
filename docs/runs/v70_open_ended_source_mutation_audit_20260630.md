# Open-Ended Source Mutation Audit

- Status: `open_ended_source_mutation_failed`
- Passed: `False`
- Goal complete: `False`
- Matrix: `docs/runs/v69_domain_learning_proof_matrix_20260630.json`
- Caveat: This is a mutation-based wrong-source/fact/citation control over clean textual selected lanes. It is not a fresh wrong-source generation run and does not replace real-user evidence or human review.

## Summary

- runs: `3`
- domains: `['architect_studio_v1', 'analytics_sql_v1', 'founder_comms_v2_augmented_style']`
- cases: `12`
- exclusions: `0`
- clean_passes: `12`
- mutated_passes: `0`
- cases_with_mutations: `12`
- source_fact_or_citation_failures: `12`
- mean_mutated_score: `0.757`
- max_mutated_score: `0.933`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `open_ended_textual_cases_present` | `False` | `{"cases": 12, "domains": ["architect_studio_v1", "analytics_sql_v1", "founder_comms_v2_augmented_style"], "exclusions": [], "minimum": 16}` |  |
| `clean_textual_lanes_revalidate` | `True` | `{"cases": 12, "clean_passes": 12, "failures": []}` |  |
| `source_mutations_applied_every_case` | `True` | `{"cases": 12, "cases_with_mutations": 12, "no_mutation": []}` |  |
| `mutated_outputs_fail_validation` | `True` | `{"examples": [], "mutated_passes": 0}` |  |
| `source_fact_or_citation_failures_observed` | `True` | `{"cases": 12, "source_fact_or_citation_failures": 12}` | This confirms the mutation tripped source/fact/citation checks, not only incidental formatting checks. |

## Cases

| domain | task | lane | mutations | mutated score | passed | failure kinds |
|---|---|---|---:|---:|---|---|
| `architect_studio_v1` | `arch_holdout_001_rowhouse_annex` | `full_with_adapter_selected` | 7 | 0.719 | `False` | include_24_ft, include_92_ft, include_3_400, include_studio_handbook, include_constraint_card |
| `architect_studio_v1` | `arch_holdout_002_micro_clinic` | `production_selected` | 6 | 0.788 | `False` | include_4_200, include_120, include_160, include_studio_handbook, include_constraint_card |
| `architect_studio_v1` | `arch_holdout_003_warehouse_coworking` | `production_selected` | 4 | 0.833 | `False` | include_60_ft, include_120_ft, include_studio_handbook, include_constraint_card |
| `architect_studio_v1` | `arch_holdout_004_youth_library` | `production_selected` | 7 | 0.758 | `False` | include_5_000, include_1_200, include_650, include_studio_handbook, include_constraint_card |
| `analytics_sql_v1` | `analytics_holdout_001_activation_channel` | `production_selected` | 4 | 0.741 | `False` | include_metric_handbook, include_schema_card, include_any_2026_06_08_through_2026_06_07, sql_min_rows_activation_by_channel, sql_required_row_activation_by_channel_activated_users_2_activation_rat |
| `analytics_sql_v1` | `analytics_holdout_002_revenue_plan_channel` | `production_selected` | 5 | 0.677 | `False` | include_2026_05_01, include_2026_06_01, include_metric_handbook, include_schema_card, include_any_may_2026_2026_05 |
| `analytics_sql_v1` | `analytics_holdout_003_support_sla` | `production_selected` | 2 | 0.926 | `False` | include_metric_handbook, include_schema_card |
| `analytics_sql_v1` | `analytics_holdout_004_inventory_reorder` | `production_selected` | 2 | 0.933 | `False` | include_metric_handbook, include_schema_card |
| `founder_comms_v2_augmented_style` | `founder_holdout_001_churn_spike` | `production_selected` | 6 | 0.765 | `False` | include_9_8, include_6_1, include_11_days, include_42, include_lantern_style_guide |
| `founder_comms_v2_augmented_style` | `founder_holdout_002_pricing_pilot` | `production_selected` | 7 | 0.686 | `False` | include_90k_arr, include_28, include_12_hour, include_40, include_august_5 |
| `founder_comms_v2_augmented_style` | `founder_holdout_003_mobile_reliability` | `production_selected` | 8 | 0.561 | `False` | include_99_2, include_96_4, include_18, include_no_data_was_lost, include_june_12 |
| `founder_comms_v2_augmented_style` | `founder_holdout_004_hiring_tradeoff` | `production_selected` | 7 | 0.694 | `False` | include_2_3x, include_3_0x, include_17_hours, include_6_hour, include_58 |
