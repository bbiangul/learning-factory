# GDP-Style Diversity Audit

- Status: `gdp_style_diversity_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This checks lexical and structural diversity of local/synthetic GDP-style held-out cases. It reduces template-overfit risk but does not replace real/anonymized user material or blind human/domain review.

## Summary

- Non-tool cases: `24`
- Families: `analytics_sql, architecture_design, benefits_policy, field_ops_ocr, finance_reconciliation, founder_comms`
- Family counts: `{"analytics_sql": 4, "architecture_design": 4, "benefits_policy": 4, "field_ops_ocr": 4, "finance_reconciliation": 4, "founder_comms": 4}`
- Artifact signatures: `docx, docx+xlsx, pdf`
- Duplicate prompt groups: `0`
- Duplicate rubric groups: `0`
- High-similarity pairs: `0`
- Max same-family prompt Jaccard: `0.535`
- Max cross-family prompt Jaccard: `0.291`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `diversity_audit_matches_matrix` | `True` | `{"artifact_signatures": ["docx", "docx+xlsx", "pdf"], "cross_family_pairs": 240, "duplicate_prompt_groups": 0, "duplicate_rubric_groups": 0, "duplicate_task_id_groups": 0, "duplicate_title_groups": 0, "families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "...` |  |
| `gdp_style_family_spread` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "family_counts": {"analytics_sql": 4, "architecture_design": 4, "benefits_policy": 4, "field_ops_ocr": 4, "finance_reconciliation": 4, "founder_comms": 4}, "min_cases_per_family": 4, ...` |  |
| `case_identifiers_prompts_and_rubrics_are_unique` | `True` | `{"duplicate_prompts": [], "duplicate_rubrics": [], "duplicate_task_ids": [], "duplicate_titles": []}` |  |
| `pairwise_similarity_not_template_clone_like` | `True` | `{"high_similarity_pairs": [], "similarity_stats": {"cross_family_pairs": 240, "max_cross_family_prompt_jaccard": 0.291, "max_cross_family_prompt_sequence": 0.187, "max_cross_family_rubric_jaccard": 0.283, "max_cross_family_rubric_sequence": 0.306, "max_same_family_prompt_jaccard": 0.535, "max_same_family_prompt_sequ...` | Lexical similarity is not a complete semantic diversity proof, but it catches cloned prompt/rubric templates. |
| `artifact_signatures_are_mixed` | `True` | `{"artifact_signatures": ["docx", "docx+xlsx", "pdf"], "min_artifact_signatures": 3}` |  |
