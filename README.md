<p align="center">
  <img src="src/learning_core/api/assets/logo.svg" alt="Learning Factory" width="76" height="76">
</p>

<h1 align="center">Learning Factory</h1>

<p align="center"><em>An assistant that studies your business — and gets measurably better at it.</em></p>

> **What you see:** the flagship screen is an owner-facing workspace, not a dev console. A calm,
> ChatGPT-class chat is the hero — answers arrive with citation chips and an "is this backed by
> your documents?" badge, and when the model is weak on a topic it offers to *study up*. Around it
> sit four plain-language panels — **Teach** it material, **Correct** a wrong answer, **Train** to
> bake learning into the weights (kept only if it beats the current version, else auto-rolled back),
> and **Progress** to watch the score climb round over round. The mark — ascending layers crowned by
> a spark — is the whole thesis in one glyph: *layered learning that grows.*

A **self-improving domain-acquisition engine**: take a small local model that is *weak* in a
domain and make it measurably *stronger* — proven by moving a held-out benchmark (GDPval),
never by training on the test. Not "chat with your documents"; the goal is **capability gain**
written into the model's own weights via a LoRA train → hot-swap → gate → rollback loop. The
research write-up lives in [`docs/paper/PAPER.md`](docs/paper/PAPER.md) (submission version:
[`docs/paper/PAPER_SUBMISSION.md`](docs/paper/PAPER_SUBMISSION.md)); the product spec is
[`PRD.md`](PRD.md).

The whole orchestration runs on a deterministic **stub** backend (no GPU, no downloads) so you
can explore it in seconds, and swaps to a real Transformers + PEFT backend by config alone. The
default product model is **`google/gemma-4-E4B-it`** (4B, Apple-silicon / MPS friendly).

---

## Quickstart (3 commands)

```bash
git clone <this-repo> selflearning && cd selflearning
python scripts/setup.py                              # detect hardware, pick a model, configure
LEARNING_CORE_CONFIG=configs/local.yaml \
  .venv/bin/uvicorn learning_core.api.app:create_app --factory --app-dir src
```

> `python` above means **your Python 3.11+ interpreter** — on a Homebrew macOS box that's
> `python3` (or `python3.12`), since `brew install python@3.12` does not create a bare `python`.
> The bootstrap creates the `.venv` for you; after that, use the `.venv/bin/*` paths shown here.

`scripts/setup.py` (the **hardware-aware bootstrap**) detects your OS / arch / accelerator / RAM,
lists the models your box can actually run, picks the recommended one, installs dependencies,
downloads the weights (with a consent prompt + size estimate), writes `configs/local.yaml`, and
runs a smoke test. Want to look before you leap:

```bash
python scripts/setup.py --list                       # show fitting models, then exit
python scripts/setup.py --runtime stub --no-download # config-only, zero downloads (stub loop)
```

There's also a thin wrapper: `./setup.sh --list`.

---

## Supported hardware

The engine is honest about what each platform can and cannot do. The binding constraint is
**bitsandbytes 4-bit (QLoRA) is CUDA-only** — it has no MPS or CPU backend — so large models
that only fit via 4-bit are a CUDA-only story.

| Platform | Accelerator | Works | Limits |
|---|---|---|---|
| **Linux x86_64 + NVIDIA** | CUDA | Full stack: bf16 **and** 4-bit QLoRA. Runs the 12B on a 16–24GB card. | Needs an NVIDIA driver + CUDA torch build. |
| **macOS arm64 (Apple silicon)** | MPS | Real bf16 training + inference of 3–4B models (gemma-4-E4B-it, Qwen 3B, Phi mini). | **No 4-bit** (bitsandbytes has no MPS backend) → 12B doesn't fit; use the 4B default. |
| **Linux arm64** | CPU | Runs everything the stub does; small models load in bf16/fp32. | No GPU acceleration → real training/inference is slow. |
| **CPU-only (any)** | CPU | Full stub loop instantly; small real models load but slowly. | No 4-bit, no GPU. `[ml]` extra only installed with `--with-ml`. |
| **Windows / other** | — | Not supported directly. | Use **WSL2 (Ubuntu)** and run from inside it. |

Run `python scripts/setup.py --list` to see exactly which models fit *your* box (fitting models
are marked `fits`; too-big ones are flagged `needs more RAM`).

> **Tested where:** the bootstrap, detection, registry, and stub path are validated on
> **macOS arm64 / MPS**. The **Linux + CUDA** and **CPU-only** paths are written and unit-tested
> against synthetic platform data but **need validation on that target hardware** — see the notes
> in [`docs/INSTALL.md`](docs/INSTALL.md).

---

## Choose your model

The loop is **model-agnostic** — any Hugging Face causal-LM works via `model.name` alone. The
bootstrap curates a small, tested set (`src/learning_core/bootstrap/registry.py`):

| Model | Params | Runs on | Notes |
|---|---|---|---|
| **`google/gemma-4-E4B-it`** ★ | 4B | MPS / CUDA / CPU | Project default & recommendation. Fits a 16GB Mac in bf16. |
| `Qwen/Qwen2.5-3B-Instruct` | 3B | MPS / CUDA / CPU | Smallest strong general model; good for 12–16GB boxes. |
| `microsoft/Phi-3.5-mini-instruct` | 3.8B | MPS / CUDA / CPU | Compact, strong reasoning for its size. |
| `google/gemma-3-12b-it` | 12B | **CUDA only** | The paper's 12B — fits 16–24GB GPUs via 4-bit QLoRA only. |

Override the auto-pick:

```bash
python scripts/setup.py --model Qwen/Qwen2.5-3B-Instruct --device mps
python scripts/setup.py --model google/gemma-4-E4B-it --device cuda   # 4bit auto on big models
```

Any uncurated HF id is accepted with a "hardware fit unverified" warning — the loop still works.

---

## Manual configuration

`scripts/setup.py` writes `configs/local.yaml`. You can also copy `config.example.yaml` and edit
by hand. Point the app at it with `LEARNING_CORE_CONFIG=configs/local.yaml`. Key fields:

| Field | Meaning |
|---|---|
| `model.runtime` | `stub` (no download, dev/CI) or `transformers` (real weights). |
| `model.name` | Any HF causal-LM repo id — the only swap-by-config surface. |
| `model.device` | `auto` → `cuda`/`mps`/`cpu`, or force one. |
| `model.quantization` | `auto`, `4bit` (CUDA only), `bf16`, or `none`. |
| `embedding.runtime` | `stub` or `sentence-transformers`. |
| `grader.runtime` | GDPval judge: `stub` or `transformers`. |
| `adapter.*` | LoRA training hyperparameters (epochs, lr, rank, replay/O-LoRA). |

**Start from scratch** any time:

```bash
python scripts/setup.py --fresh            # remove configs/local.yaml
python scripts/setup.py --fresh --wipe-db  # also delete data/learning_core.db
```

The bootstrap is idempotent — re-running it just regenerates the config.

---

## Run the web UI

```bash
LEARNING_CORE_CONFIG=configs/local.yaml \
  .venv/bin/uvicorn learning_core.api.app:create_app --factory --app-dir src
# then open http://127.0.0.1:8000  (chat + Domain Packs + "study these" + jobs + scores)
```

Or a quick terminal demo of the self-improvement loop (stub, instant):

```bash
PYTHONPATH=src .venv/bin/python scripts/demo_self_improvement.py
```

---

## Reproduce the paper

The paper's numbers are pinned to a frozen tag. To reproduce exactly:

```bash
git checkout paper-v2.1-freeze
```

See [`docs/paper/REPRODUCE.md`](docs/paper/REPRODUCE.md) and [`docs/gpu_run.md`](docs/gpu_run.md)
for the North-Star GPU run (12B LoRA distillation on CUDA). **Do not modify frozen tags** — new
work lands on `main`.

---

## Contributing & tests

```bash
.venv/bin/python -m pytest        # stub-first: the whole suite runs with no GPU
```

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the stub-first design and where the `[ml]` extra
matters, and [`docs/INSTALL.md`](docs/INSTALL.md) for per-platform setup and troubleshooting.

## License

MIT — see [`LICENSE`](LICENSE).
