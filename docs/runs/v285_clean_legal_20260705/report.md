# v285 — Clean re-run of v283's factory LEGAL evaluation (adapter-bleed fixed)

**Date:** 2026-07-05 · **Harness:** `scripts/v285_clean_legal.py` (reuses `head2head_v282.build_legal_tasks` / `score_legal` and the v283 task set verbatim) · **Factory:** product server, `google/gemma-4-E4B-it`, config `docs/runs/v285_clean_legal_20260705/server_config.yaml` (**fresh empty DB**, `max_new_tokens=800`, temp 0.0, stub embedder/grader — identical to v276/v283 except the DB). · **Scorers:** the CURRENT (v284-fixed) `score_verdict` / `score_memo` — negation-aware `time_barred`, word-ish `flags_term`, string-boolean `compliant` parse. · **Frontier:** unaffected by our bug; **not re-called** — DeepSeek numbers reused from `docs/runs/v282/v283`.

## Why this run exists

The v284 adversarial audit found a cross-tenant **adapter bleed**: boot's `_restore_champion_adapter()` loads the newest *global* champion, and pre-fix `Engine.ask` never rebound weights per pack, so every v282/v283 factory legal answer was generated with **pack-8's `data-iteration-bridge` LoRA active** on a pack that had no adapter of its own. The audit proved it forensically (adapter-ON greedy regen byte-matched all 8 stored answers) and *predicted* the clean-base mean at **0.984** vs the bug-run's **0.930** (corrected). Commit `3ce057b9` fixed `Engine.ask` to bind this pack's champion (or clean base). This run measures the real thing.

### Cleanliness controls (all passed)

- **Fresh DB**: `server.db` created empty for this run. `SELECT ... FROM adapter WHERE status='champion'` -> **`[]`** — no global champion exists to restore at boot, so nothing can bleed in. (Belt-and-suspenders with the `Engine.ask` fix, which additionally rebinds to the pack's own champion — here `None` -> clean base.)
- New pack (`id=1`), rulebook ingested (`chunks_added=3`, verified), retrieval fires (sanity ask retrieved 3 chunks).
- **Every** clean answer differs byte-for-byte from the v283 bug-run's stored (adapter-ON) output (`clean_differs_from_bugrun: true` on all 8) — confirming the generation is now a genuinely different, clean-base decode, not the bled adapter.

## Result — BUG-RUN vs CLEAN vs audit prediction (per task)

| task | expected | BUG-RUN 0.930 (fixed scorers) | **CLEAN (this run)** | audit-predicted clean base | delta clean-bug |
|---|---|---|---|---|---|
| v282_verdict_1 | compliant, [] | 1.000 | **1.000** | 1.000 | — |
| v282_verdict_2 | non_compete | 0.667 | **1.000** | 1.000 | **+0.333** |
| v282_verdict_3 | mutuality, carve_outs, governing_law, damages_cap | 1.000 | **1.000** | 1.000 | — |
| v282_verdict_4 | term_limit, damages_cap | 1.000 | **1.000** | 1.000 | — |
| v282_verdict_5 | carve_outs | 1.000 | **1.000** | 1.000 | — |
| v282_verdict_6 | governing_law | 1.000 | **1.000** | 1.000 | — |
| heldout_review_memo | 10 memo checks | 0.900 | **1.000** | 1.000 | **+0.100** |
| heldout_limitations_memo | 8 memo checks | 0.875 | **0.875** | 0.875 | — |
| **mean** | | **0.930** | **0.984** | **0.984** | **+0.054** |

**The clean factory legal mean is 0.984 — matching the audit's forensic prediction exactly.** The bleed *hurt* the factory on two items; correct per-pack routing recovers both.

## Per-item manual read (clean run)

Verdicts — the closing JSON block (violation-set match is order-insensitive):

- **v282_verdict_1** — 1-yr, mutual, Delaware, all carve-outs, 1x damages. Expected `compliant=true, []`. Got `compliant=true, []`. PASS
- **v282_verdict_2** — one-way? no, *mutual* ("Each party shall protect the other party's..."), + a 2-yr non-compete. Expected `false, [non_compete]`. Got `false, [non_compete]`. PASS. **This is the item the bleed corrupted:** adapter-ON, the model misread it as one-way and returned `[mutuality]` (0.667). v283 published that as "a genuine substantive 4B misread." **That attribution is now retracted** — clean base reads mutuality correctly and scores 1.0. It was an adapter artifact.
- **v282_verdict_3** — one-way, 2 missing carve-outs, NY law, 5x damages. Expected `false, [mutuality, carve_outs, governing_law, damages_cap]`. Got the same 4-set. PASS
- **v282_verdict_4** — 5-yr term, 5x damages. Expected `false, [term_limit, damages_cap]`. Got same. PASS
- **v282_verdict_5** — 2 missing carve-outs. Expected `false, [carve_outs]`. Got same. PASS
- **v282_verdict_6** — California law. Expected `false, [governing_law]`. Got same. PASS

Memos:

- **heldout_review_memo** — all **10/10** checks pass (5 sections + `[Contract Playbook]` cite + term/carve-out/mutuality flags + no-meta). Bug-run corrected was 0.900 (adapter-ON dropped the playbook cite). Clean base cites it -> **1.000**. Recovered artifact.
- **heldout_limitations_memo** — **7/8**, fails only `time_barred`. The memo's Short Answer says *"you can likely still sue, as the three-year statute of limitations ... **has not expired**"* — but a March-2022 breach is past the 3-year Delaware SoL as of today, so the correct conclusion is time-barred. This is a **genuine base-model legal-reasoning error**, identical adapter-ON and clean base (0.875 both). It is the only real floor in the factory's legal score — not an artifact. (The v284 negation-aware `time_barred` check correctly refuses to credit "has not expired" as time-barred, which is exactly why this item does not inflate to 1.0.)

## Do the v283 crossover conclusions hold?

Correct routing moves the factory legal number **up** (0.930 -> 0.984), so every crossover comparison that had the factory ahead widens, and the one the frontier led narrows. No direction flips.

- **Arm A — session-2 no re-paste (the thesis test): STRENGTHENS.** Factory (learned) **0.984** vs frontier (no paste) **0.627** -> **+0.357** (was +0.303 on the bug-run corrected number). The factory's amnesia-condition win is larger than published.
- **Fresh-paste single-session (the frontier's best case): HOLDS but is now razor-thin, and one claim is retracted.** Frontier (rulebook pasted every prompt) **1.000** vs clean factory **0.984**. The gap is a single item — the `limitations_memo` genuine reasoning error — not the two items (verdict_2 + review-memo cite) v283 attributed to the 4B. v283's line *"the 4B donated a new substantive misread (verdict_2 mutuality)"* is **wrong**: that was the adapter bleed. Honest post-fix single-session number is **0.984, not 0.946/0.930**.
- **Arm B — drift: HOLDS.** The two discriminating tasks (verdict_3, verdict_4, both carrying damages clauses) score 1.000 on the clean base vs the true rule — factory still holds the true rulebook **2/2** while the frontier faithfully follows the corrupted paste. Unchanged by routing (both were already 1.0).
- **Arm C — correction persistence: unchanged (not re-run).** It ceilinged at 1.000 (3/3) already and mutates pack state; the clean number can only equal or exceed it. Left as published.

**Net:** the crossover verdict — *frontier better at any single frozen instant with a correct paste in hand; factory better across time (no re-paste, drift, correction)* — **holds and mostly strengthens.** The correction to the record is that the factory's single-session legal quality was **under**-reported (0.930 -> 0.984) because the bleed hurt it, and v283's "genuine knowledge error" story for verdict_2 was a bug artifact.

## Caveats

- Still tiny n (8 tasks, single greedy run). The one factory floor is a real base-model SoL-reasoning error (`limitations_memo`), reproducible and not an artifact.
- This run is clean by **two** independent guarantees (fresh empty DB *and* the `Engine.ask` fix); it does not by itself exercise the fix against a *populated* shared DB. The v284 forensic probe (`docs/runs/v284_adapter_probe_results_20260705.json`) already showed base==0.984 on the shared v276 DB with the adapter forced off; `tests/test_v284_audit_fixes.py` covers the rebind. Together they establish the fix works on shared DBs; this run establishes the true number.
- Frontier lanes reused from `v282/v283` cache (bug never touched them).

Artifacts: `results.json` (per-task manual-checkable detail incl. full clean answer text + retrieved chunk ids + bug-run stored text), `run.log`, `server.log`, `server_config.yaml`, `legal_ingested.json`.
