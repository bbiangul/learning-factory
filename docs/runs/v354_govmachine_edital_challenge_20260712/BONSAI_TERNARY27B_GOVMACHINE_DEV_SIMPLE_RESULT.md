# Bonsai Ternary-27B GovMachine development SIMPLE result

Run completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

**SIMPLE failed, and the candidate was retrospectively found contaminated.
MEDIUM and DEEP remain closed.**

The Bonsai Ternary-27B adapter did not produce a SIMPLE result inside the
unchanged GovMachine schema deadline. GovMachine reported:

```text
SIMPLE failed in 25m0s: LLM call failed (round 11): context deadline exceeded
```

The Go integration test itself ended `PASS` because the test records individual
schema failures as experiment output. That `PASS` is not a candidate-model
success. The tagged result directory exists but contains no result artifact.

Because there is no candidate JSON to source-audit, Bonsai cannot be credited
with beating the existing DeepSeek V4 Flash result. This is a stopping and
latency failure; it is not evidence for or against the factual quality of a
final answer that was never emitted. A post-run provenance check also found
that the champion adapter inherited PE17-derived training, independently
invalidating it as a clean comparator even if it had finished.

## Frozen execution

The run used the exact environment, source, adapter, serving config, GovMachine
harness, and decision rule frozen in
`BONSAI_TERNARY27B_GOVMACHINE_DEV_SIMPLE_FREEZE.md`. The evaluation request was
diagnostic only and was not added to training after the freeze. The sealed
sources were not accessed. However, the assumption that the inherited adapter
was already independent of PE17 was wrong, as corrected below.

- start: 2026-07-15 00:25:33 -03;
- schema failure: 2026-07-15 00:50:33 -03;
- elapsed schema time: 25m0s;
- completed LLM rounds: 10;
- canceled LLM round: 11;
- completed final answers: 0;
- completed tool calls: 10;
- tagged result files: 0.

## Tool trace

Every completed model response selected a tool. None selected the final SIMPLE
schema.

| Round | Prompt tokens | Completion tokens | Action |
|---:|---:|---:|---|
| 1 | 12,936 | 15 | `get_bundle_index` |
| 2 | 14,308 | 49 | search governing-law terms |
| 3 | 18,208 | 35 | search object-description terms |
| 4 | 18,558 | 33 | near-duplicate object-description search |
| 5 | 18,906 | 63 | read edital lines 1-100 |
| 6 | 22,005 | 34 | search technical-qualification terms |
| 7 | 25,605 | 65 | read edital lines 395-450 |
| 8 | 27,454 | 33 | search contract-guarantee terms |
| 9 | 28,742 | 29 | search contract-term/validity terms |
| 10 | 32,424 | 36 | search challenge/clarification deadline terms |
| 11 | n/a | n/a | generation canceled by the 25-minute deadline |

The ten completed policy decisions used only 392 completion tokens, but prompt
growth and local inference latency dominated. The prompt grew 2.51x, from
12,936 to 32,424 tokens. Round latency rose from about one minute to more than
three and a half minutes. The duplicated object search in rounds 3-4 was a
clear avoidable loop. After round 8, the policy continued opening new topics
instead of synthesizing from the evidence already collected.

The trace contains one bundle-index call, seven searches, and two bounded line
reads. This is competent retrieval behavior but not a usable end-to-end policy
under the production time budget.

## Evidence and isolation

The 11 gateway captures are stored in:

`captures/dev_exact_bonsai_ternary27b_repair_b`

Captures 1-10 contain complete requests and tool-call results. Capture 11 has a
complete request and `result: null`, which independently records cancellation
during generation. The candidate result directory is:

`govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__learning-core-pack-1__bonsai-ternary27b-repair-b`

and is empty.

After the run, the qualified Learning Factory database still had SHA-256
`87b3321540c2aaa8b6e1b6868a4412d39552df9794d9ff535ee75b745a0880cc`,
identical to its pre-run hash. SQLite integrity was `ok` and the active training
row count remained 24. Therefore the exact PE17 request, tool outputs, timeout,
and captures did not enter training.

This post-run isolation fact does **not** make the adapter itself clean. The
champion row records `train_example_ids_json` containing IDs 70, 71, and 72.
Those active examples contain:

- the literal document identifier `Edital_PE_17-2026`;
- a PE17 bundle index and line references;
- PE17 guarantee and reajuste evidence;
- a PE17-derived final JSON target;
- PE17-specific initial tool-call targets.

The champion therefore learned from PE17 before this frozen run. Marking PE17
"withdrawn from new training" prevented further ingestion but did not remove
knowledge already encoded in adapter weights. Retention of the same database
hash only proves that this particular evaluation caused no additional leak.

## What the result proves

The earlier H1R2 attribution remains evidence that weight updates changed
behavior: clean Bonsai base scored 2/8 while the learned adapter scored 8/8 on
independently held-out, schema-fair stopping tasks. It is not enough to make the
GovMachine comparison clean, because the same adapter also contains PE17
training. This exact run further exposes the limit of the learned behavior: it
did not transfer from short, two-call, 512-token trajectories to a large
production schema with a 13k-32k-token evolving context.

This is evidence of a genuine but narrow learned capability, not a successful
general cognitive core. It also rules out claiming that the current adapter
beats DeepSeek in GovMachine.

## Required next gate before any rerun

Do not train on PE17 and do not relax the GovMachine harness. A new candidate
must start from the untouched base model, not incrementally from this champion,
and be trained only from independent material on the generic failure mode:

1. stop and synthesize after variable-length, non-domain-specific tool traces;
2. reject semantically duplicate searches;
3. preserve exact large JSON contracts in long contexts;
4. finish under a realistic local-inference call budget;
5. retain the existing native and H1R2 behavior.

Before PE17 can be rerun, that candidate needs a new frozen, evaluation-only
long-context gate with unrelated entities, content, tool names, and schemas.
The gate must measure final-answer rate, duplicate-search rate, exact schema,
fresh-process reproducibility, clean-base attribution, and wall-clock time.
Only a clean pass reauthorizes one unchanged SIMPLE diagnostic rerun. MEDIUM and
DEEP remain prohibited until SIMPLE produces a source-audited material win.
