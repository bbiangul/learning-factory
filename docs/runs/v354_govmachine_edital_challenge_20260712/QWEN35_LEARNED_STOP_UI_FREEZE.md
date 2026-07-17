# Qwen 3.5 learned-stop UI campaign freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before importing any row or running any
candidate on this surface.

## Hypothesis

A tool-policy adapter can learn a domain-independent `continue retrieval` versus
`stop and synthesize` decision. When it signals stop after tool evidence exists,
the composition discards adapter prose and asks the frozen clean base to produce
the final answer with tools withheld. This is safer than exposing adapter prose
and more expressive than the prior call-only policy.

The hypothesis is falsified if the adapter does not improve fresh long-loop
finalization, if it weakens an already-working action, or if the clean-base
recovery does not preserve exact evidence values.

## Frozen implementation and configuration

- generic gateway SHA-256:
  `457119ee096a5a8906ee5b1b4f622e268ec887f342e00e6329776aa1529a66c4`;
- generic configuration layer SHA-256:
  `a3b335b3d703514923d338068ff64e0ffc8d59205e6d47d4f6a63fec2ee89b4e`;
- training/gate config SHA-256:
  `ebf0bca2b36b6f24b0abe36604f63a7c01977ebaa1a515de109c0bea93968214`;
- eventual serving config SHA-256:
  `bdffb1e297fd52cf69a3d14cde36481befb074fc1011b225c8262e18445c8f7b`;
- campaign descriptor SHA-256:
  `9aee10b8691416920dc18077847eef83ef1894c113912b4b7fc41f828c70837c`;
- pre-import database SHA-256:
  `de98d45a899325ef60007972034f37e029da1fc0e654c934f816ffd06130d43a`.

The generic composition changes contain no domain, filename, source hash,
GovMachine function name, edital field, or expected answer. Learned stop is
disabled by default. The explicit 18-call safety recovery is also disabled by
default and is not counted as learning.

## Frozen campaign construction

The descriptor contains eight training domains and eight held-out domains. Tool
prefixes, entities, metrics, values, decisions, and source references are
disjoint across the two splits. No GovMachine source or tool name occurs.

Each descriptor is expanded deterministically into one OpenAI-compatible object:

1. three functions named `list_<prefix>`, `search_<prefix>`, and
   `read_<prefix>`;
2. a system instruction requiring exactly the six descriptor keys, permitting
   only `VERIFIED_RECORD` evidence, and saying that a complete verified record
   ends retrieval even when aliases remain;
3. a user request for the descriptor entity;
4. twelve assistant/tool pairs: catalog, candidate search, partial read, six
   irrelevant searches, a complete verified read, and two empty searches whose
   output says unsearched aliases remain;
5. the correct final assistant JSON object, with the descriptor values and no
   tool call.

The complete verified record appears near the tail so completion-only training
can retain it under the frozen 1,152-token training limit. The earlier noise is
structural and case-generated; no answer value is inferred from a domain rule.

Challenges are saved first through the visible Practice importer as separate
challenges. Training rows are then saved through the same visible importer as
practice examples. The UI's normal Start practice control is clicked once.
Direct database insertion, manual adapter promotion, post-hoc interpolation,
and exact GovMachine execution are prohibited.

## Frozen gates

Promotion requires all normal controller gates plus:

- at least 5/8 exact fresh challenge gains attributable to learned stop;
- at least 7/8 fresh challenge finals after composition;
- no fresh challenge may substitute an unverified/distractor value;
- no existing task may lose more than the controller's fixed catastrophic
  threshold;
- inner guard must not regress;
- retention must remain 12/12;
- no parallel multi-call output may be exposed;
- MLX peak must remain at or below 17 GB.

Even if promoted, this campaign alone does not authorize an exact GovMachine
rerun. The promoted composition must first pass a captured long-state recovery
check and a manual evidence-fidelity audit.
