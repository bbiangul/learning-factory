# User Contribution Audit

- Status: `user_contribution_view_verified`
- Passed: `True`
- Goal complete: `False`
- Safe claim: From the user's point of view, the verified lift comes primarily from source grounding, tools/execution, repair, and strict selection. LoRA/weights were exercised and measured, but remain optional and not globally promoted.

## Summary

- Runs: `9`
- Cases: `96`
- Base mean: `0.342`
- Selected mean: `1.0`
- Selected delta vs base: `0.658`
- Source/RAG mean delta: `0.403`
- Tools/execution mean delta: `0.51`
- Repair/selection mean delta: `0.106`
- Adapter-only mean delta: `0.111`
- Adapter+tools mean delta: `-0.003`
- Adapter-selected mean delta: `-0.001`
- Tool-selected cases: `88`
- Repair/selection-selected cases: `96`
- Adapter-selected cases: `3`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"layer_status": "layer_isolation_verified", "weights_status": "weights_contribution_audited_not_promoted"}` |  |
| `user_view_covers_matrix` | `True` | `{"card_cases": 96, "cards": 9, "layer_cases": 96, "matrix_cases": 96, "matrix_runs": 9}` |  |
| `weak_base_and_factory_lift_visible` | `True` | `{"base_mean": 0.342, "cases": 96, "selected_delta_vs_base": 0.658, "selected_wins_vs_base": 96}` |  |
| `source_rag_materially_contributes` | `True` | `{"mean_delta": 0.403, "negative_cases": 4, "positive_cases": 88, "present_cases": 96, "zeroish_cases": 4}` |  |
| `tools_execution_materially_contributes` | `True` | `{"tool_selected_cases": 88, "tools_vs_base": {"mean_delta": 0.51, "negative_cases": 2, "positive_cases": 84, "present_cases": 96, "zeroish_cases": 10}}` |  |
| `repair_selection_materially_contributes` | `True` | `{"repair_or_selection_selected_cases": 96, "selected_vs_full": {"mean_delta": 0.106, "negative_cases": 0, "positive_cases": 38, "present_cases": 96, "zeroish_cases": 58}}` |  |
| `weights_isolated_without_global_promotion` | `True` | `{"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_cases": 96, "zeroish_cases": 38}, "adapter_selected_cases": 3, "adapter_selected_vs_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 96, "zeroish_cases": 95}, "adapter_tools...` | Weights can show local or conditional signal, but this audit preserves the no-global-promotion boundary. |

## Domain Cards

| domain | cases | source delta | tools delta | repair/selection delta | adapter-only delta | adapter+tools delta | adapter-selected delta | reading |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 0.24 | 0.021 | 0.289 | 0.011 | -0.064 | 0.0 | architect_studio_v1: source grounding plus tools were measured but not the lead route; repair/selection carried the user-safe route; weights were noisy or regressive. |
| `analytics_sql_v1` | 4 | 0.296 | 0.091 | 0.233 | -0.019 | -0.047 | -0.025 | analytics_sql_v1: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights were neutral or mixed. |
| `member_benefits_v4_noisy_manual` | 4 | 0.298 | 0.036 | 0.24 | -0.035 | 0.016 | 0.0 | member_benefits_v4_noisy_manual: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights were neutral or mixed. |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 0.26 | 0.025 | 0.409 | -0.013 | -0.026 | 0.0 | field_ops_v5_adversarial_scanned_pdf_sources: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights were neutral or mixed. |
| `founder_comms_v2_augmented_style` | 4 | 0.22 | 0.006 | 0.209 | -0.0 | 0.058 | -0.007 | founder_comms_v2_augmented_style: source grounding plus tools were measured but not the lead route; repair/selection carried the user-safe route; weights helped locally but stayed behind the same strict selector. |
| `finance_recon_v1` | 4 | 0.13 | 0.159 | 0.368 | 0.006 | 0.001 | 0.0 | finance_recon_v1: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights were neutral or mixed. |
| `tool_call_lora_probe_v2_seed2606` | 24 | 0.337 | 0.653 | 0.066 | 0.24 | 0.0 | 0.0 | tool_call_lora_probe_v2_seed2606: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights changed behavior before stronger factory controls. |
| `tool_call_lora_probe_v2_seed99` | 24 | 0.701 | 0.701 | 0.0 | 0.152 | 0.0 | 0.0 | tool_call_lora_probe_v2_seed99: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights changed behavior before stronger factory controls. |
| `tool_call_lora_probe_v2_seed123` | 24 | 0.333 | 0.632 | 0.066 | 0.062 | 0.0 | 0.0 | tool_call_lora_probe_v2_seed123: source grounding plus tools/execution were selected; repair/selection carried the user-safe route; weights changed behavior before stronger factory controls. |

## Forbidden Claims

- LoRA/weights are globally promoted.
- Weights-only learning explains the production proof.
- The full learning-factory goal is complete without external evidence.
