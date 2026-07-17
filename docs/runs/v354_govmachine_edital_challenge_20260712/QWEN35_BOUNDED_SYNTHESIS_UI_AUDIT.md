# Qwen 3.5 bounded-synthesis UI campaign audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

**Rejected, with the previous champion preserved.** The campaign was performed
through the visible Learning Factory UI and exercised a real incremental MLX
training run. It did not teach a new synthesis capability. The clean base and
candidate were already exact on all eight fresh short-context final-answer
tasks, while the candidate regressed two previously working single-tool actions
into parallel two-call outputs.

The UI correctly exposed the safety outcome to a nontechnical user as:

> Done — new version weakened some checks; previous version kept

No rejected weights were deployed.

## UI protocol and provenance

- campaign source:
  `qwen35_bounded_synthesis_ui_campaign.json`;
- campaign SHA-256:
  `3c2cd86d32ba05feab247c6f8eab244c74d61d0b094e70e2716b466a21139c26`;
- challenges were visibly imported and saved before examples;
- challenge IDs: 21–28, each with seven context turns and three offered tools;
- example IDs: 153–160, each with eight messages and three offered tools;
- training and challenge domains were disjoint;
- all 48 tool names were unique across train and challenge splits and absent
  from the earlier database surface;
- no edital text, GovMachine function name, source filename, source hash, or
  expected GovMachine answer was present;
- database after the completed campaign, SHA-256:
  `de98d45a899325ef60007972034f37e029da1fc0e654c934f816ffd06130d43a`.

The import was performed through Practice -> Import checked tool sequence ->
Save as separate challenge for the held-out rows, and Save for practice for the
training rows. Direct database writes were not used.

## Job 2: safe preflight refusal

The first visible Start practice click created job 2. Baseline, inner, and
retention evaluation completed, but training did not begin. Structural action
balancing expanded the selected material to 32 rows, while the frozen update
ceiling was 16. The trainer stopped before allocating a candidate:

```text
MLX update ceiling would stop before one complete dataset pass:
16 single-row updates for 32 training rows
```

No adapter row or adapter directory was created. Raising only the mechanical
ceiling from 16 to 32 was preregistered before the retry.

## Job 3: completed training and rollback

- training mode: incremental from champion adapter 1;
- selected rows: 32;
- new examples: 8;
- accepted-lineage replay: 16;
- structural balancing copies: 8;
- optimizer updates: 32;
- loss at updates 8/16/24/32: 0.640 / 0.636 / 0.915 / 1.038;
- MLX peak: 15.680 GB, below the frozen 17 GB ceiling;
- inner guard: 29 -> 29;
- retention: 12/12 -> 12/12;
- raw controller wins/losses: 0/2;
- regressions: task 10, 0.5 -> 0.0; task 18, 1.0 -> 0.0.

Both regressions were structurally the same: the champion returned the expected
single offered call, while adapter 2 returned two valid offered calls in
parallel. The generic gate correctly treated additional executable actions as
a regression.

Adapter 2 remains `rolled_back`; adapter 1 remains the sole champion.

Artifact hashes:

- adapter 2 `adapters.safetensors`:
  `50971ace94b0f57ef04487dd31e80627b477abded259fda9e6d1da41594d988c`;
- adapter 2 `data/train.jsonl`:
  `b5801cbd6327ed16d0a9aad52ea72b7f68c1e54eee801db3c0b2fa8579a5f2da`;
- adapter 2 `mlx_train.yaml`:
  `4fcc6652599d66ad191d79b45211c22f6eeb46aea23e46a96661f3f21f25968a`;
- adapter 2 `training_preprocess.json`:
  `0ed6a989742559ee7df468030eb22345eea2eacdb04dd271164542708b7d2ad8`.

## Generic grader defect and corrected interpretation

The historical structural scorer assigned zero to tasks 21–28 because each
answer began with an optional Markdown `json` fence and generation stopped
immediately after the complete closing brace, before the cosmetic closing
fence. Manual and structural re-evaluation found that all eight answers in both
lanes contained the exact requested JSON values and correctly stopped without a
tool call.

The scorer was repaired generically to strip an optional opening JSON fence and
an optional closing fence before parsing. It contains no campaign domains,
fields, values, or tool names. Focused tests cover closed fences, an opening
fence without its cosmetic closer, and a wrong JSON leaf.

Corrected measurements are:

| lane | whole-system | weights-only | fresh tasks 21–28 |
|---|---:|---:|---:|
| champion baseline | 0.699405 | 0.687500 | 8/8 exact |
| adapter 2 candidate | 0.645833 | 0.633929 | 8/8 exact |

The corrected scores do not reverse the decision. There was no fresh win and
two material regressions remained.

## Scientific implication

This short campaign was saturated before training. Its 1.3k-token held-out
prompts did not model the production failure, where the exact GovMachine
conversation grew from 12,932 to 79,896 tokens and never changed from retrieval
to final synthesis. Further short final-answer examples cannot establish the
missing capability. The next gate must exercise long/repetitive evidence
histories and bounded termination on unseen domains before another exact
GovMachine run is allowed.
