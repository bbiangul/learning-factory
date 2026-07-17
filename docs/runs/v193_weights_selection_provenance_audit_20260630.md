# Weights Selection Provenance Audit

- Status: `weights_selection_provenance_verified`
- Passed: `True`
- Runs: `9`
- Cases: `96`
- Production adapter count: `3`
- Shadow adapter count: `96`
- Same-surface win count: `3`
- Count mismatches: `0`
- Artifact issues: `0`
- Adapter artifact identities hash-recorded: `9`
- Minimum adapter artifact size: `9115400` bytes
- Weights globally promoted: `False`

## Checks

- `raw_records_available_for_all_matrix_runs`: `True`
- `matrix_counts_recompute_from_raw_records`: `True`
- `production_and_shadow_adapter_counts_not_conflated`: `True`
- `production_adapter_records_have_same_surface_wins`: `True`
- `adapter_selected_records_have_replayable_artifacts`: `True`
- `weights_not_globally_promoted`: `True`

## Runs

- `architect_studio_v1`: production `{'full_constrained_repaired': 4}`, shadow `{'full_with_adapter_constrained_repaired': 4}`
- `analytics_sql_v1`: production `{'full_sql_tool': 3, 'full_with_adapter_sql_tool': 1}`, shadow `{'full_with_adapter_sql_tool': 4}`
- `member_benefits_v4_noisy_manual`: production `{'full_extracted_decision_tool': 4}`, shadow `{'full_with_adapter_extracted_decision_tool': 4}`
- `field_ops_v5_adversarial_scanned_pdf_sources`: production `{'full_extracted_decision_tool': 4}`, shadow `{'full_with_adapter_extracted_decision_tool': 4}`
- `founder_comms_v2_augmented_style`: production `{'full_constrained_repaired': 2, 'full_with_adapter_constrained_repaired': 2}`, shadow `{'full_with_adapter_constrained_repaired': 4}`
- `finance_recon_v1`: production `{'full_decision_tool': 4}`, shadow `{'full_with_adapter_decision_tool': 4}`
- `tool_call_lora_probe_v2_seed2606`: production `{'source_tool_induced_guard': 24}`, shadow `{'adapter_source_tool_induced_guard': 24}`
- `tool_call_lora_probe_v2_seed99`: production `{'source_tool_induced_guard': 24}`, shadow `{'adapter_source_tool_induced_guard': 24}`
- `tool_call_lora_probe_v2_seed123`: production `{'source_tool_induced_guard': 24}`, shadow `{'adapter_source_tool_induced_guard': 24}`
