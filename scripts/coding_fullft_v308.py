"""v308: FULL fine-tuning on the v307 RFT corpus — the rank ablation.

v307 (LoRA r=16) deployed but left held-out at 0.700. Two candidate limits:
the DATA (25 frontier examples are few) or the RANK (low-rank updates cannot
reach the directions coding competence needs). Literature: "LoRA Learns Less
and Forgets Less" (Biderman et al. 2024) predicts full FT learns more in-domain
and forgets more outside. Same corpus, same walls (frozen probes 10 / held 20,
gate = candidate >= base on probes), only the update mechanism changes.

Memory: bf16 weights + Adafactor (factored states, no AdamW moments) +
gradient checkpointing + batch 1 => ~22-26 GB on 48 GB unified. AdamW paths
need 60-80 GB and do NOT fit; bitsandbytes 8-bit has no MPS support.

  .venv/bin/python scripts/coding_fullft_v308.py --phase train
  .venv/bin/python scripts/coding_fullft_v308.py --phase gate
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coding_convergence_v306 import eval_pool, pools_306  # noqa: E402

BASE = "google/gemma-4-E4B-it"
V307_STATE = ROOT / "docs/runs/v307_coding_rft_20260707/state.json"
OUT = ROOT / "docs/runs/v308_fullft_20260708"
MODEL_DIR = OUT / "fullft"
EPOCHS = 3
LR = 1e-5
SEED = 308
FLUSH_EVERY = 8

# registered v307 baselines on the identical walls (probe/base rows in
# docs/runs/v307_coding_rft_20260707/{result.json,train_gate.log})
BASE_PROBE = 7
BASE_HELD = 0.700


def train() -> None:
    import random
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from transformers.optimization import Adafactor

    random.seed(SEED)
    torch.manual_seed(SEED)
    examples = json.loads(V307_STATE.read_text())["examples"]
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(BASE)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).to(device)
    # E4B anatomy: 7.94B raw params, 44% of them embedding tables
    # (embed_tokens_per_layer alone is 2.82B -> its fp32 grad upcast inside
    # Adafactor is a single 10.5 GiB allocation, the v308 first-launch OOM).
    # Freeze the embedding family; the 4.4B transformer proper stays trainable.
    frozen = 0
    for n, p in model.named_parameters():
        if "embed_tokens" in n:
            p.requires_grad_(False)
            frozen += p.numel()
    print(f"[fullft] frozen embeddings: {frozen/1e9:.2f}B params", flush=True)
    model.enable_input_require_grads()   # checkpointing needs grad-requiring inputs
    model.gradient_checkpointing_enable()
    model.config.use_cache = False
    model.train()
    if device == "mps":
        torch.mps.empty_cache()
    opt = Adafactor((p for p in model.parameters() if p.requires_grad), lr=LR,
                    scale_parameter=False, relative_step=False, warmup_init=False)

    def render(ex: dict) -> tuple[str, str]:
        # identical framing to PeftTrainer (F11): chat template + completion target
        prompt = tok.apply_chat_template([{"role": "user", "content": ex["input"]}],
                                         tokenize=False, add_generation_prompt=True)
        return prompt, f"{prompt}{ex['ideal_output']}{tok.eos_token}"

    step = 0
    t0 = time.time()
    order = list(examples)
    for epoch in range(EPOCHS):
        random.Random(SEED + epoch).shuffle(order)   # F12: per-epoch shuffle
        for ex in order:
            prompt_only, text = render(ex)
            enc = tok(text, return_tensors="pt", truncation=True,
                      max_length=1024).to(device)
            labels = enc["input_ids"].clone()
            n_prompt = tok(prompt_only, return_tensors="pt", truncation=True,
                           max_length=1024)["input_ids"].shape[1]
            labels[0, :min(n_prompt, labels.shape[1])] = -100   # completion-only loss
            loss = model(input_ids=enc["input_ids"],
                         attention_mask=enc["attention_mask"], labels=labels).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            opt.zero_grad()
            step += 1
            if step % FLUSH_EVERY == 0 and device == "mps":
                torch.mps.empty_cache()
            if step % 25 == 0:
                print(f"[fullft] step {step} loss {loss.item():.4f} "
                      f"({(time.time()-t0)/60:.1f} min)", flush=True)
        print(f"[fullft] epoch {epoch + 1}/{EPOCHS} done", flush=True)

    model.config.use_cache = True
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(MODEL_DIR), safe_serialization=True)
    tok.save_pretrained(str(MODEL_DIR))
    print(f"[fullft] trained {step} steps in {(time.time()-t0)/60:.1f} min "
          f"-> {MODEL_DIR}", flush=True)


def gate() -> None:
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    assert (MODEL_DIR / "config.json").exists(), "train first"
    held, probes, _ = pools_306()
    llm = get_llm(ModelConfig(runtime="transformers", name=str(MODEL_DIR),
                              device="auto", temperature=0.0, max_new_tokens=512))
    pr = eval_pool(llm, probes, "probe/fullft")
    deployed = pr["passed"] >= BASE_PROBE
    print(f"GATE: {'DEPLOYED' if deployed else 'ROLLED BACK'} "
          f"(probe {BASE_PROBE} -> {pr['passed']})", flush=True)
    hr = eval_pool(llm, held, "held/fullft")
    result = {"probe": {"base": BASE_PROBE, "fullft": pr["passed"]},
              "gate": "deployed" if deployed else "rolled_back",
              "held_base": BASE_HELD, "held_fullft": hr["score"],
              "lr": LR, "epochs": EPOCHS, "optimizer": "adafactor",
              "probe_rows": pr["rows"], "held_rows": hr["rows"]}
    (OUT / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("probe_rows", "held_rows")}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["train", "gate"], required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    train() if args.phase == "train" else gate()


if __name__ == "__main__":
    main()
