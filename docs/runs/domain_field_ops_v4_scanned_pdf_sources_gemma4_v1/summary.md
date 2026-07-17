# Domain Learning Trial

Domain: `field_ops_v4_scanned_pdf_sources`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.275 | - | - |
| `source_grounded` | 0.597 | +0.322 | 4 |
| `skill_only` | 0.351 | +0.076 | 3 |
| `tools_only` | 0.305 | +0.030 | 2 |
| `adapter_only` | 0.245 | -0.030 | 0 |
| `adapter_tools` | 0.275 | +0.000 | 0 |
| `full` | 0.616 | +0.341 | 4 |
| `full_repaired` | 0.636 | +0.361 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_selected` | 1.000 | +0.725 | 4 |
| `full_with_adapter` | 0.642 | +0.367 | 4 |
| `full_with_adapter_repaired` | 0.616 | +0.341 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.725 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ops_holdout_001_cafe_launch` | 0.333 | 0.513 | 0.333 | 0.300 | 0.231 | 0.359 | 0.667 | 0.667 | 1.000 | 1.000 | 0.667 | 0.667 | 1.000 | 1.000 |
| `ops_holdout_002_returns_recovery` | 0.243 | 0.703 | 0.324 | 0.297 | 0.243 | 0.270 | 0.649 | 0.676 | 1.000 | 1.000 | 0.676 | 0.730 | 1.000 | 1.000 |
| `ops_holdout_003_pick_pack_surge` | 0.308 | 0.632 | 0.395 | 0.359 | 0.263 | 0.282 | 0.579 | 0.632 | 1.000 | 1.000 | 0.711 | 0.526 | 1.000 | 1.000 |
| `ops_holdout_004_housekeeping_turnover` | 0.216 | 0.541 | 0.351 | 0.263 | 0.243 | 0.189 | 0.568 | 0.568 | 1.000 | 1.000 | 0.514 | 0.541 | 1.000 | 1.000 |
