# Qwen 3.5 learned-stop repair job 5 audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

**Promoted with broad, genuinely fresh gains, but not yet sufficient for the
GovMachine benchmark.** Adapter 4 learned the repaired stop policy on eight new
domains, passed all eight previously locked challenges, preserved the
one-result continuation that had rejected adapter 3, and produced no measured
task regression. The visible Learning Factory UI reported:

> Done — practice helped; new version kept

This is evidence of generic policy learning, not edital memorization: training
and challenge domains, tool names, entities, values, and source references were
disjoint, and none contains GovMachine, procurement, edital, or the development
PDF. The exact GovMachine harness remains blocked because a replay of its real
61k-token state still requested another search rather than finalizing.

## UI provenance and frozen boundary

- campaign: `qwen35_learned_stop_repair_ui_campaign.json`;
- campaign SHA-256:
  `0284ed47a54f5303be693c26cf11ecb92b11e374483a275a80b7d616b66574a1`;
- challenge IDs 37–44 were saved through the visible UI before examples;
- training-example IDs 169–176 were then saved through the visible UI;
- pre-job database snapshot SHA-256:
  `c50cb6abbe6a6f8c0555e2c44e7f4337708c92475711ecbe02cc468c200cea39`;
- job 5 was started with one visible `Start practice` click;
- detailed import evidence is in
  `QWEN35_LEARNED_STOP_REPAIR_UI_IMPORT_AUDIT.md`.

The browser session expired after the seventh example. Database verification
showed that examples 169–175 existed exactly once and that the visible textarea
still contained the eighth payload. After reconnecting, one save click created
example 176; no duplicate row was introduced.

## Training and resources

- incremental parent: champion adapter 1, never rejected adapter 3;
- rows: 32 = 8 new + 16 replay + 8 structural balancing copies;
- updates: 32;
- losses at updates 8/16/24/32: 0.914 / 0.881 / 1.193 / 1.140;
- peak physical/MLX training allocation reported by the guarded run: 15.706 GB,
  below the 17 GB hard ceiling;
- trainable parameters: 2.029M / 4,205.750M (0.048%);
- adapter weights SHA-256:
  `d40400326e1638aa9684712e538667efd95d2c65a8ee8041dd11e2f6e6aa4bb7`;
- train JSONL SHA-256:
  `447c9fb80177a7f3e69615f64f82c26fe6b69e689d8f05d8828b22f16c47d01d`;
- training configuration SHA-256:
  `c1ea06288f921b3b784419478731b9ca2712a56987c22be0808e033d2f54a549`;
- completion-preserving preprocess SHA-256:
  `db78be44abdd43efa13a034f9a06053689a94ffc189f52a8e17a5641fc4c9ec3`.

The preprocessor changed 10/32 rows. Every supervised completion was preserved;
the maximum original/prepared lengths were 3,603/1,149 tokens under the frozen
1,152-token limit.

## Gate measurements

| measurement | champion baseline | adapter 4 | result |
|---|---:|---:|---|
| whole-system score | 0.376894 | 0.808712 | pass |
| weights-only score | 0.369318 | 0.801136 | pass |
| wins / losses | — | 19 / 0 | pass |
| inner checks | 29 | 29 | preserved |
| general retention | 12/12 | 12/12 | preserved |

Both whole-system and weights-only lanes had mean delta +0.431818 over 44
locked tasks, zero negative deltas, and a 0% loss fraction. The catastrophic
per-task guard and the working-task guard both passed.

Fresh challenge behavior was exact 8/8. Every task 37–44 finalized through the
generic `learned_tool_stop` path, returned the required six-key JSON object,
copied the correct source value, and ignored its distractor. Tool prefixes and
domains had no overlap with examples 169–176.

The job-4 regression was also repaired. Task 19 still emitted the required
`read_dispatch_event` action after one prior lookup, because learned stopping is
not eligible until two prior assistant tool calls. This boundary contains no
domain, prompt, filename, task, entity, answer, or tool-name rule.

## Real-state transfer check

After promotion, the exact captured GovMachine round-17 request was replayed
through the live service:

- messages: 34;
- prior completed tool calls: 16;
- prompt tokens: 60,910;
- safety cap: 18, so hard recovery was intentionally not eligible;
- result: another valid `search` call with
  `{"keywords":"pregão eletrônico sessão sessão pública sessão pública pregão"}`;
- final answer: none.

The response is frozen at
`captures/learned_stop_round17_replay_response.json`. Its behavior proves that
the synthetic stop capability did not transfer to this materially different,
long real distribution. This negative result protects the claim against
overfitting: promotion was real on its frozen scope, but the overall
GovMachine objective is not reached.

## Next gate

Use only the already-consumed development PDF and captured requests to teach a
real long-state retrieve-to-synthesis transition through the visible UI. Lock
separate large-schema and long-history checks first. Do not run the exact
GovMachine harness, MEDIUM, DEEP, the retired PE07 source, or the second sealed
edital until a captured real state produces a parseable, manually source-audited
answer that is stronger than the development DeepSeek baseline.
