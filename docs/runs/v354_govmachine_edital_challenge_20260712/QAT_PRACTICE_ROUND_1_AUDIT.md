# Isolated Gemma 4 QAT practice round 1 audit

## Verdict

Rejected before promotion. The visible Learning Factory UI successfully started
the frozen practice job, but MLX training reported `Train loss nan` at both
recorded checkpoints (updates 64 and 128). The serialized adapter is wholly
non-finite: all 224 tensors and all 13,828,096 values contain NaN or infinity.
It is not a model-quality candidate and no candidate score is claimed.

The production PTQ champion, its database, and the exact GovMachine harness were
not touched. No sealed edital was opened.

## Frozen run

- backbone: `mlx-community/gemma-4-E4B-it-qat-4bit`;
- isolated database and registry under `backbone_campaign_qat/`;
- started through the visible UI on `127.0.0.1:8743`;
- training mode: `fresh_bounded`;
- 64 deterministic owner-approved examples, 2 epochs, 128 updates;
- 30 plain answers, 8 initial tool calls, 9 continuation calls, 17 final
  answers;
- 17 tool-call targets and 17 final-answer targets, with no balancing copies;
- learning rate `7.5e-6`, rank 16, maximum length 2,048, completion-only loss;
- no prior adapter and no sealed material.

The exact selected IDs remain frozen in
`QAT_BACKBONE_REASSESSMENT.md` and in the adapter training lineage.

## Artifact evidence

| Artifact | SHA-256 |
|---|---|
| training JSONL | `fc71a2510bd90a7ed5b258a7b79dcd6b25bd83a91501b433f4c34e99271c9eb9` |
| invalid adapter | `1989a581869e33f49ebef06fe04abc1b9670c935644ad01d86327b3398a73bbd` |
| campaign config | `e10ef6ade30d770e233451e6de2464eea52441ab8926b7c1e9c333cedec91f69` |
| generated MLX config | `bb306c22fe5bd48b78d08386351a7476b2fc5dd883f5bfd1c67420bc79703177` |
| adapter config | `569fa28725ab9723b1f79568ab0e11752386543487295ca85d96ea3655cef28b` |

The live implementation at job start trusted a successful trainer subprocess
exit and therefore began candidate evaluation. Non-finite outputs can fail to
emit a stop token, so the invalid evaluation ran longer than the valid baseline.
After more than 18 minutes of candidate scoring, it was aborted: the tensor
audit already made promotion mathematically impossible, and continuing would
only spend compute on invalid values.

Before intervention, the database was backed up byte-for-byte to
`backbone_campaign_qat/learning_factory_before_invalid_eval_abort.db`, SHA-256
`fdeb7f1978282bee8809bc7e00f73661b535b70055decd8a370d41d627825a06`.
That snapshot preserves job 1 as `running` and adapter 1 as `candidate`. The
working isolated database then recorded job 1 as failed, adapter 1 as
`rolled_back`, the categorical finite-weight counts, and
`candidate_evaluation: aborted`. It contains no champion.

## Product repairs caused by the UI run

1. `MLXTrainer` now validates every safetensors value immediately after the
   training subprocess. Empty, NaN, or infinite adapters fail before
   registration, evaluation, or promotion. Focused trainer/controller/gate
   tests pass (32 tests at implementation time).
2. Single-round practice status is now recoverable from the server after a
   reload or workspace switch. Practice and Progress show the active or latest
   job instead of losing the background work from view. The complete API suite
   passes (39 tests).
3. The MLX chat renderer now requests `enable_thinking=False` through a generic
   tokenizer capability fallback. This keeps answer-format training and
   evaluation aligned for compatible backbones without any checkpoint or
   domain-name branch.
4. The initial isolated copy accidentally retained 28 PTQ score-history points
   even though adapter and job rows were cleared. The raw snapshot preserves
   that fact. The working isolated database history was reset to `[]`; future
   isolated campaigns must clear adapter rows, job rows, and score history as
   one operation.

## Branch decision

The precommitted stop remains active: the invalid QAT run gets no learning-rate
or seed retry on this development surface. At this point in the chronology the
next authorized action was a read-only, no-adapter screen of a different small
backbone. The later diagnosis below corrects the causal interpretation of the
NaN. Exact GovMachine analysis remains forbidden until a candidate learns,
passes all gates, and survives raw output audit.

## Later root-cause diagnosis

The subsequent Qwen portability work identified the concrete source of this
NaN, and it is a Learning Factory/MLX preprocessing bug rather than evidence
that QAT weights are intrinsically untrainable. `mlx-lm` computes the prompt
mask before right-truncating an overlength chat sequence. When the prompt alone
exceeds 2,048 tokens, the truncated row contains zero supervised completion
tokens and the loss divides by zero.

Replaying the tokenizer math over this exact frozen QAT JSONL found 6 unsafe
rows—the same rows 46 through 51 later found in the Qwen corpus. Their Gemma
prompt offsets were 13,936; 13,361; 3,122; 3,130; 3,121; and 3,124 tokens, all
beyond the 2,048 cap. Thus the all-NaN artifact is fully explained by
zero-supervision truncation. The finite-weight guard remains necessary, but the
pipeline now also prevents the cause by compacting verbose tool schemas and
shortening only pre-target text with the actual tokenizer while preserving the
complete final assistant target.

The QAT branch is still not retried: Qwen 3.5 4B subsequently doubled the QAT
no-adapter score and retained 12/12 ordinary probes. The corrected conclusion is
"QAT attempt invalid due to harness truncation," not "QAT cannot learn."
