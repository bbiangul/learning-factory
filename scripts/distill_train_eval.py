"""TURNKEY North-Star run: train a 12B LoRA on the DeepSeek reasoning-trace corpus, then evaluate on
HELD-OUT GDPval (never distilled) vs base and vs frontier — pairwise, position-bias controlled.

The question this answers: does distilling a teacher's REASONING into the 12B's weights make it GROW
on real professional tasks (base → distilled), and how much of the frontier gap does it close?

Needs a GPU (local 12B training thrashes on 48GB MPS — see docs/e2e_loop_4b.md). On a rented
A100/H100 (device auto → cuda) the whole run is ~30 min. Uses the existing PeftTrainer + the
position-bias-controlled judge we built.

Run on the GPU box:
  LC_OR_KEY=sk-... LC_MODEL=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/distill_train_eval.py
"""
import json
import os
import tempfile
import time
import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

OR_KEY = os.environ.get("LC_OR_KEY")                       # frontier generation + judging (cloud)
MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-12b-it")
CORPUS = os.environ.get("LC_CORPUS", "data/distill_traces_deepseek.json")  # staged in repo
OUT = os.environ.get("LC_OUT", "/tmp/distill_train_eval.json")
FRONTIER = os.environ.get("LC_FRONTIER", "anthropic/claude-opus-4.1")
JUDGE = os.environ.get("LC_JUDGE", "google/gemini-2.5-pro")
ATTN_MLP = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
EPOCHS = int(os.environ.get("LC_EPOCHS", "3"))
RANK = int(os.environ.get("LC_RANK", "16"))
MAXLEN = int(os.environ.get("LC_MAXLEN", "3072"))          # fits median ~1.8k-tok target + the prompt
GEN_TOK = int(os.environ.get("LC_GEN_TOK", "2200"))        # MUST fit reason + answer (else unfair truncation)
N_EVAL = int(os.environ.get("LC_N_EVAL", "20"))            # held-out tasks to score
Q4 = os.environ.get("LC_4BIT", "").lower() in ("1", "true", "yes")  # QLoRA for 16-24GB Colab GPUs


def org(model, prompt, max_tokens=1500, temperature=0.0):
    body = json.dumps({"model": model, "temperature": temperature, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=180).read())["choices"][0]["message"]["content"] or ""
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def judge_once(task, A, B):
    # terse one-token verdict (thinking judges burn the budget on hidden reasoning otherwise)
    p = ("Grade which deliverable better fulfills the task: correctness, completeness, sound "
         "reasoning, real (non-fabricated) authority, actionable output. Ignore length. "
         "Reply with ONLY one token, no explanation: A, B, or TIE.\n\n"
         f"TASK:\n{task[:1000]}\n\nA:\n{A[:3000]}\n\nB:\n{B[:3000]}\n\nANSWER:")
    t = (org(JUDGE, p, max_tokens=400) or "").strip().upper()
    return "A" if t.startswith("A") else "B" if t.startswith("B") else "tie"


def compare(task, xn, xo, yn, yo):                          # position-bias controlled
    v1, v2 = judge_once(task, xo, yo), judge_once(task, yo, xo)
    x = (v1 == "A") + (v2 == "B")
    y = (v1 == "B") + (v2 == "A")
    return xn if x == 2 else yn if y == 2 else "tie"


def deliverable(text):
    """Strip the <reasoning>…</reasoning> block → the deliverable the student produces after it."""
    if "</reasoning>" in text:
        return text.split("</reasoning>", 1)[1].strip()
    return text.strip()


def main():
    data = json.load(open(CORPUS))
    examples = [{"input": e["input"], "ideal_output": e["ideal_output"]} for e in data["corpus"]]
    held = data["heldout"][:N_EVAL]
    print(f"corpus: {len(examples)} train examples · {len(held)} held-out to score", flush=True)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=GEN_TOK, quantization="4bit" if Q4 else "auto"))
    print(f"loaded {MODEL} on {llm.device} (4bit={Q4})", flush=True)

    def chat(p):
        return llm.tok.apply_chat_template([{"role": "user", "content": p}],
                                           tokenize=False, add_generation_prompt=True)

    # ── TRAIN: 12B LoRA on the reasoning-trace corpus ────────────────────────
    print(f"[train] {len(examples)} ex · epochs={EPOCHS} rank={RANK} maxlen={MAXLEN} …", flush=True)
    t0 = time.time()
    adapter = PeftTrainer(epochs=EPOCHS, lr=1e-4, r=RANK, seed=0, target_modules=ATTN_MLP,
                          max_length=MAXLEN).train(
        examples, Path(tempfile.mkdtemp()) / "distill_adapter", MODEL,
        reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
    print(f"[train] done in {(time.time()-t0)/60:.1f} min → {adapter}", flush=True)
    try:
        llm._base.config.use_cache = True   # QLoRA prep disables the KV-cache; restore for fast gen
    except Exception:
        pass

    # ── GENERATE held-out: base / distilled / frontier ───────────────────────
    recs = []
    for t in held:
        p = t["prompt"]
        llm.set_adapter(None)
        base = deliverable(llm.generate(chat(p), max_new_tokens=GEN_TOK))
        llm.set_adapter(adapter)
        distilled = deliverable(llm.generate(chat(p), max_new_tokens=GEN_TOK))
        llm.set_adapter(None)
        frontier = org(FRONTIER, p, max_tokens=2000) if OR_KEY else ""
        recs.append({"occupation": t["occupation"], "task_id": t["task_id"], "prompt": p,
                     "outputs": {"base": base, "distilled": distilled, "frontier": frontier}})
        json.dump({"model": MODEL, "teacher": data.get("teacher"), "frontier": FRONTIER,
                   "judge": JUDGE, "records": recs}, open(OUT, "w"), indent=1)
        print(f"  gen {t['task_id'][:8]} {t['occupation'][:18]:18s} "
              f"base={len(base)}c distilled={len(distilled)}c frontier={len(frontier)}c", flush=True)

    if not OR_KEY:
        print("\nNo LC_OR_KEY → generations saved; judge later with the OpenRouter judge.")
        return

    # ── JUDGE pairwise (position-bias controlled, neutral judge) ──────────────
    pairs = [("distilled", "base"),        # did distillation make the 12B GROW?
             ("distilled", "frontier"),    # how much of the frontier gap closed?
             ("base", "frontier")]         # reference gap
    tally = {pr: {"win": 0, "loss": 0, "tie": 0} for pr in pairs}
    print("\n[judge] pairwise …", flush=True)
    for r in recs:
        for hi, lo in pairs:
            if not r["outputs"][lo] or not r["outputs"][hi]:
                continue
            w = compare(r["prompt"], hi, r["outputs"][hi], lo, r["outputs"][lo])
            tally[(hi, lo)]["win" if w == hi else "loss" if w == lo else "tie"] += 1
            r.setdefault("verdicts", {})[f"{hi}_vs_{lo}"] = w
        json.dump({"model": MODEL, "teacher": data.get("teacher"), "frontier": FRONTIER,
                   "judge": JUDGE, "tally": {f"{a}__{b}": v for (a, b), v in tally.items()},
                   "records": recs}, open(OUT, "w"), indent=1)
        print(f"  judged {r['task_id'][:8]}", flush=True)

    n = len(recs)
    print(f"\n=== NORTH-STAR RESULT (n={n}, position-bias controlled, judge {JUDGE}) ===")
    for (hi, lo), v in tally.items():
        print(f"  {hi:9s} vs {lo:9s}:  {hi} {v['win']}/{n} · {lo} {v['loss']}/{n} · tie {v['tie']}/{n}")
    db = tally[("distilled", "base")]
    grew = db["win"] > db["loss"]
    print(f"\n  VERDICT: distillation {'GREW the 12B' if grew else 'did NOT grow the 12B'} "
          f"(distilled beat base {db['win']}/{n}, lost {db['loss']}/{n}).")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
