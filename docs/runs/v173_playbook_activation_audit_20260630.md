# Playbook Activation Audit

- Status: `playbook_activation_verified`
- Passed: `True`
- Domains: `6`
- Registered playbooks: `6`
- Underspecified correct: `6/6`
- Sufficient-context correct: `6/6`
- Product surface: `Engine.learn_knowledge_gap_playbook -> Engine.diagnose_knowledge_gap`
- API surface: `POST /knowledge-gap/playbooks -> POST /knowledge-gap`
- Weights claimed: `False`

## Checks

- `learned_playbooks_registered`: `True`
- `ordinary_diagnosis_uses_learned_playbooks`: `True`
- `ordinary_diagnosis_does_not_overask_when_slots_present`: `True`
- `learned_playbooks_are_domain_rich`: `True`
- `no_weights_overclaim`: `True`

## Cases

- `architect_studio_v1`: underspecified `ask_clarifying_questions`, sufficient `answer`
- `analytics_sql_v1`: underspecified `ask_clarifying_questions`, sufficient `answer`
- `member_benefits_v4_noisy_manual`: underspecified `ask_clarifying_questions`, sufficient `answer`
- `field_ops_v5_adversarial_scanned_pdf_sources`: underspecified `ask_clarifying_questions`, sufficient `answer`
- `founder_comms_v2_augmented_style`: underspecified `ask_clarifying_questions`, sufficient `answer`
- `finance_recon_v1`: underspecified `ask_clarifying_questions`, sufficient `answer`
