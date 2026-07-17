# v335 — Expanded cognitive-core hardcoding audit

Status: **FAIL**

## Checks

- `default_playbook_set_is_empty`: `True`
- `engine_inference_uses_only_persisted_playbooks`: `True`
- `engine_has_no_known_domain_id_switch`: `True`
- `production_has_no_audit_eval_tokens`: `False`
- `named_domains_receive_no_cold_start_privilege`: `True`
- `renamed_unseen_domains_get_equivalent_learned_behavior`: `True`

## Caveat

This falsifies several concrete hardcoding paths; no finite static/black-box audit can prove the absence of every possible overfit mechanism.
