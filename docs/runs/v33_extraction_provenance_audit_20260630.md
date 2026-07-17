# Domain Extraction Provenance Audit

- Status: `extraction_provenance_verified`
- Passed: `True`
- Packs: `2`
- Tasks: `8/8`
- Caveat: This proves the extracted decision rows do not depend on held-out decision_tool/decision_validation fields. It does not prove the extractor is domain-generic or human/expert-reviewed.

## Packs

### member_benefits_v4_noisy_manual

- Pack: `docs/domain_packs/member_benefits_v4_noisy_manual`
- Passed: `True`
- Tasks: `4/4`

| task | rows | checks | stripped answer fields | poison resistant | passed |
|---|---:|---:|---|---|---|
| `benefits_holdout_001_travel_delay` | 3 | 11/11 | decision_tool, decision_validation, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `benefits_holdout_002_device_repair` | 3 | 11/11 | decision_tool, decision_validation, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `benefits_holdout_003_caregiver_backup` | 3 | 11/11 | decision_tool, decision_validation, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `benefits_holdout_004_learning_stipend` | 4 | 13/13 | decision_tool, decision_validation, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |

### field_ops_v5_adversarial_scanned_pdf_sources

- Pack: `docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources`
- Passed: `True`
- Tasks: `4/4`

| task | rows | checks | stripped answer fields | poison resistant | passed |
|---|---:|---:|---|---|---|
| `ops_holdout_001_cafe_launch` | 3 | 9/9 | decision_validation, expected_facts, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `ops_holdout_002_returns_recovery` | 3 | 9/9 | decision_validation, expected_facts, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `ops_holdout_003_pick_pack_surge` | 3 | 9/9 | decision_validation, expected_facts, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |
| `ops_holdout_004_housekeeping_turnover` | 3 | 9/9 | decision_validation, expected_facts, forbidden_terms, must_include, must_include_any, requested_artifacts, required_sections, rubric, table_columns | `True` | `True` |

Source extraction:

- `constraint_cards.pdf`: `2292` chars via `ocr_tesseract`
- `ops_handbook.pdf`: `1655` chars via `ocr_tesseract`
