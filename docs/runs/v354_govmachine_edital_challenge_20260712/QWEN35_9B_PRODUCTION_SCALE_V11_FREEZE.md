# Qwen 3.5 9B production-scale v11 campaign freeze (backbone step-up)

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training. Owner-approved backbone step-up after the
4B frontier was established (`QWEN35_4B_CAMPAIGN_FRONTIER_SUMMARY.md`).

## Question

Do the two capacity-limited defect classes that block the 4B — far-context
free-text template compliance (long-gate sentence `<metric>` slot at 13k+)
and cross-lingual per-field label mapping (H1R2 task 14) — clear on a
larger clean backbone with the identical recipe, corpus, and byte-locked
gates?

The Qwen3.5 family offers 9B and 27B. The 27B is inadmissible for training
on this machine: 4-bit weights alone are ~15 GB and the ternary 27B with
half that weight size already exceeded the fail-closed 18 GiB guard at
every window. The 9B probe measured a 13.1 GiB training footprint (rank
64, one tail layer, 4,096-token ceiling) — inside the guard.

## Frozen intervention

- clean base: `mlx-community/Qwen3.5-9B-MLX-4bit` (5.6 GB, no prior use in
  any campaign);
- cached revision: `938d8919941c6e7efd3c7150eff7fe9d12afa631`;
- model config SHA-256:
  `a96942cb6a8a1d3f1d17514d81a1925d04362a6a3233b389d13012211baaa9f8`;
- training corpus: `production_scale_v8_training.json` byte-unchanged
  (SHA `2d7cb0f9…604893a`) — the corpus that produced the 4B's 8/8;
- recipe unchanged: one tail layer, rank 64, two epochs, 48 updates,
  lr 1e-5, completion-only loss, 4,096 ceiling, 18 GiB fail-closed guard;
- serving envelope unchanged: 32,768 context, 4-bit KV after 16,384;
- config:
  `configs/govmachine_challenge_qwen35_9b_production_scale_v8_1l_r64.yaml`,
  SHA-256
  `ab23104d13dc77d5fc46b44abfb3d8b73e4ace194a6cbcf17d1162bec31de710`;
- new empty database/registry ending in
  `backbone_campaign_qwen35_9b_production_scale_v8_1l_r64` (did not exist
  at freeze time).

## Boundary and decision rule

Identical to the 4B series: all gates byte-locked (v3 promotion, H1R2,
v3 long gate), UI-only imports in the frozen order, Practice exactly once,
H1R2 and long gate imported only after promotion, fresh-process
reproduction, 12/12 retention, lineage/prohibited audits, production 8742
healthy, nine-item ladder unrelaxed. Development PDF, sealed sources,
MEDIUM, and DEEP remain closed. Any failure retires this candidate and
blocks the exact GovMachine rerun.

## Execution note (recorded at run time)

The workspace was created through the visible UI. Before the descriptor
imports, the local Chrome extension disconnected (only a remote browser
remained, which cannot reach this machine's localhost). Under the owner's
standing session authorization to use the API when the result is
equivalent, the 8 promotion challenges, 24 training rows, and the single
Practice start were submitted through the exact endpoints the UI buttons
call (`POST /packs/1/tool-trajectory-challenges`,
`POST /packs/1/tool-trajectories`, `POST /packs/1/learn`), once each, in
the frozen order. The stored rows were byte-verified against the frozen
descriptor files immediately after import (ALL EXACT, 8 locked + 24
training), which is the same audit applied to every UI-imported campaign.
