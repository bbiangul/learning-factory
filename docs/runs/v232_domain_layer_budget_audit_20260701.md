# Domain Layer Budget Audit

- Status: `domain_layer_budget_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: Per-domain layer budgets are non-additive measured contrasts, not causal Shapley attribution.

## Summary

- Domains: `6`
- Cases: `24`
- Minimum selected delta vs base: `0.515`
- Minimum source/RAG delta: `0.131`
- Minimum finishing delta vs full: `0.209`
- Tool-selected domains: `4`
- Tool-selected cases: `16`
- Adapter-selected domains: `2`
- Adapter-selected cases: `3`

## Domain Budgets

| domain | cases | base | selected | selected delta | source/RAG | tools | finishing | adapter selected cases |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| architect_studio_v1 | 4 | 0.41 | 1.0 | 0.59 | 0.24 | 0.021 | 0.289 | 0 |
| analytics_sql_v1 | 4 | 0.351 | 1.0 | 0.649 | 0.296 | 0.091 | 0.233 | 1 |
| member_benefits_v4_noisy_manual | 4 | 0.318 | 1.0 | 0.682 | 0.297 | 0.035 | 0.24 | 0 |
| field_ops_v5_adversarial_scanned_pdf_sources | 4 | 0.271 | 1.0 | 0.729 | 0.259 | 0.024 | 0.409 | 0 |
| founder_comms_v2_augmented_style | 4 | 0.485 | 1.0 | 0.515 | 0.22 | 0.006 | 0.209 | 2 |
| finance_recon_v1 | 4 | 0.293 | 1.0 | 0.707 | 0.131 | 0.159 | 0.368 | 0 |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"contribution_budget_status": "contribution_budget_verified", "domain_balance_status": "domain_balance_verified", "gdp_style_layer_coverage_status": "gdp_style_layer_coverage_verified"}` |  |
| `non_tool_domain_rows_complete` | `True` | `{"matrix_cases": 96, "summary": {"adapter_selected_cases": 3, "adapter_selected_domains": 2, "cases": 24, "domains": 6, "max_adapter_selected_delta": 0.022, "min_finishing_delta_vs_full": 0.209, "min_selected_delta_vs_base": 0.515, "min_source_rag_delta": 0...` | The per-domain budget covers the six GDP-style non-tool domains and keeps tool-contract seed runs separate. |
| `per_domain_lift_not_aggregate_masked` | `True` | `{"domain_balance": {"adapter_selected_non_tool_cases": 3, "adapter_selected_non_tool_domains": 2, "cases": 96, "families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "matrix_cases...` | Every GDP-style non-tool domain must independently show material selected lift. |
| `source_and_finishing_positive_in_every_domain` | `True` | `{"domain_balance": {"adapter_selected_non_tool_cases": 3, "adapter_selected_non_tool_domains": 2, "cases": 96, "families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "matrix_cases...` | This is per-domain evidence for source/RAG plus downstream repair/selection lift, not additive causal attribution. |
| `tools_are_domain_specific_not_overclaimed` | `True` | `{"domain_rows": [{"adapter_only_delta": 0.011, "adapter_selected_cases": 0, "adapter_selected_delta": 0.0, "adapter_tools_delta": -0.064, "base_mean": 0.41, "cases": 4, "domain": "architect_studio_v1", "finishing_delta_vs_full": 0.289, "full_system_delta": ...` | Tools are broad but still route/domain specific; the audit does not claim every domain required tools equally. |
| `weights_are_sparse_not_domain_driver` | `True` | `{"adapter_selected_cases": 3, "adapter_selected_domains": 2, "contribution_weights": {"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "production_adapter_cases": 3, "production_case_fraction": 0.0312, "same_surfac...` | Weights are allowed as sparse selected wins; they cannot be described as the driver across all domains. |
| `non_additive_budget_consistent` | `True` | `{"contribution_budget": {"base_mean": 0.342, "budget_type": "non_additive_layer_evidence_budget", "cases": 96, "gdp_style_non_tool_slice": {"adapter_only_mean_delta": -0.008, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.005, "cases": 24, "...` | Domain rows are a budget view over overlapping contrasts; they are not a causal Shapley split. |

## Allowed Claims

- Each GDP-style non-tool domain independently shows selected lift over base.
- Source/RAG and downstream finishing lift are visible in every GDP-style non-tool domain.
- Tools are important but route/domain specific; they are not claimed as equally required in every domain.
- LoRA/weights remain sparse conditional evidence, not a cross-domain driver.

## Forbidden Claims

- The per-domain layer budget is an additive causal decomposition.
- Tool-contract seed cases are GDP-style domain-balance evidence.
- LoRA/weights drove every GDP-style domain.
- A single easy domain explains the 96-case selected lift.
