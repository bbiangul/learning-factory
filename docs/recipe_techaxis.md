# Improved-recipe experiment (does fixing the LoRA recipe stop it hurting?)

unsloth/gemma-3-4b-it | judge google/gemma-3-12b-it (parallel) | held-out weights-only Δ(b−a) and whole-system Δ(c−a)

| variant | base(a) | weights-only(b) | +retrieval(c) | gen Δ(b−a) | sys Δ(c−a) |
|---|---:|---:|---:|---:|---:|
| D1_real18_attn | 0.396 | 0.538 | 0.494 | +0.142 | +0.098 |
| D2_real50_mlp | 0.396 | 0.547 | 0.495 | +0.152 | +0.099 |
| D3_real18x5_mlp | 0.396 | 0.447 | 0.354 | +0.051 | -0.042 |

**Reading:** genΔ(b−a) > 0 means the recipe internalised knowledge into the weights.
V0 = current (broken) recipe; V1 adds MLP targets; V2 adds real external varied facts.
If V2 genΔ > V0 genΔ → our recipe was the problem; if all ≤ 0 → confirms RAG > fine-tuning
for facts (Ovadia et al. 2024) and retrieval is the knowledge lever.

## METHODOLOGICAL CAVEAT (critical — read before trusting any single-run recipe Δ)

The recipe experiments (batch 1 tech-axis, batch 2 data-axis, batch 3 CPT) are **noise-dominated**:
- **4B generation is non-deterministic on MPS across runs** even at temp=0 — the SAME base prompts
  produced *different* deliverables across batch 1 vs batch 2 (449w vs 436w, etc.), and the base
  SCORE swung 0.53 → 0.40.
- With only **n=3 held-out tasks** and judge per-task variance (±0.1–0.2), the base mean is unstable
  (±~0.13), which swamps the ±0.05–0.15 recipe effects.
- **Batch 1 and batch 2 CONTRADICT** (real-data hurt −0.12 vs helped +0.14) — the proof that these
  single-run Δ(b−a) are within noise and must NOT be over-interpreted.

**Robust conclusions (only the well-powered evidence):** RAG helps (ablation + Ovadia et al. +
DeepSeek's separate-memory thesis); the broken self-distil recipe is ≈neutral/slightly-negative
(seed study, 5 seeds, −0.072). The recipe TWEAKS cannot be resolved at this n.

**To make recipe comparisons reliable would require:** a fixed shared base (generate + score ONCE,
reuse across all variants), ≥10 held-out tasks, multi-sample judging (average ≥3), and multiple
seeds. Until then, treat single-run recipe deltas as directional-at-best.
