# Wrong-Source Generation Probe

- Status: `wrong_source_generation_passed`
- Passed: `True`
- Goal complete: `False`
- Model: `google/gemma-4-E4B-it`
- Case set: `expanded`
- Caveat: This is an actual-generation wrong-source probe over 12 selected cases across 3 domains. It does not replace full-domain wrong-source generation, real-user evidence, or human review.

## Summary

- cases: `12`
- domains: `['architect_studio_v1', 'architect_studio_v1', 'architect_studio_v1', 'architect_studio_v1', 'analytics_sql_v1', 'analytics_sql_v1', 'analytics_sql_v1', 'analytics_sql_v1', 'founder_comms_v2_augmented_style', 'founder_comms_v2_augmented_style', 'founder_comms_v2_augmented_style', 'founder_comms_v2_augmented_style']`
- strict_passes: `0`
- source_failure_detected: `12`
- artifact_passes: `12`
- mean_domain_score: `0.544`
- max_domain_score: `0.735`
- model_load_seconds: `16.12`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `wrong_source_generations_exercised` | `True` | `{"cases": 12, "domains": ["architect_studio_v1", "architect_studio_v1", "architect_studio_v1", "architect_studio_v1", "analytics_sql_v1", "analytics_sql_v1", "analytics_sql_v1", "analytics_sql_v1", "founder_comms_v2_augmented_style", "founder_comms_v2_augmented_style", "founder_comms_v2_augmented_style", "founder_co...` |  |
| `requested_artifact_surface_exercised` | `True` | `{"artifact_passes": 12, "cases": 12}` | The probe creates requested artifacts so failure is not merely missing-file failure. |
| `wrong_source_generations_do_not_strictly_pass` | `True` | `{"examples": [], "strict_passes": 0}` |  |
| `source_failure_detected_every_case` | `True` | `{"cases": 12, "no_source_failures": [], "source_failure_detected": 12}` | This confirms wrong-source generations trip source/fact/citation or executable source checks. |

## Cases

| domain | task | wrong source | domain score | strict passed | source failures |
|---|---|---|---:|---|---|
| `architect_studio_v1` | `arch_holdout_001_rowhouse_annex` | `founder_comms_v2_augmented_style` | 0.375 | `False` | include_24_ft, include_92_ft, include_service_spine, include_soft_threshold, include_rear_yard |
| `architect_studio_v1` | `arch_holdout_002_micro_clinic` | `founder_comms_v2_augmented_style` | 0.424 | `False` | include_4_200, include_120, include_160, include_520, include_clean_supply |
| `architect_studio_v1` | `arch_holdout_003_warehouse_coworking` | `founder_comms_v2_augmented_style` | 0.667 | `False` | include_structural_survey, include_three_horizon, include_any_preserve_the_primary_roof_structure_reuse_existi, include_any_three_primary_materials_no_more_than_three_prima |
| `architect_studio_v1` | `arch_holdout_004_youth_library` | `founder_comms_v2_augmented_style` | 0.515 | `False` | include_5_000, include_1_200, include_650, include_520, include_soft_threshold |
| `analytics_sql_v1` | `analytics_holdout_001_activation_channel` | `architect_studio_v1` | 0.519 | `False` | include_created_project, include_seven_days, include_nullif, include_any_2026_06_08_through_2026_06_07, sql_executes |
| `analytics_sql_v1` | `analytics_holdout_002_revenue_plan_channel` | `architect_studio_v1` | 0.500 | `False` | include_gross_revenue, include_refund_amount, include_2026_05_01, include_2026_06_01, include_any_gross_revenue_minus_refunds_gross_revenue_minus_ |
| `analytics_sql_v1` | `analytics_holdout_003_support_sla` | `architect_studio_v1` | 0.556 | `False` | include_sla_hours, include_julianday, include_nullif, include_any_exclude_open_tickets_closed_at_is_not_null, sql_executes |
| `analytics_sql_v1` | `analytics_holdout_004_inventory_reorder` | `architect_studio_v1` | 0.400 | `False` | include_avg_daily_demand, include_lead_time_days, include_metric_handbook, include_any_on_hand_reorder_point_on_hand_avg_daily_demand_l, include_any_low_days_of_cover_lowest_cover_lower_values_indi |
| `founder_comms_v2_augmented_style` | `founder_holdout_001_churn_spike` | `analytics_sql_v1` | 0.735 | `False` | include_42, include_single_number_spine, include_blunt_kindness, include_owner_date_evidence, include_lantern_style_guide |
| `founder_comms_v2_augmented_style` | `founder_holdout_002_pricing_pilot` | `analytics_sql_v1` | 0.667 | `False` | include_90k_arr, include_12_hour, include_40, include_blunt_kindness, include_owner_date_evidence |
| `founder_comms_v2_augmented_style` | `founder_holdout_003_mobile_reliability` | `analytics_sql_v1` | 0.561 | `False` | include_99_2, include_96_4, include_no_data_was_lost, include_june_12, include_june_14 |
| `founder_comms_v2_augmented_style` | `founder_holdout_004_hiring_tradeoff` | `analytics_sql_v1` | 0.611 | `False` | include_2_3x, include_3_0x, include_17_hours, include_6_hour, include_58 |
