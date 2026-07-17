# Split Contamination Audit

- Status: `split_contamination_audit_passed`
- Passed: `True`
- Runs: `9`
- Record tasks: `96`
- Training examples inspected: `94`
- Held-out tasks inspected: `96`
- Near duplicates: `0`
- Exact leaks: `0`
- Answer leaks: `0`
- Tool input overlaps: `0`
- Caveat: This strengthens split hygiene beyond exact prompt/title checks. It remains a lexical and exact-answer audit, not a complete semantic no-overfit proof.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `record_split_integrity` | `True` | `[]` |  |
| `no_train_heldout_id_overlap` | `True` | `{"id_overlap": 0, "tool_config_overlap": 0}` |  |
| `no_exact_prompt_title_or_prompt_overlap` | `True` | `{"exact_pack_leaks": 0, "tool_prompt_overlap": 0}` |  |
| `no_high_similarity_train_heldout_prompts` | `True` | `{"near_duplicate_count": 0, "sequence_threshold": 0.92, "token_jaccard_threshold": 0.88}` | This is lexical near-duplicate screening, not a proof of all semantic independence. |
| `no_hidden_answer_row_leaks` | `True` | `{"answer_leak_count": 0}` | Checks exact required rows, claim/workstream IDs, and expected fact strings against training examples. |
| `tool_contract_inputs_disjoint` | `True` | `{"input_tuple_overlap": 0}` |  |

## Runs

| domain | kind | training | held-out | records | exact leaks | near duplicates | answer leaks | input overlaps | passed |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `architect_studio_v1` | `domain_pack` | 6 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `analytics_sql_v1` | `domain_pack` | 4 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `member_benefits_v4_noisy_manual` | `domain_pack` | 4 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | `domain_pack` | 4 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `founder_comms_v2_augmented_style` | `domain_pack` | 12 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `finance_recon_v1` | `domain_pack` | 4 | 4 | 4 | 0 | 0 | 0 | 0 | `True` |
| `tool_call_lora_probe_v2_seed2606` | `tool_contract` | 20 | 24 | 24 | 0 | 0 | 0 | 0 | `True` |
| `tool_call_lora_probe_v2_seed99` | `tool_contract` | 20 | 24 | 24 | 0 | 0 | 0 | 0 | `True` |
| `tool_call_lora_probe_v2_seed123` | `tool_contract` | 20 | 24 | 24 | 0 | 0 | 0 | 0 | `True` |
