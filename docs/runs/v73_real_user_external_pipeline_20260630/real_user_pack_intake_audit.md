# Real User Domain Pack Intake Audit

- Status: `real_user_pack_not_ready`
- Passed: `False`
- Goal requirement satisfied: `False`
- Pack: `/Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates/real_user_pack`
- Next action: Provide a real/anonymized user-domain pack that satisfies every intake check before claiming external-validity evidence.

## Summary

- Material status: `real_anonymized`
- Source files: 1
- Supported source files: 1
- Training examples: 2
- Held-out tasks: 1

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `required_files_present` | `True` | `{"heldout_tasks.json": true, "source/": true, "training_examples.jsonl": true, "user_domain_manifest.json": true}` |  |
| `manifest_declares_real_or_anonymized_user_material` | `True` | `{"accepted": ["real_anonymized", "real_licensed_user_material", "real_user_authorized"], "material_status": "real_anonymized"}` |  |
| `anonymization_attested` | `False` | `{"attestation": false, "method": "Describe how names, addresses, client identifiers, emails, phone numbers, and sensitive fields were removed or replaced before ingestion.", "removed_identifiers": []}` |  |
| `eval_consent_attested` | `False` | `{"permission_to_use_for_eval": false}` |  |
| `frozen_split_policy_declared` | `True` | `{"split_policy": "Heldout tasks are frozen before proof runs and excluded from training examples."}` |  |
| `source_files_supported_and_sufficient` | `False` | `{"all_source_files": ["source/README.md"], "minimum": 2, "supported_extensions": [".md", ".pdf"], "supported_source_files": ["source/README.md"]}` | Current domain trial loader directly supports markdown and PDF sources. |
| `training_examples_sufficient` | `False` | `{"minimum": 8, "training_examples": 2}` |  |
| `heldout_tasks_sufficient_for_goal_proof` | `False` | `{"heldout_tasks": 1, "minimum": 16}` | A smaller pack can be useful for pilot work, but not enough for the external-validity goal proof. |
| `training_schema_complete` | `True` | `{"issues": []}` |  |
| `heldout_schema_complete` | `True` | `{"issues": []}` |  |
| `unique_training_and_heldout_ids` | `True` | `{"cross_split_id_overlap": [], "duplicate_heldout_ids": [], "duplicate_training_ids": []}` |  |
| `no_exact_prompt_or_title_overlap` | `True` | `{"overlap_issues": []}` |  |
| `no_obvious_raw_pii_patterns` | `True` | `{"pii_findings": {}}` | Regex scan is not a privacy guarantee; it only catches obvious raw identifiers. |
| `no_template_placeholders` | `False` | `{"placeholder_files": ["heldout_tasks.json", "training_examples.jsonl", "user_domain_manifest.json"]}` |  |
