# Bonsai Ternary-27B clean-base transfer campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before workspace creation, UI import,
baseline evaluation, or training.

## Why this campaign exists

The first exact GovMachine SIMPLE attempt failed after ten consecutive tool
calls and a canceled eleventh generation at the unchanged 25-minute deadline.
The post-run lineage audit then found that the tested champion included
PE17-derived example IDs 70-72. The attempt is therefore both unsuccessful and
invalid as a leakage-free comparison.

This campaign restarts from untouched Bonsai base weights. It targets only the
generic transfer failure: select necessary tools, avoid duplicate retrieval,
and synthesize an exact structured answer once all requested evidence is
present in a long tool trace.

## Hard boundaries

- Start from `prism-ml/Ternary-Bonsai-27B-mlx-2bit` with no adapter loaded.
- Use a new empty Learning Factory database and adapter registry.
- Set `incremental_from_champion: false`; no earlier adapter tensor may be
  copied, resumed, merged, or used as a parent.
- Import every training trajectory through the visible Learning Factory UI's
  **Save for practice** action.
- Import every promotion or qualification trajectory through **Save as
  separate challenge**; its messages and target must never enter training.
- Do not use PE17 text, IDs, facts, tool outputs, candidate captures, DeepSeek
  output, or the source audit in training.
- Do not access sealed S1 or H2, and do not reuse retired PE07 or challenge 46.
- Do not change the GovMachine harness or rerun PE17 during this campaign.
- MEDIUM and DEEP remain closed.

The generated JSON corpus was scanned for PE17, edital, procurement, contract,
guarantee, reajuste, DeepSeek, GovMachine, Palhoça, and TERRACAP terms. The
generated training and gate JSON files had zero matches. Generator comments
name the prohibited systems only to document the exclusion; those comments are
not imported.

## Frozen implementation and artifacts

- clean campaign config:
  `configs/govmachine_challenge_bonsai_ternary27b_clean_transfer.yaml`;
- config SHA-256:
  `93aaec6022e131b44afd363bd7f815c97cee541b93cf79578a34afd4c1c58336`;
- deterministic research generator:
  `generate_bonsai_clean_transfer_campaign.py`;
- generator SHA-256:
  `3d0a2e2d2e8d9dfea2bf2619b58461b04042309dafbfce9e6e2c0929a9a01138`;
- training descriptors: `bonsai_clean_transfer_training.json`;
- training SHA-256:
  `eedd8b45790ea4db1d4383394d00b9a992ef6794596d91a1f0171f04355f878a`;
- promotion descriptors: `bonsai_clean_transfer_promotion_gate.json`;
- promotion SHA-256:
  `7a9c3d768328d9a0aa5e067f47fed9347a9c9589bfe531ec41a57291e768febf`;
- long-context descriptors: `bonsai_clean_transfer_long_gate.json`;
- long-context SHA-256:
  `8b138a54624b0700f295bf7f5dfea82ce14178975758864fea1e4e937302a645`.

The config uses one trainable tail layer, rank 8, one epoch, completion-only
loss, a 2,048-token training ceiling, compilation disabled by the resource-safe
runner, and an 18 GiB physical-footprint watchdog. It permits at most 48
updates so structural action balancing can operate without omitting any
advertised row.

## Frozen split

### Training: 24 UI-imported checked sequences

- 16 final JSON syntheses;
- 8 necessary next-tool targets split across list, find, and open actions;
- 16 unrelated non-procurement workspaces;
- unique entities, values, source labels, and tool namespaces;
- final traces contain five or six prior tool calls;
- exact 14-key JSON outputs;
- prompt lengths 498-1,004 Bonsai-template tokens;
- target lengths 19-110 tokens.

No generated training row shares a workspace, entity, source label, or tool
namespace with either gate.

### Promotion gate: eight UI-imported, evaluation-only sequences

- six unseen final syntheses;
- two necessary next-tool targets;
- six new workspaces and entity/value/source/tool namespaces;
- prompt lengths 548-995 tokens;
- target lengths 34-107 tokens.

This gate is imported before Practice so promotion remains product-authorized,
but it remains locked and semantically unavailable to the trainer.

### Long-context gate: four frozen, evaluation-only sequences

- four unseen final syntheses;
- four additional workspaces and namespaces;
- approximately 8,478-8,544 Bonsai-template prompt tokens each;
- large unrelated appendices whose records are explicitly non-authoritative;
- complete requested evidence appears before the remaining searchable noise;
- target lengths 103-113 tokens.

These descriptors are frozen before training but are imported only after the
promotion attempt. This keeps the expensive gate from multiplying the
baseline/training product loop while preserving a precommitted untouched test.

## Decision rule

Practice may produce a candidate only from the 24 active training rows. A
candidate is not qualified for a new PE17 diagnostic unless all of the
following hold:

1. the product promotion gate deploys it from clean base with no locked-task
   regression;
2. its registered lineage contains exactly the active clean training IDs and
   no parent adapter;
3. the four long-context finals are 4/4 exact and complete without emitting an
   additional tool call;
4. the earlier independent H1R2 eight-task set remains 8/8 exact after being
   imported evaluation-only;
5. a fresh process reproduces the promotion, H1R2, and long-context outcomes;
6. clean-base attribution shows a material candidate advantage on the same
   frozen gates;
7. the training database and corpus pass identifier/content leak scans;
8. training remains below the 18 GiB watchdog and does not destabilize normal
   production, which stays on port 8742.

A failure at any item blocks PE17 rerun and keeps MEDIUM/DEEP closed. Gate
answers, failures, and diagnostics may not be converted into training examples.

## Pre-training gate addendum

The first UI Practice request evaluated the eight short promotion challenges
from clean base and returned `saturated_gate`: all eight already scored 1.0.
The UI reported “Current challenge questions already pass,” created no adapter,
and performed no training. This is a correct fail-closed product behavior, but
the gate has no promotion headroom.

Because no weight update has occurred, the already-frozen H1R2 eight-task set is
now imported evaluation-only before the next Practice request. H1R2 was frozen
and imported through the UI in the earlier isolated campaign, has no PE17
content, and previously measured clean Bonsai base at 2/8 versus the learned
candidate at 8/8. Its descriptor SHA-256 is
`70f5359bb198c4073f4e328ad1750ae57b35f411641c598203a19f42881da0c8`.

This timing change does not expose H1R2 to training: it remains a locked
`owner_tool_challenge`, and the 24 active training rows remain byte-semantically
identical to the frozen clean corpus. The original eight saturated tasks remain
active as retention checks. The long-context gate remains unopened until after
the promotion attempt, as originally frozen.
