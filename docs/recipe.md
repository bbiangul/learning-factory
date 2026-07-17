# Improved-recipe experiment (does fixing the LoRA recipe stop it hurting?)

unsloth/gemma-3-4b-it | judge google/gemma-3-12b-it (parallel) | held-out weights-only Δ(b−a) and whole-system Δ(c−a)

| variant | base(a) | weights-only(b) | +retrieval(c) | gen Δ(b−a) | sys Δ(c−a) |
|---|---:|---:|---:|---:|---:|
| CPT_doc_attn | 0.548 | 0.576 | 0.549 | +0.028 | +0.001 |
| CPT_doc_mlp | 0.480 | 0.508 | 0.372 | +0.027 | -0.109 |
| CPT_then_skill_mlp | 0.548 | 0.469 | 0.541 | -0.079 | -0.007 |

**Reading:** genΔ(b−a) > 0 means the recipe internalised knowledge into the weights.
V0 = current (broken) recipe; V1 adds MLP targets; V2 adds real external varied facts.
If V2 genΔ > V0 genΔ → our recipe was the problem; if all ≤ 0 → confirms RAG > fine-tuning
for facts (Ovadia et al. 2024) and retrieval is the knowledge lever.
