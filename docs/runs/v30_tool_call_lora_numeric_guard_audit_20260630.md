# V30 Numeric Guard Tool-Contract Audit

Date: 2026-06-30

Status: production-clean synthetic tool-contract route reached; final cleanup
attributed to numeric guard, not LoRA alone

## Purpose

V29 expanded the weights-with-tools probe to 72 seed-cases but found stable
numeric-copy failures. V30 adds a numeric extraction/copy guard as a distinct
factory layer and applies it to the existing V29 generated outputs.

The deterministic tool still does not read the prompt. The numeric guard is a
pre-tool factory layer that reads the prompt, extracts labeled numeric facts,
and corrects the model-emitted tool input before execution.

## Scripts

- Probe runner: `scripts/tool_call_lora_probe.py`
- Numeric guard applicator: `scripts/tool_call_lora_probe_apply_numeric_guard.py`
- Aggregate runner: `scripts/tool_call_lora_probe_aggregate.py`
- Tests:
  - `tests/test_tool_call_lora_probe.py`
  - `tests/test_tool_call_lora_probe_aggregate.py`
  - `tests/test_tool_call_lora_probe_numeric_guard.py`

## Inputs

V29 runs:

- `docs/runs/v29_tool_call_lora_probe_gemma4_v1_seed2606_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v2_seed99_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v3_seed123_rank8e8`

V30 guarded runs:

- `docs/runs/v30_tool_call_lora_probe_gemma4_v1_seed2606_numeric_guard`
- `docs/runs/v30_tool_call_lora_probe_gemma4_v2_seed99_numeric_guard`
- `docs/runs/v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard`

Aggregate:

- `docs/runs/v30_tool_call_lora_probe_numeric_guard_aggregate_20260630.json`
- `docs/runs/v30_tool_call_lora_probe_numeric_guard_aggregate_20260630.md`

## Aggregate Results

| lane | mean | clean cases | wins vs base |
|---|---:|---:|---:|
| `base_tool` | 0.338 | 0/72 | - |
| `base_tool_repaired` | 0.393 | 0/72 | 21/72 |
| `source_tool` | 0.795 | 41/72 | 64/72 |
| `source_tool_repaired` | 0.956 | 58/72 | 72/72 |
| `adapter_tool` | 0.489 | 5/72 | 43/72 |
| `adapter_source_tool` | 0.976 | 63/72 | 72/72 |
| `source_tool_numeric_guard` | 1.000 | 72/72 | 72/72 |
| `adapter_source_tool_numeric_guard` | 1.000 | 72/72 | 72/72 |

## By Contract

### `mira_capacity`

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.312 | 0/36 |
| `source_tool` | 0.644 | 13/36 |
| `source_tool_repaired` | 0.965 | 30/36 |
| `adapter_tool` | 0.430 | 0/36 |
| `adapter_source_tool` | 0.995 | 34/36 |
| `source_tool_numeric_guard` | 1.000 | 36/36 |
| `adapter_source_tool_numeric_guard` | 1.000 | 36/36 |

### `novastock_reorder`

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.364 | 0/36 |
| `source_tool` | 0.947 | 28/36 |
| `source_tool_repaired` | 0.947 | 28/36 |
| `adapter_tool` | 0.548 | 5/36 |
| `adapter_source_tool` | 0.957 | 29/36 |
| `source_tool_numeric_guard` | 1.000 | 36/36 |
| `adapter_source_tool_numeric_guard` | 1.000 | 36/36 |

## What This Proves

- A production-clean synthetic tool-contract route now exists over 72
  seed-cases.
- The base model remains deliberately weak: `base_tool` is 0/72.
- The final clean route is not weights-only. It is source/RAG plus a numeric
  extraction/copy guard plus deterministic tool execution.
- LoRA remains useful as an intermediate layer in V29: before numeric guard,
  `adapter_source_tool` passed 63/72 vs `source_tool_repaired` at 58/72 and
  `source_tool` at 41/72.
- Once numeric guard is available, source+numeric guard also reaches 72/72.
  That means the factory should not force LoRA into the production path when a
  cheaper deterministic guard fully solves the failure class.

## What This Does Not Prove

- It does not prove global LoRA promotion.
- It does not prove weights-only internalization.
- It does not prove real-user-domain performance.
- It is still synthetic and contract-shaped.
- It does not replace the V27 need for blind human/expert review on subjective
  domains.

## Product Interpretation

For a nontechnical user, the learning factory should behave like this:

1. Learn the user's domain/tool contract from examples.
2. Use sources/glossary when available.
3. Use LoRA when it improves tool-call stability.
4. Use deterministic guards when the failure class is exact extraction or
   numeric copying.
5. Select the cheapest clean route, rather than assuming weights should always
   be promoted.

V30 is important because it shows the factory can discover that the best final
route is not always "more model." Sometimes the model gets close, and a small
verified system layer makes it production-clean.

## Next Gate

- Add the numeric-guard route to the cross-domain proof matrix as a tool-contract
  domain, or
- convert one tool-contract pack into anonymized real user material, or
- complete the V27 blind human/expert review for open-ended quality.
