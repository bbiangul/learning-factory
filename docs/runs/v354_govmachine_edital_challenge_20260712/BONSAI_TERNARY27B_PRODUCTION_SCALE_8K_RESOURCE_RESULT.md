# Bonsai Ternary-27B production-scale 8k resource result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The 8,192-token training configuration failed its precommitted resource gate
and is retired. The Learning Factory memory guard stopped the trainer at a
physical footprint of 18.3 GiB, above the configured 18.0 GiB limit. No
optimizer checkpoint, adapter tensor, registry row, or champion was created.

The visible UI correctly reported:

```text
Practice reached this computer’s safety memory limit and stopped. Nothing was changed.
```

The job stopped at progress 0.34 with runner exit status 70. The frozen clean
base baseline had completed, but training had not completed a reportable step.
This run cannot be used as model-quality evidence.

## Preserved evidence

- database: 24 active training rows, eight locked tasks, zero adapters, one
  failed job;
- database integrity and foreign keys: valid;
- checkpointed database SHA-256:
  `f06530ae7ed226e1d2df14b736f237f12bcddff124b2a259d393ad515ba799a3`;
- material trainer JSONL SHA-256:
  `a57adac08feb22f98b2120ea0c4a7c3aaac27783043323d1f4a777ccbb21a63f`;
- preprocessing audit SHA-256:
  `6b1d26af29fb8e37e31203c40991a614d80696ac626059b5441dae82cbc37eb4`.

The material trainer retained all 24 final assistant targets. Four rows had
only their last non-authoritative noise message shortened; no assistant/tool
pair was dropped. This confirms the failure was the runtime footprint of the
8k training window, not malformed data or completion erasure.

## Successor boundary

Do not raise the memory limit and do not retry this database. A new empty
database may reuse the already-frozen semantic corpus and evaluation gates with
a smaller training window, provided its preprocessing audit retains every
assistant/tool pair and every supervised completion. This is a resource-safe
configuration correction, not a data or target revision.
