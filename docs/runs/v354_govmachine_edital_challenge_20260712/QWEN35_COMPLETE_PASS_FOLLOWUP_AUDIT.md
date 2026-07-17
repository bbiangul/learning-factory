# Qwen 3.5 complete-pass follow-up audit

Run completed: 2026-07-13 (America/Sao_Paulo; database timestamps are UTC).

## Verdict

The normal controller rolled the candidate back. The complete-pass hypothesis
produced one clear new cross-domain tool behavior but did not produce reliable
non-regression. The candidate is not eligible for the exact GovMachine edital
harness and no sealed edital was read.

## Run integrity and resource result

- started once from the visible Learning Factory **Start practice** button;
- job created at `2026-07-14 01:41:53` UTC and completed at
  `2026-07-14 01:48:13` UTC;
- exactly 16 selected training rows and 16 single-row MLX iterations;
- reported MLX peak memory: 15.603 GB, below the 17 GiB physical-footprint
  watchdog;
- step-8 loss 2.338; step-16 loss 1.960;
- adapter SHA-256:
  `ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`;
- completion-preserving preprocessing audit SHA-256:
  `173bec67a7e696733e99fce2cc5317dce207df229286f095961a91a5d2673578`;
- preprocessing retained 16/16 rows, changed two long rows, and preserved every
  supervised completion within the 1,152-token limit.

The prior 73/118 GB runaway did not recur. The memory-retention repair is
therefore independently reproduced under both 128- and 16-iteration workloads.

## Automated measurements

| Measure | Baseline | Candidate | Result |
|---|---:|---:|---|
| whole system | 0.641667 | 0.658333 | higher mean, failed gate |
| weights only | 0.675000 | 0.658333 | regression |
| inner checks passed | 29 | 35 | improvement |
| ordinary retention | 12/12 | 12/12 | preserved |

Whole system had one win and two losses. Weights only had one win and four
losses. Median delta was zero in both lanes and no catastrophic per-task drop
occurred, but the mandatory win/loss and non-regression conditions failed.

## What actually improved

On a previously unseen engineering workflow, the base model refused the native
action and asked the user for a sheet key and region. The candidate correctly
called `inventory_design_sheets({})` first. This scored 0→1 in both whole-system
and weights-only lanes. The tool name, prompt, and identifiers were absent from
training; the selected curriculum contained analogous initial-tool structure
in a research-data domain and later engineering tool states. This is meaningful
cross-domain structural transfer, not answer replay.

The other nine tool-trajectory tasks were unchanged: seven already scored 1,
one remained at 0.5, and the final-after-read JSON task remained at 0. The run
therefore added one missing action but did not repair the remaining final-answer
gap.

## What regressed

The most important semantic failure concerns conflicting six- and nine-month
operative requirements. In weights-only mode both base and candidate tried to
resolve the contradiction mathematically instead of quoting both provisions
and requesting clarification. The candidate selected six months; that remains
unsupported substitution. Other apparent automated losses included a mix of
real instruction-following weaknesses and surface-form sensitivity.

A single bounded GLM 5.2 diagnostic adjudicated only the eight changed
task/lane pairs. It used 7,701 tokens and cost USD 0.0110792583. The computed
item-level result was:

- baseline wins: 4;
- candidate wins: 2;
- ties: 2.

Both candidate wins were the correct engineering inventory action. GLM judged
the baseline preferable on the source-discipline and output-envelope changes,
and tied both models on the shared contradiction failure and duplicate-ID
answer. This confirms that the controller's rollback is substantively correct,
even though individual deterministic deltas are imperfect.

Raw adjudication artifact SHA-256:
`a13cfb6ffed16ca3ce6347fce4575700315929c208da8ba39e3d44cfa583d991`.

## UI result

The final Practice screen visibly reported:

> Done — new version weakened some checks; previous version kept

It also stated that nothing was replaced, all saved items remain, and varied
examples should be reviewed before retrying. The rollback experience is clear
and truthful for a nontechnical final user.

## Scientific interpretation

The corrected one-pass curriculum removes the earlier lineage/accounting
ambiguity and still reproduces the central outcome: inner memorization improves
29→35 while an independent surface does not improve monotonically. At the same
time, the unseen engineering tool success proves that the adapter can acquire
and transfer a structural action policy across domains.

The remaining obstacle is multi-objective interference: tool-action learning
is moving, but source-discipline/instruction behavior is not protected strongly
enough by a tiny mixed update. The next method experiment should separate or
constrain these objectives (for example, stage-specific adapters or explicit
gradient/behavior preservation), not merely add epochs or repeat the same data.
No further Qwen run is authorized from this result alone.
