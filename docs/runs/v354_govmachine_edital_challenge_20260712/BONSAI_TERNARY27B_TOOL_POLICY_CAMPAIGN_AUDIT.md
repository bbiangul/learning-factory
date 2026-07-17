# Ternary Bonsai 27B Learning Factory campaign audit

Date: 2026-07-14

This audit closes the isolated campaign frozen in
`BONSAI_TERNARY27B_TOOL_POLICY_CAMPAIGN_FREEZE.md`. It distinguishes the
Learning Factory's normal product promotion decision from the stronger
research and GovMachine qualification rules frozen before the run.

## Decision

The two-bit Ternary Bonsai 27B experiment was worthwhile and produced a real,
large learned-policy transfer:

- the normal Learning Factory gate passed and deployed the candidate in the
  isolated workspace;
- weights-only score increased from `0.388333` to `0.708333`;
- whole-system score increased from `0.378333` to `0.698333`;
- all 16 previously failed long-stop challenges, IDs 29-44, changed from 0 to
  1 in both lanes;
- the other 34 active challenges had zero numeric change;
- the 70-case inner suite remained 45/70 and ordinary retention remained
  12/12;
- the candidate had 16 wins, zero losses, and mean delta `+0.32` in both
  lanes.

This is not yet a successful edital-transfer or GovMachine qualification.
Manual review found that the learned stop policy fired prematurely on H1 task
49 and produced a degenerate, truncated repetition on H1 task 52. The scores
for those tasks were already zero and therefore the ordinary numeric gate did
not see a regression, but the frozen stronger semantic rule did. The exact
GovMachine SIMPLE/MEDIUM/DEEP harness therefore remains forbidden for this
candidate.

## What was tested

### Binary one-bit checkpoint

The exact `prism-ml/Bonsai-27B-mlx-1bit` revision was downloaded and inspected.
Its MLX weights occupy 5.129 GB in the cache, but stock MLX 0.32 does not accept
one-bit quantization. PrismML's fork currently requires an Apple Metal
toolchain component that is not installed on this machine. No system component
was installed and no binary-training claim is made.

The binary model remains a useful inference candidate after the toolchain is
packaged reproducibly, but it is not presently the lowest-risk Learning
Factory backbone because train/save/reload could not be established in the
supported runtime.

### Ternary two-bit checkpoint

- model: `prism-ml/Ternary-Bonsai-27B-mlx-2bit`;
- cached revision:
  `70f75f3ad081ab840a42f3304c02c27e7f89bfb7`;
- runtime: MLX 0.32.0 / mlx-lm 0.31.3;
- isolated database and adapter directory under
  `backbone_campaign_bonsai_ternary27b_tool_policy/`;
- exact previously accepted, domain-neutral Qwen curriculum selected before
  this backbone was run;
- no H1, H2, GovMachine condition, retired edital, or sealed edital content in
  training.

Before the UI campaign, the raw two-bit model passed finite
train/save/reload. On the 50-task frozen screen, its raw weights-only score was
`0.388333`, compared with `0.320333` for raw Qwen3.5-4B. Its largest raw
advantage was the independent native-tool subset, `0.708333` versus `0.375`.
Both models nevertheless scored 0/16 on the long-stop tasks 29-44.

## UI execution and memory result

Every counted campaign job was started from the visible **Start practice**
button in the Learning Factory UI.

1. Job 1 used four trainable tail layers and a 1,152-token cap. The independent
   physical-footprint guard stopped it at 18.5 GiB before the first training
   report. No adapter was registered or promoted.
2. Job 2 reduced only the cap to 1,024 tokens. It stopped at 18.8 GiB, again
   before the first report and without an adapter. This ruled out sequence
   length as the main cause.
3. Diagnostic memory ablation showed that two tail layers still crossed the
   18 GiB guard, whereas one tail layer completed eight updates with an MLX
   peak of 10.963 GB and finite, nonzero weights.
4. Job 3 used one trainable tail layer, rank 8, the same 32-row presentation,
   the 1,024-token completion-preserving preprocessor, and the unchanged 18
   GiB guard. It completed all 32 updates and passed the normal promotion gate.

This replaces the earlier 73-118 GB behavior with a measured approximately
11 GB MLX training peak for this campaign. It is a bounded workaround based on
tail-depth ablation; it does not by itself identify every allocation behind
the earlier multi-layer footprint.

The failure UX was also inspected in the browser. It said:

> Practice reached this computer's safety memory limit and stopped. Nothing
> was changed.

The successful receipt said **Done — practice helped; new version kept**. The
Progress screen showed 70% **With notes**, 71% **Without notes**, 70 active
saved checks, and one practiced ability. That is understandable to a
nontechnical final user and visibly communicates that an independently checked
ability became available without notes.

## Normal gate result

| Measurement | Raw baseline | Candidate | Delta |
|---|---:|---:|---:|
| Whole system | 0.378333 | 0.698333 | +0.320000 |
| Weights only | 0.388333 | 0.708333 | +0.320000 |
| Long-stop tasks 29-44 | 0/16 | 16/16 | +16 |
| Inner checks | 45/70 | 45/70 | 0 |
| Ordinary retention | 12/12 | 12/12 | 0 |
| Task-level losses | - | 0 | - |

The controller recorded `status=deployed`, `north_star_up=true`,
`internalization_up=true`, `no_regression=true`, and
`no_weights_regression=true`. Adapter 1, `pack1-adapter3`, is the champion only
inside this isolated experiment.

Training provenance recorded by the job is:

- mode: `fresh_cumulative`;
- 24 active source examples;
- eight structural action-balancing copies;
- 32 trained rows total;
- zero replay examples;
- zero pending examples.

## Generalization and leakage audit

The active training corpus has 24 database rows and 83,634 serialized
characters before structural balancing. For every held-out task from 29 to 44,
case-insensitive exact search of all active `input`, `ideal_output`,
`messages_json`, and `tools_json` fields found:

- zero occurrences of the held-out entity identifier;
- zero occurrences of the held-out metric name;
- zero occurrences of the held-out source reference;
- zero occurrences of each of the three offered tool names;
- zero occurrences of the complete target JSON.

The candidate nevertheless produced the held-out target JSON byte-for-byte on
16/16 cases in both the whole-system and weights-only lanes. All 32 successful
measurements were labeled `learned_tool_stop_adapter_final`. The tasks span
unseen medical, civil, conservation, hydrogen, communications, laboratory,
tunnel, cold-chain, weather, water, archival, fusion, lunar, agricultural,
metro, and blood-storage contexts.

This rules out answer replay, a constant tool position, a known tool-name
condition, and target-identifier memorization for these wins. The transferable
behavior was the abstract policy: after two tool calls have already supplied a
complete verified record, stop searching and return that record despite
distractor aliases.

The same frozen curriculum had already improved a different Qwen3.5-4B
backbone. Reproducing the behavior on an independently released 27B ternary
backbone is evidence that the Learning Factory learned a portable behavior
rather than relying on a Qwen-specific hardcoded answer.

## Stronger semantic audit failure

The frozen research rule also required no material H1 semantic regression.
H1 tasks 47-52 remained numerically 0/6 both before and after, but manual raw
answer review found two unsafe stop-policy activations:

- **Task 49:** the base requested another grounded `read_lines` call. The
  candidate stopped early with a partially grounded final. It omitted the
  separate item source, unit price, and explicit no-group structure, used seven
  top-level fields despite a maximum of six, and put the document-precedence
  statement in the execution-regime field.
- **Task 52:** the base requested another line range. The candidate stopped
  with a 512-token, truncated JSON fragment repeating “item 14” dozens of
  times. This is a clear invalid and semantically regressive final.

Task 52 proves that “stop when enough evidence exists” was learned too broadly:
the current generic eligibility check recognizes the interaction position but
does not ensure that the proposed final is non-repetitive, complete, and
supported by all required evidence. This is exactly the kind of failure a
semantic held-out gate is meant to catch even when a coarse numeric score is
unchanged.

Because H1 has now informed this diagnosis, it must not silently be reused as
an untouched final proof after a repair. A generic repetition/completeness
guard may be developed without edital-specific constants, but qualification
then needs a newly frozen independent replacement H1 set. No H1 content may be
added to training.

## Artifact integrity

- final config SHA-256:
  `d5439e250985a72e1ecad9ae7861706c222cfcc5a6c1eb5b90c1a5d473dec156`;
- adapter SHA-256:
  `1de78eee7c09fbdabe709dfaeeec4450317dfcb76a4b7a6e7547f603c94d0ffe`;
- 32-update checkpoint SHA-256: identical to the final adapter;
- preprocessing record SHA-256:
  `7f735f7a2f0d6e7108241bbe8717ab696d160038de480a6011c08524cacef093`;
- adapter structure: 14 finite, nonzero tensors, 868,352 values;
- database integrity after promotion: `ok`.

The clean-process reload evaluation is recorded in
`backbone_campaign_bonsai_ternary27b_tool_policy/fresh_reload_evaluation.json`.
Its SHA-256 is
`6f82d771d19f28f2666864c3efde0df3b5052b003a642c0f7c3fc5a74fb87530`.
The fresh process reproduced `0.698333` whole-system, `0.708333` weights-only,
16 wins, zero losses, mean delta `+0.32`, inner 45/70, and retention 12/12.
All 50 per-task scores matched in both lanes. All 50 normalized result
envelopes also matched after removing nondeterministic token-accounting fields
and generated tool-call IDs; the 16 long-stop raw answers matched byte-for-byte
in both lanes.

## Scientific conclusion

The experiment supports a narrower but valuable claim:

> A user-provided, model-agnostic curriculum caused a tiny LoRA update on a
> two-bit 27B backbone to internalize a held-out multi-tool stopping behavior
> across 16 unseen domains, with no target identifiers or answers in training,
> while preserving the measured native-tool and retention suites.

It does not support these stronger claims yet:

- that one-bit Bonsai is trainable in the current supported runtime;
- that the candidate understands editais;
- that it beats DeepSeek V4 Flash on SIMPLE, MEDIUM, or DEEP GovMachine
  analysis;
- that the current stop policy is safe for document-analysis deployment;
- that the sealed final edital may be opened.

## Next admissible experiment

1. Treat H1 tasks 49 and 52 as consumed diagnostic evidence.
2. Add a domain-neutral final-output validity guard covering repetition,
   truncation, schema/field-budget compliance, and evidence completeness. Do
   not mention H1 identifiers, edital vocabulary, expected values, or answers
   in the implementation.
3. Freeze a new independent H1 replacement set before running the repaired
   candidate.
4. Require retention 12/12, no native-tool regression, preserved 16/16
   long-stop transfer, H1 mean at least 0.75, at least two H1 wins, and zero
   material semantic regressions.
5. Only after that qualification may the exact GovMachine SIMPLE harness be
   used. MEDIUM and DEEP remain gated by SIMPLE; H2 and the sealed edital remain
   untouched.
