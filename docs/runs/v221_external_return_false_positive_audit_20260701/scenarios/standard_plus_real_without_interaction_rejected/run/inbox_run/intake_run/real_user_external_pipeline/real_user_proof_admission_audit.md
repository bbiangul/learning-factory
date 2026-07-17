# Real User Proof Admission Audit

- Status: `real_user_proof_admitted`
- Passed: `True`
- Goal requirement satisfied: `True`
- Pack: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack`
- Next action: Use this admitted proof as the real/anonymized user evidence in the external-validity status audit.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `real_user_pack_intake_passed` | `True` | `{"goal_requirement_satisfied": true, "pack_dir": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack", "pack_intake_status": "real_user_pack_ready"}` | A template or synthetic pack cannot be admitted as real/anonymized user evidence. |
| `proof_artifacts_present` | `True` | `{"matrix_present": true, "proof_audit_present": true}` |  |
| `proof_audit_passed` | `True` | `{"proof_passed": true, "proof_status": "real_user_system_proof_verified"}` |  |
| `proof_runs_use_intake_pack` | `True` | `{"missing_manifests": [], "pack_mismatches": [], "passed": true, "runs": [{"expected_pack": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack", "manifest_pack": "docs...` | Every admitted run must have a manifest_snapshot.json whose pack equals the pack that passed intake. |
| `heldout_case_count_sufficient` | `True` | `{"intake_min_heldout_tasks": 16, "matrix_cases": 16, "minimum": 16}` |  |
| `base_is_deliberately_weak` | `True` | `{"base_mean": 0.3, "maximum": 0.6}` |  |
| `factory_materially_stronger` | `True` | `{"cases": 16, "delta": 0.62, "minimum_delta": 0.2, "wins": 16}` |  |
| `production_clean_all_cases` | `True` | `{"cases": 16, "production_clean_cases": 16, "production_clean_runs": 1, "runs": 1}` |  |
| `layer_isolation_lanes_present` | `True` | `{"missing_by_run": {}, "passed": true, "required_lanes": ["base", "source_grounded", "tools_only", "adapter_only", "adapter_tools", "full"], "runs": 1}` | The admitted proof must still isolate source/RAG, tools, and LoRA/weights lanes. |
