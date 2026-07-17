# Domain Learning Trial

Domain: `field_ops_v3_pdf_sources`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.275 | - | - |
| `source_grounded` | 0.564 | +0.289 | 4 |
| `skill_only` | 0.351 | +0.076 | 3 |
| `tools_only` | 0.305 | +0.030 | 2 |
| `adapter_only` | 0.245 | -0.030 | 0 |
| `adapter_tools` | 0.275 | +0.000 | 0 |
| `full` | 0.649 | +0.374 | 4 |
| `full_repaired` | 0.711 | +0.436 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_selected` | 1.000 | +0.725 | 4 |
| `full_with_adapter` | 0.582 | +0.307 | 4 |
| `full_with_adapter_repaired` | 0.651 | +0.376 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.725 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ops_holdout_001_cafe_launch` | 0.333 | 0.564 | 0.333 | 0.300 | 0.231 | 0.359 | 0.667 | 0.667 | 1.000 | 1.000 | 0.667 | 0.700 | 1.000 | 1.000 |
| `ops_holdout_002_returns_recovery` | 0.243 | 0.676 | 0.324 | 0.297 | 0.243 | 0.270 | 0.703 | 0.737 | 1.000 | 1.000 | 0.649 | 0.649 | 1.000 | 1.000 |
| `ops_holdout_003_pick_pack_surge` | 0.308 | 0.500 | 0.395 | 0.359 | 0.263 | 0.282 | 0.632 | 0.711 | 1.000 | 1.000 | 0.526 | 0.526 | 1.000 | 1.000 |
| `ops_holdout_004_housekeeping_turnover` | 0.216 | 0.514 | 0.351 | 0.263 | 0.243 | 0.189 | 0.595 | 0.730 | 1.000 | 1.000 | 0.486 | 0.730 | 1.000 | 1.000 |
