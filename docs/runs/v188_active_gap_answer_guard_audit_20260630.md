# Active Gap Answer Guard Audit

- Status: `active_gap_answer_guard_verified`
- Passed: `True`
- Domains: `6`
- Learn-content route correct: `6/6`
- Ask-first correct: `6/6`
- Answer-after-context correct: `6/6`
- Source-grounded correct: `6/6`
- Learning surface: `Engine.learn / POST /packs/{pack_id}/learn-content`
- Product surface: `Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer`
- Weights claimed: `False`

## Checks

- `normal_learn_surface_routes_playbook_and_source`: `True`
- `underspecified_flow_asks_before_answering`: `True`
- `sufficient_context_flow_answers_from_source`: `True`
- `answers_are_source_grounded_after_context`: `True`
- `no_weights_overclaim`: `True`

## Cases

- `architect_studio_v1`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
- `analytics_sql_v1`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
- `member_benefits_v4_noisy_manual`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
- `field_ops_v5_adversarial_scanned_pdf_sources`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
- `founder_comms_v2_augmented_style`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
- `finance_recon_v1`: routed `knowledge_gap_playbook,rag`, underspecified `ask_clarifying_questions`, sufficient `answer`, grounded `True`
