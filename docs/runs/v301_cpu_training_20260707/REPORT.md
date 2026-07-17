# v301 — The learning loop on pure CPU (Bruno: "did u exercise loops of training out of GPU?")

Answer before this run: no — v300 proved inference-only and scoped training to
the GPU/MPS runtime. This run removes that scoping honestly, through the
SHIPPING path (`train_and_gate`): staged examples → dedupe → LoRA train →
merit gate → re-measure, transformers runtime, `device: cpu`, fp32, one shared
model copy (the 48 GB memory-sharing path).

## Setup
3 invented leak-proof facts × 8 phrasings = 24 staged examples (honest v298
curriculum wrapper); 3 locked gdpval tasks (stub keyword grader) so the gate
measures and decides for real.

## Measured (M3 Max, CPU only — GPU untouched)
| Phase | Result |
|---|---|
| Engine + model load (fp32) | 20 s (weights disk-cached) |
| Baseline measure | wholesystem 0.5 / weightsonly 0.5 |
| Train + merit gate | **status: deployed — 2.9 min** |
| Candidate scores | wholesystem 1.0 / **weightsonly 1.0** |
| Re-measure after deploy | 1.0 / 1.0 confirmed |
| Peak RAM / total wall | 29.3 GB / **4.9 min** |

The weights-only 0.5 → 1.0 jump is genuine internalization (no retrieval in
that lane), earned through the same merit gate that rolls back non-improvements
(v297 Weber round 2, v291 F42).

## Honest bounds
- 24 examples is a micro-cycle; potent curricula (v294: 420 examples) extrapolate
  to ~30–50 min on CPU — overnight-feasible many times over, not interactive.
- Stub keyword grader scored the gate; the loop's mechanics (train, gate,
  deploy, closed-book improvement) are what this run certifies, not judge quality.
- fp32 training needs ~30 GB RAM. Device matrix for the cognitive-core claim:
  **16 GB laptop: serves (v300, 11 GB, real-time) · 32 GB machine: also LEARNS
  (this run) · GPU: an accelerator, not a requirement.**

Combined with v300: the full loop — teach in chat, stage, train into weights,
gate on merit, serve closed-book — runs end-to-end with zero GPU.
