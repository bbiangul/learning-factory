"""On-device training cost benchmark — the PRODUCT operation, isolated.

Question: how long + how much memory to train ONE domain adapter (the thing the product
actually does), on THIS Mac, on the path we ship (PyTorch-MPS LoRA via PeftTrainer)?

This is NOT the research harness (gdpval_weights_lane.py trains many adapters + generates across
5 conditions). This measures the single background op: train one LoRA on one domain's data.

Honesty notes baked in:
  * bitsandbytes 4-bit (real "QLoRA") is CUDA-only — it CANNOT run on MPS. Not measurable here.
  * MLX 4-bit is the genuinely-fast Apple-Silicon path but a separate stack (mlx-lm + model
    conversion). Offered as a follow-up if these numbers are too slow.
  * The one dependency-free knob on our path is SEQUENCE LENGTH (full-vocab float32 logits, which
    OOM'd the 12B, scale with seq_len). So we sweep max_length to show the lever.

Measures, per config: wall-clock, per-step time, peak MPS driver memory (sampled in a thread),
and the extrapolated "train one 120-example adapter" cost. Writes JSON + prints a table.

Run (AFTER the main run frees the GPU):
  LC_MODEL=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/bench_ondevice_train.py
"""
import json
import os
import tempfile
import threading
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-12b-it")
OUT = os.environ.get("LC_BENCH_OUT", "/tmp/bench_ondevice.json")
ATTN_MLP = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]

# (n_examples, max_length, epochs) — the seq-length sweep is the dependency-free knob.
CONFIGS = [
    (30, 512, 3),    # small domain, short seq
    (120, 512, 3),   # realistic domain size (the recipe target), short seq
    (120, 1024, 3),  # realistic size, longer seq (the memory/speed cost of length)
    (120, 256, 3),   # realistic size, very short seq (the cheap end)
]
TARGET_EXAMPLES = 120  # the product's per-domain adapter size, for extrapolation

# A realistic-length domain paragraph (legal register) — repeated/truncated to hit a token target,
# so we measure TRAINING cost cleanly, not data-prep/network/generation.
_PARA = (
    "Under Delaware General Corporation Law, a share subscription agreement must specify the number "
    "of shares, the consideration, and the closing conditions. The board's fiduciary duties of care "
    "and loyalty require informed deliberation and good-faith action in the corporation's interest. "
    "Regulation D under the Securities Act provides safe-harbor exemptions for private placements to "
    "accredited investors, subject to Form D filing and resale restrictions. "
)


def mps_mem_bytes():
    try:
        import torch
        return torch.mps.driver_allocated_memory()
    except Exception:
        return 0


class PeakSampler(threading.Thread):
    """Polls MPS driver memory in the background; records the peak during a training run."""
    def __init__(self, hz=2.0):
        super().__init__(daemon=True)
        self.interval = 1.0 / hz
        self.peak = 0
        self._stop = threading.Event()

    def run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, mps_mem_bytes())
            time.sleep(self.interval)

    def stop(self):
        self._stop.set()
        self.join(timeout=2)


def make_examples(n, target_tokens, tok):
    """n examples whose (input+output) is ~target_tokens long, built from real domain text."""
    text = _PARA
    while len(tok(text)["input_ids"]) < target_tokens + 20:
        text += _PARA
    ids = tok(text)["input_ids"][:target_tokens]
    body = tok.decode(ids, skip_special_tokens=True)
    # split ~1/4 prompt, 3/4 completion (the deliverable) — matches SFT exemplar shape
    cut = len(body) // 4
    return [{"input": body[:cut], "ideal_output": body[cut:]} for _ in range(n)]


def main():
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0, max_new_tokens=16))
    print(f"loaded {MODEL} on {llm.device}; base resident = {mps_mem_bytes()/1e9:.1f} GB", flush=True)
    base_mem = mps_mem_bytes()
    tok = llm.tokenizer

    results = []
    for n, max_len, epochs in CONFIGS:
        ex = make_examples(n, max_len, tok)
        steps = n * epochs
        sampler = PeakSampler()
        sampler.start()
        t0 = time.time()
        PeftTrainer(epochs=epochs, lr=1e-4, r=16, seed=0, target_modules=ATTN_MLP,
                    max_length=max_len).train(
            ex, Path(tempfile.mkdtemp()) / "ad", MODEL,
            reuse_base=llm.clean_base(), reuse_tok=tok)
        wall = time.time() - t0
        sampler.stop()
        per_step = wall / steps
        rec = {
            "n_examples": n, "max_length": max_len, "epochs": epochs, "steps": steps,
            "wall_s": round(wall, 1), "per_step_s": round(per_step, 2),
            "peak_mem_gb": round(sampler.peak / 1e9, 1),
            "train_mem_gb": round((sampler.peak - base_mem) / 1e9, 1),
            "extrap_120ex_3ep_min": round(per_step * TARGET_EXAMPLES * 3 / 60, 1),
        }
        results.append(rec)
        print(f"  n={n:3d} len={max_len:4d} ep={epochs}  wall={wall:6.1f}s  "
              f"{per_step:5.2f}s/step  peak={rec['peak_mem_gb']:.1f}GB  "
              f"→ 120ex×3ep ≈ {rec['extrap_120ex_3ep_min']:.1f} min", flush=True)
        Path(OUT).write_text(json.dumps(
            {"model": MODEL, "device": llm.device, "base_mem_gb": round(base_mem/1e9, 1),
             "configs": results}, indent=1))

    print(f"\nwrote {OUT}")
    print("\nNOTE: bitsandbytes 4-bit QLoRA is CUDA-only (not runnable on MPS). MLX 4-bit is the")
    print("faster Apple-Silicon path (separate stack) — add as follow-up if these are too slow.")


if __name__ == "__main__":
    main()
