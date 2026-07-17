# Weights Lane Admission Audit

- Status: `weights_lane_exercised_conditional_not_globally_admitted`
- Passed: `True`
- Admission decision: `admit_conditional_weights_signal_do_not_globally_promote`
- Replayable adapters: `True`
- Conditional weight signal admitted: `True`
- Weights globally admitted: `False`

## Summary

- Formal matrix: `9` runs, `96` cases
- Tool LoRA: `3` runs, `72` seed-cases
- Adapter+source vs source mean delta: `0.181`
- Adapter+source vs source clean delta: `22`
- Guard-saturated mean delta: `0.0`
- GDP weights gates inspected: `2`
- GDP promotion ready: `False`
- Adapter artifact identities hash-recorded: `3`
- Minimum adapter artifact size: `18192384` bytes

## Checks

| check | passed | evidence | caveat |
|---|---:|---|---|
| `weights_contribution_audit_current_and_conservative` | `True` | `{"passed": true, "promotion_decision": "do_not_globally_promote_lora", "status": "weights_contribution_audited_not_promoted"}` |  |
| `formal_matrix_adapter_lanes_complete` | `True` | `{"adapter_only": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_cases": 96, "zeroish_cases": 38}, "adapter_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 96, "zeroish_cases": 95}, "adapter_tools": {"mean_delta": -0.003, "negative_cases": 4, "positive_cases": 3, "present_cases": 96, ...` |  |
| `tool_lora_adapter_artifacts_replayable` | `True` | `{"adapter_artifact_hash_count": 3, "adapter_artifact_min_model_bytes": 18192384, "required_min_model_bytes": 1000000, "run_count": 3, "runs": [{"adapter_artifacts": [{"base_model_name_or_path": "google/gemma-4-E4B-it", "min_model_bytes": 1000000, "model_bytes": 18192384, "path": "docs/runs/v29_tool_call_lora_probe_gemma4_v1_seed2606_rank8e8/adapter", "pef...` | Replayable means the referenced Gemma 4 E4B-it LoRA adapter files are still present, hash-recorded, and above the anti-stub size floor; it does not mean this audit retrained them. |
| `tool_lora_train_heldout_split_clean` | `True` | `{"runs": [{"heldout_count": 24, "run_dir": "docs/runs/v32_tool_call_lora_probe_gemma4_v1_seed2606_induced_guard", "split_overlap": [], "train_count": 20}, {"heldout_count": 24, "run_dir": "docs/runs/v32_tool_call_lora_probe_gemma4_v2_seed99_induced_guard", "split_overlap": [], "train_count": 20}, {"heldout_count": 24, "run_dir": "docs/runs/v32_tool_call_l...` |  |
| `conditional_tool_contract_weight_signal` | `True` | `{"adapter_source_metric": {"baseline": "source_tool", "baseline_clean_cases": 41, "baseline_mean": 0.795, "clean_case_delta": 22, "lane": "adapter_source_tool", "lane_clean_cases": 63, "lane_mean": 0.976, "mean_delta": 0.181}, "adapter_source_tool_vs_source_tool_clean_delta": 22, "adapter_source_tool_vs_source_tool_mean_delta": 0.181, "runs": 3, "seed_cas...` | This isolates a narrow weights-with-source/tool-contract behavior, not broad professional-domain mastery. |
| `deterministic_guard_saturates_weight_delta` | `True` | `{"adapter_guard_vs_no_adapter_guard_clean_delta": 0, "adapter_guard_vs_no_adapter_guard_mean_delta": 0.0, "guard_metric": {"baseline": "source_tool_induced_guard", "baseline_clean_cases": 72, "baseline_mean": 1.0, "clean_case_delta": 0, "lane": "adapter_source_tool_induced_guard", "lane_clean_cases": 72, "lane_mean": 1.0, "mean_delta": 0.0}}` | Once the stronger deterministic guard is induced, both adapter and no-adapter routes hit the clean ceiling. |
| `gdp_style_weight_promotion_not_admitted` | `True` | `{"gates": [{"adapter_tools_vs_tools": {"losses": 1, "mean": 0.21, "n": 3, "ties": 0, "wins": 2}, "exists": true, "full_with_adapter_vs_full": {"losses": 1, "mean": 0.064, "n": 3, "ties": 0, "wins": 2}, "hygiene_gate_passed": false, "large_regression_count": 2, "n_cases": 3, "path": "docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights/weight...` | The GDP-style weights gates are documented and do not admit global LoRA promotion. |
| `global_weight_overclaim_blocked` | `True` | `{"any_gdp_gate_promoted": false, "promotion_decision": "do_not_globally_promote_lora"}` |  |

## User Reading

Weights did run, and there is a real conditional signal in the tool-contract lane. That signal is not yet the main product proof: stronger source/tool/guard routes erase the adapter delta, and GDP-style weights gates still block global LoRA promotion.

## Allowed Claims

- LoRA/weights were exercised with persisted adapter artifacts on the audited tool-contract seeds.
- A conditional adapter+source tool-contract signal exists before deterministic guards saturate the task.
- The current factory proof may treat weights as optional/experimental and measured.

## Forbidden Claims

- LoRA/weights are globally promoted for the current GDP-style proof.
- Weights-only professional-domain learning is proven reliable.
- The learning factory goal is complete without real/anonymized user evidence and blind review.

## Next Experiment

Run a fresh real/anonymized user-domain pack with base, source/RAG, tools, repair, LoRA-only, LoRA+source/tools, and selected routes; admit weights only if same-surface LoRA controls win without large regressions under blind review.
