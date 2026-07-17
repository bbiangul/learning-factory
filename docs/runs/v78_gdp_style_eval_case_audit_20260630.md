# GDP-Style Eval Case Audit

- Status: `gdp_style_eval_cases_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This verifies GDP-style structure of local/synthetic held-out domain work samples. It does not replace external GDPval, real-user material, or blind human/domain review.

## Summary

- Non-tool runs: 6
- Non-tool cases: 24
- GDP-style ready cases: 24
- Families: analytics_sql, architecture_design, benefits_policy, field_ops_ocr, finance_reconciliation, founder_comms
- Artifact types: docx, pdf, xlsx
- Source modalities: adversarial_ocr, markdown_text, pdf_source, scanned_pdf_ocr
- Open-ended cases: 8
- Executable cases: 16
- Tool-contract runs skipped as supporting probes: 3

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `non_tool_case_breadth_is_gdp_style_sized` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "min_non_tool_cases": 24, "min_non_tool_families": 6, "non_tool_cases": 24}` |  |
| `case_level_gdp_style_criteria_pass` | `True` | `{"cases": 24, "failures": [], "ready_cases": 24}` |  |
| `mixed_open_ended_and_executable_work` | `True` | `{"executable_cases": 16, "executable_category_counts": {"decision_execution": 12, "spreadsheet_execution": 4, "sql_execution": 4}, "min_executable_cases": 16, "min_open_ended_cases": 8, "open_ended_cases": 8}` |  |
| `artifact_and_source_breadth_match_work_sample_claim` | `True` | `{"artifact_types": ["docx", "pdf", "xlsx"], "min_artifact_types": 3, "source_modalities": ["adversarial_ocr", "markdown_text", "pdf_source", "scanned_pdf_ocr"]}` |  |
| `weak_base_and_clean_selected_are_visible_per_case` | `True` | `{"cases": 24, "max_allowed_base_score": 0.6, "max_base_score": 0.56, "selected_ready_cases": 24}` |  |

## Case Failures

- None.
