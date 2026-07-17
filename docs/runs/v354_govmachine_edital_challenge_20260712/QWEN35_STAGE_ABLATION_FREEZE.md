# Qwen 3.5 plain-vs-tool stage ablation freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before either ablation run.

## Purpose and authority

This is a closed-split causal diagnostic. It reuses the complete-pass run's
already exposed 20-task surface and the exact 16 selected training rows, divided
by message structure into two disjoint eight-row subsets. It cannot deploy a
model, authorize a new promotion split, or authorize the GovMachine harness.

The question is whether the mixed adapter's source-discipline regressions arise
from combining plain and native-tool objectives in one update, or whether one
subset causes them independently.

## Frozen subsets

Plain correction IDs:
`[1, 11, 21, 31, 40, 50, 60, 144]`.

Artifact SHA-256:
`f36b0f59be4df047d209d991e23f8c3b95171d4d218a6dbc427f3b608607122a`.

Tool-trajectory IDs:
`[70, 71, 72, 101, 130, 148, 151, 152]`.

Artifact SHA-256:
`a672691dadab6d491c0d45ddd5c498b10236d8cac882775d3bad4991c23ba323`.

The tool subset contains two initial calls, two continuation calls, and four
final answers. The split uses only frozen message/tool structure, not model
scores or answer contents.

## Frozen databases and configs

- plain DB SHA-256:
  `d7d0e55ea2f3324c8578373205cedec2a37c819ec2fd581e78c8166319cae056`;
- tool DB SHA-256:
  `e176c66e22f74fb1f25a1a3b1d7f165caa220a3080dbbc0c14d43a7c4e0079a9`;
- plain config SHA-256:
  `2c7591712368d00f63d7ab4dcaffcc9e2b4d080ac76f511dd61d99975c111465`;
- tool config SHA-256:
  `ab82d1d9130415d52a1e42914065f0d26dd5794ad58df01092a9e0ca287b8b3a`.

Each database has one pack, eight approved examples, 70 inner checks, 20 locked
closed diagnostic tasks, zero adapters, zero jobs, empty score history, and
`PRAGMA integrity_check = ok`.

## Frozen run protocol

Run order is plain first, tool second. Each run:

- starts exactly once through the visible Learning Factory **Start practice**
  button;
- uses Qwen3.5-4B MLX 4-bit, rank 8, four LoRA layers, learning rate `1e-5`;
- presents each of its eight rows exactly once in eight single-row iterations;
- uses completion-only loss, 1,152-token completion-preserving preprocessing,
  compilation disabled, and a 17 GiB physical-footprint watchdog;
- applies unchanged whole-system, weights-only, inner, retention, aggregate,
  and catastrophic guards.

The 59 focused scaling/trainer/evaluator/API tests pass. No GLM adjudication is
planned unless changed outputs are semantically ambiguous; no external judge
can overturn the diagnostic rollback.

## Interpretive criteria

- If plain-only preserves semantic behavior while tool-only creates the losses,
  future work needs tool-policy isolation or preservation constraints.
- If tool-only improves tool actions without semantic losses but the mixed run
  regresses, the problem is gradient/objective interference during mixing.
- If plain-only itself regresses, curriculum quality or update geometry—not
  tool mixing alone—is responsible.

Both results remain nonpromotable. No sealed edital is read and no exact
GovMachine SIMPLE/MEDIUM/DEEP call is made.
