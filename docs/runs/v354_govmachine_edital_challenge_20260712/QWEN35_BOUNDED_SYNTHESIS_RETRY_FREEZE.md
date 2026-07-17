# Qwen 3.5 bounded-synthesis mechanical retry freeze

Frozen: 2026-07-14 (America/Sao_Paulo), after failed job 2 and before the retry
service was started.

## Why job 2 did not train

Job 2 completed the untouched baseline, inner-check, and retention phases. The
generic action/stage balancer expanded 16 selected rows (eight champion replay
rows plus eight new final-synthesis rows) to 32 presentations. The frozen
configuration allowed only 16 MLX updates. The trainer's preflight guard refused
to begin because that would stop before one complete dataset pass.

The job failed at progress 0.34 with the explicit error:

```text
MLX update ceiling would stop before one complete dataset pass:
16 single-row updates for 32 training rows.
```

No gradient update ran, no adapter directory or database adapter row was
created, and adapter 1 remains the sole champion. No baseline answers were
inspected or used to alter any lesson, target, or challenge.

## Mechanical correction

New configuration:
`configs/govmachine_challenge_qwen35_bounded_synthesis.yaml`

SHA-256:
`5b6b3b0abde115946b81b275e22ebae51a1e1c690162aef9c34a02f7c433ef71`

It differs from the frozen independent training configuration in exactly one
value: `mlx_max_train_updates` is 32 instead of 16. This permits one complete
pass over the already selected 32 presentations. Learning rate, LoRA rank and
layers, scale, weight decay, row selection, 17 GiB watchdog, tasks, prompts,
targets, and promotion rules are unchanged. Peak allocation should therefore
remain bounded; update count affects duration, not model size.

## Retry state and rule

- checkpointed DB SHA-256:
  `5de54e74495d43255cb51f0b0611619196c9fd3ea218d1480f3981e1055d8206`;
- jobs: job 1 done, job 2 failed before training;
- adapters: only adapter 1, champion;
- practice examples/tasks: 24/28, structurally unchanged from the UI import
  audit.

Because the failed attempt was stateless inference followed by a pre-training
configuration refusal, the same locked challenges remain evaluation-only. The
retry is permitted without editing them. The service must be restarted without
the GovMachine request-capture environment, the UI must visibly show job 2's
failure, and **Start practice** may be clicked once to create job 3. The stronger
readiness rule in `QWEN35_BOUNDED_SYNTHESIS_UI_FREEZE.md` remains unchanged.
