# Qwen 3.5 training-time LoRA scale freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before model evaluation or training.

## Purpose and authority

This is a closed-split, nonpromotable training-dynamics diagnostic. It reuses
the already exposed complete-pass 20-task surface and exact 16-row mixed
curriculum. It cannot authorize the GovMachine harness or any sealed edital.

Post-hoc adapter strength did not isolate the mixed adapter's useful engineering
tool action from its semantic losses. Training-time scale is different: it
changes every gradient flowing through the LoRA branch and can therefore learn a
different direction rather than merely multiplying a finished update.

## Single controlled change

The rejected complete-pass run used rank 8 with LoRA scale 16. This run changes
only LoRA scale to 8. It keeps:

- Qwen3.5-4B MLX 4-bit at the already cached revision;
- the exact IDs
  `[1, 11, 21, 31, 40, 50, 60, 70, 71, 72, 101, 130, 144, 148, 151, 152]`;
- 16 single-row iterations, one presentation of every selected row;
- four trainable LoRA layers, rank 8, learning rate `1e-5`, AdamW weight decay
  `0.01`, dropout `0.05`, and completion-only loss;
- 1,152-token completion-preserving preprocessing;
- compilation disabled and the 17 GiB physical-footprint watchdog;
- the frozen whole-system, weights-only, inner, retention, aggregate, and
  catastrophic guards.

The new configuration controls are generic and default to the historical
values, so existing runs are unchanged.

## Frozen artifacts

- config SHA-256:
  `3ca0d019b004d9f0be4b29b46cbbb38de35893e2d96acfdb753157b78c1ac442`;
- selected-ID artifact SHA-256:
  `54a4e2891256ad4aa68a01cbaa29ce9554545a9dd1617a2ee90f9c659dd39ad8`;
- initial isolated DB SHA-256:
  `80c6bd841fab3679fa57be871e9952f4dc1ffcd5717235cd363f1cd3a4d4ccda`;
- locked-task artifact SHA-256:
  `4d60eea598e4889047df2e3e0cd29d6b2eca653efa8b2ef91c6fc17f5304b47e`.

The database has one pack, 16 approved examples, 70 inner checks, 20 locked
diagnostic tasks, zero adapters, zero jobs, empty history, and
`PRAGMA integrity_check = ok`.

## Run and interpretation rule

Start exactly once through the visible Learning Factory **Start practice**
button. The controller's result is final for this diagnostic. Record both score
lanes, per-task deltas, inner checks, retention, memory, and artifact hashes.

- A rollback rejects scale 8 and forbids the exact GovMachine harness.
- A nominal deployment remains nonpromotable because the surface is exposed; it
  may justify a fresh independent split only after answer-level manual audit.
- No legacy rubric is replaced by the newly implemented concept matcher in this
  run; doing so after seeing these tasks would change the frozen measurement.

No GLM call is planned. No edital is read or analyzed by this diagnostic.
