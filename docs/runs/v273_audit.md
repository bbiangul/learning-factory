# Current Claim Boundary Audit

- Status: `current_claim_boundary_verified`
- Passed: `True`
- Goal complete: `False`
- Core synthetic objective complete: `True`
- External admission complete: `False`
- Caveat: V228 audits current claim language and artifacts; it does not add external evidence.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `v211_core_verified_external_open` | `True` | `{"base_mean": 0.342, "cases": 96, "core_requirements": 33, "core_requirements_satisfied": 33, "core_synthetic_objective_complete": true, "external_admission_complete": false, "external_open_requirements": ["real_or_anonymized_user_domain_material", "blind_h...` | This is the core synthetic/local proof, not full external admission. |
| `v210_dossier_keeps_external_open` | `True` | `{"external_complete": false, "goal_complete": false, "passed": true, "status": "core_proof_ready_external_admission_open"}` |  |
| `v224_critique_ledger_not_hiding_external_gates` | `True` | `{"completion_goal_complete": false, "external_complete": false, "external_open_requirements": ["blind_human_or_domain_expert_review", "real_or_anonymized_user_domain_material", "user_perspective_interaction_review"], "open_external_gates": 3, "passed": true...` |  |
| `v226_domain_balance_prevents_aggregate_masking` | `True` | `{"min_domain_delta_vs_base": 0.515, "non_tool_cases": 24, "passed": true, "selected_wins_vs_base_non_tool": 24, "status": "domain_balance_verified", "weights_global_promotion": false}` | This is local/synthetic domain-balance evidence, not external representativeness. |
| `v227_external_gates_ready_but_not_admitted` | `True` | `{"admission_contract_false_positive_checks_passed": true, "admission_contract_required_return_groups": ["real_user_same_pack_proof", "standard_blind_review", "user_loop_interaction_review"], "admission_contract_status": "external_admission_contract_verified...` | Readiness is not external evidence. |
| `docs_reference_current_boundary_artifacts` | `True` | `{"failures": [], "required_tokens": ["V211", "V226", "V227", "V228", "V230", "V231", "V232", "V233", "V234"]}` |  |
| `paper_matches_current_boundary` | `True` | `{"missing": [], "paper": "docs/paper_final_20260703.md"}` |  |
| `gdp_scope_is_local_style_and_caveated` | `True` | `{"docs_with_gdp": ["docs/README.md", "docs/learning_factory_proof_plan.md", "docs/paper_final_20260703.md", "docs/paper_learning_factory_20260701.md", "docs/paper_draft_revised_20260627.md", "docs/runs/learning_factory_novelty_position_20260630.md", "docs/r...` |  |
| `weights_scope_is_selective_or_gated` | `True` | `{"docs_with_weights": ["docs/README.md", "docs/learning_factory_proof_plan.md", "docs/paper_final_20260703.md", "docs/paper_learning_factory_20260701.md", "docs/paper_draft_revised_20260627.md", "docs/runs/learning_factory_novelty_position_20260630.md", "do...` |  |
| `model_learning_claims_are_weights_off_grounded` | `True` | `{"passed": true, "ungrounded_model_learning_claims": []}` | every 'the model learned/internalized' claim must sit near a retrieval-off/bare-lane qualifier (lookup-vs-learning boundary) |
| `forbidden_current_overclaims_absent` | `True` | `{"findings": []}` |  |

## Allowed Claims

- Core synthetic/local proof: V211 verifies 9 runs, 96 cases, base mean 0.342, selected mean 1.000, +0.658 selected lift, 96/96 selected wins, 96/96 production-clean cases, and 33/33 core requirements.
- Domain-balance proof: V226 verifies all 6 non-tool GDP-style domains independently pass and keeps 72 tool-contract seed cases separate.
- External-gate readiness proof: V227 verifies the three external returns are actionable and false-positive guarded, while still leaving the full goal open.
- LoRA/weights claim: adapters were exercised and selectively routed only when they win on the same surface; global LoRA promotion is not admitted.
- Contribution-budget claim: V231 verifies the layer contribution readout is non-additive, with source/RAG and tools as large measured levers, repair/selection as finishing levers, and LoRA/weights as sparse conditional evidence.
- Domain-layer budget claim: V232 verifies the six GDP-style non-tool domains have per-domain non-additive layer budgets, with source/RAG and finishing lift visible in every domain and LoRA/weights still sparse.
- Verified flywheel asset claim: V233 verifies that synthetic/local verified outcomes are converted into reusable eval, playbook, learned-context, product-routing, and gated adapter assets under verification boundaries.
- External-admission contract claim: V234 verifies the exact returned-evidence contract for the three open external gates and confirms it is still non-admitting.

## Forbidden Claims

- The current proof is an official GDPval leaderboard result.
- The full learning-factory goal is complete.
- External proof/admission is complete.
- Real/anonymized user-domain material has been admitted.
- Blind human/domain or user-loop review has been completed and admitted.
- LoRA/weights are globally promoted.
- The model weights alone reliably learned all domains.
- The V234 admission contract is itself returned external evidence.

## Remaining Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_domain_expert_review`
- `user_perspective_interaction_review`
