# H1 transfer round 12 update-depth freeze

Frozen: 2026-07-14, after round 11 stopped and before another UI practice run.

## Controlled change

- Return to the proven one-trainable-tail-layer configuration.
- Increase requested passes from two to three.
- Increase the update ceiling from 64 to 96.

Rank 8, four installed LoRA layers, learning rate `1e-5`, 1,536-token
completion-preserving preprocessing, batch size 1, gradient checkpointing, and
the 13 GiB watchdog remain unchanged. The V2 cohort remains exactly `190-201`;
the diverse four-row structural replay fix remains active.

This experiment tests whether additional low-memory optimization resolves the
direct curriculum underfit (`0.125631` mean leaf score, 0/12 perfect) without
the impractical activation cost of a second trainable tail layer.

## Artifact isolation

The failed, unregistered `pack1-adapter8` directory remains read-only audit
evidence. Generic naming now checks both the registry and filesystem, so the next
trainer must write a new directory and cannot resume or overwrite that partial
run.

Frozen hashes:

- Config: `e5489bd1163118e1a788142ab49ea01d9ae42e43976996fcfef54291e90fb502`
- Controller: `a1a83fe5407b81b368d36355004d9a10e8198e1b97d9136af02ef56a6e2de31d`

## Gate

The frozen H1 and GovMachine gates are unchanged. A rejected or failed candidate
cannot run the exact SIMPLE harness; MEDIUM and DEEP remain gated behind SIMPLE.
