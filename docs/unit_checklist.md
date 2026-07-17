# Unit checklist — what must be PROVEN + INTEGRATED before the end-to-end test

> **NORTH STAR (do not lose this).** The goal is NOT to prove an agentic system, RAG, or tooling —
> those are table-stakes plumbing. The goal is to prove that **a small LOCAL model (the 12B) + our
> learning system GROWS — measurably better in knowledge and performance on REAL professional tasks,
> with GDPval as the yardstick.** Every unit below exists only to make that growth happen, automatic,
> and honest. The core proof is the **weights lane** (the growth mechanism); the headline experiment
> is **"does the 12B's GDPval score climb via learning, vs its base self?"**

Strategy (user, 2026-06-15): **prove each unit in isolation; only wire e2e once every unit is
proven; then test as a real user would.** This is the gate to the e2e test. Status legend:
✅ proven/built · 🔬 under test · 🛠️ built, not yet proven · ☐ to build.

## Core units
| # | unit | what "proven" means | status |
|---|------|---------------------|--------|
| U1 | **Content router** (`router.py`) | routes each content type to the right lane reliably | ✅ built + tested (heuristic + LLM); 🔬 needs a labelled-accuracy check |
| U2 | **Data preparation** (`prepare.py`, `WeightsRecipe`) | turns routed content into the right form; weights uses the validated recipe | 🛠️ built; recipe knobs pending U4 |
| U3 | **RAG lane** | facts/live retrieved + grounded, relevance-gated | ✅ built + tested (sqlite-vec+FTS5, routed grounding, relevance gate) |
| U3b | **Skill lane** | markdown skills injected; elicit latent knowledge | ✅ built (skills + the elicitation result) |
| U4 | **Weights lane PROOF** (skill/way-of-working internalises, domain improves weights-only) | `skill_weights − base > 0`, CI excludes 0; facts_weights ≤ 0; skill+RAG best | 🔬 **running now** (gdpval_weights_lane.py, 4B→12B) |
| U5 | **Ideal recipe** (quantity·quality·format·preparation·technique) | the optimal `WeightsRecipe` from the sweep | ☐ Phase 2 sweep (after U4) |
| U6 | **Validate-gate** (de-biased judge + reliability gate + CI; keep only if improves, no regression) | gate decisions are correct + honest | ✅ built this session (winrate_judge_detailed, judge reliability, multi-sample, CIs) |
| U7 | **Fact-checkers** (existence + claim entailment) | measured precision/recall | ✅ built; 🔬 entailment precision unmeasured |
| U8 | **Experiential learning — explicit** ("learn this") | add-content → route → prepare works | ✅ `Engine.learn()` wires route→prepare→apply→train→gate; tested + 4B e2e |
| U9 | **Experiential learning — from outcomes** (tool fail/success → lesson) | lesson extractor turns (context,action,outcome) into typed lessons | ✅ SFT-from-lessons path: `Engine.learn_from_episodes()` mines failures→lessons→routes back (4B e2e). DPO variant still U10 |
| U10 | **DPO / preference training** (learn "do this, NOT that" from bad≺good pairs) | preference fine-tune improves on a held-out preference benchmark | ☐ to build+prove (trainer is SFT-only today) |
| U11 | **Background training + hot-swap/rollback** | trains without blocking inference; deploy/rollback clean | ✅ built (PRD §3; base-sharing; unload-rollback) |

## Integration units (only after the above)
| # | unit | status |
|---|------|--------|
| I1 | **Wire the loop**: route → prepare → train → gate → deploy → re-measure, end to end | ✅ `Engine.learn()`; tested; ran on real 4B (docs/e2e_loop_4b.md) |
| I2 | **Domain-pack score-over-time** (the climb), persisted | ✅ `score_history_json`; demonstrated (deploy + climb recorded) |
| I3 | **Simple UI**: per-domain dashboard + "Add knowledge" + lane transparency | ✅ `POST /packs/{id}/learn-content` (Engine.learn) + UI "Add knowledge" box → lane-routing chips + gate decision + the climb; proven live over HTTP (deployed 0→100%, history persisted) |
| I4 | **End-to-end user test** (teach a domain; work in it; learn from a tool failure; see the climb) | 🔬 MECHANISM demonstrated on 4B (route→train→gate→climb + failure→lesson). Real-domain / 12B capability run still pending |

## Readiness rule
Do **not** run the e2e test (I4) until U1–U11 are ✅ and I1–I3 are ✅. The two open *science* gates
are **U4** (weights-lane proof, running) and **U10** (DPO for learn-from-failure). The two open
*build* gates are **U9** (lesson extractor wiring) and **I1–I3** (the loop + UI). Everything else is
already proven or built.
