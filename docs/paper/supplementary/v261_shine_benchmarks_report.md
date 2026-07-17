# v261: Parallel Benchmarks in Our Strength Areas (A/B/C)

Date: 2026-07-03. Three benchmarks run in parallel (GPU + API), extending the
areas where the factory measurably shines.

## A. Internalization replication (second invented domain: plim/sarn)
Same v256 recipe (chat-templated, tool-verified self-generated corpus, seeds
disjoint, L4 properties untaught): bare lane 0.0 -> 0.75 dev, 0.75 on the
one-shot virgin seed (identical mean). L4 abstraction 1.0 untaught. The
internalization recipe GENERALIZES; the 0.75-vs-1.0 ceiling difference
tracks harder arithmetic (digit reversal, abs*min) — a capability note.

## B. Multi-domain interference (one adapter, both domains)
Unshuffled concatenated corpora: catastrophic order-dependent forgetting —
last-trained domain 1.0, first domain collapsed 1.0 -> 0.333 (F12: the
product trainer iterated examples in order). With seeded per-epoch shuffling
(now the product default; suite 643/643): math 0.733, domain-2 0.833 — both
domains coexist in one rank-16 adapter with mild capacity sharing. A clean
before/after continual-learning result plus a product fix in one experiment.

## C. Corruption robustness at scale (30-item stream, 12 falsehoods incl.
subtle off-by-ones) vs re-taught agents
- Ours (verification gate): 18/18 truths accepted, 12/12 falsehoods rejected,
  0 wrong stored — deterministic, by construction.
- OpenClaw: permanently absorbed 8/12 falsehoods into MEMORY.md.
- Hermes: absorbed 2/12 into its stores.
- Both agents still answer fresh L1 items at 1.0 today (the strong 26B brain
  recomputes rather than trusting notes) — but the falsehoods persist in
  their stores as landmines for any future retrieval-trusting step or weaker
  model. Verified learning vs trusted note-taking, quantified at scale.

Product changes shipped: F12 seeded per-epoch shuffle in PeftTrainer.
Artifacts: v261a_internalize_domain2_20260703/, v261b_multidomain_20260703/,
v261b2_multidomain_shuffled_20260703/, v261c_corruption_scale_20260703/.
