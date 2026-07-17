# Ternary Bonsai 27B isolated tool-policy campaign freeze

Frozen on 2026-07-14 after `BONSAI_BACKBONE_SCREEN_AUDIT.md` and before the
isolated Learning Factory service was started or any campaign optimizer update
ran.

## Hypothesis

The raw ternary 27B backbone is substantially better than raw Qwen3.5-4B on an
independent native-tool split (0.708333 versus 0.375000) and its exact weight
pack passed finite train/save/reload. It nevertheless scores zero across the 16
newer long-stop tasks because it continues searching instead of selecting the
required list/final action.

This campaign asks whether the same domain-neutral curriculum that produced
the accepted Qwen tool-policy lineage transfers to a stronger, independently
released backbone. It tests learning across unseen tool names, domains,
entities, values, and source references. It does not test edital competence.

## Frozen model and isolated state

- Model: `prism-ml/Ternary-Bonsai-27B-mlx-2bit`.
- Cached revision:
  `70f75f3ad081ab840a42f3304c02c27e7f89bfb7`.
- MLX/mlx-lm: 0.32.0 / 0.31.3.
- Isolated database:
  `backbone_campaign_bonsai_ternary27b_tool_policy/learning_factory.db`.
- Initial database SHA-256:
  `e44f490ec4934011c8364b7e36cdb0ce6d1a17d2c79ee61a184ba65b5cd9eb37`.
- Database integrity: `ok`.
- Initial counts: one workspace, 24 active training examples, 52 frozen task
  rows (50 active; withdrawn 45-46 remain inspectable but invalidated), 70
  inner checks, zero adapters, and zero jobs.

The source Qwen campaign and accepted adapter remain untouched.

## Frozen curriculum

Exactly these previously approved domain-neutral example IDs are active:

`1, 11, 21, 31, 40, 50, 60, 70, 71, 72, 101, 130, 144, 148, 151, 152, 169, 170, 171, 172, 173, 174, 175, 176`.

They are the accepted Qwen champion lineage, chosen before this model was run.
They contain no H1/H2 prompt, value, locator, source text, answer, GovMachine
application condition, or sealed-edital content.

Structural action balancing adds eight training repetitions using immutable
IDs `71, 72, 148, 151, 71, 72, 148, 151`. The resulting 32 rows contain:

- 8 plain lessons;
- 12 final-answer trajectories;
- 6 initial tool-call trajectories;
- 6 continuation tool-call trajectories.

Repetitions are not new lineage and cannot be reported as new user examples.

## Tokenizer preflight

The exact 27B tokenizer and production completion-preserving preprocessor were
run before training:

- rows: 32;
- changed rows: 10;
- maximum original/prepared length: 3,603 / 1,149 tokens;
- supervised completion range: 18-408 tokens;
- every final assistant target and tool-call structure preserved;
- no row exceeds the 1,152-token cap.

## Frozen optimizer and serving policy

- one complete presentation of all 32 balanced rows;
- 32 updates, batch size 1, AdamW, learning rate `1e-5`, weight decay 0.01;
- LoRA rank/scale 8/16, four tail layers, dropout 0.05;
- completion-only loss and gradient checkpointing;
- MLX compilation disabled, 0.5 GiB cache limit, 18 GiB independent physical
  footprint watchdog;
- `tool_policy_only` composition: requests without offered tools use the clean
  27B base; adapter output is accepted only for structurally valid calls to
  offered functions;
- generic learned-stop eligibility only after at least two prior assistant
  tool calls; no domain, task, prompt, answer, or tool-name condition.

Frozen artifacts at the first UI start:

- config SHA-256:
  `d01fcdb044d0cd59c6a9a0fabb63a75d920bbabcf0d5e3f30728019f79d61d5d`;
- controller SHA-256:
  `a1a83fe5407b81b368d36355004d9a10e8198e1b97d9136af02ef56a6e2de31d`;
- trainer SHA-256:
  `241e3a829781571ce500e2ba5204b465520f547f3179b9af396e724f995cf5ba`;
- gateway SHA-256:
  `5a48e50c5c86d4121a1762d667d6272844f2444ab9e1951e37b453e87ae3c695`.

### Attempt 1 safety stop and retry amendment

UI job 1 completed the frozen baseline, 70-case inner suite, and 12-case
retention measurement, then entered training. The independent watchdog stopped
the trainer before its first eight-update report when physical footprint
reached 18.5 GiB, above the frozen 18.0 GiB ceiling. The subprocess exited 70,
the job failed at progress 0.34, no adapter was registered or promoted, and
system memory recovered to 55% free. This is retained as safety evidence and is
not scored as a learning result.

Before any retry optimizer update, the only campaign parameter changed is
`max_train_length`, from 1,152 to 1,024 tokens. The memory ceiling, curriculum,
row selection/order, optimizer, rank, layers, evaluator, tasks, and decision
rules remain unchanged. An exact reconstruction from the untouched database
using the production tokenizer, structural balancer, and completion-preserving
preprocessor found:

- the same 24 source IDs and eight balancing copies in the same 32-row order;
- 32/32 rows valid at 1,024 tokens, with 10 structurally compacted;
- maximum original/prepared length 3,603 / 1,016 tokens;
- supervised completion range 18-408 tokens, all targets preserved;
- minimum retained pre-target content 107 characters;
- 896 tokens was explicitly rejected because one 408-token target could not be
  preserved.

The retry must be started from the visible UI as a new job. It may count only
if the 18 GiB watchdog does not fire. The amended config SHA-256 is
`4db18049e8eee70ed7a07f8000951d4123b89d38a59e1b7381b4bb823980b15d`;
the original first-start hash above remains the provenance for job 1.

### Attempt 2 safety stop and tail-depth preflight

UI job 2 repeated the full baseline, inner, and retention measurements from a
fresh service start, then used the amended 1,024-token rows. It also stopped
safely before its first eight-update report: physical footprint reached 18.8
GiB against the unchanged 18.0 GiB ceiling. The job failed at progress 0.34,
no adapter was registered or promoted, and memory recovered. This disproves
the hypothesis that sequence length was the dominant allocation.

Before another UI job, two diagnostic-only runs used job 2's exact generated
32-row dataset, rank 8, 1,024 tokens, and the same 18 GiB watchdog:

- two tail layers stopped at 18.3 GiB before the first two-update report;
- one tail layer completed eight updates, with finite losses
  `1.557, 2.655, 0.955, 0.854` at reports 2/4/6/8 and an MLX peak of
  10.963 GB;
- the saved one-layer diagnostic contained 14 finite, nonzero tensors and
  868,352 values; SHA-256
  `f591562d945c4de4c89f138a46a04c9eec8f6c314b7edc773bf9d317350754ca`.

Diagnostic adapters are outside the database and cannot be promoted or used
for scoring. Based on this direct memory ablation, the only additional UI retry
change is `mlx_lora_layers: 4 -> 1`. Rank, scale, 32-update full presentation,
curriculum, row order, 1,024-token completion preservation, optimizer,
watchdog, evaluators, and decision rules remain unchanged. The final amended
config SHA-256 is
`d5439e250985a72e1ecad9ae7861706c222cfcc5a6c1eb5b90c1a5d473dec156`.

## Frozen baseline

The no-adapter base on the current 50 active tasks is:

- weights-only: 0.388333;
- retention: 12/12;
- tasks 29-44: 0/16 exact;
- H1 tasks 47-52: mean 0.0, 0/6 exact.

The current accepted Qwen champion remains 0.705 weights-only. Beating the raw
Qwen base is not enough to replace it.

## Run and decision rules

Start exactly once through the visible Learning Factory **Start practice**
button. The normal controller remains final; no score or rubric is changed
after the click.

For a result to count as successful tool-policy transfer, all must hold:

1. normal whole-system and weights-only promotion gates pass;
2. at least four exact improvements occur across tasks 29-44, covering at
   least four unseen task IDs;
3. no native-tool task regresses;
4. inner checks do not regress and ordinary retention remains 12/12;
5. adapter weights are finite and a fresh reload matches the evaluated
   artifact;
6. raw-answer audit confirms gains are valid offered tool calls or grounded
   finals, not a parser artifact, constant tool position, or leaked training
   identifier;
7. H1 output has no material semantic regression or newly fabricated evidence.

A controller deployment that misses the stronger rule is retained only as a
product result; it does not establish the research hypothesis.

### Pre-start configuration correction

The first service preflight stopped during Pydantic validation, before engine
startup, model load, job creation, or optimizer execution: the descriptive
`model.quantization` field accepts `auto`, `4bit`, `bf16`, or `none`, not the
literal label `2bit`. MLX reads the actual two-bit format from the model's
frozen `config.json`, so the field was corrected from `2bit` to `auto`. No
runtime, curriculum, selection, optimizer, evaluator, or gate changed. The
final config hash above includes this pre-start correction.

Even a fully successful campaign does not authorize the exact GovMachine
harness unless the separate H1 gate also reaches mean at least 0.75, at least
two H1 wins, zero material H1 regressions, retention 12/12, clean lineage, and
grounded outputs. MEDIUM and DEEP remain downstream of SIMPLE. H2 and the
sealed final edital remain unopened under every outcome.
