# v350 finalization failure

Both process-isolated model evaluations completed and were persisted. The final
aggregation phase then failed closed because the champion UI evaluation wrote
ordinary interaction state to the source database, changing the DB hash that
v350 had frozen before evaluation.

No adapter weights changed. v351 performs no model calls; it verifies the saved
output hashes and the pre-frozen adapter-weight hashes, then aggregates the
already completed measurements without treating the mutable evaluation DB as an
immutable artifact.
