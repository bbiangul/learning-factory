# Qwen 3.5 rejected-adapter strength sweep audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

No scaled adapter satisfies the preregistered diagnostic criteria. In
particular, the unseen engineering `inventory_design_sheets({})` improvement
appears only at full adapter strength. Lower strength does not preserve the
useful behavior while removing semantic losses. No strength is eligible for a
fresh promotion split or the GovMachine harness.

## Results

| Effective strength | Whole system | Whole gate | Weights only | Weights gate | Inner | Retention |
|---:|---:|---|---:|---|---:|---:|
| 0.00 baseline | 0.641667 | — | 0.675000 | — | 29 | 12/12 |
| 0.25 | 0.658333 | 1 win / 0 losses, pass | 0.641667 | 1 / 3, fail | 31 | 12/12 |
| 0.50 | 0.675000 | 2 / 1, pass | 0.625000 | 0 / 2, fail | 33 | 12/12 |
| 0.75 | 0.641667 | 0 / 0, fail | 0.625000 | 0 / 3, fail | 32 | 12/12 |
| 1.00 rejected run | 0.658333 | 1 / 2, fail | 0.658333 | 1 / 4, fail | 35 | 12/12 |

Every scaled point fails mandatory whole/weights non-regression. The engineering
tool task remains at its baseline score for 0.25, 0.50, and 0.75, then jumps to
0→1 in both lanes only at 1.00.

Answer-level changes are not monotonic with strength. For example, 0.25 improves
the source-availability question in both lanes, 0.50 improves whole-system JSON
envelope and strict-threshold questions, and 0.75 leaves the entire whole-system
surface unchanged. Meanwhile different weights-only source-discipline tasks
regress at each point. This is expected for discrete autoregressive decoding:
linear parameter scaling can cross different token-decision boundaries.

Evaluation artifact SHA-256 values:

- 0.25: `640dfad013c65173343de1db60725d1982bf5689fff2cb2be19d6ac950792ea4`;
- 0.50: `f433c45c880cdd04d44f926453da5ec68c4ebc8718801c93`;
- 0.75: `9cd2f2653271d03cff7a2ed2d6c37d6a23e43862324f02571673bfd6bfc92bc5`.

## Interpretation

The useful tool policy and the unwanted semantic changes cannot be separated by
a single global LoRA-strength knob. The next closed-split diagnostic must train
the exact frozen plain and tool subsets separately. That ablation can determine
whether the interference is created by mixing objectives in one update or
whether one subset already causes the regressions on its own.

This sweep performed no training, no edital analysis, and no sealed-data access.
