# Practice round 10 audit — promoted champion continuation

## Intervention

- Round 10 is the first opt-in incremental run resumed from the accepted
  adapter 7 champion rather than initialized from the immutable base model.
- The training cohort contains the 15 examples unseen by adapter 7 plus 36
  deterministic replay examples sampled across its approved lineage: 51 rows
  and 102 updates (two epochs).
- MLX loaded adapter 7 through `resume_adapter_file`; no adapter composition or
  edital-specific routing was added to inference.
- Learning rate: `2e-6`; maximum length: 16,384; completion-only masking enabled.
- Loss: 0.230 at update 51 and 0.074 at update 102.
- Peak memory: 45.253 GB.
- Train JSONL SHA-256:
  `93e7ae9113776f1b9c1908cb602fad37786907eed80757c0f6ca90a027db108c`.
- Adapter SHA-256:
  `eb55fbcdcebcea7e12cf953935e3a6517a7a5e797fcd3b76e3f958dbc77c0bea`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.410062 | 0.444056 | +0.033994 | 7 / 3 | pass |
| Weights only | 0.356643 | 0.367133 | +0.010490 | 5 / 4 | pass |
| Inner checks | 36 | 40 | +4 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Both aggregate lanes improved, per-task loss fractions remained below the 25%
cap (7.69% whole-system and 10.26% weights-only), inner checks improved, and no
retention item regressed. Adapter 10 was therefore deployed as the new champion.

Locked challenges 38 and 39 remained at 1.0. The production-shaped long-context
challenge 37 remained at 0.5, so this promotion proves a broad guarded gain but
does not by itself prove that the exact GovMachine multi-turn SIMPLE run now
finishes. That claim is reserved for the unchanged external harness.

## Visible UI verification

The final-user UI reports round 10 as `new version kept`, shows 44% with notes
and 37% without notes, and exposes one practiced ability as ready. The practice
history also preserves the rejected rounds as `previous version kept`, making
the keep/rollback behavior visible instead of implying that every training run
succeeded.

## Mechanism conclusion

This round supports the generic continual-learning mechanism that round 9
motivated: a small unseen cohort plus bounded replay, optimized from the current
champion at a low learning rate, improved both integrated and weights-only
scores where repeated fresh-base retraining had regressed internalization. It
is evidence of learned parameter change under locked tests; the next required
test is real multi-turn transfer in GovMachine with no harness changes.
