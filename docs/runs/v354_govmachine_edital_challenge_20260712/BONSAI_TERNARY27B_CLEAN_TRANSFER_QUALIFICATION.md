# Bonsai Ternary-27B clean-transfer qualification

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The clean-transfer candidate satisfies every precommitted qualification item
in `BONSAI_TERNARY27B_CLEAN_TRANSFER_FREEZE.md`. One unchanged GovMachine
development SIMPLE diagnostic is authorized. MEDIUM and DEEP remain closed
until SIMPLE both completes and wins a manual source audit.

This authorization applies only to PE17, which is already-consumed diagnostic
material. PE17 may not become training data. Sealed S1 and H2 remain unopened.

## Clean lineage and training

- base: `prism-ml/Ternary-Bonsai-27B-mlx-2bit`;
- candidate: `pack1-adapter1`;
- candidate tensor SHA-256:
  `2e90bbd8f0c98f0c4174d379c4ba06b8019383ad370d2846cefdcbb77e8558b8`;
- no parent/resume adapter and no replay examples;
- training mode: `fresh_cumulative`;
- 24 UI-imported checked training sequences plus eight structural action
  copies, for 32 optimizer updates;
- one trainable tail layer, rank 8, 868 thousand trainable parameters out of
  26.896 billion (approximately 0.003%);
- completion-only loss; preprocessing changed 0/32 rows;
- maximum original and prepared training length: 1,112 tokens;
- losses at steps 8/16/24/32: 0.433, 0.126, 0.015, 0.008;
- peak training footprint: 11.253 GiB, below the frozen 18 GiB guard, with no
  swaps.

The registered champion contains exactly training IDs 1-24. The database has
one domain pack, 24 training examples, 20 locked evaluation tasks, one adapter,
zero document chunks, and no inherited adapter.

## Visible product result

The first visible UI Practice request correctly refused to train because the
original short gate was already saturated at 8/8 from clean base. No adapter
was created. The independently frozen H1R2 set was then imported as a separate
challenge, creating genuine promotion headroom without changing training.

The second visible Practice request trained and retained the candidate:

| Measure | Clean base | Candidate |
|---|---:|---:|
| 16 locked tasks, whole-system | 0.625 (10/16) | 1.000 (16/16) |
| 16 locked tasks, weights-only | 0.625 (10/16) | 1.000 (16/16) |
| General retention checks | 12/12 | 12/12 |

Both score lanes recorded six wins, zero losses, and mean delta +0.375. The UI
reported “Practice helped — new version kept.” After promotion, the four
pre-frozen long-context descriptors were imported through **Save as separate
challenge**. The visible Progress refresh then reported 100% with notes and
100% without notes over all 20 challenges.

## Independent fresh-process reproduction

The promoted adapter was loaded explicitly in new evaluator processes, not
through the running UI server or restored in-memory champion state.

| Frozen set | Clean base | Candidate | Candidate elapsed |
|---|---:|---:|---:|
| short promotion + H1R2 (tasks 1-16) | 10/16 in product baseline | 16/16 | 104.110 s |
| unrelated long-context finals (tasks 17-20) | 0/4 | 4/4 | 187.237 s |
| combined | 10/20 | 20/20 | 291.347 s |

The clean-base long run required 160.025 evaluator seconds. On all four tasks
it emitted another domain-specific tool call. The candidate instead returned
the exact requested 14-key final JSON with `finish_reason=stop`, no tool calls,
and 99-109 completion tokens after prompts of 8,480-8,546 tokens. The four
workspaces were unseen volcanic gas, marine robotics, protein freezer, and
urban lidar namespaces.

The generic learned-stop guard marked these accepted finals with
`learned_tool_stop_adapter_final`. It does not contain a gate answer or domain
rule: it validates and returns the adapter's own generated final content after
the minimum prior-call evidence condition. The same controller path leaves the
clean base's next tool calls untouched. The product's weights-only lane and the
explicit-adapter fresh processes reproduce the advantage.

Raw evidence:

- `clean_transfer_short_h1r2_fresh_candidate.json`, SHA-256
  `da681dcac8b4efad193615309fd678eb1b09091c210cc9b9a241e5bc19622a64`;
- `clean_transfer_long_gate_fresh_candidate.json`, SHA-256
  `56da35e2531f48133230ff82e3158d612442232764dfe5b61546b7a38850cca7`;
- `clean_transfer_long_gate_fresh_base.json`, SHA-256
  `c8721523be86396aabb1c620a091f67105fda83b68347c247a41d3f13cdcaea1`.

Both 27B inference processes peaked near 16.3 GiB physical footprint and
reported zero swaps. Normal production remained healthy on port 8742 with the
Gemma champion throughout.

## Leakage and integrity audit

The generated training, promotion, and long-gate descriptors and the material
trainer JSONL were scanned for PE17 identifiers and procurement/GovMachine/
DeepSeek terms. Training-table text was independently scanned in SQLite. Every
semantic scan returned zero hits. Paths include the campaign directory name
`govmachine` but the imported example content does not.

The database passed `PRAGMA integrity_check` and `PRAGMA foreign_key_check`.
After graceful shutdown and WAL checkpoint it had SHA-256
`57ff6d9d0f506d9903307b3b0360fedb86fd59c8c3ee77ad9e19ab9e37d88701`.
The exact PE17 harness has not been called by this clean campaign as of this
qualification checkpoint.

Additional artifact hashes:

- material trainer JSONL:
  `e8beb27cd83cd0636021242b2742786fc2dce5268c4953598d3cc832b7b280ab`;
- preprocessing audit:
  `364fc483f8dec5a068a36b1e822aeedac8321861f8c017e565a6ca100bde94d9`;
- evaluation helper:
  `f23508b7558e086936c8e810e4f5a4728212de9069ae29e77e845700d5be391b`.

## Authorized next action

Use the unchanged GovMachine SIMPLE harness, source PDF, 25-minute per-schema
deadline, Docling path, and manual decision rule already frozen for the earlier
attempt. Change only the candidate registry/config and result tag:

- serving config:
  `configs/govmachine_challenge_bonsai_ternary27b_clean_transfer_serving.yaml`;
- serving-config SHA-256:
  `dafef40253e9e3f87caa08c4a2d7d0149b1f2a674cd30af02021d73e8655ee00`;
- model identifier: `learning-core-pack-1`;
- result tag: `bonsai-ternary27b-clean-transfer`;
- new capture directory:
  `captures/dev_exact_bonsai_ternary27b_clean_transfer`.

No SIMPLE capture, candidate answer, DeepSeek answer, or source-audit finding
may be fed back into this adapter. A timeout, invalid result, or factual loss
ends the run and keeps MEDIUM/DEEP closed.

## Post-qualification outcome

The authorized unchanged SIMPLE run subsequently failed at 25m0s on round 10
without a final JSON. See
`BONSAI_TERNARY27B_CLEAN_TRANSFER_GOVMACHINE_SIMPLE_RESULT.md`. This does not
invalidate the clean held-out qualification; it falsifies its transfer to the
larger production schema. This adapter is retired from PE17 reruns, and
MEDIUM/DEEP remain closed.
