# GDP-Style Layer Coverage Audit

- Status: `gdp_style_layer_coverage_verified`
- Passed: `True`
- Goal complete: `False`
- Safe claim: On the 24 GDP-style non-tool held-out cases, source/RAG and repair are material, tools are selected for executable workflows, bounded final selection wins and stays clean, and LoRA/weights are measured and gated without global promotion. The stronger adapter-only signal is reported separately on the 72 tool-contract seed cases.

## Summary

- Matrix cases: `96`
- GDP-style non-tool cases: `24`
- Tool-contract seed cases: `72`
- Source/RAG non-tool mean delta: `0.241`
- Tools non-tool mean delta: `0.056`
- Repair non-tool mean delta: `0.123`
- Repair/selection non-tool mean delta: `0.291`
- Selection non-tool mean delta: `0.645`
- Adapter-only non-tool mean delta: `-0.008`
- Adapter-selected non-tool mean delta: `-0.005`
- Adapter-only tool-contract mean delta: `0.151`
- Non-tool tool-selected cases: `16`
- Non-tool repair candidate cases: `24`
- Non-tool adapter-selected cases: `3`
- Weights global promotion: `False`

## Checks

| check | passed | evidence | caveat |
|---|---:|---|---|
| `input_audits_passed` | `True` | `{"gdp_style_status": "gdp_style_eval_cases_verified", "layer_contribution_status": "layer_contribution_decision_verified", "layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_status": "layer_isolation_verified", "selection_integrity_status": "selection_integrity_verified", "selection_policy_status": "selection_policy_verified", "wei...` |  |
| `gdp_style_slice_matches_eval_audit` | `True` | `{"gdp_style_summary": {"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "gdp_style_ready_cases": 24, "non_tool_cases": 24, "non_tool_runs": 6}, "non_tool_slice": {"cases": 24, "domains": ["architect_studio_v1", "analytics_sql_v1", "member_benefits_v4_noisy_manual", "field_...` | Domain IDs and family names differ in granularity; the case count is the hard alignment check. |
| `non_tool_metrics_have_complete_denominators` | `True` | `{"cases": 24, "metric_present_cases": {"adapter_only_vs_base": 24, "adapter_selected_vs_selected": 24, "adapter_tools_vs_tools": 24, "repair_vs_full": 24, "selected_vs_base": 24, "selected_vs_full": 24, "source_rag_vs_base": 24, "tools_vs_base": 24}}` |  |
| `source_rag_material_on_gdp_style_cases` | `True` | `{"mean_delta": 0.241, "negative_cases": 0, "positive_cases": 24, "present_cases": 24, "zeroish_cases": 0}` |  |
| `tools_execution_used_on_gdp_style_cases` | `True` | `{"route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", "sql_tool"], "tool_selected_cases": 16, "tools_vs_base": {"mean_delta": 0.056, "negative_cases": 2, "positive_cases": 12, "present_cases": 24, "zeroish_cases": 10}}` | The GDP-style tool claim is selected execution coverage; aggregate tool-only delta is reported but not used as the admission rule. |
| `repair_material_on_gdp_style_cases` | `True` | `{"repair_candidate_cases": 24, "repair_sources": {"full_constrained_repaired": 16, "full_repaired": 8}, "repair_vs_full": {"mean_delta": 0.123, "negative_cases": 1, "positive_cases": 14, "present_cases": 24, "zeroish_cases": 9}}` | Repair is measured against unrepaired full/source-tool baselines, separately from bounded selection. |
| `selection_wins_clean_on_gdp_style_cases` | `True` | `{"selected_clean_cases": 24, "selected_vs_base": {"mean_delta": 0.645, "negative_cases": 0, "positive_cases": 24, "present_cases": 24, "zeroish_cases": 0}, "selected_vs_full": {"mean_delta": 0.291, "negative_cases": 0, "positive_cases": 24, "present_cases": 24, "zeroish_cases": 0}, "selected_wins_vs_base": 24, "selection_integrity_status": "selection_inte...` | Selected GDP-style outputs must win and stay clean, while the selection mechanism remains bounded by V120/V163. |
| `lora_weights_measured_and_gated_on_gdp_style_cases` | `True` | `{"adapter_only_vs_base": {"mean_delta": -0.008, "negative_cases": 3, "positive_cases": 2, "present_cases": 24, "zeroish_cases": 19}, "adapter_selected_cases": 3, "adapter_selected_vs_selected": {"mean_delta": -0.005, "negative_cases": 1, "positive_cases": 0, "present_cases": 24, "zeroish_cases": 23}, "adapter_tools_vs_tools": {"mean_delta": -0.01, "negati...` | This proves GDP-style adapter lanes were measured and gated, not that LoRA is a globally positive GDP-style contributor. |
| `tool_contract_weight_signal_is_separated` | `True` | `{"non_tool_adapter_selected_vs_selected": {"mean_delta": -0.005, "negative_cases": 1, "positive_cases": 0, "present_cases": 24, "zeroish_cases": 23}, "tool_contract_adapter_only_vs_base": {"mean_delta": 0.151, "negative_cases": 10, "positive_cases": 43, "present_cases": 72, "zeroish_cases": 19}, "tool_contract_cases": 72, "weights_globally_admitted": false}` | The strongest adapter-only positive signal remains separated from the non-tool GDP-style claim. |

## Forbidden Claims

- The 72 tool-contract seed cases are GDP-style non-tool work samples.
- LoRA is globally promoted by the GDP-style non-tool slice.
- Aggregate 96-case layer attribution can be quoted without separating the GDP-style and tool-contract slices.
