# V28 Tool-Call LoRA Probe Audit

Date: 2026-06-30

Status: narrow positive weights-with-tools result; not global weights promotion

## Purpose

The previous domain runs repeatedly exercised LoRA, but the strict weights gate
rejected global promotion. V28 asks a narrower question:

Can LoRA help a small local model use a required tool when the tool cannot solve
the task unless the model emits the correct machine-readable plan?

## Probe Design

Script:

`scripts/tool_call_lora_probe.py`

Test:

`tests/test_tool_call_lora_probe.py`

The tool only executes this JSON plan shape:

```json
{"tool":"ops_capacity_v1","input":{"f7":1260,"q2":6,"m9":35,"r4":4,"z6":8}}
```

The natural-language prompt uses nontechnical MiraOps terms:

- `tiles`
- `lamp hours`
- `maker pace`
- `benches live`
- `bench cap`

The field IDs are intentionally opaque. The tool never reads the prompt; it
only reads the model's JSON plan.

## Lanes

- `base_tool`: base model, schema only, then tool execution.
- `source_tool`: base model with source glossary, then tool execution.
- `adapter_tool`: LoRA model, schema only, then tool execution.
- `adapter_source_tool`: LoRA model with source glossary, then tool execution.

## Hardening During V28

Two initial smoke attempts saturated because the prompt leaked the field order.
The probe was hardened before the reported result:

- field names changed from semantically obvious IDs to opaque IDs,
- held-out prompt number order no longer matches schema order,
- prompt tells the model the field IDs are opaque,
- prompt tells the model to copy numeric values exactly,
- unit tests cover parsing, tool execution, and wrong-field penalties.

Smoke run after hardening:

`docs/runs/v28_tool_call_lora_probe_gemma4_smoke3`

Result:

- `base_tool`: 0.000
- `source_tool`: 1.000
- `adapter_tool`: 0.333
- `adapter_source_tool`: 1.000

This showed the probe was discriminative.

## Main Runs

Run 1:

`docs/runs/v28_tool_call_lora_probe_gemma4_v2_rank8e8`

- Seed: 2606
- Rank: 8
- Epochs: 8
- Held-out cases: 4

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.333 | 0/4 |
| `source_tool` | 0.500 | 0/4 |
| `adapter_tool` | 0.625 | 1/4 |
| `adapter_source_tool` | 1.000 | 4/4 |

Run 2:

`docs/runs/v28_tool_call_lora_probe_gemma4_v3_seed99_rank8e8`

- Seed: 99
- Rank: 8
- Epochs: 8
- Held-out cases: 4

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.396 | 0/4 |
| `source_tool` | 0.625 | 1/4 |
| `adapter_tool` | 0.583 | 1/4 |
| `adapter_source_tool` | 1.000 | 4/4 |

## Two-Seed Aggregate

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.364 | 0/8 |
| `source_tool` | 0.562 | 1/8 |
| `adapter_tool` | 0.604 | 2/8 |
| `adapter_source_tool` | 1.000 | 8/8 |

## What This Proves

- This is the first local proof in this project where LoRA has a positive,
  isolated role in a tool-required path.
- The role is not "weights replace tools" and not "weights replace sources."
  The positive result is specifically `adapter_source_tool`: learned weights
  plus source glossary plus deterministic tool execution.
- Product interpretation: a nontechnical user can teach a small model a stable
  tool contract, while the runtime still uses source grounding and executable
  tools for reliability.
- The useful learned behavior appears to be stricter tool-plan stability:
  source-only runs often corrupted opaque field IDs or copied numbers into the
  wrong fields, while adapter+source produced valid, exact tool plans in 8/8
  held-out seed cases.

## What This Does Not Prove

- It does not promote LoRA globally across the five synthetic production
  domains in V26.
- It does not prove weights-only learning. `adapter_tool` improved over
  `base_tool` on mean score, but passed only 2/8 cases.
- It does not prove real-user performance. The domain is synthetic and small.
- It does not prove broad generalization. The held-out set has 4 cases run
  under 2 seeds.
- It does not replace the need for constrained decoding or schema validation;
  it shows weights can make that layer much more reliable.

## Why It Matters

This is not more of the same. V26 showed the factory can select the right system
layer and reject LoRA when tools or repair dominate. V28 shows a different
pattern: a task where the tool is necessary, but the tool needs a learned
contract to be called correctly. In that setting, the best behavior came from
weights plus sources plus tool execution.

That is closer to the user's global learning-system thesis: the system should
learn across layers, not force every improvement into weights or every
improvement into RAG.

## Next Gate

V29 should expand this into a promotion-grade tool-contract domain:

- 20+ held-out cases.
- At least 3 adapter seeds.
- At least 2 independent synthetic tool contracts.
- A no-glossary `adapter_tool` target and a glossary-present
  `adapter_source_tool` target.
- JSON-schema constrained decoding or automatic repair as an additional lane,
  so we can separate learned schema stability from deterministic grammar
  enforcement.
- Promotion claim only if `adapter_source_tool` remains clean and either
  `adapter_tool` improves materially over base or constrained decoding shows
  the remaining error is syntax rather than learned mapping.
