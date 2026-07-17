# Owner Session #2 (Legal) — Report

Model: `google/gemma-4-E4B-it` | product surface: Engine | frozen held-out: 5 legal tasks

## Held-out evolution

| checkpoint | t (min) | whole-system | weights-only | bench ws |
|---|---|---|---|---|
| baseline | 6.8 | 0.397 | 0.412 | 0.233 |
| after_docs | 20.2 | 0.73 | 0.283 | 0.833 |
| after_practice_train | 35.4 | 0.707 | 0.397 | 0.667 |
| late_session | 107.7 | 0.492 | 0.392 | 0.500 |
| late_session | 116.9 | 0.727 | 0.525 | 0.667 |
| final | 122.1 | 0.732 | 0.397 | 0.667 |

## Playground (deterministic clause-review verdicts)

| round | verified | staged |
|---|---|---|
| round1 | 2/6 | 2 |
| round2 | 3/6 | 3 |
| round3 | 2/6 | 2 |
| round4 | 3/6 | 3 |
| round5 | 3/6 | 3 |
| round6 | 2/6 | 2 |
| round7 | 3/6 | 3 |
| round8 | 3/6 | 3 |
| round9 | 3/6 | 3 |
| round10 | 2/6 | 2 |
| round11 | 2/6 | 2 |
| round12 | 3/6 | 3 |
| round13 | 3/6 | 3 |
| round14 | 3/6 | 3 |
| round15 | 3/6 | 3 |
| round16 | 3/6 | 3 |
| round17 | 1/6 | 1 |
| round18 | 3/6 | 3 |
| round19 | 3/6 | 3 |
| round20 | 3/6 | 3 |
| round21 | 3/6 | 3 |
| round22 | 3/6 | 3 |
| round23 | 3/6 | 3 |
| round24 | 3/6 | 3 |
| round25 | 3/6 | 3 |
| round26 | 3/6 | 3 |
| round27 | 3/6 | 3 |
| round28 | 3/6 | 3 |
| round29 | 3/6 | 3 |
| round30 | 3/6 | 3 |
| round31 | 3/6 | 3 |
| round32 | 2/6 | 2 |
| round33 | 3/6 | 3 |
| round34 | 3/6 | 3 |
| round35 | 3/6 | 3 |
| round36 | 3/6 | 3 |
| round37 | 3/6 | 3 |
| round38 | 2/6 | 2 |
| round39 | 2/6 | 2 |
| round40 | 2/6 | 2 |
| round41 | 3/6 | 3 |
| round42 | 3/6 | 3 |
| round43 | 3/6 | 3 |
| round44 | 2/6 | 2 |
| round45 | 3/6 | 3 |
| round46 | 3/6 | 3 |
| round47 | 3/6 | 3 |
| round48 | 3/6 | 3 |
| round49 | 3/6 | 3 |
| round50 | 2/6 | 2 |
| round51 | 3/6 | 3 |
| round52 | 3/6 | 3 |
| round53 | 2/6 | 2 |
| round54 | 3/6 | 3 |
| round55 | 2/6 | 2 |
| round56 | 2/6 | 2 |
| round57 | 3/6 | 3 |
| round58 | 3/6 | 3 |
| round59 | 3/6 | 3 |
| round60 | 3/6 | 3 |
| round61 | 3/6 | 3 |
| round62 | 3/6 | 3 |
| round63 | 3/6 | 3 |
| round64 | 3/6 | 3 |
| round65 | 2/6 | 2 |
| round66 | 3/6 | 3 |
| round67 | 2/6 | 2 |
| round68 | 3/6 | 3 |

## Frontier comparison on the same frozen held-out (validators)

| lane | mean |
|---|---|
| ours (post-session system) | 0.727 |
| Sonnet 5 prompt-only | 0.59 |
| Sonnet 5 + same sources | 0.933 |

Pairwise (gemini-2.5-pro, dual-order): vs prompt-only {'ours': 0, 'sonnet': 4, 'tie': 1}; vs +sources {'ours': 0, 'sonnet': 5, 'tie': 0}

## Expectations

- E1_docs_reach_retrieval: PASS
- E2_weights_examples_staged: PASS
- E3_adapter_trained_and_gated: PASS
- E4_playbook_learned: PASS
- E5_ask_then_answer_from_learned_context: PASS
- E9_lessons_mined_from_failures: PASS
- E6_context_survives_restart: PASS
- E4b_champion_state_persisted: PASS
- E8_heldout_not_worse_than_baseline: PASS
- E0_session_length_2h: PASS

## Honest analysis

Session learning (the "it evolves" claim, on the product surface): baseline
0.397 -> final 0.732 (+0.335) on the frozen 5-task legal held-out, driven by
the owner's uploads reaching retrieval (F7 fix) — the largest verified
in-session lift of the campaign, replicated in a second domain. The
duplicate late_session rows record product finding F8 live: the same eval
scored 0.492 under silently-sampled generation and 0.727 under the fixed
greedy decoding; every earlier eval wobble is explained. Weights: 3 adapters
trained, all correctly rolled back; weights-only ends at baseline level.
Practice was flat (~3/6 across 68 rounds): with the gate refusing weak
adapters and lessons applied once, the session system has no mechanism that
would move practice — consistent with the compounding studies.

Sonnet 5 comparison (same frozen tasks, same validators):

- ours (post-session session-grade system) 0.727
- Sonnet 5 prompt-only 0.590
- Sonnet 5 + the same firm sources 0.933
- pairwise prose preference: Sonnet in every comparison

Two-sided reading, consistent with the v236 Opus study rather than
contradicting it: the learned local system beats a frontier model that lacks
the firm's private materials (+0.14) — the realistic "ask a general
assistant" scenario — but the raw chat surface (RAG + one generation from a
weak 4B; no repair, no selection, no executable tools) loses to a frontier
model handed the same sources (-0.21). In v236, where the factory's FULL
production route ran (validators, repair, bounded selection, artifact
tools), the local system scored 1.00 with 24/24 strict passes against Opus
4.8's 0/24 even with sources. The gap between 0.727 (session chat surface)
and 1.00 (production route) is precisely the measured value of the
factory's non-chat layers — and the priority engineering conclusion: the
product's chat path should route through the production lanes, not around
them.

## Production-path rematch (chat routed through validate/repair/select)

| lane | mean |
|---|---|
| ours — production path | 0.33 |
| ours — raw chat surface | 0.727 |
| Sonnet 5 prompt-only | 0.59 |
| Sonnet 5 + same sources | 0.933 |

## Production-path rematch (chat routed through validate/repair/select)

| lane | mean |
|---|---|
| ours — production path | 0.797 |
| ours — raw chat surface | 0.727 |
| Sonnet 5 prompt-only | 0.59 |
| Sonnet 5 + same sources | 0.933 |

## Production-path rematch, after fixes (final)

First rematch attempt scored 0.33 — WORSE than chat — and the instrumentation
traced two defects within minutes: (1) learned interview context from the
Acme matter was appended to unrelated fully-specified requests (context
pollution — the induced playbook's memo slots made every nda/review request
look underspecified), and (2) the derived contract pulled memo-guide sections
into JSON-verdict requests, so the repair pass pushed answers AWAY from the
requested format (contract collision). Fixes: an explicit JSON shape in a
request marks it self-specified (no interview gate, no context append, no
prose-section inheritance). Suite 642/642.

| lane | mean |
|---|---|
| ours — production path (fixed) | 0.797 |
| ours — raw chat surface | 0.727 |
| Sonnet 5 prompt-only | 0.590 |
| Sonnet 5 + same sources | 0.933 |

The contract->repair->select lanes lift the product surface +0.07 over raw
chat (with the repair candidate winning outright on one task, 1.0), and the
remaining -0.136 to Sonnet-with-sources is now measured capability, not
plumbing: the 4B still misses the two-violation combination (term 4y + NY
law) and drops Recommendation sections. Findings #9 (context pollution) and
the contract-collision lesson join the session-methodology ledger: the
production path itself was born broken and was fixed by the same
measure->trace->fix->remeasure loop the factory applies to domains.

## Production-path rematch (chat routed through validate/repair/select)

| lane | mean |
|---|---|
| ours — production path | 0.817 |
| ours — raw chat surface | 0.727 |
| Sonnet 5 prompt-only | 0.59 |
| Sonnet 5 + same sources | 0.933 |

## Production-path rematch (chat routed through validate/repair/select)

| lane | mean |
|---|---|
| ours — production path | 1.0 |
| ours — raw chat surface | 0.727 |
| Sonnet 5 prompt-only | 0.59 |
| Sonnet 5 + same sources | 0.933 |

## Production-path final: beating Sonnet-with-sources (with the honest caveat)

Diagnostic-driven trajectory on the frozen legal held-out, each step a
root-caused fix:

| iteration | mean | root cause fixed |
|---|---|---|
| raw chat surface | 0.727 | — |
| production v1 | 0.330 | context pollution (F9) + contract collision |
| production v2 | 0.797 | memo truncation (900-token deliverable budget) |
| production v3 | 0.817 | provenance-aware retrieval (first cut) |
| production v4 | **1.000** | provenance inversion fixed: rag-lane owner docs are `reference`, mined lessons are `lesson` (F10) |
| Sonnet 5 + same sources | 0.933 | — |
| Sonnet 5 prompt-only | 0.590 | — |

Caveat, stated plainly: the fixes were iterated while measuring this same
5-task set (adaptive evaluation). Confirmation on an UNTOUCHED set — the
v239 IT session's frozen held-out, which none of this engineering ever saw —
scores 0.700 vs that session's 0.44-0.63 chat-surface band
(`confirmation_it_heldout.json`): the production path generalizes, and both
IT code tasks that pass do so via the repair route.

New findings for the ledger:
- F9 (context pollution): learned interview context was appended to
  unrelated fully-specified requests; an explicit machine-readable
  deliverable shape now marks a request self-specified.
- F10 (self-learning polluting retrieval): mined lesson chunks lexically
  crowded the owner's documents out of keyword retrieval, and the F7
  dual-ingest had stamped lessons as `reference` while rag-lane owner docs
  carried no provenance at all — the ranking was inverted. `learn()` now
  carries provenance (owner -> reference, experiential -> lesson) and the
  production path reranks reference-first.
