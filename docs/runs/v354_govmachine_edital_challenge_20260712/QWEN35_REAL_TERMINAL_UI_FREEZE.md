# Qwen 3.5 real-distribution terminal lesson freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before practice job 6.

## Purpose and claim boundary

Teach the generic learned tool policy to transition from a materially long real
tool history to a complete structured final answer, and allow a separately
gated adapter final to carry learned synthesis corrections. This campaign uses
only the already-consumed development edital. It can prove development-state
transfer and system mechanics; it cannot prove unseen-edital generalization.
Only the untouched second sealed edital can provide that later proof.

The retired PE07 source and the second sealed edital were not accessed.

## Frozen source and answer

- allowed source PDF SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- corrected 46-field terminal target:
  `dev_simple_corrected_terminal.json`;
- target SHA-256:
  `0608f9b8b75b58a3ce19f9511e9f53dc36e4c5dcb37b422a9ddae63ac288b687`;
- compact target length: 3,191 characters / 980 Qwen tokens;
- source validation basis: `DEEPSEEK_DEV_SIMPLE_SOURCE_AUDIT.md` and
  `QWEN35_LONG_CONTEXT_TERMINATION_DIAGNOSTIC.md`.

The target preserves the exact 46-field SIMPLE contract and corrects the
decision-critical baseline defects: technical atestados are required; no
certification is invented; two ungrouped item records coexist with the literal
global-price criterion; execution is not single-location; the service is not
classified as dedicated labor; URL/UASG sentinels remain empty; source snippets
are literal; and the 12-month/decennial-extension term is present.

## Challenge locked before lesson

Challenge 45 was saved first through the visible Learning Factory UI:

- frozen request state: 36 pre-target messages, 17 prior assistant tool calls;
- capture SHA-256:
  `6755960d50739f3bb62df8788cd19b99a896649c723e167d233994d3b475d499`;
- canonical UI payload SHA-256:
  `9b574d2babd3ef83eaf1cfe40b345c3e44c4eb7ef057a07bc8494f3e554a8461`;
- target: the corrected terminal object above;
- locked: yes;
- created at: `2026-07-14 14:04:04` UTC in the database.

This state is later than and byte-distinct from the lesson state. It is a
development transfer check, not an independent source holdout: both states
derive from the same allowed PDF and share the terminal answer.

## Lesson saved second

Training example 177 was then saved once through the visible UI:

- frozen request state: 34 pre-target messages, 16 prior assistant tool calls;
- capture SHA-256:
  `4e7af79320fa4d66acfa7714d4f4b8da2ac7f9d390eb2cd8dc7bd5a2747f304c`;
- canonical UI payload SHA-256:
  `3f381c5c69fd74062d14ea610ea7c0df818c99b853e01547107aa88d92a8ad07`;
- saved input/tool-history sizes: 19,527 / 193,485 characters;
- target size: 3,191 characters;
- created at: `2026-07-14 14:05:23` UTC in the database;
- approved by: user (the UI's checked-sequence path).

The target is the only supervised assistant turn. Earlier messages remain
context. At 2,048 training tokens the completion-preserving preprocessor keeps
all 984 templated completion tokens plus about 1,061 prompt tokens and the two
most recent tool-result pairs; the full 61k-token trace itself is never silently
right-truncated through the answer.

## Generic infrastructure change

The default composition still discards adapter prose and asks the clean base to
finalize. A new opt-in setting,
`learned_tool_stop_return_adapter_final`, lets a deployment return the adapter's
normal final response only after the same structural learned-stop boundary is
met. It is disabled by default, contains no domain/tool/prompt/filename rules,
and leaves hard-budget recovery on the clean frozen base.

The development config explicitly enables this mode and raises only its
training sequence limit from 1,152 to 2,048, which the earlier guarded memory
pilot covered. The 17 GB physical-footprint watchdog, compilation disablement,
batch size one, four LoRA layers, completion-only loss, 32-update ceiling, and
incremental-from-champion rule remain unchanged.

- config SHA-256:
  `c3297e8f26a2fd6c096ec176c9a5ded7856c90a88f01547a2a4b4af02b5ba4ac`;
- gateway SHA-256:
  `5a48e50c5c86d4121a1762d667d6272844f2444ab9e1951e37b453e87ae3c695`;
- focused tests: 91 passed.

## Pre-job state

- challenge count before import: 44; after challenge lock: 45;
- maximum example ID before import: 176; lesson ID: 177;
- champion: adapter 4;
- pre-import database snapshot SHA-256:
  `8b3ef15b6e387b72a62e5da4acd2e45c506f96dabd25dc28862492c687c88579`.

## Promotion and benchmark gates

Practice may promote only if the existing aggregate, per-task, weights-only,
retention, and working-task guards pass, including challenge 45. A promotion is
still not permission to run the exact GovMachine harness. Before that run, the
promoted candidate must be replayed on the captured real state, return a
parseable SIMPLE object without another tool call, and pass a manual source
audit that is stronger than the development DeepSeek answer.
