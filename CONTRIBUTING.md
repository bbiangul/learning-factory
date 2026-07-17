# Contributing

Thanks for looking at Learning Factory. This is a research engine with a strong bias toward being
**runnable and testable without a GPU**. Please keep that property intact.

## Running the tests

The whole suite runs on the deterministic **stub** backend — no GPU, no model downloads:

```bash
.venv/bin/python -m pytest             # all tests
.venv/bin/python -m pytest tests/test_bootstrap.py -q   # just the bootstrap
```

If you don't have a venv yet, `python scripts/setup.py --runtime stub --no-download --yes` will
create/configure one and smoke-test the stub path.

## The stub-first design

Every heavyweight component has two implementations behind one interface:

- **`llm/gateway.py`** — `StubLLM` (deterministic, honest simulation of internalization) vs
  `TransformersLLM` (real weights + PEFT LoRA hot-swap). Selected by `model.runtime`.
- Embeddings, and the GDPval grader, follow the same stub-vs-real split.

The rule: **new orchestration logic must be exercisable on the stub path.** The stub simulates
domain internalization via a vocabulary "knowledge bag" distilled from the curriculum (never from
the locked benchmark), so the whole train → gate → deploy/rollback loop is testable and the
anti-leak guarantee holds. If a feature can only be tested with real weights, it's probably at the
wrong layer.

## Where the `[ml]` extra matters

The heavy stack (`torch`, `transformers`, `peft`, `datasets`, `sentence-transformers`,
`accelerate`) is the **optional `[ml]` extra**, lazy-imported only inside the real backends. It is
needed only when:

- `model.runtime: transformers` (real generation / LoRA training),
- `embedding.runtime: sentence-transformers`,
- `grader.runtime: transformers`,
- or you run a `scripts/demo_real_*.py` demo.

Core code, the API, and all stub tests must **never import torch at module load** — probe for it
defensively (see `src/learning_core/bootstrap/detect.py` for the pattern). This keeps
`pip install -e ".[dev]"` light and CI fast.

## Hardware notes

- **4-bit QLoRA (bitsandbytes) is CUDA-only.** Any code touching quantization must guard for this
  and fail with a friendly message on MPS/CPU (see `resolve_quantization` in `scripts/setup.py`
  and the guard in `TransformersLLM.__init__`).
- New curated models go in `src/learning_core/bootstrap/registry.py` with honest
  `backends` / `min_ram_gb` / `min_vram_gb` so `compatible_models()` filters correctly.

## Frozen paper tags

The paper's results are pinned to `paper-v2.1-freeze` (and earlier `paper-v*` tags). **Never modify
a frozen tag.** All new work lands on `main`.

## Style

Match the surrounding code: type hints, docstrings that explain *why* (often citing the PRD
section), and small, focused modules. Prefer editing an existing module over adding a new one.
