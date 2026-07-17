# Bonsai Ternary-27B production-scale 4k successor freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline, or training.

The 8k and 6k configurations both failed the unchanged 18 GiB memory guard and
produced no adapter. This successor reuses the exact same frozen semantic
training, promotion, and long-gate descriptor bytes in a third new database.
No result from either failed resource run and no development evidence enters
the corpus.

## Only authorized change

- new empty database and registry ending in
  `production_scale_transfer_4k`;
- `max_train_length`: 6,144 → 4,096 tokens;
- all other settings and every descriptor byte unchanged.

Config:
`configs/govmachine_challenge_bonsai_ternary27b_production_scale_transfer_4k.yaml`

Config SHA-256:
`82f7b4dd8f394729a85c130dba584a57e503d286e6aacc258f2c3b17e905c294`

The database did not exist at freeze time.

## Exact preprocessing projection

At 4,096 tokens the completion-preserving preprocessor projects the 24 frozen
rows as follows:

- 12 next-action rows unchanged;
- 12 long final rows shortened;
- maximum prepared sequence: 2,903 tokens;
- minimum prepared sequence: 1,586 tokens;
- all seven-to-nine-call assistant/tool pairs retained;
- all 18 offered tool choices retained;
- zero target edits and zero target truncation;
- retained prompt content spans 974-4,463 characters.

The conservative compactor removes only volume from non-authoritative catalog
noise and shortens verbose evidence text head/tail. It keeps the full ordered
action structure, decisive literal values, sufficiency markers, semantic
duplicate warnings, and nested completion.

## Binding rule

All boundaries and gates in the original production-scale freeze remain in
force. The model starts from untouched base weights; imports must occur through
the visible UI; promotion, H1R2, and long tasks remain evaluation-only; the
development document and captures remain forbidden for training.

The 18 GiB limit may not be raised. If 4k also fails the memory guard, this 27B
long-trajectory training design is blocked on the current resource-safe runner
and must switch architecture or model size rather than continue lowering an
already compacted sequence. A successful train still requires the complete
independent qualification before any exact development rerun.
