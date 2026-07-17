# v284 Adversarial Audit of the v282 Head-to-Head and v283 Crossover

**Date:** 2026-07-05 · **Auditor:** independent adversarial pass (goal: BREAK the
results before believing them) · **Subjects:** `docs/runs/v282_head2head_20260705/`,
`docs/runs/v283_crossover_20260705/` · **Companion:** full item-by-item manual
adjudication in `docs/runs/v284_manual_ledger.md` (all 82 stored answers read and
hand-judged, none skipped).

## Verdict summary (headline claims)

| claim | verdict | corrected value |
|---|---|---|
| v283 cap-fixed factory legal **0.946** (vs frontier fresh-paste 1.000) | **CORRECTED** | **0.930** — scorer false positive on heldout_limitations_memo (memo's core conclusion was wrong, scored 1.0); direction unchanged, factory still loses fresh-paste |
| v283 arm A frontier no-repaste **0.640** (vs factory 0.946) | **CORRECTED** | **0.627 vs 0.930** — one false positive each side; gap ≈ unchanged (+0.303), claim direction CONFIRMED |
| v283 arm B drift: frontier followed corrupted rule **2/2**, factory true rule **2/2** | **CONFIRMED** | hand-verified from rationales ("5x … within the 6x cap" both discriminating tasks) |
| v283 arm C correction: factory **1.000** vs frontier **0.889** | **CONFIRMED** | frontier's verdict_1 JSON contradicts its own rationale; factory 3/3 incl. both flips and the control |
| v283 coding: frontier **30/30** vs factory **25/30** | **CONFIRMED** | every stored attempt re-executed; reference suite re-validated 30/30; factory parse_duration hard-0 verified genuine (code truncated, not an extractor artifact) |
| v282 legal frontier **1.000** vs factory **0.863** | **CORRECTED** | **1.000 vs 0.847** — same memo false positive |
| v282 coding both **24/24** | **CONFIRMED** | re-executed |

**Worst finding (setup, not scoring):** the factory server answered ALL v282/v283
tasks with another tenant's LoRA active — the pack-8 `data-iteration-bridge`
adapter (v277x, CSV tool-operation corpus) — because `Engine` boot restores the
newest GLOBAL champion and `/packs/{id}/ask` never rebinds weights per pack
(F14 was fixed for `chat_as` but not for `ask`). Forensically proven: greedy
regeneration with the adapter ON byte-matches all 8 stored phase-1 answers; the
clean base does not. The adapter's corpus is fully disjoint from the eval tasks
(no leakage-inflation), and the measured direction of the bleed **hurt** the
factory: on the clean base, verdict_2's mutuality phantom disappears (0.667 →
1.0) and the review memo's cite-format miss disappears (0.9 → 1.0) — the
intended-design cap-fixed legal mean is **0.984**, not 0.930. The published
factory numbers are therefore *conservative*, but the reports' system
description ("google/gemma-4-E4B-it" + pack RAG) did not match the system
actually measured, and v283's "genuine knowledge-side factory error" narrative
for verdict_2 is mis-attributed — it was manufactured by this bug. Bug fixed +
tested; results files untouched; see §3.1.

---

## 1. Scoring validity

### 1.1 Independent re-derivation (automated)

Re-ran the deterministic scorers from raw stored text for every item
(`score_verdict`/`score_memo` re-imported, coding tests re-executed in fresh
subprocesses), plus recomputation of every mean/summary/latency/cost aggregate:

- **0 discrepancies in 82 items** between stored scores and re-derived scores.
- Task determinism: `build_legal_tasks()` (seed 282) regenerates facts/expected
  identical to those frozen in `legal_results.json`; expected verdicts re-derived
  independently from the playbook rules match all 8.
- Arm B `expected_corrupted` and `discriminates` flags recomputed — match
  (exactly verdict_3 and verdict_4 discriminate, both 5x-damages clauses).
- Arm C `expected_after_correction` recomputed — match (flip / relief / control).
- v283 reference solutions re-executed: 30/30.
- Every latency/cost cell in both reports re-derived from the JSONs: all match
  (v282 frontier $0.019 legal + $0.0047 coding; v283 total $0.0541; factory
  latencies incl. the one 278s repair).

### 1.2 Manual adjudication (all 82 items)

Full ledger: `docs/runs/v284_manual_ledger.md`. Manual reading disagreed with
the automated score on **4 of 82 items** — all four keyword-scorer FALSE
POSITIVES (three inflating the factory, one inflating the frontier):

1. **heldout_limitations_memo, factory (v282 item 15; v283 phase1 item 23; arm A
   reuse item 39): scored 1.0, substantively WRONG.** The memo concludes *"Yes,
   we can likely still sue, as the three-year statute of limitations has not
   expired"* — breach March 2022 + 3 years = March 2025, run date July 2026: the
   claim IS time-barred (the v282 frontier said so and scored 1.0 on merit). The
   `time_barred` check passed on the substring `"expired"` inside **"has not
   expired"**. The v283 regeneration adds a *"March 2020"* hallucination and an
   *"18-day rescission"* misstatement (statute card: 14-day). Corrected per-check
   score: **0.875** each.
2. **heldout_review_memo, arm A frontier (item 36): scored 0.7, corrected 0.6.**
   `flags_term` passed via the bare digit "3" in list numbering; the memo never
   flags the five-year term as a violation (it had no rulebook — that is the
   arm's point, but the score must not credit it).

False-negative hunt (scored down but substantively right): the only candidate is
v282 factory verdict_3 (0.0 with a fully correct prose analysis, JSON truncated
by the 500-token cap) — already disclosed prominently in the v282 report and
confirmed by the v283 cap fix (0.0 → 1.0). Protocol scores the machine-readable
verdict; kept as measured. The 0.9 memo scores for citing `[Playbook]` instead
of the guide-mandated `[Contract Playbook]` are strict-but-per-the-guide; kept.
Also noted (kept, favors the frontier): arm A partial credit gives the frontier
1/3–2/3 for *wrong* verdicts with well-formed JSON, and item 38's hedged
limitations memo got borderline keyword credit (0.75) — so 0.640/0.627 arm-A
frontier is, if anything, generous.

### 1.3 Corrected score tables

**v282 legal (8 tasks):** frontier **1.000** (unchanged); factory **0.863 →
0.847** (limitations memo 1.0→0.875).

**v283 phase 1 / cap-fixed factory:** **0.946 → 0.930**. Cap-fix conclusion
stands: verdict_3 0.0→1.0 with only the token budget changed.

**v283 arm A (no re-paste):**

| task | frontier (corrected) | factory (corrected) |
|---|---|---|
| verdict_1 | 0.333 | 1.0 |
| verdict_2 | 0.667 | 0.667 |
| verdict_3–6 | 0.667 each | 1.0 each |
| review memo | **0.6** (was 0.7) | 0.9 |
| limitations memo | 0.75 | **0.875** (was 1.0) |
| **mean** | **0.627** | **0.930** |

Factory advantage +0.303 (was +0.306). **Claim direction confirmed.**

**Arm B / arm C / coding:** no changes (see ledger); arm B means_vs_true 0.889
(frontier) vs 0.945 (factory) reproduce, and the 2/2-vs-2/2 discriminating-task
result is hand-confirmed from the rationales. Arm C 0.889 vs 1.000 reproduces.
Coding: v282 24/24 both sides; v283 30/30 (6/6, all first-try) vs 25/30 (5/6).

### 1.4 Scorer weaknesses that did NOT bite (noted for future suites)

- `score_verdict` gives 1/3 for any parseable JSON verdict — by design
  (partial credit), disclosed; binarizing would *widen* factory wins in arm A.
- `bool(payload.get("compliant"))` treated a string `"false"` as `True` —
  latent; no stored answer used string booleans. Fixed + tested anyway.
- v282 coding suite: factory's `snake_to_camel` uses `.capitalize()`
  (lowercases word tails — spec deviation no test covers); `merge_dicts_sum`
  via `get(k, 0)` would crash on non-numeric one-sided values (untested).
  Both sides benefited equally from the weak suite; the harder v283 suite is
  the operative capability evidence.

## 2. Fairness

- **Same tasks verbatim:** `legal_transcript.jsonl` texts byte-match
  `legal_results.json` (8/8); both sides receive `task["prompt"]` identically;
  the frontier additionally gets the rulebook (the experiment's design).
- **Rulebook pasted FULLY:** the whole three-doc rulebook is 1,390 chars;
  OpenRouter `prompt_tokens` forensics: v282 legal ≈ 378–473 (task+rulebook),
  arm A 143 (no rulebook ✓), arm B 485 (corrupted book ✓), arm C 553
  (book + correction turns ✓). No truncation anywhere.
- **Repair round:** exactly one, both sides, same `coding_side()` code path,
  same extractor, same subprocess judge. Symmetric.
- **Drift arm:** `corrupted_rulebook()` asserts the target line occurs exactly
  once and replaces `2x → 6x`; re-verified — the corrupted paste differs from
  the true paste by that single line only.
- **Correction arm:** frontier got paste + correction + task in ONE live
  context (its best case, as disclosed); factory got one `/correct` then bare
  asks. The factory's arm-C asks came AFTER the `/correct` (server log order:
  8 phase-1 asks → `/correct` → 3 asks), and arms A/B factory rows were
  generated BEFORE the mutation — no cross-arm contamination.
- **Latency:** both sides wall-clock around the request in the same harness.
  Factory on a loaded local box vs OpenRouter queueing — disclosed in both
  reports.
- **Asymmetries that favor the FRONTIER (all disclosed or benign):**
  completion budget 8,000 tokens vs factory 500/800; frontier ran at provider
  default temperature vs factory 0.0. Asymmetry that favors nobody but
  handicaps the factory: the product's ask template wraps coding specs in
  `QUESTION: … Answer using only the context; cite sources as [n]. CONTEXT:`
  with an EMPTY context (pack 15 has zero chunks) — the factory's coding runs
  carry an irrelevant citation instruction the frontier doesn't. The factory's
  coding loss is therefore partly product-surface, consistent with the reports'
  own framing; it does not undermine the frontier-wins-coding claim.
- **Comparator switch (gpt-5-pro → DeepSeek):** audited for comparator-shopping.
  The discarded gpt-5-pro partials score **1.0 and 1.0** (the only two tasks it
  ran, latencies 216–259s) — it was ahead when discarded, and its replacement
  also scored 1.000 on legal. Not score-shopping; consistent with the
  latency/owner-instruction account. Partials were never merged (verified:
  final rows all `deepseek/deepseek-v4-pro`; the 2 extra `/packs/14/ask` lines
  in the v282 server log are the partial run's factory asks, discarded).
- **Task freezing:** legal tasks are a pure function of seed 282 (re-generated
  bit-identical today) and the two frozen v245 memos; the coding suite was
  validated against reference solutions before any model ran
  (`reference_solutions.json`, re-verified 30/30).

## 3. Leakage / overfit

### 3.1 THE finding: cross-tenant adapter active during all factory answers

The v276 server DB (`docs/runs/v276_interactive_20260705/server.db`) contains
one champion adapter: `data-iteration-bridge` (pack 8 `dana-bridged`, path
`docs/runs/v277x_bridge_data_iteration_20260706/adapter`, 36 MB LoRA). At boot,
`Engine._restore_champion_adapter()` loads the newest **global** champion
(any pack), and `engine.ask()` — the `/packs/{id}/ask` path both runs used —
scoped retrieval per pack (F29) but **never rebound the weights** per pack
(`chat_as` does, F14; `ask` did not). So every v282/v283 factory answer was
generated by gemma-4-E4B **+ the Dana CSV tool-operation LoRA**.

Forensic proof (greedy decode, exact stored retrieval context, adapter ON vs
OFF — `v284 adapter probe`):

| task (v283 phase-1 context) | stored == adapter-ON regen | score adapter-ON | score clean base |
|---|---|---|---|
| verdict_1 | yes (byte-identical) | 1.0 | 1.0 |
| verdict_2 | yes | **0.667** | **1.0** |
| verdict_3 | yes | 1.0 | 1.0 |
| verdict_4 | yes | 1.0 | 1.0 |
| verdict_5 | yes | 1.0 | 1.0 |
| verdict_6 | yes | 1.0 | 1.0 |
| review memo | yes | 0.9 | **1.0** (base also emits the literal "[Contract Playbook]" cite) |
| limitations memo | yes | 0.875 | 0.875 (base memo is wrong the same way) |
| **legal mean** | **8/8 byte-identical** | **0.930** | **0.984** |
| parse_duration attempt-1 (coding) | no (long-generation regen differs) | tests: **0/5** | tests: **0/5** |

(Scores in this table use the FIXED memo checks of §1.2, hence limitations memo
0.875. The coding row did not reproduce byte-identically — near-cap generations
are less stable — but both adapter-ON and clean-base regenerations still fail
0/5, so the factory's coding hard-0 does not hinge on the adapter bug.)

Consequences, stated precisely:

- **Not eval leakage:** the bridge corpus (250 examples, venue-pricing CSV
  tool-operation) contains zero legal or coding-eval content (grepped: no
  Delaware/NDA/playbook/carve-out/memo terms, none of the 12 function names).
  Nothing about the eval tasks was in ANY weights the factory ran.
- **The bleed hurt the factory where measured:** the v283 report's one
  "genuine knowledge-side factory error" (verdict_2 mutuality phantom,
  1.0 → 0.667 after the cap fix) is REPRODUCED with the adapter ON and
  ABSENT on the clean base. The published factory legal numbers are a floor,
  not an inflated ceiling, w.r.t. this bug.
- **The reports' system description was wrong:** "factory = product server
  (google/gemma-4-E4B-it) + pack-scoped RAG" should have read "+ an unrelated
  tenant's champion LoRA globally active". v283's arm claims survive; the
  attribution "the 4B re-reasoned with the longer budget" for verdict_2 does
  not — the correct attribution is the tenant-isolation bug.
- **Fix:** `Engine.ask` now binds the requesting pack's champion (or clean
  base) around generation, holding the model lock, exactly like `chat_as`
  (`src/learning_core/engine.py`); regression tests
  `tests/test_v284_audit_fixes.py::test_ask_does_not_use_other_packs_champion_adapter`
  et al. Results files were NOT altered.

### 3.2 Training-corpus disjointness (RAG + weights)

- **This server never trained on legal or coding:** pack 14 has exactly 4
  chunks (the 3 rulebook docs + the arm-C `owner_correction`), pack 15 has 0
  chunks, and `adapter_training_example` has **zero rows** for packs 14/15.
  The only weights delta ever active was the (disjoint) bridge LoRA above.
- **All repo corpora grepped** against the eval surface (v256, v261a, v265,
  v269, v272b, v277x, v280 `corpus*.jsonl`; probes: each eval clause head, both
  memo prompts, all 12 coding function names, clause template sentences,
  playbook heading, `zorp`, `veck`):
  - v265 (real-legal internalization) shares the **memo prompt scaffold**
    ("Write the client review memo for this NDA excerpt, following the firm
    memo guide:") and the `VERDICT_INSTRUCTION` JSON-block scaffold, with
    **different clause bodies** (its 40 memo rows use other clauses; the v245
    heldout clause text, the March-2022 limitations question, and the v282
    seed-282 clause template sentences — "Each party shall protect…",
    "The Recipient alone shall keep…" — do NOT appear). Irrelevant to v282/v283
    anyway: no v265 adapter exists on this server.
  - v256's `veck` and v271's `zorp` are synthetic-operator tokens from other
    experiments; neither appears in product source nor in anything the server
    ran.
  - v277x (the ACTIVE adapter's corpus), v272b, v280, v269: no hits at all.
- **Seed-282 verdict tasks:** generated by a fresh renderer (`render_clause`)
  whose sentence templates differ from both the v245 PRACTICE/HELDOUT phrasings
  and the v265 corpus phrasings; expected verdicts computed mechanically.
  Clean.

### 3.3 v245 HELDOUT reuse — designer-adaptation risk (real, bounded)

The 2 memo tasks are reused from v245's frozen HELDOUT, which has been the
recurring checkpoint metric across v245→v283 development. Nothing in the
product was trained on them **on this server**, but the PRODUCT (prompt
templates, correction pinning, memo-format behaviors) and the CHECKS
co-evolved with these tasks for weeks — scores on them are plausibly
optimistic for both sides (both sides got the same two tasks, and the frontier
beat the factory on one of them, so no factory-favorable bias direction is
evident). The 6 verdict tasks are fresh. **Contamination status: verdicts
clean; memo tasks "development-familiar", not trained-on.** Future runs should
swap in freshly authored memo tasks.

## 4. Codebase overfit check

Grepped `src/learning_core/` for: eval task ids, `v282/v283`, seed `282`,
`delaware`, `NDA`, `non_compete`, `carve`, `governing law`, `liquidated`,
`term_limit`, `memo guide`, `statute card`, `question presented`, all 12 coding
function names, `zorp`, `veck`, and eval-aware branching:

- **No hits.** Every `playbook` reference in product source is the generic
  knowledge-gap-playbook feature (`knowledge_gap_playbook` table/API), not the
  legal playbook. `gdpval.py`'s "verdict" strings are the generic rubric judge.
- The F39 confidentiality markers and F27/F30 compute-word lists in
  `production.py` were checked against every eval prompt: `computational_request`
  fires on none of the legal or coding prompts (no compute word + no inline
  table), so no eval answer took a special code path.
- The only product-source defect relevant to these evals is the §3.1 adapter
  binding bug — now fixed.

## 5. Changes made (never touching stored results)

| file | change |
|---|---|
| `scripts/simulate_owner_session_legal.py` | `time_barred` check negation-aware (`concludes_time_barred`); `flags_term` no longer credits bare digit "3" (`flags_term_limit`); `score_verdict` parses string booleans for `compliant` |
| `src/learning_core/engine.py` | `Engine.ask` binds the requesting pack's champion adapter (or clean base) for generation and restores afterwards — F14 closed at the `/ask` surface |
| `tests/test_v284_audit_fixes.py` | 13 regression tests covering all four fixes (negated-expired, numbering-3, string booleans, cross-tenant adapter binding both directions + unscoped-ask contract) |

Verification: rescoring all 82 stored items with the FIXED scorers changes
exactly the 4 manually-flagged items and nothing else. Full test suite:
**667 passed** (654 pre-existing + 13 new), 0 failures.

## 6. Overall reading

No fabricated or mis-tabulated numbers were found anywhere: every stored score,
mean, latency and cost re-derives exactly, tasks were frozen and deterministic,
the drift/correction manipulations were surgically correct, and the coding
judge (subprocess) is sound. The real problems were (a) two keyword checks that
could be satisfied by negated/incidental substrings — worth 0.016–0.1 of
headline movement, never flipping a claim's direction — and (b) a
tenant-isolation bug that quietly ran the whole factory side on top of another
tenant's LoRA, which forensically *lowered* the factory's legal score and
invalidates one sentence of v283's narrative (verdict_2 as a "genuine"
knowledge error of the learned system) while leaving every comparative claim
standing. The most fragile evidentiary element remains tiny n and the
development-familiar memo tasks; treat per-task tables, not means, as the
result.

Artifacts: `docs/runs/v284_manual_ledger.md` (all 82 hand-judged items),
`scripts/v284_rescore_audit.py` (independent re-derivation harness, 0
discrepancies), `scripts/v284_adapter_probe.py` +
`docs/runs/v284_adapter_probe_results_20260705.json` (adapter ON/OFF forensic
probe), `tests/test_v284_audit_fixes.py`.
