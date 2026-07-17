# Qwen 3.5 GovMachine development SIMPLE audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

**Failed; automatic loss to the DeepSeek V4 Flash baseline.** The independently
promoted Learning Factory champion never produced a SIMPLE JSON value. The
unchanged GovMachine harness ended the schema query at its 25-minute deadline
while the candidate was starting LLM round 25. MEDIUM and DEEP remain blocked
by the preregistered SIMPLE-first rule.

This failure is more informative than a malformed field-level answer. The
adapter demonstrated valid document-tool syntax and relevant evidence seeking,
but did not learn the termination and synthesis policy required to turn that
evidence into the requested structured artifact.

## Exact run result

- allowed PDF SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- model: `learning-core-pack-1`;
- champion adapter SHA-256:
  `ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`;
- level: `simple`;
- wall time: 1,503.17 seconds;
- completed model calls observed by GovMachine before its deadline: 24;
- timed-out in-progress model call: 1;
- last prompt completed before the deadline: 76,166 tokens;
- timed-out request prompt: 79,896 tokens;
- calls available to GovMachine returning a tool call: 24/24;
- final answers: 0;
- structured result files: 0.

The tagged result directory was created but contains no result file:

`/Users/brunobiangulo/projects/govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__learning-core-pack-1__qwen35-tool-policy-independent`

The generic gateway captured 25 request envelopes under
`captures/dev_exact_qwen35_tool_policy_independent`. At the GovMachine timeout,
twenty-four contained completed responses and one recorded the in-progress
request. The local server later finished that already-started request after its
client context had been cancelled; it produced another `search` tool call and
was never consumed by GovMachine. The stabilized directory therefore contains
25/25 tool-call responses and no final answer. The SHA-256 of the stabilized
sorted per-file SHA-256 manifest is
`4f068f968ba86204a11a688b9b17abb5b954abc6a31deb2e839b5b5ab9d44177`;
the corresponding path-independent digest of its ordered file-content digests
is `80a4545f7deefcffd1cc7ee89fe3610d428ca40ed3dc7a3a30fd6979c53bc0fa`.

GovMachine's test process exits successfully because the integration harness
logs and swallows individual schema-query errors so sibling queries can finish.
The relevant line is nevertheless unambiguous:

```text
SIMPLE failed in 25m0s: LLM call failed (round 25): context deadline exceeded
```

The benchmark must therefore be judged from its per-schema outcome and output
artifact, not the outer `go test` exit code.

## Behavior audit

The first nine completed actions were coherent:

1. inspect the bundle index;
2. search for legal basis;
3. search for the object/reference terms;
4. read broad source ranges from line 1 through roughly line 750.

The candidate then issued fifteen more one-topic searches for fields such as
guarantee, contract term, financial qualification, certifications, minimum
team, procurement system, proposal validity, continuing-service status, and
impugnação deadlines. It revisited proposal validity and impugnação with
near-duplicate searches. Prompt size grew from 12,932 tokens at round 1 to
76,166 at round 24, and a single call slowed from 10.45 seconds to 114.52
seconds.

There was no memory runaway: after the run the serving process was roughly
3.2 GiB RSS. The dominant failure was unbounded conversation/retrieval growth,
not the earlier 73–118 GB training allocation bug.

## Root cause at the learned-system boundary

The independent evaluation proved three bounded native tool-policy gains, but
its trajectories did not test a long workflow's stop-and-synthesize decision.
The deployed `tool_policy_only` composition accepts a learned adapter output
whenever it is a structurally valid call to a currently offered tool. In this
run every adapter response met that structural condition, so the clean base
never supplied a final answer. Structural validity prevented hallucinated tool
names, but it did not prevent redundant or indefinitely continuing calls.

The failure is not edital-specific and should not be repaired with an edital
keyword list. The missing generic capabilities are:

- decide when accumulated evidence is sufficient for the requested artifact;
- prefer final structured synthesis over another low-value/repeated lookup;
- avoid repeating semantically equivalent queries;
- budget rounds and context growth;
- preserve exact schema shape, boundaries, source literalness, and explicit
  uncertainty when evidence is absent.

## Comparison with DeepSeek

DeepSeek's SIMPLE answer has material factual, schema, and citation defects,
documented in `DEEPSEEK_DEV_SIMPLE_SOURCE_AUDIT.md`, but it completed the
production schema and created a reviewable artifact. A candidate with no output
cannot beat it. No field-level candidate/source comparison is possible in this
run.

## Next gate

Do not run this candidate on MEDIUM, DEEP, the retired PE07 edital, or the
second sealed edital. Use the captures only as development evidence. The next
Learning Factory practice must be launched through the visible UI, teach
generic bounded retrieve/read/synthesize trajectories rather than source
answers, and face fresh model-unexposed termination and structured-output
checks before any exact GovMachine rerun.

## Post-run root-cause correction

Subsequent clean-base replays of the frozen 79,896-token round-25 request showed
that adapter 1 was not the direct cause of that particular search action. With
no adapter, Qwen 3.5 returned the identical `search` call and arguments under
both the production 32,768-token KV policy and a complete 131,072-token cache.
The stronger conclusion is therefore that the deployed system lacks a generic
long-agent termination/recovery policy; the adapter-only explanation above is
insufficient. Full measurements and the failed field-level recovery audit are
recorded in `QWEN35_LONG_CONTEXT_TERMINATION_DIAGNOSTIC.md`.
