# End-to-end self-improvement loop on real 4B hardware (I1 / I2 / I4)

**What this proves:** the full loop runs on this Mac with a real model + real LoRA training —
`add knowledge → ROUTE → PREPARE → APPLY → TRAIN (real 4B LoRA) → GATE → DEPLOY → RE-MEASURE →
persist the climb`, plus the experiential path `failed episode → mined lesson → routed back`.

**What this does NOT prove:** that 4B got *smart on real GDPval*. The score here is the **stub
keyword grader on a tiny synthetic domain** — it tests the loop MECHANISM, not capability. The
capability/science question (does a strong model grow on real GDPval) is the separate 12B /
rented-GPU track. Keeping these apart is the point of the "drop to 4B, prove the loop" strategy.

## The run (`scripts/e2e_loop_4b.py`, unsloth/gemma-3-4b-it on mps)
```
STEP 1 baseline:        whole-system=0.500  weights-only=0.250
STEP 2 learn():
  ROUTING:  [rag]     "A bending moment is defined as…"          (fact → retrieval)
            [weights] "MEMORANDUM Re: …conventions…structure…"   (way-of-working → weights)
  APPLIED:  rag: 1 chunk ingested · weights: 4 examples staged (augmented from the memo)
  GATE:     DEPLOYED  (north_star_up=True, internalization_up=True, no_regression=True)
  SCORE:    before ws=0.250 wo=0.500  →  after ws=1.000 wo=1.000   (climb +0.750)
STEP 3 experiential:    1 lesson mined from a FAILED episode → routed → [skill] lane
STEP 4 persisted climb: cycle 0: deployed ws=1.000 wo=1.000 (pack1-adapter1)
```

## Each loop stage, exercised on real hardware
1. **Route** — fact→`rag`, way-of-working memo→`weights` (router heuristics, transparent reasons). ✓
2. **Prepare** — the memo augmented into 4 weights examples (completion format, the recipe). ✓
3. **Apply** — RAG chunk ingested; weights examples staged to `adapter_training_example`. ✓
4. **Train** — a real Gemma-3-4B LoRA trained via `PeftTrainer` (no thrash; 4B fits). ✓
5. **Gate** — `DEPLOYED` on a genuine improvement with no regression (the real gating logic ran). ✓
6. **Deploy / hot-swap** — adapter promoted to champion, set active. ✓
7. **Re-measure + persist** — climb written to `domain_pack.score_history_json`. ✓
8. **Experiential** — `log_episode` (failure) → `extract_lessons` → routed back via `learn()`. ✓

## Honest caveats
- **Noisy grader.** Baseline bounced (ws 0.500 then 0.250 across two measures) because generation
  samples at temperature 0.2. The *direction* (deploy, climb to 1.0) is solid; the absolute baseline
  is noisy. A rigorous climb needs temp-0 or multi-sample measurement.
- **Keyword grader rewards keyword-weaving.** The adapter maxes the rubric by internalizing the
  domain vocabulary — by design for a mechanism test, NOT a real-task capability gain.
- **Tiny synthetic domain, n=1 task.** This is a plumbing proof, not a study.

## Status moved
I1 (wire the loop) ✅ · I2 (score-over-time persisted) ✅ · U8 (explicit "learn this") ✅ ·
U9 (experiential from outcomes) ✅ for the SFT-from-lessons path (DPO/U10 still ☐) ·
I4 demonstrated as a mechanism run (a real-domain / 12B user test is still the final gate). Built on
the system: `Engine.learn` / `Engine.learn_from_episodes`; tests in `tests/test_engine_learn.py`.
