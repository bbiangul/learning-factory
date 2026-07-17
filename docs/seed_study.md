# Generalization seed study (backlog #5)

5 seeds. Held-out weights-only Δ(b−a) vs control Δ.

- **Held-out:** mean -0.072 ± sd 0.036 (95% CI ±0.032), n=5
- **Control:** mean +0.018 ± sd 0.069, n=5

**Verdict: WITHIN NOISE (not established).** The single-run +0.06 is only a real effect if it clears the control's noise band and its CI excludes 0 across seeds.

Per-seed:

| seed file | held-out Δ | control Δ |
|---|---:|---:|
| generalize_lawyers_gemma-3-4b-it_seed0_judged.json | -0.055 | +0.090 |
| generalize_lawyers_gemma-3-4b-it_seed1_judged.json | -0.033 | +0.000 |
| generalize_lawyers_gemma-3-4b-it_seed2_judged.json | -0.060 | -0.089 |
| generalize_lawyers_gemma-3-4b-it_seed3_judged.json | -0.084 | +0.030 |
| generalize_lawyers_gemma-3-4b-it_seed4_judged.json | -0.127 | +0.060 |

## Honest interpretation + manual judge audit

**The intended positive generalization (+0.06 from the single-run Exp 3) is REFUTED.** All 5 seeds
give negative held-out weights-only Δ (mean −0.072). The original +0.06 was one lucky draw — the
per-task spread is enormous (individual held-out tasks swing from +0.086 to −0.207 across seeds), so
a single run is meaningless.

**Direction of the real effect:** the held-out mean −0.072 has a 95% CI of roughly [−0.10, −0.04]
that *excludes 0 on the negative side* → the naive LoRA self-distillation **mildly DEGRADES** held-out
performance (overfitting), not just "no effect". Caveats keeping this honest: only **2 underlying
held-out tasks** (re-measured across 5 LoRA seeds), and the **control is very noisy** (±0.069), so
treat "−0.072" as "clearly not positive, probably mildly negative" rather than a precise degradation
size.

**Manual judge audit (user request) — the judge is reliable, so these negatives are trustworthy:**
- Seed 0, held-out aad21e4c (Share Subscription Agreement): adapter-off dropped 2/5 specific deal
  facts (10M authorized, par value) + hedged → judge correct on 10/10 spot-checked criteria.
- Seed 4, held-out cd9efc18 (Last Will): adapter-off dropped the **spendthrift clause** and detailed
  **trustee** provisions → judge correctly flipped exactly those 16 trust criteria to NO.
- Mechanism: the adapter overfits toward **generic/abbreviated legal prose** and **drops specific
  required clauses** on unseen tasks. Retrieval (condition c) does not have this problem.

**Conclusion (backlog #5):** naive LoRA self-distillation does NOT produce durable, positive
weights-only generalization on these tasks — it overfits and mildly degrades. The system's working
lever for these task types is **retrieval (condition c)**, not weight internalization. The paper's
generalization claim is downgraded accordingly.
