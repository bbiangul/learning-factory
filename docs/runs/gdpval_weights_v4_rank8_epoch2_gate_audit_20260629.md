# GDPval Weights V4 Rank-8/Epoch-2 Gate Audit

Date: 2026-06-29

Run:

`docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights`

Manifest:

`docs/runs/gdpval_weights_manifest_20260629_v4_multiocc3_rank8_epoch2_tool_weights.json`

Judge:

`unsloth/gemma-3-12b-it`

## Purpose

V4 tested whether the weak/unstable v3 LoRA recipe was underpowered.

Changes from v3:

- 3 sibling training tasks per occupation instead of 2.
- Rank 8 instead of rank 4.
- 2 epochs instead of 1.
- Longer max length and generation budget.
- Removed no-source retrieval lanes from the run.
- Applied the strict weights promotion gate.

Focused tests:

`62 passed`

## Judge Summary

| lane | mean judge score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.415 | - | - |
| `tools_only` | 0.368 | -0.047 | 0 |
| `skill_only` | 0.470 | +0.055 | 2 |
| `adapter_only` | 0.410 | -0.005 | 1 |
| `adapter_tools` | 0.707 | +0.292 | 2 |
| `full` | 0.526 | +0.111 | 2 |
| `full_with_adapter` | 0.490 | +0.075 | 2 |

## Strict Gate

Gate file:

`docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights/weights_gate.md`

Aggregate:

- Adapter+tools vs tools mean delta: +0.339
- Adapter+tools wins/losses/ties: 2/1/0
- Full+adapter vs full mean delta: -0.037
- Full+adapter wins/losses/ties: 0/1/2
- Artifact failure count: 2
- Task-validator failure count: 1
- Large regression count: 2
- Promotion gate passed: false

Per-case:

| occupation | adapter+tools vs tools | full+adapter vs full | adapter-only vs base | gate reading |
|---|---:|---:|---:|---|
| Lawyers | +0.607 | -0.079 | -0.050 | Strong weights+tools gain, but full adapter regressed. |
| Concierges | +0.592 | +0.000 | -0.056 | Strong weights+tools gain, but image/source URL hygiene failed. |
| Software Developers | -0.182 | -0.031 | +0.091 | Adapter-tools regressed and OverpassQL validation failed. |

## What Improved

- `adapter_tools` is now consistently strong on the two artifact/document cases.
- The larger adapter recipe fixed some v3 instability in the isolated tool surface.
- Removing empty retrieval lanes made the contribution table cleaner.
- The strict gate gives an honest no-promotion decision instead of relying on positive means.

## What Failed

- `full_with_adapter` did not beat `full` on mean.
- Lawyers still regressed when the adapter was added to the full skill/tool surface.
- Concierges still failed artifact validation because the no-retrieval setup cannot supply required image/source URLs.
- Software Developers failed the static OverpassQL validator again.
- The adapter recipe is therefore not production-promotable.

## Interpretation

V4 strengthens the novel insight from v3:

LoRA is not reliably useful as a standalone weight update, but it can become a strong contributor when paired with the artifact/tool surface.

However, the learning factory must treat LoRA as a gated per-surface capability, not a blanket model upgrade. The correct user-facing product behavior is:

- show `adapter_tools` as an experimental learned-weights-with-tools score,
- do not silently attach the adapter to the full lane unless it passes per-case gates,
- block promotion when task-specific validators or artifact validators fail.

## Decision

Experimental milestone: passed.

Global LoRA promotion: failed.

Reason:

V4 demonstrates stronger weights+tools behavior but fails full-surface, artifact, validator, and regression gates.

## Next Step

The next useful experiment is not simply "more LoRA." It should split the problem:

1. Run a document-only LoRA subset without code/query tasks to test whether `adapter_tools` can promote for artifact-writing domains.
2. Run retrieval-enabled full lanes for source-sensitive tasks such as Concierges, because no-retrieval isolation is structurally unable to satisfy image/source URL requirements.
3. Build a repair/validator path for OverpassQL before treating Software Developers as a LoRA promotion candidate.
