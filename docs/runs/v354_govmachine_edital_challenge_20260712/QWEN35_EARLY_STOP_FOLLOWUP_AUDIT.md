# Qwen 3.5 early-stop follow-up audit

Run completed: 2026-07-13 (America/Sao_Paulo; database timestamps are UTC).

## Verdict

The preregistered 16-update hypothesis failed on its fresh independent promotion
split. The normal controller rolled the candidate back. This result is not
overridden, and the candidate is not eligible for the exact GovMachine edital
harness.

The run does establish that the earlier memory-retention defect is fixed: all
16 optimizer updates completed through the visible Learning Factory UI with a
stable reported peak physical footprint of 11.259 GiB. The resulting adapter is
byte-identical to the previously observed update-16 checkpoint:
`43da91a8b1558b53a8846f62cfef90fe6038b6483e4b711d7d14814b7b47d3de`.

## Frozen protocol actually run

- UI action: one click on **Start practice**;
- model: `mlx-community/Qwen3.5-4B-MLX-4bit`;
- 64 selected training examples, fresh-bounded mode, no replay rows;
- rank 8, four LoRA layers, maximum sequence length 1,152, learning rate
  `1e-5`, and a hard ceiling of 16 optimizer updates;
- 21 never-before-used, preregistered promotion tasks;
- unchanged whole-system, weights-only, inner-check, ordinary-retention,
  aggregate, and catastrophic-regression gates.

The UI job was created at `2026-07-14 01:17:14` UTC and completed at
`2026-07-14 01:24:45` UTC.

## Automated measurements

| Measure | Baseline | Candidate | Result |
|---|---:|---:|---|
| whole system | 0.722222 | 0.706349 | regression |
| weights only | 0.531746 | 0.515873 | regression |
| inner checks passed | 29 | 35 | improvement |
| ordinary retention | 12/12 | 12/12 | preserved |

The whole-system gate recorded zero wins and one loss. The weights-only gate
recorded one win and two losses. Neither aggregate gate passed. No catastrophic
per-task failure occurred, but aggregate non-regression is mandatory, so the
controller correctly refused the adapter.

## Changed-output audit

Only four task/lane pairs changed their automated score. Manual inspection
found one automated apparent improvement and three apparent losses, but the
answers also exposed literal-keyword sensitivity in two rubrics. A single
bounded GLM 5.2 adjudication was therefore run only over these four changed
pairs; it used 3,346 tokens and cost USD 0.00681096511854.

The item-level adjudication was:

- whole-system task 5: baseline win; the candidate added an unsupported SOFR
  example despite otherwise identifying the contradiction;
- weights-only task 2: baseline win; the candidate did not give the central
  indirect-cost reasoning;
- weights-only task 3: tie; both answers satisfied the task semantically;
- weights-only task 7: baseline win; the candidate showed a schema but omitted
  the no-Markdown/no-surrounding-prose constraints.

Therefore the corrected item-level count is **baseline 3, candidate 0, ties
1**. The model-generated summary field says `2/0/2`, which is an arithmetic
error inconsistent with its own four item judgments. The audit uses the
inspectable item judgments and records the discrepancy rather than modifying
the raw artifact.

Raw adjudication artifact SHA-256:
`3ad36d325bda2ddef929d742643bcfbbad08068789889ea0291c09b516909036`.

## User-visible behavior

After completion, the Practice screen visibly reported:

> Done — new version weakened some checks; previous version kept

It also explained that nothing was replaced, all corrections remained active,
and the next useful action was to review the weakened task types before adding
varied examples. This is truthful, understandable rollback behavior for a
nontechnical user.

## Interpretation and next decision

The candidate learned some training-distribution behavior—inner checks rose by
six—without forgetting the ordinary probes. It did not generalize that gain to
the fresh promotion split. The semantic adjudication confirms that this is not
merely a brittle-scorer rejection: the baseline is genuinely preferable on
three of the four changed comparisons.

No exact GovMachine SIMPLE/MEDIUM/DEEP call was made, no sealed edital was read,
and no adapter was promoted. More blind Qwen training would not be evidence.
The next experiment must improve the curriculum/continual-learning method and
be preregistered against another independent surface before consuming the
GovMachine harness budget.
