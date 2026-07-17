# QAT backbone reassessment and isolated campaign freeze

## Why the previous branch stopped

Round 28 activated the precommitted stop for continued LoRA updates on
`mlx-community/gemma-4-e4b-it-4bit`. The model learned individual generic
state transitions, but repeated updates could not compose first-call,
continuation, and exact-final behavior without destroying established tasks.
Promotion gates remain fixed and no failed locked-task answer enters training.

## Current model check

Gemma 4 does have local quantizations. Google publishes official QAT checkpoints
for E2B, E4B, 12B, 26B A4B, and 31B; Google describes QAT as learning to
compensate for low-bit precision loss. MLX Community publishes uniform and
mixed-precision MLX conversions. Sources:

- <https://ai.google.dev/gemma/docs/core>
- <https://huggingface.co/collections/mlx-community/gemma-4-qat>
- <https://huggingface.co/collections/mlx-community/gemma-4>

The recent Step models do not currently provide a cleaner local training path.
STEP3-VL-10B is the lightweight 10B release and officially documents
Transformers, vLLM, and SGLang serving; the latest Step 3.7 Flash is about 200B
total parameters and targets production agents. Neither is a stock MLX QLoRA
drop-in for this Mac campaign. Sources:

- <https://huggingface.co/stepfun-ai/Step3-VL-10B>
- <https://huggingface.co/stepfun-ai/models>
- <https://platform.stepfun.com/>

## Read-only base screen

Both E4B models were evaluated with no adapter on the same 41 locked development
tasks and 12 ordinary retention probes. No database row was changed.

| Model | Weights-only | Retention | Material task changes vs PTQ |
|---|---:|---:|---|
| Existing uniform PTQ E4B | 0.109756 | 11/12 | reference |
| Uniform QAT-derived E4B | 0.121951 | 11/12 | tasks 29/33 +0.5; task 37 -0.5 |

Artifacts:

- `backbone_screen/current_ptq_e4b.json` SHA-256
  `04c06aa5aa052ae1c9c70795a376c3d9056ffaa2990b5edd64bcb3b156bf4c75`
- `backbone_screen/qat_uniform_e4b.json` SHA-256
  `f87a9e6d36244f4316e1610204ac805e683eaab9eff5b891501fea6d92a7ccb0`

The QAT gain is positive but not decisive. It earns one isolated learning test;
it does not replace adapter 10 or authorize a GovMachine run.

## Isolated QAT campaign freeze

The original PTQ database and champion remain untouched. A consistent database
copy was created at
`backbone_campaign_qat/learning_factory.db`, then its adapter/job history was
cleared. It retains one workspace, 147 unique owner-approved examples, and all
41 locked tasks. Initial SHA-256:
`908840248402f5b25318ac259f4eacb3bc2fc30808a0dd69dbcf077153764a30`.

The first QAT practice attempt is frozen as follows:

- model: `mlx-community/gemma-4-E4B-it-qat-4bit`;
- visible Learning Factory UI on the isolated service;
- no prior adapter and no sealed source;
- deterministic bounded seed: 64 of 147 approved examples;
- structural composition: 30 plain rows, 8 initial tool calls, 9 continuation
  calls, and 17 final answers;
- tool targets/finals: 17/17, with no balancing copies;
- two epochs, 128 updates, `7.5e-6`, rank 16, 2,048-token cap, completion-only
  loss;
- every existing aggregate, matched-task, catastrophic-regression, inner, and
  ordinary-retention gate remains unchanged.

Selected immutable IDs:

`1,3,6,8,11,13,15,18,20,22,25,27,30,32,34,37,39,41,44,46,49,51,53,56,58,60,63,70,71,72,76,77,79,85,87,92,96,97,99,101,104,109,113,114,116,118,124,128,129,130,132,133,136,137,139,140,141,142,144,145,147,148,151,152`.

If this first adapter fails, it is rolled back and QAT does not receive a
hyperparameter retry on this development surface. If it safely promotes, later
rounds may consume the pending examples through bounded continuation and replay.
The exact GovMachine harness remains forbidden until a promoted QAT candidate
also passes manual raw-output audit. The second sealed edital remains unread.

## Campaign outcome

The first adapter failed categorically. Training reported NaN loss and every
serialized adapter value was non-finite (13,828,096/13,828,096 values across
224/224 tensors). Candidate evaluation was aborted after the invalid artifact
ran for more than 18 minutes; no candidate score was manufactured from it. The
adapter is rolled back, the isolated database has no champion, and this QAT
branch is closed under the frozen rule above. Full evidence and the product
repairs triggered by the run are in `QAT_PRACTICE_ROUND_1_AUDIT.md`.

Later tokenizer-level replay diagnosed the NaN as zero-supervision right
truncation in the MLX completion-only path (6 prompts exceeded the 2,048-token
cap before their targets). This run therefore rejects the artifact, not the
trainability of the QAT backbone. QAT is not retried because the corrected Qwen
3.5 base screen is materially stronger; see the audit for exact offsets.
