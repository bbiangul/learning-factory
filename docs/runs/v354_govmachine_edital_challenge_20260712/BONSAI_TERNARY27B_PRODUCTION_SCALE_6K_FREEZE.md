# Bonsai Ternary-27B production-scale 6k successor freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before this successor's database
creation, UI import, baseline, or training.

This is the resource-safe successor to the failed 8,192-token configuration in
`BONSAI_TERNARY27B_PRODUCTION_SCALE_8K_RESOURCE_RESULT.md`. The training,
promotion, and long-gate descriptor files remain byte-for-byte unchanged from
`BONSAI_TERNARY27B_PRODUCTION_SCALE_TRANSFER_FREEZE.md`. No evaluation result,
development capture, or new semantic example is added.

## Only authorized change

- new empty database and registry directory ending in
  `production_scale_transfer_6k`;
- `max_train_length`: 8,192 → 6,144 tokens;
- all other model, optimizer, adapter, gate, recovery, and memory settings are
  unchanged.

Config:
`configs/govmachine_challenge_bonsai_ternary27b_production_scale_transfer_6k.yaml`

Config SHA-256:
`6966c0e875ee0bad087e8e2f6d8fb70ae69f50009d530fd1bca3df015a40319a`

The database did not exist at freeze time.

## Preprocessing projection

The frozen corpus was passed through the exact Bonsai tokenizer and the
completion-preserving preprocessor at 6,144 tokens before authorizing runtime:

- 24 rows total;
- 12 short next-action rows unchanged;
- 12 long final rows text-shortened;
- maximum prepared sequence: 6,002 tokens;
- zero assistant/tool pairs dropped;
- zero supervised completions edited or truncated;
- minimum retained prompt content: 974 characters;
- maximum retained prompt content: 12,655 characters.

Only non-authoritative catalog noise is abbreviated. The full sequence of seven
to nine tool calls, decisive evidence statements, duplicate-query warnings,
18 offered choices, nested targets, and distinct namespaces remains present.

## Boundaries and decision rule

Every hard boundary and qualification item in
`BONSAI_TERNARY27B_PRODUCTION_SCALE_TRANSFER_FREEZE.md` remains binding. In
particular, this successor starts from untouched base weights, uses only UI
imports, never reads evaluation targets during training, and cannot access or
learn from the development document or its captures.

The 18 GiB memory guard is unchanged. A second memory-limit failure retires this
configuration; the limit may not be raised. Successful training still does not
authorize an exact development rerun until the independent promotion, H1R2,
long-context, clean-base, fresh-process, latency, retention, lineage, integrity,
and leak checks all pass.
