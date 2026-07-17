# Bonsai Ternary-27B clean-transfer GovMachine SIMPLE result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

**SIMPLE failed at the unchanged 25-minute deadline. The candidate did not
beat DeepSeek V4 Flash. MEDIUM and DEEP remain closed.**

GovMachine reported:

```text
SIMPLE failed in 25m0s: LLM call failed (round 10): context deadline exceeded
```

The Go test ended `PASS` because this research harness records per-schema
failures as experiment output. It is not a candidate success. The tagged
result directory contains zero result files, and no final JSON exists to
source-audit.

Unlike the earlier Bonsai attempt, this is a clean negative result. The tested
adapter started from untouched base weights, passed the frozen independent
qualification, and has no PE17-derived training lineage. The failure therefore
identifies a real transfer boundary rather than a provenance defect.

## Frozen execution

The run used the unchanged local-PDF → Docling → agentic bundle → KB-augmented
SIMPLE path and the already-frozen source and decision rule. Only the clean
candidate registry/config and a unique result tag changed.

- source SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- candidate tensor SHA-256:
  `2e90bbd8f0c98f0c4174d379c4ba06b8019383ad370d2846cefdcbb77e8558b8`;
- serving config SHA-256:
  `dafef40253e9e3f87caa08c4a2d7d0149b1f2a674cd30af02021d73e8655ee00`;
- harness file SHA-256:
  `581c602e79ba340f5dced086229d946f197cac659f2e8186da60c82c2dd9485e`;
- Go harness elapsed: 1,503.15 seconds;
- accepted LLM rounds: 9;
- final answers: 0;
- accepted tool calls: 9;
- timed-out harness round: 10.

The local generation for round 10 continued briefly after the caller's
deadline and eventually produced another `read_lines` call at 42,818 prompt
tokens. The gateway capture records that late decision, but GovMachine had
already canceled the round and never executed the tool. It is evidence about
policy behavior, not a completed harness round.

## Accepted tool trace

| Round | Prompt tokens | Completion tokens | Action |
|---:|---:|---:|---|
| 1 | 12,935 | 15 | `get_bundle_index` |
| 2 | 14,306 | 56 | search governing-law terms |
| 3 | 18,298 | 26 | search `objeto` |
| 4 | 21,786 | 28 | search `Termo de Referência` |
| 5 | 25,280 | 31 | search technical qualification |
| 6 | 29,019 | 26 | search estimated value |
| 7 | 32,631 | 30 | search challenge/clarification deadline |
| 8 | 36,072 | 27 | search `garantia` |
| 9 | 39,986 | 29 | search `garantia de execução` |
| 10 | 42,818 | 66 | late `read_lines(978-1010)`; canceled by caller |

The nine accepted policy decisions used only 268 completion tokens, but their
generation time grew from 1m00s to 4m17s as the prompt expanded. Prompt size
grew 3.09x within accepted rounds and 3.31x including the late round. The
accepted calls consumed about 22m19s of model-generation time before the final
timed-out attempt.

Rounds 8-9 are an unambiguous semantic duplicate (`garantia` immediately
followed by `garantia de execução`). Rounds 3-4 are also overlapping object/TR
retrieval. The candidate never emitted its learned stop signal. It spent the
entire deadline expanding topic coverage instead of deciding that the schema
could be synthesized from available evidence.

## Evidence and isolation

Ten complete gateway envelopes are stored at:

`captures/dev_exact_bonsai_ternary27b_clean_transfer`

Their ordered SHA-256 manifest has digest
`5e5793f92d7333a67fbcbddbfcdb933d5c78347c399fff43e8eef5be9121dc33`.
The result directory is:

`govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__learning-core-pack-1__bonsai-ternary27b-clean-transfer`

and contains zero files.

After the run, the Learning Factory database still contained 24 training rows,
20 locked evaluation tasks, one adapter, two historical learning jobs, and
zero document chunks. Its SHA-256 remained
`57ff6d9d0f506d9903307b3b0360fedb86fd59c8c3ee77ad9e19ab9e37d88701`,
byte-identical to the pre-run checkpoint. SQLite integrity and foreign-key
checks passed. No request, tool output, timeout, or answer entered training.

The diagnostic server on port 8743 and temporary local Docling container were
stopped after evidence capture. Normal production remains healthy on port 8742
with `mlx-community/gemma-4-e4b-it-4bit`.

## What this proves

The clean 0/4 → 4/4 long-gate attribution and 10/20 → 20/20 combined held-out
improvement remain valid evidence of an actual learned weight change across
unseen domains. They are not evidence of production readiness. The synthetic
gate covered roughly 8.5k-token prompts, compact 14-key answers, and complete
evidence after five or six prior calls. GovMachine starts at roughly 13k tokens,
grows past 40k, offers 16 tools, asks for a much larger nested schema, and
requires the policy to trade evidence completeness against a hard wall-clock
budget.

The current campaign therefore proves a narrow generic stopping capability and
also falsifies the stronger hypothesis that this curriculum is sufficient for
the production GovMachine distribution. This distinction is important for the
paper: the negative exact transfer must be reported alongside the positive
held-out attribution.

## Next admissible experiment

Do not train on PE17 and do not rerun it with this adapter. A successor must
again start from untouched base weights and learn only from unrelated material.
Its frozen curriculum and gates need to add the missing structural dimensions:

1. 16+ offered tools and large nested output contracts;
2. 13k-45k evolving prompts with high-volume tool results;
3. variable evidence budgets and explicit opportunity cost for another call;
4. semantically duplicate query pairs, not only byte-identical repeats;
5. final synthesis after five to ten calls with incomplete but sufficient
   evidence;
6. a latency-aware gate that fails if the policy cannot finish under the same
   local wall-clock envelope.

Only a new clean candidate that wins fresh-process and clean-base attribution
on those independently frozen conditions may reauthorize another PE17 SIMPLE
diagnostic. Captures from this run remain evaluation evidence and may not be
used as training examples. No GLM call is warranted because there is no
candidate final to adjudicate.
