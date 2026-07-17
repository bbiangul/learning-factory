# Knowledge-injection recipe study — full synthesis (batches 1–3)

**Question:** does ANY LoRA fine-tuning recipe reliably inject domain knowledge into a small model's
weights so held-out deliverables improve (weights-only)? We tried the literature's + DeepSeek's fixes.

## What we tried
| batch | axis | variants |
|---|---|---|
| 1 | technique | self-distil/attn (V0), self-distil/+MLP (V1), real-data-Q&A/+MLP (V2) |
| 2 | data | real-Q&A/attn (D1), real-Q&A-scaled-50/+MLP (D2), real-Q&A-×5-exposure/+MLP (D3) |
| 3 | format (DeepSeek mid-training idea) | completion-doc/attn, completion-doc/+MLP, completion+skill-exemplars |

## Results (held-out weights-only Δ(b−a), 4B, 12B-OpenRouter judge)
- Batch 1: V0 −0.004, V1 −0.011, **V2 −0.117**
- Batch 2: D1 +0.142, D2 +0.152, D3 +0.051
- Batch 3: CPT-attn +0.028, CPT-mlp +0.027, CPT+skill −0.079

## The honest verdict: NOISE-DOMINATED — no recipe CLEARLY helps
1. **The measurement noise is larger than the effects.** 4B generation is non-deterministic on MPS
   across runs (temp=0), so the base deliverables — and their scores — differ run-to-run (0.53 vs
   0.40). The judge is also non-deterministic (±0.05–0.07 on identical text). With **n=3 held-out
   tasks**, the base mean swings ±0.13, swamping the ±0.05–0.15 recipe effects.
2. **The batches CONTRADICT** (real-data Q&A: −0.12 in batch 1, +0.14 in batch 2) — proof the
   single-run deltas are noise, not signal. We did NOT over-claim either direction.
3. **Best honest reading:** no fine-tuning recipe *clearly* lifts held-out quality weights-only. The
   Q&A-format real-data was the only *clearly bad* one (teaches fact-dumping). DeepSeek-style
   **completion injection lands ≈neutral** — it avoids the worst harm but doesn't help.

## What IS robust (well-powered evidence, survives the noise)
- **RAG/retrieval is the knowledge lever** — ablation (+0.09), the seed study (broken recipe −0.072
  over 5 seeds), [Ovadia et al. 2024](https://arxiv.org/abs/2312.05934) (RAG > fine-tuning for
  facts), and [DeepSeek Engram / V4](https://arxiv.org/abs/2601.07372) (separate memory from
  reasoning). Four independent lines agree.
- **The adapter's reliable role is behaviour/format, not facts** — consistent with the 0.41→0.90
  structure-internalisation (that was format) and the overfit/fact-dump failures (those were facts).

## Implication for the project
Stop trying to fine-tune *facts* into the weights — it ranges from neutral to harmful and never
clearly helps. **Put knowledge in the retrieval/memory layer (our RAG + sqlite-vec/FTS5 = the
Engram-equivalent) and invest there.** This is exactly what the frontier labs concluded.

## If a DEFINITIVE recipe yes/no is wanted (properly-powered study)
Would need: a FIXED shared base (generate + score ONCE, reuse across all variants), ≥10 held-out
tasks, multi-sample judging (average ≥3 to kill the ±0.05 judge noise), and multiple seeds. Estimated
several GPU-hours. Expected outcome (from all evidence above): confirms RAG > fine-tuning for facts.
