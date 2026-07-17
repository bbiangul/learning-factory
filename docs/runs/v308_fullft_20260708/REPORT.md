# v308 — Full fine-tuning on the v307 RFT corpus: the rank ablation

**Question:** v307 (LoRA r=16 on RFT-grade data) deployed but left held-out at
0.700. Is that a RANK limit (low-rank updates can't reach what coding needs)
or a DATA limit (25 frontier examples are few)? Full FT on the identical
corpus and walls isolates the mechanism. Literature prediction: "LoRA Learns
Less and Forgets Less" (Biderman et al. 2024) — full FT should learn more
in-domain and forget more.

## Protocol

Identical to v307 except the update mechanism: same 103-example corpus (read
from v307 state.json), same frozen walls (10 probes, gate = candidate >= base
7; held-out 20 vs 0.700), same completion-only loss and chat-template
rendering. Full FT config: bf16, Adafactor (lr 1e-5, grad clip 1.0), gradient
checkpointing, 3 epochs, seed 308, MPS.

Two infrastructure findings recorded on the way:

1. **The "4B" is an 7.94B MatFormer**: 44% of raw parameters are embedding
   tables — `embed_tokens_per_layer` alone is 2.82B params, and its fp32
   gradient upcast inside Adafactor is a single 10.5 GiB allocation → instant
   MPS OOM on the naive launch. Fix: freeze the embedding family (3.49B);
   the 4.4B transformer proper (attention + MLPs) trains. Footprint then
   stabilized at ~33 GB.
2. Memory arithmetic that decides feasibility on 48 GB unified: AdamW paths
   need 60-80 GB (impossible); bf16 + Adafactor + checkpointing + frozen
   embeddings ≈ 33 GB (fits). bitsandbytes 8-bit has no MPS support.

## Result

| | probe (10) | frozen held-out (20) |
|---|---|---|
| base | 7 | 0.700 |
| LoRA r=16 (v307, same corpus) | 8 — deployed | 0.700 |
| **full FT** | **6 — ROLLED BACK** | **0.550** |

Flip-sets (hand-verified at completion level):

- Probe: fixed HumanEval/136 (8/8 artifact-verified training runs across
  two corpora, three hyperparameter settings, and two mechanisms — v306
  iters 1 and 3, v307 deploy + two matched seeds + two corrupted pilots,
  and this run: every run that ever trained on these corpora fixed it),
  broke 1 and 38 (net −1).
- Held: fixed 162 (a genuine clean md5 solution — a second transfer LoRA
  never achieved), broke 24, 34, 59, 87 (net −3).

Manual failure-mode review of the broken tasks:

- HumanEval/24: genuine semantic regression — `range(n, 1, -1)` returns `n`
  itself as its own "largest divisor smaller than n" (off-by-one the base
  model did not make).
- HumanEval/87: docstring-copy corruption (`[1,2,3,p]`) plus verbosity —
  full FT RE-INTRODUCED the v305 hygiene failure class on tasks where the
  base was healthy.
- HumanEval/1: verbosity → truncation at the 512-token cap (code ends
  mid-identifier).

## Reading

The result is CONSISTENT WITH the Biderman prediction in both directions
(single seed, single lr; the held flip-set is 1-fixed/4-broken, exact
binomial p=0.375 — direction corroborated independently by the v309
collateral probe and by the hand-verified semantic regressions, not by
this run's n alone):
full FT **learned more** (two transfers: 136 + 162, vs LoRA's one) and
**forgot much more** (six breaks vs LoRA's zero-to-two seed lottery; held
−0.15). The v307 flat held-out was therefore NOT a rank bottleneck — removing
the low-rank constraint made the model strictly worse under the gate. The
constraint was protective, not limiting. Combined verdict of the coding arc:
the binding limit is **data/scale** (25 frontier examples), not the update
mechanism — and the merit gate correctly refused the third harmful candidate
class in a row (v306 distillation ×3, v307b seed-noise admitted at probe
granularity, v308 full FT).

Practical corollary for the product: LoRA is not merely the memory-cheap
choice on consumer hardware; at this model scale and data budget it is the
BETTER-BEHAVED one. Full FT's 10 GB checkpoint vs LoRA's 30 MB adapter also
makes gate-rollback economics categorically worse.

Bounds: n=10/20, single seed (308), single lr (1e-5). Load-path control
(v311, adversarial review): the base model saved with save_pretrained and
reloaded from directory scores an IDENTICAL 7/10 with zero per-task flips —
the candidate's from-checkpoint evaluation path is innocent; the held drop
is attributable to training. A full-FT lr sweep was not run (each attempt costs ~1 h + 10 GB); the conclusion is scoped to this
recipe. Embeddings frozen (44% of raw params) — an unfrozen-embedding run is
memory-infeasible on this machine.

Artifacts: result.json (per-task rows + completions), train_gate.log,
fullft/ (10 GB checkpoint, delete after paper freeze if disk pressure).
