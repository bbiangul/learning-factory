# H1 round 14 two-tail capacity freeze

Frozen before starting Learning Factory practice on 2026-07-14.

## Question

Round 13 proved that one trainable tail layer changed a few atomic procurement
fields but produced zero exact taught records at every saved checkpoint. Round
14 tests one variable only: whether two trainable tail layers can represent the
same approved atomic curriculum more faithfully under the existing 13 GB
physical-memory stop.

This is a capacity test, not another curriculum search.

## Fixed cohort and selector preflight

- New examples: exactly `202-213`, the same 12 V3 atomic lessons used once in
  round 13.
- The generic least-attempted selector has 52 pending examples: 40 at one
  attempt and 12 at two attempts. Its one-retry rule selects exactly `202-213`
  because they are the latest rejected cohort in the lowest-attempt bucket.
- Replay IDs: exactly `1, 40, 70, 71, 72, 144, 171, 176`.
- Expected balanced training batch: 33 rows: 12 new, 8 replay, 13 structural
  action copies.
- No lesson is re-imported, duplicated, rewritten, or chosen using H1 output.

The V3 curriculum definition remains frozen in
`MULTIDOC_CURRICULUM_V3_ATOMIC_FREEZE.md`. Its content digest is
`546f072e1a4a80c875929ab31005020aa426ce0fe3b134d489c37fc7d30c00d0`.

## Frozen configuration

- Base: `mlx-community/Qwen3.5-4B-MLX-4bit`.
- Parent: current champion `pack1-adapter4`.
- LoRA rank/scale/dropout: 8 / 16 / 0.05.
- LoRA insertion layers: 4.
- **Trainable tail layers: 2** (the only capacity change).
- Updates: 96; batch size 1; learning rate `1e-5`; completion-only loss.
- Maximum training length: **1,024** (memory-safety compensation).
- Physical-memory stop: 13 GB; it must not be raised during this run.
- Config: `configs/govmachine_challenge_qwen35_capacity.yaml`, SHA-256
  `8c4df862c9bd6811c9f4aeeb623e97ea335f04a60a734cd28efa7df1b1c7ae13`.
- Controller SHA-256:
  `a1a83fe5407b81b368d36355004d9a10e8198e1b97d9136af02ef56a6e2de31d`.

## Completion-preservation preflight

The exact frozen 33-row round-13 training file was reprocessed at candidate
caps without training:

- 1,024: all 33 rows valid; 3 long replay prompts shortened; maximum prepared
  length 1,016; minimum supervised completion 18 tokens.
- 896 and 768: one row cannot retain its full 408-token completion and is
  therefore rejected by the safety preprocessor.

The 1,024 cap is the smallest tested safe cap. No supervised final assistant
action is shortened or removed.

## Decision rules

The promotion decision remains the ordinary fail-closed product gate. The
independent H1 gate remains stricter:

1. mean H1 score at least 0.75;
2. at least two H1 wins;
3. zero material H1 regressions;
4. ordinary retention 12/12;
5. no H1 training contamination and grounded outputs retained.

The exact GovMachine SIMPLE harness is forbidden unless every H1 rule passes.
MEDIUM and DEEP remain downstream of SIMPLE. No checkpoint will be selected by
H1 or by inspecting the sealed edital.

## Resource rule

An independent sampler will record parent, child, and combined RSS during
training. If the 13 GB guard trips, round 14 ends as a safe capacity failure;
the memory limit will not be relaxed and the candidate will not be salvaged.
