# Matrix Breadth Audit

- Status: `matrix_breadth_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This verifies breadth of the local/synthetic proof matrix. It does not replace real/anonymized user material or blind human/domain review.

## Summary

- Runs: `8`
- Cases: `92`
- Families: `['analytics_sql', 'architecture_design', 'benefits_policy', 'field_ops_ocr', 'founder_comms', 'induced_tool_contract']`
- Artifact types: `['docx', 'pdf', 'xlsx']`
- Source modalities: `['adversarial_ocr', 'markdown_text', 'pdf_source', 'scanned_pdf_ocr', 'synthetic_tool_contract']`
- Executable cases: `84`
- Rubric cases: `20`
- Selected passed: `92`
- Layer counts: `{"adapter_only": 8, "adapter_tools": 8, "base": 8, "selection": 8, "source_rag": 8, "tools_execution": 8}`

## Category Counts

- `artifact`: `20`
- `decision_execution`: `8`
- `safety_forbidden`: `20`
- `source_fact`: `20`
- `sql_execution`: `4`
- `structure`: `20`
- `tool_contract_execution`: `72`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `breadth_audit_matches_matrix` | `True` | `{"artifact_types": ["docx", "pdf", "xlsx"], "cases": 92, "category_counts": {"artifact": 20, "decision_execution": 8, "safety_forbidden": 20, "source_fact": 20, "sql_execution": 4, "structure": 20, "tool_contract_execution": 72}, "executable_cases": 84, "families": ["analytics_sql", "architecture_design", "benefits_...` |  |
| `domain_family_breadth` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "founder_comms", "induced_tool_contract"], "non_tool_families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "founder_comms"]}` |  |
| `artifact_breadth` | `True` | `{"artifact_types": ["docx", "pdf", "xlsx"], "rubric_cases": 20}` |  |
| `source_modality_breadth` | `True` | `{"source_modalities": ["adversarial_ocr", "markdown_text", "pdf_source", "scanned_pdf_ocr", "synthetic_tool_contract"]}` | This covers local/synthetic source modalities, not real-user sources. |
| `executable_surface_breadth` | `True` | `{"decision_execution": 8, "executable_cases": 84, "sql_execution": 4, "tool_contract_execution": 72}` |  |
| `learning_layer_breadth` | `True` | `{"layer_counts": {"adapter_only": 8, "adapter_tools": 8, "base": 8, "selection": 8, "source_rag": 8, "tools_execution": 8}, "runs": 8}` |  |
| `selected_clean_across_breadth` | `True` | `{"cases": 92, "failures": [], "selected_passed": 92}` |  |

## Runs

| domain | family | cases | artifacts | sources | executable | selected passed |
|---|---|---:|---|---|---:|---:|
| `architect_studio_v1` | `architecture_design` | 4 | `['docx', 'pdf', 'xlsx']` | `['markdown_text']` | 0 | 4 |
| `analytics_sql_v1` | `analytics_sql` | 4 | `['docx', 'pdf', 'xlsx']` | `['markdown_text']` | 4 | 4 |
| `member_benefits_v4_noisy_manual` | `benefits_policy` | 4 | `['docx', 'pdf', 'xlsx']` | `['markdown_text']` | 4 | 4 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | `field_ops_ocr` | 4 | `['docx', 'pdf', 'xlsx']` | `['adversarial_ocr', 'pdf_source', 'scanned_pdf_ocr']` | 4 | 4 |
| `founder_comms_v2_augmented_style` | `founder_comms` | 4 | `['docx', 'pdf']` | `['markdown_text']` | 0 | 4 |
| `tool_call_lora_probe_v2_seed2606` | `induced_tool_contract` | 24 | `[]` | `['synthetic_tool_contract']` | 24 | 24 |
| `tool_call_lora_probe_v2_seed99` | `induced_tool_contract` | 24 | `[]` | `['synthetic_tool_contract']` | 24 | 24 |
| `tool_call_lora_probe_v2_seed123` | `induced_tool_contract` | 24 | `[]` | `['synthetic_tool_contract']` | 24 | 24 |
