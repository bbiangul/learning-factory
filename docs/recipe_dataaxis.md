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
