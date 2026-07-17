# Real User Domain Pack Intake Audit

- Status: `real_user_pack_not_ready`
- Passed: `False`
- Goal requirement satisfied: `False`
- Pack: `docs/domain_packs/_templates/real_user_pack`
- Next action: Provide a real/anonymized user-domain pack that satisfies every intake check before claiming external-validity evidence.

## Summary

- Material status: `real_anonymized`
- Source origin: `user_supplied`
- Source files: 1
- Supported source files: 1
- Total text source words: 53
- Training examples: 2
- Held-out tasks: 1
- GDP-style ready held-out tasks: 0

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `required_files_present` | `True` | `{"heldout_tasks.json": true, "source/": true, "training_examples.jsonl": true, "user_domain_manifest.json": true}` |  |
| `manifest_declares_real_or_anonymized_user_material` | `True` | `{"accepted": ["real_anonymized", "real_licensed_user_material", "real_user_authorized"], "material_status": "real_anonymized"}` |  |
| `manifest_identity_is_specific_and_non_demo` | `False` | `{"domain_id": "replace_with_real_domain_id", "forbidden_tokens": ["demo", "example", "fake", "placeholder", "replace", "sample", "synthetic", "test", "your"], "issues": [{"field": "domain_id", "issue": "placeholder_or_demo_token", "tokens": ["replace"], "va...` | This rejects template/demo/synthetic identities; it still relies on the user's attestation for truthfulness. |
| `source_origin_attested` | `True` | `{"accepted": ["client_supplied", "customer_supplied", "domain_owner_supplied", "licensed_user_material", "user_supplied"], "source_origin": "user_supplied"}` |  |
| `anonymization_attested` | `False` | `{"attestation": false, "method": "Describe how names, addresses, client identifiers, emails, phone numbers, and sensitive fields were removed or replaced before ingestion.", "removed_identifiers": []}` |  |
| `eval_consent_attested` | `False` | `{"permission_to_use_for_eval": false}` |  |
| `frozen_split_policy_declared` | `True` | `{"split_policy": "Heldout tasks are frozen before proof runs and excluded from training examples."}` |  |
| `source_files_supported_and_sufficient` | `False` | `{"all_source_files": ["source/README.md"], "minimum": 2, "supported_extensions": [".md", ".pdf"], "supported_source_files": ["source/README.md"]}` | Current domain trial loader directly supports markdown and PDF sources. |
| `source_files_are_substantive_not_stubs` | `False` | `{"issues": [], "minimum_total_text_source_words": 100, "minimum_words_per_text_source": 40, "text_source_word_counts": {"source/README.md": 53}, "total_text_source_words": 53}` | This prevents tiny note files from satisfying the real-user material gate. |
| `source_files_are_not_near_duplicates` | `True` | `{"issues": [], "max_source_similarity": 0.92}` | This prevents duplicated source files from inflating the apparent depth of user material. |
| `training_examples_sufficient` | `False` | `{"minimum": 8, "training_examples": 2}` |  |
| `heldout_tasks_sufficient_for_goal_proof` | `False` | `{"heldout_tasks": 1, "minimum": 16}` | A smaller pack can be useful for pilot work, but not enough for the external-validity goal proof. |
| `training_schema_complete` | `True` | `{"issues": []}` |  |
| `heldout_schema_complete` | `True` | `{"issues": []}` |  |
| `heldout_tasks_are_gdp_style_work_samples` | `False` | `{"criteria": {"min_prompt_words": 8, "min_rubric_items": 2, "supported_requested_artifacts": ["docx", "html", "md", "pdf", "pptx", "xlsx"]}, "heldout_tasks": 1, "issues": [{"id": "holdout_001", "issues": [{"issue": "missing_action_verb"}], "title": "Replace...` | This is a pre-proof task-quality gate; final GDP-style proof still depends on generated artifacts and validators. |
| `unique_training_and_heldout_ids` | `True` | `{"cross_split_id_overlap": [], "duplicate_heldout_ids": [], "duplicate_training_ids": []}` |  |
| `no_exact_prompt_or_title_overlap` | `True` | `{"overlap_issues": []}` |  |
| `no_near_duplicate_training_heldout_overlap` | `True` | `{"near_overlap_issues": [], "threshold": 0.82}` | Token-overlap screening reduces leakage risk but does not prove semantic independence. |
| `no_obvious_raw_pii_patterns` | `True` | `{"pii_findings": {}}` | Regex scan is not a privacy guarantee; it only catches obvious raw identifiers. |
| `no_template_placeholders` | `False` | `{"placeholder_files": ["heldout_tasks.json", "training_examples.jsonl", "user_domain_manifest.json"]}` |  |
