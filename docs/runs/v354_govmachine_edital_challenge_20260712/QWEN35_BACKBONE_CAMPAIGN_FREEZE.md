# Qwen 3.5 4B backbone screen and isolated campaign freeze

## Qualification result

`mlx-community/Qwen3.5-4B-MLX-4bit` was evaluated with no adapter on the exact
same 41 locked development tasks and 12 ordinary retention probes as both Gemma
4 backbones. The database was read only and its SHA-256 remained
`be2654cb25a253733c1d0967d62e12c03675165c9b11ba995341b4bb1339a700`.

| Backbone | Weights-only | Ordinary retention | Elapsed |
|---|---:|---:|---:|
| Gemma 4 E4B uniform PTQ | 0.109756 | 11/12 | 201.319 s |
| Gemma 4 E4B uniform QAT-derived | 0.121951 | 11/12 | 423.984 s |
| Qwen 3.5 4B MLX 4-bit | **0.223577** | **12/12** | 122.677 s |

The final Qwen screen is
`backbone_screen/qwen35_4b_mlx4bit.json`, SHA-256
`d4e5765a9f70eaad270499818bb86eabd24eef43f46b45a8ecfdf1eef172843e`.
Relative to Gemma PTQ, Qwen preserved every scored success and improved tasks
1, 5, 7, 13, 15, 16, 20, 21, 22, 24, and 33. It therefore qualifies for one
isolated learning campaign; it does not yet qualify for GovMachine execution.

## Harness portability evidence

The first completed Qwen screen scored 0.101626 and is preserved as
`backbone_screen/qwen35_4b_mlx4bit_pre_xml_parser.json`, SHA-256
`68962448b80049789830fdc9b67fea62aa18836264eac6e798ba351af5d1880f`.
It produced empty parsed responses on Qwen's otherwise-valid tool calls because
the gateway understood JSON and Gemma envelopes but not the XML-like function
grammar declared by Qwen's own tokenizer template.

The repair is protocol-only and generic:

- parse `<function=...>` and `<parameter=...>` fields inside a standard
  `<tool_call>` envelope;
- decode parameter bodies as JSON when valid and otherwise retain them as text;
- normalize OpenAI JSON-string `function.arguments` to mappings before any
  compatible tokenizer template renders prior tool calls;
- request `enable_thinking=False` when a tokenizer supports that optional
  switch, with a capability fallback when it does not.

No task prompt, expected argument, tool name, document term, or GovMachine
branch appears in the repair. After it, Qwen recovered all five previously lost
trajectory tasks and gained one additional trajectory item. The relevant
gateway, trainer, evaluator, and controller tests pass (43 focused tests).

## Isolated campaign

The source production evaluation database and adapter 10 remain untouched. A
SQLite-consistent copy was created at
`backbone_campaign_qwen35/learning_factory.db`, then adapter rows, job rows, and
all 28 inherited score-history points were cleared in one transaction. It has:

- 1 workspace;
- 147 unique approved training examples;
- 41 locked development tasks;
- 0 adapters, 0 jobs, and 0 score-history points.

Initial SHA-256:
`4eb37b3c775f1d0b98996c086a0f2de488d6ce3632598af5816d7ee719de7f97`.

The one authorized fresh practice attempt is frozen as follows:

- visible Learning Factory UI on an isolated local service;
- checkpoint revision `32f3e8ecf65426fc3306969496342d504bfa13f3`;
- deterministic `fresh_bounded` selection of the same 64 rows used for the QAT
  comparison;
- 30 plain rows, 8 initial tool calls, 9 continuation calls, and 17 final
  answers;
- 17 tool targets and 17 final targets, with no balancing copies;
- two epochs, 128 updates, MLX's standard LoRA learning rate `1e-5`, rank 16,
  2,048-token cap, and completion-only loss;
- finite-weight validation before registration or evaluation;
- every existing aggregate, working-task, catastrophic-regression, inner, and
  ordinary-retention gate unchanged.

Selected immutable example IDs:

`1,3,6,8,11,13,15,18,20,22,25,27,30,32,34,37,39,41,44,46,49,51,53,56,58,60,63,70,71,72,76,77,79,85,87,92,96,97,99,101,104,109,113,114,116,118,124,128,129,130,132,133,136,137,139,140,141,142,144,145,147,148,151,152`.

If the run produces non-finite weights, aggregate regression, a working-task
catastrophe, or no genuine independent-check gain, the candidate is rolled back
and this development-surface attempt closes. A finite safe promotion must still
pass manual raw-output audit before the exact GovMachine harness is authorized.
The second sealed edital remains unread.

## Invalid preflight attempt and completion-preserving repair

The first process started from this freeze was stopped before adapter
serialization when MLX printed its overlength warning. Tokenizer replay proved
that rows 46–51 had prompt offsets beyond 2,048 (up to 14,102 tokens), so MLX's
right truncation would remove every supervised target token from all six rows.
That interrupted state is preserved under
`backbone_campaign_qwen35_truncation_bug/`: job 1 is failed, no adapter row was
registered, and the unprocessed training JSONL has SHA-256
`257b7a22f3db3911ed0acddf06e579635e4c627b51bb4996600a912493b10b81`.
It is a harness failure, not a model attempt or a gate result.

The generic MLX preprocessing repair uses the active checkpoint tokenizer
before launching the trainer. For an unsafe row it:

1. keeps every tool name and argument-schema structure while removing verbose
   schema prose;
2. shortens only text in messages before the final assistant target, retaining
   head and tail context plus all message/tool-call structure;
3. re-renders with the real chat template until the complete row fits;
4. fails closed unless the entire final completion remains supervised;
5. writes a per-row preprocessing audit alongside the adapter.

On the exact 64 frozen Qwen rows, only rows 46–51 change. Their prepared totals
are 2,042; 1,720; 1,450; 1,472; 1,448; and 1,452 tokens, and their preserved
completion targets contain 61, 63, 112, 126, 111, and 113 tokens. All 64 rows
pass the cap and positive-supervision assertions. The focused
trainer/gateway/controller/gate suite passes 44 tests.

A fresh database was then recreated at the original isolated path with the same
SHA-256
`4eb37b3c775f1d0b98996c086a0f2de488d6ce3632598af5816d7ee719de7f97`.
The visible UI started the first valid learning attempt from that clean state;
the corpus selection and all promotion gates remain unchanged.

## Resource incident and guarded retry

The first completion-preserving worker was manually stopped after variable
sequence shapes drove the process to roughly 73 GiB with a peak near 118 GiB.
No checkpoint was serialized, no adapter was registered, and no candidate was
evaluated or promoted. Controlled real-backbone A/B pilots isolated retained
`mx.compile` graphs as the dominant multiplier: on the same 16 mixed-length
updates, compilation raised the MLX peak from 11.267 to 20.708 GB and the
macOS physical footprint from 12.592 to 25.216 GB. See
`MLX_MEMORY_RETENTION_AUDIT.md`.

The authorized retry remains the same scientific campaign—same checkpoint,
64 immutable example IDs, 41 locked tasks, inner suite, retention probes,
scorers, and promotion gates—but uses a fresh isolated database under
`backbone_campaign_qwen35_safe/` and generic resource controls:

- MLX training compilation disabled to avoid concrete-shape graph retention;
- four LoRA layers, rank 16, and two epochs;
- tokenizer-aware 1,536-token completion-preserving cap;
- 18 GiB macOS physical-footprint watchdog (initially 16 GiB; see below);
- eight-step reporting and sixteen-step diagnostic checkpoints.

The initial guarded database SHA-256 was
`39821132274808ba5a15b6efba0e17723bcb0d7fd4f7d62ace6333569b57864d`.
The first UI job on it failed closed after the expensive baseline but before
launching MLX because the original compactor could not fit one 1,584-token
minimum trajectory at the 1,536 cap. No weights existed. A generic second
compaction pass now keeps all offered tool names, retains complete schemas for
tools referenced in the trajectory, and reduces only schemas of unused tools
to valid empty-object parameters. Tokenizer replay over all frozen rows passes:
six rows change, the largest prepared row is 1,512 tokens, and all six final
targets remain complete with 61, 63, 112, 126, 111, and 113 supervised tokens.
UI job 2 was the first guarded model attempt. It reached 16 finite updates
(loss reports 0.960 and 2.232; MLX peak 11.284 GB), saved a finite 4,058,112-
value checkpoint, then the independent watchdog stopped it when macOS physical
footprint reached 16.2 GiB against the initial 16 GiB ceiling. Exit status 70
prevented registration and evaluation. This proves the guard, but the margin
was too tight for rank 16. Its artifacts are preserved as
`pack1-adapter1_job2_memory_trip/`, including checkpoint SHA-256
`5f8fe023874b0fdde25bce885297682c11431f1db0cc0a9a0b735e8e16a5616e`.

The retry ceiling is narrowly raised to 18 GiB. That remains below 38% of this
48 GiB machine and far below the stopped unguarded process. Compilation stays
disabled and no partial checkpoint is resumed or treated as learned. UI job 3
is the first attempt allowed to complete all 128 frozen updates.

UI job 3 showed that rank 16 remained too close to the ceiling: it reproduced
the same deterministic finite step-16 checkpoint, then stopped at 19.2 GiB.
Two bounded rank-8 pilots established that the remaining multiplier was a
longer sequence encountered after step 16, not retained compiled graphs:
at the 1,536-token cap active MLX memory rose from 11.3 to 16.8 GB by step 20.
Both watchdog exits were non-promotable and no candidate evaluation ran.

The final resource configuration therefore reduces the source of memory rather
than raising the ceiling: rank 8, four layers, a 1,152-token cap, and the strict
16 GiB watchdog. Tokenizer replay proves all 64 rows fit. Seven rows change;
57 remain byte-equivalent after rendering. The preprocessor preserves every
final completion (including the longest 408-token target), keeps all tool names
and schemas of referenced tools, retains the two most recent complete
call/result pairs, and removes only complete older pairs. No tool result is
orphaned. UI job 4 is the first final-config attempt.

## Final guarded run and campaign closure

Job 4 saved a finite update-16 checkpoint but crossed the 16 GiB watchdog by a
rounding margin before it could continue. Its adapter was not registered. The
single narrow retry raised only the physical-footprint ceiling to 17 GiB and
was started through the visible UI as job 5. It completed all 128 updates with
MLX peak memory stable at 15.720 GB, proving that concrete-shape compile-cache
retention no longer accumulated across the corpus.

Job 5 improved the whole-system aggregate from 0.408537 to 0.412232 and the
weights-only aggregate from 0.223577 to 0.251663 while preserving 12/12
ordinary probes. It was nevertheless rolled back: both score gates had six
wins and six losses, inner checks did not improve, and whole-system tasks 8,
13, 20, and 27 crossed the catastrophic-drop boundary. The exact GovMachine
harness was not run.

Post-job diagnostic evaluation of non-promotable checkpoints identified a
strong but still rejected update-16 point: whole system 0.432927, weights only
0.266260, inner 35 versus 29, and retention 12/12. Its only automated safety
failure was task 13's literal-keyword score; manual inspection found the
requested meaning in a cleaner JSON response. The frozen rubric remains
unchanged and no manual override was used. This campaign is closed. See
`QWEN35_SAFE_JOB5_CHECKPOINT_AUDIT.md` for hashes, raw-failure interpretation,
and the separately labeled early-stopping follow-up hypothesis.
