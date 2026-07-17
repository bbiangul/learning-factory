# User-Perspective Learning Loop Audit

- Status: `user_perspective_learning_loop_verified`
- Passed: `True`
- Domains: `7`
- First learning plan correct: `7/7`
- First answer asks before answering: `7/7`
- Context learning correct: `7/7`
- Later plan answerable from context: `7/7`
- Later answer from context: `7/7`
- Tool-required domains correct: `3/3`
- Source-only shortcut blocked: `7/7`
- Weights not globally promoted: `7/7`
- Learning-plan surface: `Engine.plan_learning_layers / POST /learning-plan`

## Checks

- `normal_learn_surface_teaches_interview_and_source`: `True`
- `first_plan_exposes_missing_user_context_before_answer`: `True`
- `first_answer_asks_before_answering`: `True`
- `interview_answers_become_learning_material`: `True`
- `later_plan_uses_learned_context_and_all_layers`: `True`
- `later_answer_is_grounded_in_learned_context`: `True`
- `tool_need_is_explicit_for_executable_domains`: `True`
- `computer_recommendation_behaves_like_specialist_intake`: `True`
- `source_rag_not_treated_as_self_learning_by_itself`: `True`
- `weights_are_measured_but_not_globally_promoted`: `True`

## Domains

- `architect_studio_v1`: first plan asks `True`, later plan answerable `True`, tools `optional_if_files_or_computation_are_supplied`, weights `shadow_measure_or_conditional_route_only`
- `analytics_sql_v1`: first plan asks `True`, later plan answerable `True`, tools `required`, weights `shadow_measure_or_conditional_route_only`
- `member_benefits_v4_noisy_manual`: first plan asks `True`, later plan answerable `True`, tools `optional_if_files_or_computation_are_supplied`, weights `shadow_measure_or_conditional_route_only`
- `field_ops_v5_adversarial_scanned_pdf_sources`: first plan asks `True`, later plan answerable `True`, tools `required`, weights `shadow_measure_or_conditional_route_only`
- `founder_comms_v2_augmented_style`: first plan asks `True`, later plan answerable `True`, tools `optional_if_files_or_computation_are_supplied`, weights `shadow_measure_or_conditional_route_only`
- `finance_recon_v1`: first plan asks `True`, later plan answerable `True`, tools `required`, weights `shadow_measure_or_conditional_route_only`
- `computer_recommendation_learned`: first plan asks `True`, later plan answerable `True`, tools `optional_if_files_or_computation_are_supplied`, weights `shadow_measure_or_conditional_route_only`
