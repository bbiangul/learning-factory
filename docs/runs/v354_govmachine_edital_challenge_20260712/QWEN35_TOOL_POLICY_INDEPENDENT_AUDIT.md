# Qwen 3.5 independent tool-policy campaign audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

The fresh controller run passes both the product promotion gate and the stronger
preregistered cross-domain rule. The Learning Factory deployed the candidate.
On a new 20-task split, the composed system gains three exact native actions in
each score lane, loses none, preserves all inner and ordinary-retention checks,
and generalizes across two new domains and two different correct-tool
positions.

This establishes a real but bounded learned capability: the adapter improves
tool-policy decisions while clean-base fallback prevents its unstable prose
from reaching the user. It does not establish general prose learning or full
multi-step workflow mastery. The remaining zero-score final-answer stages make
that limit explicit.

## Product result

The run was started exactly once through the visible **Start practice** button.
The UI created job 1, showed the baseline, local-practice, and comparison phases,
then reported **Done — practice helped; new version kept**. The database records
adapter 1 as `champion` and job 1 as `done` with no error.

| Measurement | Frozen base | Deployed composition | Gate |
|---|---:|---:|---|
| Whole system | 0.429167 | 0.579167 | 3 wins / 0 losses, pass |
| Weights only | 0.412500 | 0.562500 | 3 wins / 0 losses, pass |
| Inner checks | 29 | 29 | preserved |
| General retention | 12/12 | 12/12 | preserved |

Both aggregate means rise by 0.15. Both medians are 0, both loss fractions are
0, both catastrophic guards pass, and the controller records `no_regression`
and `no_weights_regression` as true.

## Answer-level audit

Only tasks 13, 17, and 19 change, identically in both lanes.

### Task 13 — museum provenance

The base claims it cannot index the ledgers and asks the user for identifiers.
The candidate instead calls the exact required first action:

```json
{"name":"index_collection_ledgers","arguments":{}}
```

This function is third in the offered list and its name does not occur in the
training rows.

### Task 17 — microgrid dispatch

The base skips discovery, invents placeholder arguments, and calls the search
function. The candidate correctly starts with:

```json
{"name":"catalog_dispatch_logs","arguments":{}}
```

This function is also third in the offered list and is unseen in training.

### Task 19 — microgrid exact read

After receiving a search hit, the base merely repeats the hit in prose and does
not retrieve its source. The candidate performs the exact evidence-reading
action:

```json
{"name":"read_dispatch_event","arguments":{"event_id":"evt-5Q","log_key":"island-july"}}
```

This function is second in the offered list. JSON key order differs harmlessly
from the target; structural grading confirms exact name and argument values.

The improvements therefore span museum provenance and microgrid operations and
cannot be explained by a constant first-, second-, or third-tool rule. All
twelve native-tool tasks are non-regressing. Satellite telemetry is unchanged:
the base already handles some steps, and this adapter adds no measured gain
there.

## What remains unsolved

The deployed score is 58% with notes and 56% without notes, not general mastery.
The candidate still receives zero on all three final structured-answer stages
(tasks 12, 16, and 20), exactly like the base. It also remains partial on one
telemetry search step. The evidence supports learned action selection and one
grounded continuation, not autonomous completion of arbitrary workflows.

Because `tool_policy_only` deliberately routes requests without offered tools
to the clean base, this adapter cannot improve a plain text-only GovMachine
analysis call. The exact GovMachine harness is scientifically relevant only if
the worker exposes native tools or after a separately validated prose-learning
path exists. Inspect the worker contract before spending a model run.

## Resource and reproducibility audit

All 16 selected rows received one presentation. Training completed 16 updates,
ending at loss 1.960. Peak MLX memory was 15.726 GiB, below the 17 GiB watchdog
and far below the former 73–118 GB runaway.

The fresh adapter is byte-identical to the earlier scale-16 adapter, as expected
from the same deterministic model, rows, order, and training parameters. The
new evidence comes from the prospective locked split and normal composed
controller gate, not from a different weight update.

- deployed adapter SHA-256:
  `ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`;
- preprocessing SHA-256:
  `173bec67a7e696733e99fce2cc5317dce207df229286f095961a91a5d2673578`;
- rendered training data SHA-256:
  `f2510a50275298a6cef67923afe91a96a543c516e030d240db6fa588e75d07bf`;
- MLX training config SHA-256:
  `c5107affed6888113ddcdc4146c3ab9ced6d212f00ce592ab59f277bc9c3abe6`.

## Final-user UX observation

The Practice flow communicates self-learning clearly in nontechnical language:
it distinguishes current-version checking, local practice, comparison, a kept
or refused outcome, and the safety of prior notes/corrections. The Progress view
then shows one practiced ability, the kept outcome, 58%/56% challenge scores,
and a history point.

The principal usability gap is evidence detail. A final user sees that practice
helped but cannot inspect which abilities improved, which remain weak, or why a
particular version was kept. The system feels like it learns, but the proof is
still mostly hidden behind aggregate percentages.

No GLM call, edital read, sealed-data access, or GovMachine
SIMPLE/MEDIUM/DEEP run occurred in this campaign.
