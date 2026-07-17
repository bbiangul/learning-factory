# Installation & setup

Deeper setup notes for each platform, plus the from-scratch restart flow. For the 30-second
version, see the [Quickstart in the README](../README.md#quickstart-3-commands).

The fastest path on any supported box is:

```bash
python scripts/setup.py         # detects hardware, picks a model, installs, configures
```

Here and below, `python` means **your Python 3.11+ interpreter**: on a Homebrew macOS box use
`python3` (or `python3.12`) — `brew install python@3.12` does not create a bare `python`. The
bootstrap then creates the `.venv`, and the per-platform sections use the `.venv/bin/*` paths.

Everything below is the manual detail behind what that script automates.

---

## Prerequisites by platform

### macOS (Apple silicon, arm64) — TESTED

```bash
brew install python@3.12          # 3.11+ works; needs loadable sqlite extensions for sqlite-vec
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"       # core only (stub loop, tests)
.venv/bin/pip install -e ".[dev,ml]"    # add the real Transformers/PEFT backend (torch w/ MPS)
```

- MPS (Apple GPU) is used automatically by the `transformers` runtime in **bf16**.
- **4-bit QLoRA is not available** on MPS (bitsandbytes is CUDA-only). The bootstrap therefore
  will not offer the 12B here — stick to the 4B default `google/gemma-4-E4B-it` or another 3–4B
  model.
- If Homebrew's Python can't load SQLite extensions, install a python build with
  `--enable-loadable-sqlite-extensions` (pyenv does this by default).

### Linux x86_64 + NVIDIA (CUDA) — WRITTEN, needs validation on target hardware

```bash
sudo apt-get update && sudo apt-get install -y python3.12 python3.12-venv build-essential
# Install a CUDA build of PyTorch matching your driver (see pytorch.org for the exact index-url):
python3.12 -m venv .venv
.venv/bin/pip install --index-url https://download.pytorch.org/whl/cu124 torch
.venv/bin/pip install -e ".[dev,ml]"
nvidia-smi                        # confirm the driver + VRAM the bootstrap will read
```

- This is the only platform with **4-bit QLoRA** — it fits the 12B on a 16–24GB card
  (T4/L4/A100). `scripts/setup.py --model google/gemma-3-12b-it --device cuda` selects 4-bit
  automatically for large models.
- The full North-Star GPU run is documented in [`gpu_run.md`](gpu_run.md).

### Linux arm64 / CPU-only — WRITTEN, needs validation on target hardware

```bash
sudo apt-get install -y python3.12 python3.12-venv build-essential
python3.12 -m venv .venv
.venv/bin/pip install -e ".[dev]"           # stub loop + tests, instantly
.venv/bin/pip install -e ".[dev,ml]"        # small real models load, but run slowly on CPU
```

- No GPU acceleration and no 4-bit. The stub loop is fully functional; real training/inference of
  even a 3B model will be slow. The bootstrap installs the `[ml]` extra on a CPU box only when you
  pass `--with-ml`.

### Windows

Not supported directly. Install **WSL2** with Ubuntu and follow the Linux instructions from inside
the WSL shell.

---

## What the bootstrap installs

- **Base deps** (always): `pydantic`, `pyyaml`, `fastapi`, `uvicorn`, `httpx`, `sqlite-vec`.
- **The `[ml]` extra** (heavy — torch, transformers, peft, datasets, sentence-transformers,
  accelerate): installed automatically when a real accelerator (CUDA/MPS) is detected or when you
  pass `--with-ml`. Skipped for the stub runtime and for CPU-only boxes unless forced.

The bootstrap skips any install whose packages are already importable, so re-running it is cheap.

---

## Manual / from-scratch restart

The bootstrap is idempotent; re-running regenerates `configs/local.yaml`. To wipe state and start
over:

```bash
python scripts/setup.py --fresh              # delete configs/local.yaml
python scripts/setup.py --fresh --wipe-db    # also delete data/learning_core.db (+ -wal/-shm)
```

To rebuild the environment from zero:

```bash
rm -rf .venv configs/local.yaml
python scripts/setup.py                       # recreates the venv, reinstalls, reconfigures
```

Downloaded model weights live in the Hugging Face cache (`~/.cache/huggingface`), not in the repo,
so `--fresh` does not re-download them.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `quantization=4bit needs CUDA` | You forced 4-bit on MPS/CPU. Only CUDA supports bitsandbytes; drop to bf16 or use a smaller model. |
| Gated-repo 401 on download | Some HF repos require auth. Run `huggingface-cli login`, or pick an ungated model with `--model`. |
| `sqlite-vec` fails to load | Your Python can't load SQLite extensions. Use a build compiled with `--enable-loadable-sqlite-extensions` (pyenv, or Homebrew python). |
| Bootstrap uses the wrong Python | It prefers `.venv/bin/python` if present. Create/select the venv first, or run `python scripts/setup.py` with the interpreter you want. |
| Out-of-memory during training | Model too big for the box. Run `--list` to see what fits; use the 4B default, or on CUDA use 4-bit. |
| MPS `NaN`/multinomial crash | Known with some Gemma sampling configs — the gateway forces greedy when `temperature=0`. Keep `temperature: 0` for deterministic eval. |

Still stuck? The stub path (`--runtime stub`) always works with zero downloads and is the fastest
way to confirm the orchestration itself is healthy before debugging the ML stack.
