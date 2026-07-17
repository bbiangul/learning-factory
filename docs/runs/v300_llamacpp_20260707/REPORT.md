# v300 — The universal CPU runtime: the cognitive core on any computer

**Trigger:** Bruno's thesis — verified against 2026 market data — that AI compute
scarcity (RAM +89% in 2026, AI consuming ~70% of world memory output,
datacenter builds gated 2–4 years by transformers/substations) is partly driven
by routing everyday inference to frontier models that the task doesn't need.
The counter-move: a taught **cognitive core** on the device the user already
owns. This run makes that claim *measured* instead of aspirational.

## What was built

`runtime: llamacpp` — the config Literal that existed since the OSS bootstrap
but had no implementation — now dispatches to `LlamaCppLLM` (gateway.py):
4-bit GGUF via llama.cpp, `device: cpu` forces zero GPU offload, GGUF repo
auto-download with mmproj disambiguation, same `generate`/`exclusive` contract
as every other runtime. Model: **Google's official QAT Q4_0**
(`google/gemma-4-E4B-it-qat-q4_0-gguf` — quantization-aware trained, not
post-hoc compressed).

**Honest boundary, stated in code:** inference-only. The weights lane (LoRA
train + merit gate) needs the transformers runtime; `set_adapter` is an honest
no-op that never claims an adapter is active. The architecture this implies is
the right one for the thesis: **learn where there is compute, serve where the
user is** (train on GPU/MPS → merge + re-quantize → deploy to CPU).

## Measured (M3 Max, CPU-only, GPU untouched)

| Metric | fp32 transformers CPU (baseline, v299 era) | **Q4 llamacpp CPU** |
|---|---|---|
| Peak RAM | ~32 GB | **11.0 GB** (8K ctx; smaller ctx → less) |
| Model load | 129 s | 74 s incl. first-time 4.5 GB download; warm ≈ seconds |
| Short-math answer ("6 euros" — correct) | 26 s | **0.7 s** (≈37×) |
| Decode rate | unusable | **32.8 tok/s** |

## Full product lifecycle on pure CPU (server on :8745, real nomic embedder)

| Turn | Latency | Result |
|---|---|---|
| Teach "Our espresso costs 1.50 euros." | 1.8 s | taught, filed ✓ |
| Ask back | 1.9 s | "An espresso costs 1.50 euros [1]" — cited ✓ |
| About-product | 3.5 s | about_product route ✓ |
| /correct → 1.70 | 0.6 s | ✓ |
| Ask again | 1.4 s | "An espresso is 1.70 euros [2]" — correction wins ✓ |

Noteworthy: these turns are FASTER than the bf16 MPS demo server (10–30 s) —
for this size class, QAT-4bit + llama.cpp beats fp16-on-Metal.

## Universality statement (the honest version)

llama.cpp compiles on x86 and ARM across Windows/Linux/macOS (and Android /
Raspberry Pi); the same GGUF file serves everywhere. With this run's settings
the product needs **~11 GB peak RAM and no GPU**, putting it on any 16 GB
laptop from the last ~5 years; smaller context or the smaller QAT family
variants push the floor lower. What is NOT claimed: on-device *training* (stays
on the transformers runtime), phone-class deployment (untested here), or any
frontier-parity capability beyond what the taught lanes already demonstrated in
v282–v299.

Registry: the GGUF deployment is a curated bootstrap entry. Tests:
tests/test_llamacpp_runtime.py (wiring + honest-noop; heavy load tests opt-in).
