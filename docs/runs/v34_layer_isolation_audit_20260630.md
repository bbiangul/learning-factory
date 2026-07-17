# Domain Layer-Isolation Audit

- Status: `layer_isolation_verified`
- Passed: `True`
- Runs: `8`
- Cases: `92`
- Caveat: Layer isolation uses the available lanes in the current synthetic proof matrix. It verifies attribution and rejection decisions; it does not add real-user or human-review evidence.

## Checks

| check | passed | evidence |
|---|---|---|
| `selected_beats_base_every_case` | `True` | `{"cases": 92, "mean_delta": 0.656, "wins": 92}` |
| `selected_clean_every_case` | `True` | `{"cases": 92, "clean": 92}` |
| `source_rag_isolated` | `True` | `{"mean_delta": 0.415, "negative_cases": 4, "positive_cases": 84, "present_cases": 92, "zeroish_cases": 4}` |
| `tools_or_structured_execution_isolated` | `True` | `{"mean_delta": 0.526, "negative_cases": 2, "positive_cases": 80, "present_cases": 92, "tool_selected_cases": 84, "zeroish_cases": 10}` |
| `repair_selection_isolated` | `True` | `{"mean_delta": 0.094, "negative_cases": 0, "positive_cases": 34, "present_cases": 92, "repair_or_selection_selected_cases": 92, "zeroish_cases": 58}` |
| `weights_exercised_not_promoted` | `True` | `{"adapter_only": {"mean_delta": 0.116, "negative_cases": 13, "positive_cases": 45, "present_cases": 92, "zeroish_cases": 34}, "adapter_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 92, "zeroish_cases": 91}, "ad...` |

## Aggregate Layer Metrics

| layer comparison | present | positive | negative | zero-ish | mean delta |
|---|---:|---:|---:|---:|---:|
| `source_rag_vs_base` | 92 | 84 | 4 | 4 | 0.415 |
| `skill_vs_base` | 20 | 19 | 1 | 0 | 0.153 |
| `tools_vs_base` | 92 | 80 | 2 | 10 | 0.526 |
| `adapter_only_vs_base` | 92 | 45 | 13 | 34 | 0.116 |
| `adapter_tools_vs_tools` | 92 | 3 | 4 | 85 | -0.003 |
| `selected_vs_base` | 92 | 92 | 0 | 0 | 0.656 |
| `selected_vs_full` | 92 | 34 | 0 | 58 | 0.094 |
| `adapter_selected_vs_selected` | 92 | 0 | 1 | 91 | -0.001 |

## Selected Sources

- `full_constrained_repaired`: `6` cases
- `full_extracted_decision_tool`: `8` cases
- `full_sql_tool`: `3` cases
- `full_with_adapter_constrained_repaired`: `2` cases
- `full_with_adapter_sql_tool`: `1` cases
- `source_tool_induced_guard`: `72` cases

## Runs

| domain | cases | selected wins | selected clean | source + | tools + | repair/selection + | adapter-tools mean | selected sources |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 4/4 | 4/4 | 4 | 2 | 4 | -0.064 | `{"full_constrained_repaired": 4}` |
| `analytics_sql_v1` | 4 | 4/4 | 4/4 | 4 | 4 | 4 | -0.047 | `{"full_sql_tool": 3, "full_with_adapter_sql_tool": 1}` |
| `member_benefits_v4_noisy_manual` | 4 | 4/4 | 4/4 | 4 | 1 | 4 | 0.016 | `{"full_extracted_decision_tool": 4}` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 4/4 | 4/4 | 4 | 0 | 4 | -0.026 | `{"full_extracted_decision_tool": 4}` |
| `founder_comms_v2_augmented_style` | 4 | 4/4 | 4/4 | 4 | 1 | 4 | 0.058 | `{"full_constrained_repaired": 2, "full_with_adapter_constrained_repaired": 2}` |
| `tool_call_lora_probe_v2_seed2606` | 24 | 24/24 | 24/24 | 21 | 24 | 7 | 0.0 | `{"source_tool_induced_guard": 24}` |
| `tool_call_lora_probe_v2_seed99` | 24 | 24/24 | 24/24 | 24 | 24 | 0 | 0.0 | `{"source_tool_induced_guard": 24}` |
| `tool_call_lora_probe_v2_seed123` | 24 | 24/24 | 24/24 | 19 | 24 | 7 | 0.0 | `{"source_tool_induced_guard": 24}` |
