# Domain Playbook Induction Audit

- Status: `playbook_induction_verified`
- Passed: `True`
- Domains: `6`
- Cases: `12`
- Base mean: `0.367`
- Learned mean: `1.0`
- Delta vs base: `0.633`
- Ask cases correct: `6/6`
- Sufficient-context controls correct: `6/6`
- Min induced slots: `10`
- Mean held-out alignment: `0.978`
- Held-out used for induction: `False`
- Weights claimed: `False`

## Checks

- `induction_spans_current_domains`: `True`
- `playbooks_induced_from_training_examples_only`: `True`
- `induced_playbooks_have_domain_slots`: `True`
- `underspecified_tasks_ask_induced_questions`: `True`
- `sufficient_context_controls_do_not_overask`: `True`
- `induced_slots_align_with_heldout_requirements`: `True`
- `product_surface_exposed`: `True`
- `no_weights_overclaim`: `True`

## Domains

- `architect_studio_v1`: slots `10`, held-out alignment `1.0`
- `analytics_sql_v1`: slots `10`, held-out alignment `0.87`
- `member_benefits_v4_noisy_manual`: slots `10`, held-out alignment `1.0`
- `field_ops_v5_adversarial_scanned_pdf_sources`: slots `10`, held-out alignment `1.0`
- `founder_comms_v2_augmented_style`: slots `10`, held-out alignment `1.0`
- `finance_recon_v1`: slots `10`, held-out alignment `1.0`
