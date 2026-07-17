# Domain Balance Audit

- Status: `domain_balance_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This verifies no aggregate masking inside the current local/synthetic matrix. It does not replace real/anonymized user material or blind human/domain review.

## Summary

- Runs: `9`
- Cases: `96`
- Non-tool runs/cases: `6/24`
- Tool-contract runs/cases: `3/72`
- Families: `['analytics_sql', 'architecture_design', 'benefits_policy', 'field_ops_ocr', 'finance_reconciliation', 'founder_comms']`
- Selected wins vs base, non-tool: `24`
- Minimum domain delta vs base: `0.515`
- Minimum case delta vs base: `0.44`
- Minimum source delta vs base: `0.13`
- Minimum selected delta vs full: `0.209`
- Tool-selected non-tool domains/cases: `4/16`
- Route families: `['constrained_repair', 'decision_tool', 'extracted_decision_tool', 'sql_tool']`
- Adapter-selected non-tool domains/cases: `2/3`
- Weights global promotion: `False`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `domain_balance_matches_matrix` | `True` | `{"adapter_selected_non_tool_cases": 3, "adapter_selected_non_tool_domains": 2, "cases": 96, "families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "matrix_cases": 96, "matrix_runs": 9, "max_domain_base_mean": 0.485, "min_case_delta_vs_base": 0.44, "min_domain_delta_vs_base": 0.5...` |  |
| `non_tool_domain_lift_is_broad` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "max_domain_base_mean": 0.485, "min_case_delta_vs_base": 0.44, "min_domain_delta_vs_base": 0.515, "min_domain_selected_mean": 1.0, "non_tool_cases": 24, "non_tool_runs": 6, "selected_passes": 24, "selected_wins_vs_base": 24}` | This is per-domain balance over local/synthetic GDP-style cases, not external representativeness. |
| `source_rag_lift_is_broad_across_non_tool_domains` | `True` | `{"min_source_delta_vs_base": 0.13, "source_positive_domains": ["architect_studio_v1", "analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources", "founder_comms_v2_augmented_style", "finance_recon_v1"], "threshold": 0.1}` |  |
| `repair_selection_lift_is_broad_across_non_tool_domains` | `True` | `{"min_selected_delta_vs_full": 0.209, "repair_selection_positive_domains": ["architect_studio_v1", "analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources", "founder_comms_v2_augmented_style", "finance_recon_v1"], "threshold": 0.15}` | This checks the selected/repair path beats the unrepaired full baseline per domain; selection policy integrity remains audited separately. |
| `tool_contract_cases_are_accounted_separately` | `True` | `{"non_tool_cases": 24, "threshold": 72, "tool_contract_cases": 72, "tool_contract_runs": 3}` | Tool-contract probes may support weights/tool evidence, but they are not counted as GDP-style non-tool domain balance. |
| `selected_route_breadth_is_not_one_trick` | `True` | `{"min_route_families": 4, "min_tool_selected_non_tool_domains": 4, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", "sql_tool"], "tool_selected_domains": ["analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1"], "tool_selected_non_tool_cases": 16}` | Some domains legitimately use constrained repair rather than tools; this check requires route breadth, not tools everywhere. |
| `weights_signal_is_bounded_not_global` | `True` | `{"adapter_selected_domains": ["analytics_sql_v1", "founder_comms_v2_augmented_style"], "adapter_selected_non_tool_cases": 3, "gdp_layer_summary": {"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "adapter_selected_non_tool_mean_delta": -0.005, "gdp_style_ready_cases": 24, "matrix_cases": 96, "matrix_runs": 9, "no...` | LoRA/weights are exercised and selectively routed; this check blocks treating them as the global source of the gain. |
| `gdp_layer_coverage_matches_domain_balance` | `True` | `{"domain_balance_adapter_selected_cases": 3, "domain_balance_non_tool_cases": 24, "domain_balance_tool_contract_cases": 72, "domain_balance_tool_selected_cases": 16, "gdp_layer_summary": {"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "adapter_selected_non_tool_mean_delta": -0.005, "gdp_style_ready_cases": 24, ...` |  |

## Runs

| domain | family | cases | base | selected | delta | min case delta | source delta | selected-full delta | selected source counts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `architect_studio_v1` | `architecture_design` | 4 | `0.41` | `1.0` | `0.59` | `0.44` | `0.24` | `0.289` | `{'full_constrained_repaired': 4}` |
| `analytics_sql_v1` | `analytics_sql` | 4 | `0.351` | `1.0` | `0.649` | `0.609` | `0.296` | `0.233` | `{'full_sql_tool': 3, 'full_with_adapter_sql_tool': 1}` |
| `member_benefits_v4_noisy_manual` | `benefits_policy` | 4 | `0.318` | `1.0` | `0.682` | `0.633` | `0.298` | `0.24` | `{'full_extracted_decision_tool': 4}` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | `field_ops_ocr` | 4 | `0.271` | `1.0` | `0.729` | `0.692` | `0.26` | `0.409` | `{'full_extracted_decision_tool': 4}` |
| `founder_comms_v2_augmented_style` | `founder_comms` | 4 | `0.485` | `1.0` | `0.515` | `0.444` | `0.22` | `0.209` | `{'full_constrained_repaired': 2, 'full_with_adapter_constrained_repaired': 2}` |
| `finance_recon_v1` | `finance_reconciliation` | 4 | `0.293` | `1.0` | `0.707` | `0.679` | `0.13` | `0.368` | `{'full_decision_tool': 4}` |
| `tool_call_lora_probe_v2_seed2606` | `induced_tool_contract` | 24 | `0.347` | `1.0` | `0.653` | `0.455` | `0.337` | `0.066` | `{'source_tool_induced_guard': 24}` |
| `tool_call_lora_probe_v2_seed99` | `induced_tool_contract` | 24 | `0.299` | `1.0` | `0.701` | `0.417` | `0.701` | `0.0` | `{'source_tool_induced_guard': 24}` |
| `tool_call_lora_probe_v2_seed123` | `induced_tool_contract` | 24 | `0.368` | `1.0` | `0.632` | `0.364` | `0.333` | `0.066` | `{'source_tool_induced_guard': 24}` |
