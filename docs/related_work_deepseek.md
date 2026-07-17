# DeepSeek V4 / Engram — relevance to our knowledge-injection problem

Sources: [Engram paper arXiv:2601.07372](https://arxiv.org/abs/2601.07372) ·
[code](https://github.com/deepseek-ai/Engram) · V4 model card + architecture writeups (Apr–Jun 2026).

## What it is
- **Engram (Conditional Memory via Scalable Lookup):** static N-gram embedding tables added to the
  transformer as an **O(1) knowledge-lookup primitive** — a new sparsity axis complementary to MoE.
  Thesis: MoE scales *computation*; Transformers lack a native primitive for *knowledge lookup*, so
  add one. Replacing ~20% of MoE params with hash-lookups improved knowledge+reasoning (Engram-27B).
  **V4 did NOT adopt it** in the end.
- **V4's actual approach:** separate knowledge at the *pipeline* level — **distinct domain experts
  merged via distillation**; **mid-training** injection (knowledge baked into the base as document
  text, before post-training, not post-hoc fine-tuning); **sample-level attention masking** (no
  attention across packed-document boundaries → no spurious cross-doc associations).

## Why it validates our findings
Their core premise = what our experiments showed: **keep knowledge in a separate lookup/memory; do
NOT cram facts into the reasoning weights.**
- Our "LoRA fact-injection hurts, RAG helps" = the retrieval-based small-scale version of Engram's
  "separate memory from compute."
- Our V2 failure (real facts as Q&A answers → fact-dumping, format corruption) = the
  spurious-association / format problem their attention-masking + mid-training-as-completion avoid.

## Actionable for us
1. **Continued-pretraining (completion-style) vs Q&A fine-tuning** — NEXT EXPERIMENT. Inject the legal
   text as plain document completion (no question framing), as V4 does at mid-training. Tests whether
   our V2 failure was the *data framing* (Q&A → fact-dump) rather than fine-tuning per se.
2. **Domain experts + merge** — we already have TIES/cat/O-LoRA merging; lean into per-domain experts
   + router over one overfit adapter.
3. **Invest in the retrieval/memory primitive** (sqlite-vec + FTS5 = our Engram-equivalent), not the
   weights — it's the lever that works.

NOT replicable cheaply: the Engram architecture (N-gram tables in-transformer needs pretraining) on a
frozen-base + LoRA local setup. The *principle* and the *continued-pretraining* idea are.

## CORRECTION (user was right): adapters work — it's a DATA-SCALE problem

[Synthetic Continued Pretraining / EntiGraph, Stanford, ICLR 2025 (arXiv:2409.07431)](https://arxiv.org/abs/2409.07431):
- Knowledge acquisition is **data-inefficient**: a model needs **hundreds-to-thousands of diverse
  representations PER FACT** to learn it. A small corpus where each fact appears once → fine-tuning
  fails. **This is exactly our failure: we used ~18 examples.** Off by 4–6 orders of magnitude.
- **Fix — EntiGraph:** extract salient entities from the corpus, synthesize **diverse text drawing
  connections between entity pairs/triples** → small corpus becomes large. Accuracy scales
  **log-linearly to 600M tokens** (naive rephrase saturates ~2M).
- **Knowledge from synthetic CPT is COMPLEMENTARY to RAG** — the competitive recipe is
  augmentation + CPT + RAG together, not RAG instead of fine-tuning.

**So "adapters hurt" was a DATA artifact, not a property of adapters.** Adapters demonstrably work
for behaviour/format (our own 0.41→0.90 structure win). For knowledge they need EntiGraph-style
synthetic augmentation. **Revised powered study adds the data-SCALE axis: ~18 un-augmented examples
vs ~hundreds of EntiGraph-lite synthetic examples** (entity-connection augmentation), the real lever.
