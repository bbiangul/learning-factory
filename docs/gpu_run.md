# The North-Star GPU run — turnkey

Everything GPU-independent is done: the **reasoning-trace corpus** (`data/distill_traces_deepseek.json`,
97 examples, 30 held-out — docs/distill_corpus.md) and the **train+eval script**
(`scripts/distill_train_eval.py`). The only thing left is a GPU (local 12B training thrashes on 48 GB
MPS — docs/e2e_loop_4b.md). This is the run that answers the North Star: **does distilling reasoning
into the 12B's weights make it GROW on held-out GDPval, and how much of the frontier gap closes?**

## What the run does
1. Train a 12B LoRA (attn+MLP, rank 16, 3 epochs, maxlen 3072) on the 97 reasoning-trace examples.
2. Generate held-out deliverables (20 tasks, never distilled) for **base / distilled / frontier**.
3. Judge pairwise, position-bias controlled, neutral judge (gemini-2.5-pro):
   - `distilled vs base` → **did the 12B grow?**
   - `distilled vs frontier` → how much of the gap closed
   - `base vs frontier` → the reference gap
4. Print the verdict + write `/tmp/distill_train_eval.json`.

## Easiest path: Google Colab (free/Pro) via 4-bit QLoRA
`notebooks/distill_run.ipynb` — open in Colab, set **Runtime → GPU**, run top to bottom. It checks the
GPU tier, regenerates the corpus, and runs the train+eval with **`LC_4BIT=1`** (QLoRA). This fits the
12B on a **T4 16GB / L4 24GB** — possible only because **bitsandbytes 4-bit is CUDA-only** (the exact
thing the Mac's MPS can't do). Tier → maxlen the notebook auto-sets:

| Colab GPU | VRAM | maxlen | note |
|---|---|---|---|
| T4 (free) | 16GB | 1024 | longest trace targets get truncated — still trains the reasoning behavior |
| L4 (Pro) | 24GB | 1536 | most targets fit |
| A100 (Pro+) | 40GB | 2560 | targets fit; closest to the full run |

QLoRA quantizes the *weights*; Gemma's ~262k-vocab logits stay heavy, which is why maxlen scales down
on smaller cards. A free T4 run is a valid first proof; an A100/L4 gives the cleaner number.

## Provision a dedicated GPU (alternative)
A single **A100 80GB** or **H100 80GB** is plenty (~30 min, a few dollars):
- **RunPod / Lambda / Vast.ai** — spin up a PyTorch GPU pod, ssh in.
- **Modal** — serverless GPU; wrap the command in a `@app.function(gpu="A100")`.

CUDA matters here (not MPS): 80 GB + FlashAttention + bf16 means the 12B + LoRA + 3072-token logits
fit with room — the exact thing that thrashed the 48 GB Mac.

## Run (on the box)
```bash
git clone <this repo> && cd selflearning
pip install -e .            # transformers, peft, accelerate, datasets, torch (CUDA build)

# the corpus is gitignored (data/) so it does NOT travel with the clone. Either:
#  (a) regenerate it on the box — fully self-contained, ~8 min, costs cents:
LC_OR_KEY=sk-or-...  PYTHONPATH=src python scripts/distill_traces_deepseek.py
#  (b) or scp it up:  scp data/distill_traces_deepseek.json box:selflearning/data/

# then the North-Star run:
LC_OR_KEY=sk-or-...  \
LC_MODEL=unsloth/gemma-3-12b-it \
PYTHONPATH=src python scripts/distill_train_eval.py
```
Both the data-prep and train+eval default to `data/distill_traces_deepseek.json`, so (a) writes
exactly where the run reads.
Knobs (env): `LC_EPOCHS` (3) · `LC_RANK` (16) · `LC_MAXLEN` (3072) · `LC_GEN_TOK` (2200) ·
`LC_N_EVAL` (20 held-out) · `LC_FRONTIER` (anthropic/claude-opus-4.1) · `LC_JUDGE` (google/gemini-2.5-pro).
`LC_OR_KEY` is needed for the frontier output + judging; without it the script saves generations to
judge later.

## Reading the result
- **`distilled` beats `base`** (win > loss, CI-style margin) → the weights lane GROWS the 12B in
  reasoning — the North Star, supported. Proceed to scale the corpus / recipe sweep.
- **`distilled ≈ base`** → reasoning distillation didn't move it at this scale; the honest conclusion
  is the capability gap needs more data or a different technique (and we say so).
- **`distilled vs frontier`** quantifies how much of the 6/6 gap (docs/skill_vs_frontier.md) closed.

## Cost / safety
~30 min on one GPU, a few dollars. The teacher/judge/frontier API calls cost cents. Rotate the
OpenRouter key after (it has been in plaintext). The corpus respects anti-leak: held-out task_ids are
disjoint from the training set (verified).
