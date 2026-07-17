# GDP-Style Semantic Coverage Audit

- Status: `gdp_style_semantic_coverage_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This is a deterministic semantic-facet coverage audit over local/synthetic GDP-style held-out cases. It strengthens the anti-template and task-variety claim but does not replace real/anonymized user material or blind human/domain review.

## Summary

- Non-tool cases: `24`
- Specific intents: `24`
- Workflow intents: `7`
- Reasoning modes: `11`
- Artifact roles: `7`
- Unclassified cases: `0`
- Duplicate semantic signature groups: `0`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `semantic_audit_matches_matrix` | `True` | `{"artifact_role_count": 7, "artifact_roles": ["executable_sql_block", "pdf_packet", "presentation_packet", "spreadsheet_workbook", "structured_json_state", "tabular_decision_artifact", "word_report"], "duplicate_semantic_signature_groups": 0, "families": ["analytics_sql", "architecture_design", "benefits_policy", "f...` |  |
| `specific_case_intents_cover_each_gdp_style_case` | `True` | `{"min_case_intents": 24, "min_non_tool_cases": 24, "non_tool_cases": 24, "specific_intent_count": 24, "unclassified_cases": []}` | Intent labels are deterministic keyword/facet labels, not human semantic judgments. |
| `family_semantic_spread` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "family_specific_intent_counts": {"analytics_sql": 4, "architecture_design": 4, "benefits_policy": 4, "field_ops_ocr": 4, "finance_reconciliation": 4, "founder_comms": 4}, "min_case_i...` |  |
| `semantic_signatures_are_not_reused` | `True` | `{"duplicate_semantic_signatures": []}` | This catches repeated intent/artifact/workflow shapes; it does not prove real-world task distribution. |
| `workflow_and_reasoning_modes_are_mixed` | `True` | `{"min_reasoning_modes": 8, "min_workflow_intents": 6, "reasoning_mode_count": 11, "reasoning_modes": ["artifact_composition", "executable_sql", "numeric_computation", "operational_bottleneck", "policy_rule_application", "risk_and_mitigation", "source_grounding", "spreadsheet_row_validation", "stakeholder_tradeoff", ...` |  |
| `artifact_roles_are_mixed` | `True` | `{"artifact_role_count": 7, "artifact_roles": ["executable_sql_block", "pdf_packet", "presentation_packet", "spreadsheet_workbook", "structured_json_state", "tabular_decision_artifact", "word_report"], "min_artifact_roles": 5}` |  |

## Intent Families

- `analytics_sql`: `4` specific intents
- `architecture_design`: `4` specific intents
- `benefits_policy`: `4` specific intents
- `field_ops_ocr`: `4` specific intents
- `finance_reconciliation`: `4` specific intents
- `founder_comms`: `4` specific intents
