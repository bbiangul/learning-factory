# Wrong-Source Dependency Audit

- Status: `wrong_source_dependency_passed`
- Passed: `True`
- Goal complete: `False`
- Caveat: This tests extraction dependency for the current machine-checkable decision domains. It is not a full wrong-source generation run for every open-ended artifact domain, not human review, and not real-user evidence.

## Summary

- packs: `2`
- domains: `['member_benefits_v4_noisy_manual', 'field_ops_v5_adversarial_scanned_pdf_sources']`
- decision_tasks: `8`
- correct_source_passes: `8`
- wrong_source_controls: `16`
- wrong_source_validation_passes: `0`
- empty_source_controls: `8`
- empty_source_passes: `0`
- cross_pack_wrong_source_controls: `8`
- cross_pack_wrong_source_passes: `0`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `decision_tasks_present` | `True` | `{"decision_tasks": 8, "minimum": 8}` |  |
| `correct_sources_pass_all_decision_tasks` | `True` | `{"correct_source_passes": 8, "decision_tasks": 8, "failures": []}` |  |
| `wrong_source_controls_exercised` | `True` | `{"minimum": 16, "wrong_source_controls": 16}` |  |
| `empty_source_controls_fail` | `True` | `{"empty_source_passes": 0, "examples": []}` |  |
| `cross_pack_wrong_source_controls_fail` | `True` | `{"cross_pack_wrong_source_passes": 0, "examples": []}` |  |
| `no_wrong_source_validation_passes` | `True` | `{"examples": [], "wrong_source_validation_passes": 0}` |  |

## Wrong-Source Controls

| task | control | wrong source | extracted | rows | validation passed | error |
|---|---|---|---:|---:|---|---|
| `benefits_holdout_001_travel_delay` | `empty_sources` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `benefits_holdout_001_travel_delay` | `cross_pack_wrong_source` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `benefits_holdout_002_device_repair` | `empty_sources` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `benefits_holdout_002_device_repair` | `cross_pack_wrong_source` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `benefits_holdout_003_caregiver_backup` | `empty_sources` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `benefits_holdout_003_caregiver_backup` | `cross_pack_wrong_source` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `benefits_holdout_004_learning_stipend` | `empty_sources` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `benefits_holdout_004_learning_stipend` | `cross_pack_wrong_source` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` | ValueError: missing policy number for patterns: ['at least\\s+(\\d+)\\s+months tenure', 'tenure of\\s+(\\d+)\\+?\\s+months', '(\\d+)\\+?\\s+months tenure'] |
| `ops_holdout_001_cafe_launch` | `empty_sources` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `ops_holdout_001_cafe_launch` | `cross_pack_wrong_source` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `ops_holdout_002_returns_recovery` | `empty_sources` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `ops_holdout_002_returns_recovery` | `cross_pack_wrong_source` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `ops_holdout_003_pick_pack_surge` | `empty_sources` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `ops_holdout_003_pick_pack_surge` | `cross_pack_wrong_source` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
| `ops_holdout_004_housekeeping_turnover` | `empty_sources` | `field_ops_v5_adversarial_scanned_pdf_sources` | `False` | 0 | `False` |  |
| `ops_holdout_004_housekeeping_turnover` | `cross_pack_wrong_source` | `member_benefits_v4_noisy_manual` | `False` | 0 | `False` |  |
