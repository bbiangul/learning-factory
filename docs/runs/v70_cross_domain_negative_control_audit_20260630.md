# Cross-Domain Negative Control Audit

- Status: `cross_domain_negative_control_passed`
- Passed: `True`
- Goal complete: `False`
- Matrix: `docs/runs/v69_domain_learning_proof_matrix_20260630.json`
- Caveat: This is a validator-specificity negative control over existing selected outputs. It is not a wrong-source generation run, not human review, and not real-user evidence.

## Summary

- domain_runs: `6`
- source_cases: `24`
- own_domain_selected_clean: `24`
- target_tasks: `24`
- cross_domain_validations: `480`
- wrong_domain_passes: `0`
- max_wrong_domain_score: `0.513`
- mean_wrong_domain_score: `0.226`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `domain_pack_runs_present` | `True` | `{"domain_runs": 6, "domains": ["architect_studio_v1", "analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources", "founder_comms_v2_augmented_style", "finance_recon_v1"], "minimum": 6}` |  |
| `own_domain_selected_outputs_clean` | `True` | `{"clean": 24, "failures": [], "source_cases": 24}` |  |
| `cross_domain_controls_exercised` | `True` | `{"cross_domain_validations": 480, "minimum": 480}` |  |
| `no_wrong_domain_outputs_pass_target_validators` | `True` | `{"examples": [], "wrong_domain_passes": 0}` |  |
| `wrong_domain_scores_stay_below_pass_threshold` | `True` | `{"max_wrong_domain_score": 0.513, "pass_threshold": 0.85}` |  |

## Top Wrong-Domain Scores

| source | target | score | passed |
|---|---|---:|---|
| `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | `finance_recon_v1::finance_holdout_003_expense_exceptions` | 0.513 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `finance_recon_v1::finance_holdout_003_expense_exceptions` | 0.487 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | `finance_recon_v1::finance_holdout_001_ap_three_way_match` | 0.447 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | `finance_recon_v1::finance_holdout_002_accrual_cutoff` | 0.447 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | `finance_recon_v1::finance_holdout_004_cash_application` | 0.447 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `finance_recon_v1::finance_holdout_001_ap_three_way_match` | 0.447 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `finance_recon_v1::finance_holdout_002_accrual_cutoff` | 0.447 | `False` |
| `member_benefits_v4_noisy_manual::benefits_holdout_003_caregiver_backup` | `finance_recon_v1::finance_holdout_004_cash_application` | 0.447 | `False` |
| `finance_recon_v1::finance_holdout_003_expense_exceptions` | `member_benefits_v4_noisy_manual::benefits_holdout_001_travel_delay` | 0.400 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_001_cafe_launch` | `finance_recon_v1::finance_holdout_001_ap_three_way_match` | 0.395 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_001_cafe_launch` | `finance_recon_v1::finance_holdout_002_accrual_cutoff` | 0.395 | `False` |
| `field_ops_v5_adversarial_scanned_pdf_sources::ops_holdout_001_cafe_launch` | `finance_recon_v1::finance_holdout_004_cash_application` | 0.395 | `False` |
