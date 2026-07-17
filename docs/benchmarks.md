# Model Benchmarks (PRD §7.5)

P0 deliverable: record tokens/s + peak memory for each candidate model on Mac
(MPS) and Linux/CUDA before committing a default per platform.

> Status: first Gemma 4 E4B-it MPS inference smoke completed on 2026-06-27.
> The stub backend used by tests/CI does not exercise real models, so every row
> below must come from real hardware runs.

## Inference

| Model | Platform | Runtime | Quant | tokens/s | peak mem | notes |
|-------|----------|---------|-------|---------:|---------:|-------|
| `google/gemma-4-E4B-it` | M3 Max / MPS | Transformers 5.12 + `AutoProcessor` | bf16 | 7.17 | 16.0 GB MPS | cached load 15.36s; 34 generated tokens; artifact `docs/runs/gemma4_smoke_bf16_mps_cached.json` |
| `google/gemma-4-E4B-it` | M3 Max / MPS | Transformers 5.12 + `AutoProcessor` | bf16 | 2.76 | 16.0 GB MPS | first run included 15.99 GB download; load/download 285.5s; artifact `docs/runs/gemma4_smoke_bf16_mps.json` |
| `mlx-community/gemma-4-e4b-it-4bit` | M3 Max / MLX | MLX LM | 4bit | _TBD_ | _TBD_ | next inference lane; model file about 5.2 GB |
| `unsloth/gemma-4-E4B-it-GGUF` | M3 Max / llama.cpp | GGUF | Q4_K_M | _TBD_ | _TBD_ | next local-server lane; file about 5.0 GB |
| `unsloth/gemma-3-4b-it` | M3 Max / MPS | Transformers + PEFT | bf16 | _TBD_ | _TBD_ | known-good training control from earlier loop work |
| `Qwen/Qwen3-4B-Instruct-2507` | M3 Max / MPS | Transformers + PEFT | bf16 | _TBD_ | _TBD_ | portability comparison family |

Command used for Gemma 4 BF16:

```bash
PYTHONPATH=src .venv/bin/python scripts/gemma4_smoke.py \
  --dtype bf16 \
  --device mps \
  --max-new-tokens 48 \
  --out docs/runs/gemma4_smoke_bf16_mps_cached.json
```

Observation: Gemma 4 requires the `Gemma4Processor` path for the official
chat template and response parsing, so the ML extra now includes `torchvision`.
`AutoTokenizer` can render a text-only template, but the lead model path should
follow the model card's `AutoProcessor` loading flow.

Gateway compatibility smoke: the existing `TransformersLLM` wrapper can load
`google/gemma-4-E4B-it` on MPS and generate when the caller supplies a
Gemma 4 chat-template prompt. Native gateway support should still add
processor-aware prompt formatting and `parse_response` handling.

## Training

| Model | Platform | Runtime | Quant | adapter train wall | peak mem | notes |
|-------|----------|---------|-------|-------------------:|---------:|-------|
| `google/gemma-4-E4B-it` | M3 Max / MPS | Transformers + PEFT | bf16 | works | _TBD_ | proof run trained a LoRA adapter; target only `model.language_model.layers.*` modules, because vision/audio clippable linears are not PEFT LoRA targets |
| `unsloth/gemma-3-4b-it` | M3 Max / MPS | Transformers + PEFT | bf16 | _TBD_ | _TBD_ | known-good control |
| `google/gemma-4-E4B-it` | Linux / CUDA | Transformers + PEFT | 4bit | _TBD_ | _TBD_ | QLoRA candidate if bitsandbytes path supports Gemma 4 |

How to measure (once `[ml]` is installed and a checkpoint is available):
```bash
LEARNING_CORE_CONFIG=config.yaml \
  .venv/bin/python -c "from learning_core.engine import Engine; e=Engine(); \
  import time; t=time.time(); print(e.chat('hello')); print('wall', time.time()-t)"
```
