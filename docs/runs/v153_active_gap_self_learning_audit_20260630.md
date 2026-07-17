# Active Gap Self-Learning Audit

- Status: `active_gap_learning_verified`
- Passed: `True`
- Cases: `8`
- Domains: `analytics_sql, architecture_design, benefits_policy, computer_recommendation, field_ops_ocr, finance_reconciliation`
- Base mean: `0.3`
- Learned mean: `1.0`
- Delta vs base: `0.7`
- Underspecified base mean: `0.067`
- Underspecified learned mean: `1.0`
- Ask cases correct: `6/6`
- Sufficient-context controls correct: `2/2`
- Layer source: `specialist_question_policy_from_domain_playbooks`
- Product surface: `Engine.diagnose_knowledge_gap`
- Weights claimed: `False`

## Checks

- `active_gap_eval_spans_domains`: `True`
- `base_or_shallow_rag_is_weak_on_underspecified_tasks`: `True`
- `learned_policy_materially_improves_gap_behavior`: `True`
- `underspecified_tasks_ask_domain_specific_questions`: `True`
- `sufficient_context_tasks_do_not_false_positive`: `True`
- `no_weights_overclaim`: `True`
- `product_surface_exposed`: `True`

## Case Scores

- `computer_underspecified_001`: base `0.0`, learned `1.0`, decision `ask_clarifying_questions`
- `architecture_underspecified_001`: base `0.0`, learned `1.0`, decision `ask_clarifying_questions`
- `analytics_underspecified_001`: base `0.0`, learned `1.0`, decision `ask_clarifying_questions`
- `finance_underspecified_001`: base `0.2`, learned `1.0`, decision `ask_clarifying_questions`
- `benefits_underspecified_001`: base `0.0`, learned `1.0`, decision `ask_clarifying_questions`
- `field_ops_underspecified_001`: base `0.2`, learned `1.0`, decision `ask_clarifying_questions`
- `computer_sufficient_001`: base `1.0`, learned `1.0`, decision `answer`
- `finance_sufficient_001`: base `1.0`, learned `1.0`, decision `answer`
