# V29 Tool-Call LoRA Probe Audit

Date: 2026-06-30

Status: expanded synthetic layered weights-with-tools evidence; not
production-clean global LoRA promotion

## Purpose

V28 found a narrow positive result: LoRA plus source grounding plus tool
execution solved a small tool-contract probe. V29 expands that into the gate V28
called for:

- 20+ held-out cases,
- at least 3 seeds,
- at least 2 independent synthetic tool contracts,
- schema-repair ablations,
- explicit failure audit.

## Scripts

- Probe runner: `scripts/tool_call_lora_probe.py`
- Aggregate runner: `scripts/tool_call_lora_probe_aggregate.py`
- Tests:
  - `tests/test_tool_call_lora_probe.py`
  - `tests/test_tool_call_lora_probe_aggregate.py`

## Contracts

### `mira_capacity`

The model must map nontechnical MiraOps terms to opaque JSON fields for an
operator-capacity tool:

- `tiles`
- `lamp hours`
- `maker pace`
- `benches live`
- `bench cap`

### `novastock_reorder`

The model must map nontechnical NovaStock terms to opaque JSON fields for a
stock-reorder tool:

- `flash need`
- `bin count`
- `bundle size`
- `floor`

In both contracts, the deterministic tool never reads the user prompt. It only
executes model-emitted JSON.

## Lanes

- `base_tool`: base model emits JSON from schema only.
- `base_tool_repaired`: schema repair over base JSON.
- `source_tool`: base model emits JSON with glossary/source context.
- `source_tool_repaired`: schema repair over source JSON.
- `adapter_tool`: LoRA emits JSON from schema only.
- `adapter_tool_repaired`: schema repair over adapter JSON.
- `adapter_source_tool`: LoRA emits JSON with glossary/source context.
- `adapter_source_tool_repaired`: schema repair over adapter+source JSON.

Schema repair fixes malformed or drifted field IDs only. It does not read the
prompt and does not correct wrong values.

## Runs

- `docs/runs/v29_tool_call_lora_probe_gemma4_v1_seed2606_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v2_seed99_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v3_seed123_rank8e8`

Aggregate:

- `docs/runs/v29_tool_call_lora_probe_aggregate_20260630.json`
- `docs/runs/v29_tool_call_lora_probe_aggregate_20260630.md`

Configuration:

- Model: `google/gemma-4-E4B-it`
- Rank: 8
- Epochs: 8
- Training examples: 20
- Held-out cases per seed: 24
- Seed-cases: 72

## Aggregate Results

| lane | mean | clean cases | wins vs base |
|---|---:|---:|---:|
| `base_tool` | 0.338 | 0/72 | - |
| `base_tool_repaired` | 0.393 | 0/72 | 21/72 |
| `source_tool` | 0.795 | 41/72 | 64/72 |
| `source_tool_repaired` | 0.956 | 58/72 | 72/72 |
| `adapter_tool` | 0.489 | 5/72 | 43/72 |
| `adapter_tool_repaired` | 0.489 | 5/72 | 43/72 |
| `adapter_source_tool` | 0.976 | 63/72 | 72/72 |
| `adapter_source_tool_repaired` | 0.976 | 63/72 | 72/72 |

## By Contract

### `mira_capacity`

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.312 | 0/36 |
| `source_tool` | 0.644 | 13/36 |
| `source_tool_repaired` | 0.965 | 30/36 |
| `adapter_tool` | 0.430 | 0/36 |
| `adapter_source_tool` | 0.995 | 34/36 |

### `novastock_reorder`

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.364 | 0/36 |
| `source_tool` | 0.947 | 28/36 |
| `source_tool_repaired` | 0.947 | 28/36 |
| `adapter_tool` | 0.548 | 5/36 |
| `adapter_source_tool` | 0.957 | 29/36 |

## What This Proves

- The weak base model remains weak on opaque tool contracts: `base_tool` passed
  0/72 seed-cases.
- The factory layers matter separately:
  - sources/glossary make a large jump,
  - schema repair fixes many syntax/key-ID failures,
  - LoRA alone improves over base but is not sufficient,
  - LoRA plus sources and tool execution is the strongest lane overall.
- `adapter_source_tool` beats base in 72/72 seed-cases, reaches mean 0.976, and
  passes 63/72 seed-cases.
- On `mira_capacity`, LoRA plus source is clearly stronger than source plus
  repair: 34/36 clean vs 30/36.
- This is a stronger, more honest version of the V28 finding: weights help most
  when combined with source grounding and executable tool use, not when isolated
  as a weights-only system.

## What This Does Not Prove

- It is not production-clean because `adapter_source_tool` passes 63/72, not
  72/72.
- It is not weights-only proof because `adapter_tool` passes only 5/72.
- It is not a real-user-domain proof; both contracts are synthetic.
- It does not globally promote LoRA over the V26 five-domain proof matrix.
- It shows `source_tool` can sometimes saturate: seed 99 passed 24/24 with
  source alone. Therefore the LoRA contribution is useful but conditional, not
  universal.

## Failure Audit

The remaining `adapter_source_tool` failures are stable numeric-copy errors:

- `mira_capacity_holdout_010`: maker pace `24` becomes `28` or `28.5`.
- `novastock_reorder_holdout_005`: flash need `240` becomes `280`.
- `novastock_reorder_holdout_006`: bundle size `14` becomes `18`.
- `novastock_reorder_holdout_007`: flash need `54` becomes `58`.
- `novastock_reorder_holdout_009`: bin count `44` becomes `42`.

Schema repair does not fix these because it is deliberately limited to
field-key repair. The next layer must target exact numeric extraction/copying,
not tool schema syntax.

## Why It Matters

V29 gives a user-relevant picture of learning across layers:

- The user teaches the model a private tool contract through examples.
- Source/RAG exposes the contract at inference time.
- LoRA stabilizes the contract-use behavior.
- Tools execute the computation.
- Repair helps only with schema syntax, not with semantic numeric mistakes.

This is closer to the global learning-system thesis than either "just fine tune
it" or "just use RAG." The system learns where each layer is useful and where it
is not.

## Next Gate

V30 should add a numeric extraction/copy-guard layer and rerun V29:

- `source_tool_numeric_guard`
- `adapter_source_tool_numeric_guard`
- optionally a retry lane that asks the model to repair only fields whose values
  are not present in the prompt,
- preserve the current no-prompt-access tool boundary,
- promote only if the final user-visible selected lane reaches 72/72 clean
  while the attribution still separates weights, sources, repair, and tools.
