# Learning Factory Goal Status Audit

- Status: `system_proof_verified_external_validity_open`
- Goal complete: `False`
- Requirements satisfied: `10/12`
- Current safe claim: Synthetic system-level learning and layer attribution are verified; weights are optional/experimental for the current product proof.

## Requirements

| requirement | status | evidence | caveat |
|---|---|---|---|
| `deliberately_weak_base_model` | `satisfied` | `{"base_mean": 0.344, "model": "google/gemma-4-E4B-it", "threshold": "<= 0.60"}` | The base is deliberately weak relative to the current synthetic GDP-style matrix. |
| `factory_materially_stronger_than_base` | `satisfied` | `{"cases": 92, "delta": 0.656, "user_selected_mean": 1.0, "wins": 92}` |  |
| `heldout_gdp_style_domain_matrix` | `satisfied` | `{"cases": 92, "proof_status": "synthetic_system_proof_verified", "runs": 8}` | This is GDP-style synthetic/local held-out evidence, not official GDPval certification. |
| `production_clean_current_matrix` | `satisfied` | `{"cases": 92, "production_clean_cases": 92, "production_clean_runs": 8, "runs": 8}` | Validator-clean does not equal human/expert-certified quality. |
| `source_rag_layer_isolated` | `satisfied` | `{"mean_delta": 0.415, "negative_cases": 4, "positive_cases": 84, "present_cases": 92, "zeroish_cases": 4}` |  |
| `tools_layer_isolated` | `satisfied` | `{"mean_delta": 0.526, "negative_cases": 2, "positive_cases": 80, "present_cases": 92, "tool_selected_cases": 84, "zeroish_cases": 10}` | This includes structured execution/guards in the tool-contract runs. |
| `repair_and_selection_layers_isolated` | `satisfied` | `{"mean_delta": 0.094, "negative_cases": 0, "positive_cases": 34, "present_cases": 92, "repair_or_selection_selected_cases": 92, "zeroish_cases": 58}` |  |
| `lora_weights_exercised_and_gated` | `satisfied` | `{"adapter_only": {"mean_delta": 0.116, "negative_cases": 13, "positive_cases": 45, "present_cases": 92, "zeroish_cases": 34}, "adapter_tools": {"mean_delta": -0.003, "negative_cases": 4, "positive_cases": 3, "present_cases": 92, "zeroish_cases": 85}, "produ...` | Weights are measured and optional/experimental, not globally promoted. |
| `extraction_rows_not_copied_from_hidden_answers` | `satisfied` | `{"packs": 2, "passed_tasks": 8, "tasks": 8}` | This strengthens extracted-decision lanes but does not make the extractor domain-generic. |
| `claim_boundary_prevents_overclaiming` | `satisfied` | `{"allowed_claims": ["Synthetic system-level learning proof: the weak local base model is materially improved by the factory-selected route across the current held-out GDP-style synthetic matrix.", "Layer attribution proof: source/RAG, structured tools/execu...` |  |
| `real_or_anonymized_user_domain_material` | `open` | `{"remaining_open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_expert_review_for_open_ended_quality"]}` |  |
| `blind_human_or_expert_review` | `open` | `{"remaining_open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_expert_review_for_open_ended_quality"]}` |  |

## Remaining Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_expert_review`

## Forbidden Claims

- The current proof uses real/anonymized user material.
- The current proof is blind human/expert-reviewed.
- LoRA/weights are globally promoted.
- The base model weights alone reliably learned the domains.
