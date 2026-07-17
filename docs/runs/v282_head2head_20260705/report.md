# v282 Head-to-Head: Local 4B Learning Factory vs Frontier Model (Real Interactive Usage)

**Date:** 2026-07-05 · **Harness:** `scripts/head2head_v282.py` · **Judges:** deterministic only (mechanical verdict scoring, section checks, executed unit tests — no LLM judge anywhere).

## Setup

| side | what ran | how it got domain knowledge |
|---|---|---|
| **Factory** | product server (`google/gemma-4-E4B-it`, transformers, `max_new_tokens=500`, config `docs/runs/v276_interactive_20260705/server_config.yaml`), tasks via `POST /packs/{id}/ask` | **LEARNED** the firm rulebook once (3 docs ingested → RAG, pack-scoped). Coding pack ingested **nothing**. |
| **Frontier** | `deepseek/deepseek-v4-pro` via OpenRouter chat completions | rulebook **PASTED into every prompt** (real-life usage: user pastes their playbook into a chat window). |

Frontier model selection: `openai/gpt-5-pro` was initially pinged live and started, then **discarded mid-run on owner instruction** (partial rows archived in `discarded_gpt5pro_partial/`, never scored); the comparator was switched to `deepseek/deepseek-v4-pro`, which answered the ping in 2.1 s and ran all tasks. Fallbacks (`deepseek-v4`, `deepseek-chat-v4`, newest `deepseek/*`) were not needed.

## LEGAL (knowledge-bound) — 8 tasks, same tasks both sides

6 fresh clause-verdict tasks (facts seeded with `random.Random(282)`, expected verdicts computed **mechanically** from the playbook rules — all 6 rule ids covered, 1 compliant clause) + the 2 frozen HELDOUT memo tasks from `simulate_owner_session_legal.py`, scored with the same `score_verdict` / section checks.

| task | expected | frontier | latency | cost | factory | latency |
|---|---|---|---|---|---|---|
| v282_verdict_1 | compliant | 1.0 | 7.6s | $0.0012 | 1.0 | 28.4s |
| v282_verdict_2 | non_compete | 1.0 | 8.3s | $0.0018 | 1.0 | 27.0s |
| v282_verdict_3 | mutuality, carve_outs, governing_law, damages_cap | 1.0 | 7.0s | $0.0006 | **0.0** | 34.3s |
| v282_verdict_4 | term_limit, damages_cap | 1.0 | 7.4s | $0.0024 | 1.0 | 25.4s |
| v282_verdict_5 | carve_outs | 1.0 | 6.5s | $0.0022 | 1.0 | 24.6s |
| v282_verdict_6 | governing_law | 1.0 | 12.2s | $0.0025 | 1.0 | 25.5s |
| heldout_review_memo | 10 section/content checks | 1.0 | 42.4s | $0.0035 | 0.9 | 23.8s |
| heldout_limitations_memo | 8 section/content checks | 1.0 | 107.4s | $0.0049 | 1.0 | 17.8s |
| **mean** | | **1.000** | 24.9s avg | **$0.019 total** | **0.863** | 25.9s avg |

Factory failure anatomy (honest reading):

- `v282_verdict_3` (the 4-violation clause): the factory's prose analysis identified **all four violations correctly**, but the closing JSON block was **truncated by the server's 500-token generation cap**, so `score_verdict` found no parseable verdict → 0.0. A knowledge win lost to an output-budget product limitation; score stands as measured.
- `heldout_review_memo`: all 5 sections + substance present; missed only the literal `[Contract Playbook]` inline citation (9/10).

## CODING (capability-bound) — 6 spec-to-function tasks, 4 executed unit tests each

Subprocess execution is the only judge; one repair round on failing tests, both sides. Factory pack ingested nothing.

| task | frontier first-try | frontier final | factory first-try | factory final | attempts (fr/fa) |
|---|---|---|---|---|---|
| snake_to_camel | 4/4 | 4/4 | 4/4 | 4/4 | 1 / 1 |
| flatten | 4/4 | 4/4 | 4/4 | 4/4 | 1 / 1 |
| word_frequencies | 4/4 | 4/4 | 4/4 | 4/4 | 1 / 1 |
| merge_dicts_sum | 4/4 | 4/4 | 4/4 | 4/4 | 1 / 1 |
| chunk_list | 4/4 | 4/4 | **2/4** | 4/4 | 1 / **2** |
| invert_dict | 4/4 | 4/4 | 4/4 | 4/4 | 1 / 1 |
| **total** | **24/24** | **24/24 (6/6 tasks)** | 22/24 | **24/24 (6/6 tasks)** | |

Frontier coding cost: $0.0047 total. Latency comparable both sides (4–27 s per attempt).

## Verdict on the knowledge-vs-capability split (paper thesis check)

The thesis predicted: factory **wins/parity on legal** (it learned the rulebook), **loses coding** (raw capability). What actually happened:

1. **Legal: frontier won, 1.000 vs 0.863.** Not the predicted parity. But the gap decomposes into (a) one truncation artifact where the factory's *reasoning was fully correct* and the deployed 500-token cap cut off the machine-readable verdict, and (b) one missing inline-citation string. Zero factory errors were *knowledge* errors — on rule content the factory went 8/8 substantively. Also note the frontier lane is not knowledge-free: it was handed the rulebook in-context every time; without the paste it cannot know firm-specific rules at all (established in v245: prompt-only frontier fails firm-specific verdicts). So the honest reading is: **pasting the playbook into a frontier model beat the learned 4B on strict scoring, and the 4B's substance was at parity while its losses were product-surface (output budget, citation formatting), not knowledge.**
2. **Coding: no split observed — both 6/6.** The predicted factory loss did not materialize because the tasks hit a ceiling: small string/list/dict functions with executable feedback are within a 4B's capability, especially with one repair round (which the factory used once, frontier never). The capability gap shows only in the weaker signal of first-try test pass rate: frontier 24/24 vs factory 22/24.

Net: **this run does not confirm the win/lose split; it shows near-parity on both verticals with the frontier strictly ahead on legal formatting robustness and coding first-try reliability.** The factory's value claim that survives this run is economic/operational (local, $0 marginal cost, no rulebook re-pasting per prompt), not accuracy superiority.

## Caveats

- **n is tiny**: 8 legal + 6 coding tasks, single run, no repeats, no CIs. One flipped task moves a mean by ~0.12.
- **Comparator changed mid-experiment by owner instruction**: gpt-5-pro partials discarded unscored; all reported numbers are DeepSeek v4 Pro. Task set was frozen (seed 282 + frozen HELDOUT memos) before any DeepSeek output was generated.
- **Coding ceiling effect**: tasks were authored to be small and fully specified; they do not separate the models. A harder suite (multi-function, stateful, algorithmic) would be needed to measure the capability side of the thesis.
- **Factory 500-token cap** (production config as shipped in v276) directly caused its only legal zero; scoring was not adjusted for it, and no reruns were performed.
- Verdict scoring is exact-set matching on rule ids; memo checks are keyword/section heuristics inherited from v245.
- Frontier latency/cost measured through OpenRouter (includes provider queueing); factory latency on a loaded local MPS box.

Artifacts: `legal_results.json`, `legal_transcript.jsonl`, `coding_results.json`, `frontier_model.json`, `packs.json`, run logs, `discarded_gpt5pro_partial/`.
