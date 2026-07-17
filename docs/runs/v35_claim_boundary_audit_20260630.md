# Learning Factory Claim Boundary Audit

- Status: `claim_boundary_verified`
- Passed: `True`
- Product position: `system_learning_with_weights_optional_experimental`
- Closed requirement: `weights_positive_result_or_explicit_product_claim_that_weights_are_not_required`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `synthetic_system_claim_supported` | `True` | `{"cases": 92, "layer_status": "layer_isolation_verified", "production_clean_cases": 92, "proof_status": "synthetic_system_proof_verified", "wins": 92}` | Synthetic local validators are not human/expert certification. |
| `layer_attribution_claim_supported` | `True` | `{"repair_selection": {"mean_delta": 0.094, "negative_cases": 0, "positive_cases": 34, "present_cases": 92, "zeroish_cases": 58}, "source_rag": {"mean_delta": 0.415, "negative_cases": 4, "positive_cases": 84, "present_cases": 92, "zeroish_cases": 4}, "tools_...` |  |
| `weights_optional_product_claim_supported` | `True` | `{"adapter_selected_vs_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 92, "zeroish_cases": 91}, "adapter_tools_vs_tools": {"mean_delta": -0.003, "negative_cases": 4, "positive_cases": 3, "present_cases": 92, "zer...` | This supports a product claim that weights are optional/experimental here; it is not a weights-positive result. |
| `weights_positive_claim_forbidden` | `True` | `{"adapter_selected_vs_selected_mean_delta": -0.001, "adapter_tools_vs_tools_mean_delta": -0.003, "weights_promoted_runs": 0}` |  |
| `real_user_claim_forbidden` | `True` | `{"open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_expert_review_for_open_ended_quality", "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required"]}` |  |
| `human_expert_claim_forbidden` | `True` | `{"open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_expert_review_for_open_ended_quality", "weights_positive_result_or_explicit_product_claim_that_weights_are_not_required"]}` |  |

## Allowed Claims

- Synthetic system-level learning proof: the weak local base model is materially improved by the factory-selected route across the current held-out GDP-style synthetic matrix.
- Layer attribution proof: source/RAG, structured tools/execution, repair, selection, and LoRA/weights were separately exercised and measured.
- Weights are optional and experimental for the current product proof: the selected production route does not require LoRA promotion.

## Forbidden Claims

- The current proof uses real/anonymized user material.
- The current proof is blind human/expert-reviewed.
- LoRA/weights are globally promoted.
- The base model weights alone reliably learned the domains.

## Remaining Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_expert_review_for_open_ended_quality`
