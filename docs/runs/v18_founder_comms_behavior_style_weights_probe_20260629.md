# V18 Founder Comms Behavior/Style Weights Probe

Date: 2026-06-29

## Purpose

V18 tests LoRA in a domain where deterministic tools should not saturate
correctness: a founder trains the model to write board/customer memos in a
specific house style called Lantern Brief.

This is a behavior/style domain, not a SQL or extracted-rule domain. The goal
was to see whether weights can internalize:

- exact section habits,
- decision-ledger formatting,
- banned-language avoidance,
- house phrases such as `blunt kindness`, `single-number spine`, and
  `owner / date / evidence`,
- concise executive memo behavior.

## Domain Pack

Pack:

`docs/domain_packs/founder_comms_v1`

Held-out cases:

- `founder_holdout_001_churn_spike`
- `founder_holdout_002_pricing_pilot`
- `founder_holdout_003_mobile_reliability`
- `founder_holdout_004_hiring_tradeoff`

Training examples:

6 synthetic Lantern Brief examples. Held-out prompts, titles, and rubrics are
not used in training.

Sources:

- `lantern_style_guide.md`
- `operating_notes.md`

## Recipe A: Attention-Only LoRA

Run:

`docs/runs/domain_founder_comms_v1_gemma4_v1_weights_probe`

Recipe:

- model: `google/gemma-4-E4B-it`
- LoRA rank: 8
- LoRA alpha: 16
- epochs: 2
- target modules: 132 attention modules
- adapter size: 17 MB

Result:

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.456 | - | - |
| `source_grounded` | 0.732 | +0.276 | 4 |
| `skill_only` | 0.738 | +0.282 | 4 |
| `tools_only` | 0.480 | +0.024 | 1 |
| `adapter_only` | 0.422 | -0.034 | 0 |
| `adapter_tools` | 0.479 | +0.023 | 0 |
| `full_selected` | 0.896 | +0.440 | 4 |
| `full_with_adapter_selected` | 0.897 | +0.441 | 4 |

Gate:

- System score gate: passed
- System learning gate: passed
- Production quality gate: failed
- Weights gate: failed
- Adapter+tools vs tools mean delta: -0.000
- Full+adapter vs full mean delta: +0.000
- Strict domain failure tasks: 4
- Meta failure tasks: 0

## Recipe B: Attention Plus MLP LoRA

Run:

`docs/runs/domain_founder_comms_v1_gemma4_v2_mlp_weights_probe`

Recipe:

- model: `google/gemma-4-E4B-it`
- LoRA rank: 8
- LoRA alpha: 16
- epochs: 2
- target modules: 258 attention plus MLP modules

Result:

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.488 | - | - |
| `source_grounded` | 0.787 | +0.299 | 4 |
| `skill_only` | 0.730 | +0.242 | 4 |
| `tools_only` | 0.471 | -0.017 | 2 |
| `adapter_only` | 0.365 | -0.123 | 0 |
| `adapter_tools` | 0.473 | -0.015 | 1 |
| `full_selected` | 0.873 | +0.385 | 4 |
| `full_with_adapter_selected` | 0.826 | +0.338 | 4 |

Gate:

- System score gate: passed
- System learning gate: passed
- Production quality gate: failed
- Weights gate: failed
- Adapter+tools vs tools mean delta: +0.001
- Full+adapter vs full mean delta: -0.047
- Strict domain failure tasks: 4
- Meta failure tasks: 0

## Manual Review

The strict failures are real enough to keep production quality failed. Outputs
often had the right overall memo shape but missed exact task facts or exact
house-style phrases such as:

- `blunt kindness`
- `single-number spine`
- `owner / date / evidence`
- specific percentages and dates from the prompt

One representative case:

- Attention-only recipe, pricing pilot:
  - adapter selected output improved some operational detail,
  - but still missed exact required phrases,
  - and did not cross the strict production threshold.

No artifact failures and no meta/placeholder failures were found.

## Pairwise Semantic Judge

Because founder communications are open-ended, V18 also ran the independent
dual-order pairwise judge used in V16.

Judge:

`unsloth/gemma-3-12b-it`

### Selected Factory vs Base

Records:

`docs/runs/domain_founder_comms_v1_pairwise_full_selected_vs_base_20260629.jsonl`

Summary:

`docs/runs/domain_founder_comms_v1_pairwise_full_selected_vs_base_20260629.summary.md`

Result:

| lane | n | selected wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| `full_selected` | 4 | 4 | 0 | 0 | 1.000 |

### Adapter-Selected vs No-Adapter Selected

Records:

`docs/runs/domain_founder_comms_v1_pairwise_adapter_selected_vs_full_selected_20260629.jsonl`

Summary:

`docs/runs/domain_founder_comms_v1_pairwise_adapter_selected_vs_full_selected_20260629.summary.md`

Result:

| lane | n | adapter wins | no-adapter wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| `full_with_adapter_selected` | 4 | 3 | 0 | 1 | 0.750 |

Interpretation:

The pairwise judge creates a split verdict. Static validation does not promote
weights because exact facts and house-style phrases are still missing. But the
semantic judge prefers the adapter-selected answer over the no-adapter selected
answer in 3 of 4 cases, with one tie caused by order disagreement.

This is not enough to promote LoRA, but it is the first useful signal that
weights may help open-ended communication quality even when strict production
checks remain unsatisfied.

## Interpretation

This is a useful split result because this domain is a fairer place for LoRA
than SQL or extracted-rule tasks. The current local LoRA recipes still did not
earn strict promotion:

- source-grounding and explicit skill text provided large gains,
- full factory routing improved all held-out cases,
- adapter-only was worse than base in both recipes,
- adapter+tools did not beat tools-only,
- full+adapter tied or trailed full after repair/selection.

But semantic pairwise judging suggests the adapter may improve style quality on
the final communication surface. The product lesson is therefore more nuanced:
LoRA should remain an experimental candidate layer, but open-ended style domains
deserve human or blind preference review rather than only static phrase checks.
For this user domain, the safe production path is still source memory, skill
instruction, repair, validation, and selection.

## What This Proves

- A behavior/style domain pack can be added and evaluated with the same layer
  decomposition as the other domains.
- The weak base model becomes materially stronger after source/skill/full
  factory layers on held-out founder-communication tasks.
- LoRA was tested in two plausible recipes and rejected by the gate.
- The system is correctly separating "the factory learned" from "the weights
  learned."
- The first semantic signal for style LoRA appeared: adapter-selected beat
  no-adapter selected 3/4 under the local pairwise judge, but not under strict
  production validation.

## What This Does Not Prove

- It does not prove weights-positive learning.
- It does not prove weights-positive production promotion.
- It does not prove production-quality founder communications yet.
- It does not prove real-user material; the pack is synthetic.
- It does not prove human expert preference; the pairwise judge is still a local
  model judge.

## Verification

Added a unit test for the founder-comms validator:

`tests/test_domain_learning_trial.py`

Focused proof suite:

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_domain_learning_pairwise.py tests/test_domain_learning_trial.py tests/test_domain_learning_gate.py tests/test_gdpval_task_validators.py tests/test_gdpval_weights_gate.py tests/test_gdpval_factory_batch.py tests/test_gdpval_fileaware_batch.py -q`

Result:

99 passed.

## Next Gate

- If pursuing weights-positive proof, increase training-example diversity and
  run a smaller style-specific adapter sweep before involving artifacts.
- Add a human/blind preference judge for founder-comms outputs, because strict
  phrase checks may be too brittle for communication quality.
- Treat the local 3/4 adapter pairwise win as a hypothesis for human review, not
  as promotion evidence.
- Keep production claims on benefits and field-ops, where executable validators
  and manual audits are stronger.
