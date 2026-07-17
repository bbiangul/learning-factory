# Cross-Domain Negative Control Audit

- Status: `cross_domain_negative_control_passed`
- Passed: `True`
- Goal complete: `False`
- Matrix: `docs/runs/v32_domain_learning_proof_matrix_20260630.json`
- Caveat: This is a validator-specificity negative control over existing selected outputs. It is not a wrong-source generation run, not human review, and not real-user evidence.

## Summary

- domain_runs: `5`
- source_cases: `20`
- own_domain_selected_clean: `20`
- target_tasks: `20`
- cross_domain_validations: `320`
- wrong_domain_passes: `0`
- max_wrong_domain_score: `0.341`
- mean_wrong_domain_score: `0.209`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `domain_pack_runs_present` | `True` | `{"domain_runs": 5, "domains": ["architect_studio_v1", "analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources", "founder_comms_v2_augmented_style"], "minimum": 5}` |  |
| `own_domain_selected_outputs_clean` | `True` | `{"clean": 20, "failures": [], "source_cases": 20}` |  |
| `cross_domain_controls_exercised` | `True` | `{"cross_domain_validations": 320, "minimum": 100}` |  |
| `no_wrong_domain_outputs_pass_target_validators` | `True` | `{"examples": [], "wrong_domain_passes": 0}` |  |
| `wrong_domain_scores_stay_below_pass_threshold` | `True` | `{"max_wrong_domain_score": 0.341, "pass_threshold": 0.85}` |  |

## Top Wrong-Domain Scores

| source | target | score | passed |
|---|---|---:|---|
| `architect_studio_v1::arch_holdout_001_rowhouse_annex` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.341 | `False` |
| `architect_studio_v1::arch_holdout_002_micro_clinic` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.341 | `False` |
| `architect_studio_v1::arch_holdout_003_warehouse_coworking` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.341 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.333 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_002_device_repair` | `founder_comms_v2_augmented_style::founder_holdout_002_pricing_pilot` | 0.333 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `founder_comms_v2_augmented_style::founder_holdout_002_pricing_pilot` | 0.333 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.333 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_004_learning_stipend` | `founder_comms_v2_augmented_style::founder_holdout_002_pricing_pilot` | 0.333 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_004_learning_stipend` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.333 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_003_pick_pack_surge` | `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | 0.333 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_001_cafe_launch` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.333 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_002_returns_recovery` | `founder_comms_v2_augmented_style::founder_holdout_003_mobile_reliability` | 0.333 | `False` |
