# Bonsai Ternary-4B production-scale transfer: UI import integrity audit

Audited: 2026-07-15 (America/Sao_Paulo), after UI import, before Practice,
baseline evaluation, or training.

## Question

The previous session observed a checksum discrepancy between the frozen
promotion descriptors and the rows the UI import stored. Was any imported
byte lost or mutated, and is the campaign database admissible for the single
UI Practice run authorized by
`BONSAI_TERNARY4B_PRODUCTION_SCALE_TRANSFER_FREEZE.md`?

## Frozen inputs re-verified on disk

File SHA-256 values recomputed and equal to the freeze:

- `bonsai_production_scale_training.json`
  `1274c0e755552aa421d9c4ad5095747661beb694a1d84f01cfe916f327a37dd3`
- `bonsai_production_scale_promotion_gate.json`
  `df696dd9fadc07cd8d139be30b60531813f2bf8a70074b39e4735ea764468113`
- `bonsai_production_scale_long_gate.json`
  `9cb0010033fe1dd934fa277e5d0238f887916f0cdef837ad0b319145bf0aa6fc`
- config `configs/govmachine_challenge_bonsai_ternary4b_production_scale_transfer_4k.yaml`
  `1258d79abb02e66670a0ecfc263690da525c085666b6be9f361995c44ef16cd1`

Canonical JSON SHA-256 (json.dumps with sort_keys=True and
separators=(",", ":"), ASCII escapes, SHA-256 of the UTF-8 bytes) recomputed
and equal to the frozen values
`dd1cac7a…0ddfc`, `a1d48c79…c15b23`, `e307e076…20b76cc`.

## Root cause of the discrepancy

The discrepancy is a storage representation, not corruption. The visible
**Save as separate challenge** action splits each frozen descriptor into two
database fields:

- `gdpval_task.rubric_json.tool_trajectory.messages` holds the trajectory
  prefix — every message except the final assistant target;
- `gdpval_task.reference_deliverable` holds that final assistant target
  (the supervised completion, or the required next tool action).

A checksum computed over the stored `messages` array alone therefore cannot
match the frozen descriptor: the stored array is one message shorter by
construction. The correct invariant is prefix + reference target ==
frozen descriptor.

## Verification performed (audited copy of the campaign database)

Database:
`backbone_campaign_bonsai_ternary4b_production_scale_transfer_4k/learning_factory.db`
(audited via a snapshot copy including WAL; the live files were not modified).

1. Promotion, 8/8: for every `gdpval_task` row in id order against the frozen
   promotion file in order,
   `canonical(stored messages) == canonical(frozen messages[:-1])` and
   `canonical(reference_deliverable) == canonical(frozen messages[-1])` and
   `canonical(stored tools) == canonical(frozen tools)`. All 8 rows pass;
   all 8 rows are `locked = 1`.
2. Training, 24/24: for every `adapter_training_example` row in id order
   against the frozen training file in order,
   `canonical(messages_json) == canonical(frozen messages)` and
   `canonical(tools_json) == canonical(frozen tools)`. All 24 rows pass;
   `invalidated = 0` on all rows; `approved_by = 'user'` on all rows.
3. Import order matches the freeze protocol: workspace
   "Production Scale Transfer Ternary 4B Lab" created 09:08:35; the eight
   promotion challenges imported 09:09:30-09:09:44; the 24 practice sequences
   imported 09:10:06-09:10:52 (all times America/Sao_Paulo, 2026-07-15).
4. Counts: `gdpval_task` 8, `adapter_training_example` 24, `adapter` 0,
   `learning_job` 0, `lesson` 0, `eval_case` 0, `document_chunk` 0. No
   training, adapter, or auxiliary content exists yet.
5. `PRAGMA integrity_check` returns `ok`.

## Verdict

No imported byte was lost or mutated. Every one of the 32 imported
descriptors is reconstructible exactly from the database, and the final
supervised targets of the promotion set live only in the locked
evaluation-only `reference_deliverable` field, never in training rows. The
checksum discrepancy is resolved as a field-mapping artifact of the UI
import, with zero semantic drift.

The campaign database is admissible. The next authorized action is a single
visible-UI **Start Practice** under the frozen config, with the
tokenizer-specific materialization re-audit required to fail closed if any
completion or ordered action pair is lost at the 4,096-token ceiling.
