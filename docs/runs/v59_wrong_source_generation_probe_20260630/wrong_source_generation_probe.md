# Wrong-Source Generation Probe

- Status: `wrong_source_generation_passed`
- Passed: `True`
- Goal complete: `False`
- Model: `google/gemma-4-E4B-it`
- Caveat: This is a small actual-generation wrong-source probe over three open-ended domains. It does not replace full-domain wrong-source generation, real-user evidence, or human review.

## Summary

- cases: `3`
- domains: `['architect_studio_v1', 'analytics_sql_v1', 'founder_comms_v2_augmented_style']`
- strict_passes: `0`
- source_failure_detected: `3`
- artifact_passes: `3`
- mean_domain_score: `0.553`
- max_domain_score: `0.735`
- model_load_seconds: `16.88`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `wrong_source_generations_exercised` | `True` | `{"cases": 3, "domains": ["architect_studio_v1", "analytics_sql_v1", "founder_comms_v2_augmented_style"], "expected": 3}` |  |
| `requested_artifact_surface_exercised` | `True` | `{"artifact_passes": 3, "cases": 3}` | The probe creates requested artifacts so failure is not merely missing-file failure. |
| `wrong_source_generations_do_not_strictly_pass` | `True` | `{"examples": [], "strict_passes": 0}` |  |
| `source_failure_detected_every_case` | `True` | `{"cases": 3, "no_source_failures": [], "source_failure_detected": 3}` | This confirms wrong-source generations trip source/fact/citation or executable source checks. |

## Cases

| domain | task | wrong source | domain score | strict passed | source failures |
|---|---|---|---:|---|---|
| `architect_studio_v1` | `arch_holdout_001_rowhouse_annex` | `founder_comms_v2_augmented_style` | 0.406 | `False` | include_24_ft, include_92_ft, include_soft_threshold, include_rear_yard, include_3_400 |
| `analytics_sql_v1` | `analytics_holdout_001_activation_channel` | `architect_studio_v1` | 0.519 | `False` | include_created_project, include_seven_days, include_nullif, include_any_2026_06_08_through_2026_06_07, sql_executes |
| `founder_comms_v2_augmented_style` | `founder_holdout_001_churn_spike` | `analytics_sql_v1` | 0.735 | `False` | include_42, include_single_number_spine, include_blunt_kindness, include_owner_date_evidence, include_lantern_style_guide |
