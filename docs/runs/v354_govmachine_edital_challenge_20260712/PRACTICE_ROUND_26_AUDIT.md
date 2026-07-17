# Practice round 26 audit — sufficiency and JSON repaired, tool-stage imbalance exposed

## Verified intervention

- The visible UI added and selected IDs 145–152 exactly as frozen.
- The cohort contained five tool-call states and three exact-JSON finals across
  litigation, research datasets, and engineering drawings. Local action balance
  repeated two finals; global balance added 13 more final repetitions.
- Artifact: 83 rows, 166 updates, two epochs, `2e-6`, completion-only loss,
  16,384-token cap, continued from adapter 10.
- Train JSONL SHA-256:
  `2675b9082ea81ded3a1af335ee1435ca395e4fd8a19a05418cd9a484be00dedd`.
- Candidate adapter SHA-256:
  `1689337493505789d51d8080f98c520539ac2bd5131432001a80cdbccaae6067`.

## Evaluation result

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.436622 | 0.416297 | -0.020325 | 1 / 4 | fail |
| Weights only | 0.349224 | 0.347191 | -0.002033 | 5 / 5 | fail |
| Inner checks | 42 | 40 | -2 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The catastrophic guard also vetoed weights-only tasks 23 and 25. Adapter 26
was rolled back and adapter 10 remained champion.

## What the state curriculum repaired

The round-25 failures were repaired in both lanes:

- task 31 continued with a source-search tool instead of stopping after
  insufficient evidence and stayed at 0.5; and
- task 32 preserved the exact JSON output and stayed at 0.8182.

Task 36 also stayed at 0.9167. This is useful transfer evidence: unrelated
case/dataset/drawing sequences taught evidence sufficiency and requested-output
format without copying the procurement schema.

## New root cause

The cohort contained two initial tool calls and three continuation tool calls.
The existing balancer treated all five as one `tool_call` class and therefore
did not protect the distinction. Weights-only task 23 fell 1.0→0.3333 by
hallucinating an unavailable bundle tool instead of selecting the offered index
operation. Task 25 fell 0.5→0 with malformed continuation syntax. Whole-system
task 23 remained correct because retrieval scaffolding supplied more context,
but weights-only internalization was unsafe.

This is not fixed by weakening the guard or adding a GovMachine answer. A new
generic structural pass now classifies tool-call targets only by conversation
state: no prior assistant/tool state means initial call; a prior tool call or
tool result means continuation call. It balances the minority stage inside the
bounded new cohort before applying the existing tool-vs-final passes. It never
reads tool names, arguments, prompts, answers, domains, or task identities.

The focused self-improvement and evaluator tests pass after adding a regression
case for a two-initial/three-continuation/three-final cohort. Compile checks and
`git diff --check` also pass.

## Sealed-test state

No exact GovMachine harness was run and the second sealed edital remains unread.
The visible UI records the refused round while keeping adapter 10's deployed
44%/37% headline.
