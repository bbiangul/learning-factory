# v291 — CONVERGENCE: does a weak local 4B, taught over its LIFE, catch up to a FIXED frontier line?

**Date:** 2026-07-05 · **Task #37** · **Harness:** `scripts/convergence_v291.py` · **Comparator (fixed line):** `deepseek/deepseek-v4-pro` via OpenRouter. · **Factory:** the real product `Engine` / `SelfImprovementController` run **in-process** (`engine.ask` = the `/packs/{id}/ask` compute-aware, pack-scoped, F40 lane; `controller.train_and_gate` = the real merit gate) — the identical objects the FastAPI server wraps, on a **dedicated fresh DB + adapter registry per domain** (`google/gemma-4-E4B-it`, MPS). · **Judges:** deterministic only (numeric exact-match with tolerance; label match). · Scoring reuses the v290 scorers; frontier plumbing reuses v282.

## The reframe — from SNAPSHOT to TRAJECTORY

v282–v290 asked "on a given day, factory vs frontier?" v291 asks the capstone question as a **learning curve**: draw a FIXED horizontal frontier line (deepseek measured once on a FROZEN held-out set), then a rising FACTORY CURVE — iteration 0 = the bare 4B (fresh clean DB, 0 adapters), then for iterations 1..4 each iteration **teaches** more of the domain (ingest), **practices** with mechanically-verified feedback and **harvests** its own correct trajectories (v278), stages a verified curriculum, runs the **real merit gate**, and **re-measures on the SAME frozen held-out**. Three domains expose the per-capability convergence PROFILE.

Every held-out set is disjoint (by construction and by audit) from all teaching/practice/gate data. Frontier spend total: **$0.20** (of which $0.17 is the domain-3 no-def arm, where deepseek burns 140–305 s of "thinking" per task trying to guess an op it cannot know). Factory: local MPS, $0 marginal.

## The three convergence curves (whole-system held-out; full tables in `curves.md`, raw in `results.json`)

| domain | iter0 (base) | iter1 | iter2 | iter3 | iter4 | **frontier line** | gap closed | crossed? |
|---|---|---|---|---|---|---|---|---|
| **1 · rule-application** | 0.10 | 0.40 | 0.60 | 0.70 | **0.80** | **1.00** (def pasted) | **77.8%** | no (plateau at 0.80) |
| **2 · multi-step compute** | 0.00 | 0.375 | 0.50 | **0.625 (peak)** | **0.00** | **1.00** (def pasted) | 62.5% at peak, then regressed | no |
| **3 · private-invented moat** | 0.00 | 0.125 | 0.125 | 0.125 | **0.125** | **1.00** def-pasted / **0.00** no-def | 12.5% vs def; **beats no-def** | crosses the no-def line at iter1 |

```
D1 rule-application (frontier 1.00)      D2 multi-step compute (frontier 1.00)     D3 drosk moat (def 1.00 / no-def 0.00)
iter0  0.10   ####                       iter0  0.00                                iter0  0.00
iter1  0.40   ################           iter1  0.375  ###############             iter1  0.125  #####  (crosses no-def line)
iter2  0.60   ########################   iter2  0.50   ####################        iter2  0.125  #####
iter3  0.70   ############################  iter3 0.625 #########################  iter3  0.125  #####
iter4  0.80   ################################  iter4 0.00  (gate-deploy regression) iter4 0.125  #####
FRONT  1.00   ========================================
```

## The honest per-capability PROFILE

### Domain 1 — RULE-APPLICATION: **catches up fast (prediction CONFIRMED).**
A clean, monotone climb: **0.10 → 0.40 → 0.60 → 0.70 → 0.80** as each iteration teaches more of the invented Meridian policy. **77.8% of the base gap closed** in four iterations. It does **not** cross the frontier's 1.00 — the residual 0.20 is the 4B's own rule-application slips on a couple of held-out lookups (and 2 lookups mis-routed to the compute lane and failed loud). *Where the gap closes fast: single-rule lookups and one-step decisions, where retrieval hands the model the private number and it only has to read it back.*

### Domain 2 — MULTI-STEP COMPUTE: **plateaus below frontier = base ceiling (prediction CONFIRMED), then a merit-gate REGRESSION (new finding).**
The curve rises to a **peak of 0.625 at iter3** — the F40 compute lane fires (7/8 `compute_tool`) and lands the perdiem/mileage/simple-markup rows, but never reaches the frontier's 1.00 because the 4B fumbles the multi-step and markup-constant arithmetic (exactly the v290 ceiling). That is the predicted sub-frontier plateau.

Then at **iter4 the score COLLAPSES to 0.00**, and the audit shows *why*, honestly: the merit gate **deployed** an adapter at iter4. But the gate scores **fact-recall internalization** (weights-only lookups of the private numbers) — it is **blind to code-generation**. The deployed adapter improved recall and, in doing so, **damaged the very code-generation the compute lane depends on**: all **8/8 held-out tasks routed `compute_failed`** — the F40 lane could no longer emit valid code. Crucially this is a **loud** failure ("I could not compute this reliably…"), never a silent wrong number — F40's core promise held even through the regression. *The base ceiling caps the peak; a gate that optimizes the wrong signal for this capability can then give the gain back.*

### Domain 3 — PRIVATE-INVENTED MOAT: **frontier ~0 without the def; factory rises from 0 (prediction CONFIRMED).**
The frontier with the drosk definition pasted scores **1.00** (a strong model follows an invented op from its spec). The frontier **without** the def scores **0.00** — 8/8 wrong (it guessed 5/0/42/27/324532/… for true 12/26/7/26/35/…): **it cannot know an operation that exists nowhere in its training data.** This is the real moat. The factory, taught the op, rises **0.00 → 0.125** and **crosses the no-def frontier line at iteration 1** — the only across-time comparison where private knowledge is the whole game. It plateaus at 0.125 (1/8) far below the def-pasted 1.00 because the invented op is itself **multi-step** (table lookup + positional weighting + modulo + a parity branch): it hits the same reasoning ceiling as domain 2 (the factory nails 3-letter SKUs via chat reasoning, drops the 6-letter ones).

### The cross-cutting finding — the catch-up is a RETRIEVAL story, not (yet) a weights story.
The weights-only curves are almost flat (D1 0.20→0.40 only; D2/D3 stay 0.00), and the merit gate **deployed only 3 times in 12 iterations** (D1 iter4, D2 iter4, D3 iter1). At 4B scale with ~100–250 verified examples per iteration, weight **internalization rarely clears the gate** — consistent with the repo's v277 finding. So the convergence that *does* happen is driven by **teaching → retrieval**, with harvested-trajectory training as a mostly-rolled-back side channel. Where the weights lane *did* deploy on a capability it doesn't measure (D2 iter4), it hurt.

## Iterations-to-converge
- **D1:** never crosses; 77.8% closed, plateau 0.80 vs 1.00.
- **D2:** never crosses; peak 0.625 (iter3), then a gate-induced regression to 0.00.
- **D3:** crosses the **no-def** frontier at **iter1**; never approaches the def-pasted 1.00 (plateau 0.125).

## Adversarial self-audit — CONFIRMED across the board (`audit.json`)

| check | verdict | grounding |
|---|---|---|
| Independent score re-derivation from raw transcripts | **CONFIRMED** | **0 discrepancies / 294** re-scored (34 frontier + 130 factory-WS + 130 factory-WO) |
| Frozen held-out disjoint from all training/curriculum | **CONFIRMED** | 0 held-out prompts found in any staged training input (per-domain `disjointness.json`) |
| Practice seeds disjoint from held-out instances | **CONFIRMED** | 0 prompt overlap, all three domains |
| `compute_failed` always scored 0 (loud, never silent-correct) | **CONFIRMED** | **21** `compute_failed` routes on held-out, **all** scored 0 |
| Clean base at iter0 (v284 no-adapter-bleed guard) | **CONFIRMED** | adapter table empty, `active_adapter=None`, all three fresh DBs |

**Worst audit finding: none — all five integrity checks CONFIRMED.** Manual spot-ledger (`audit.json`) hand-reads 6 tasks incl. the D2 iter4 collapse (verified `compute_failed`, honest 0), a D3 win (`DAK`→12, correct) and a D3 loss (`CGEBHK`→wrong, 6-letter). The most important *substantive* finding is not an integrity break but the **merit-gate blind spot** at D2 iter4: a gate that scores fact-recall deployed weights that regressed code-generation.

## Verdict — CONFIRMED, with an honest per-capability profile

The capstone thesis — *a weak local model, taught over its life, closes the gap to a fixed frontier line* — **holds, and its shape is capability-specific**:
- **Rule-application:** strong, fast, monotone catch-up (78% of the gap) via teaching+retrieval — the factory's home turf.
- **Multi-step compute:** genuine catch-up to a **sub-frontier plateau** (peak 0.625), bounded by the 4B's arithmetic/codegen ceiling — *and* a cautionary regression when the merit gate optimizes a signal (recall) orthogonal to the capability under test (compute).
- **Private-invented knowledge:** the **moat is real** — the frontier is 0.00 forever without the definition, and the factory, having learned the op, is the only side that answers at all — but the invented op's own multi-step nature caps the factory far below a frontier that simply reads the pasted spec.

Plateaus are findings, not failures: the factory converges where the bottleneck is **knowledge** (rule-application, private facts) and stalls where the bottleneck is **the 4B's multi-step reasoning** (compute, long drosk) — cleanly separating "what teaching can fix" from "what the base model cannot yet do."

## Caveats
- **n is tiny:** held-out sets of 10/8/8 tasks, single run, no repeats/CIs. Treat every number as a small-sample point.
- **The convergence is retrieval-dominated:** weight internalization rarely cleared the merit gate at this scale; the curves are mostly a teaching→RAG story (honestly labelled; weights-only curves recorded alongside).
- **D2 iter4 regression** is a real product finding (gate blind to codegen), not a scorer artifact — the audit confirms the 0.00 is 8/8 loud `compute_failed`.
- **The policies/op are invented** (leak-proof moat) so external validity is internal-consistency only; the def-pasted frontier arms (all 1.00) are that consistency check.
- **Factory ran in-process** against the real `Engine`/`SelfImprovementController` (the objects the HTTP server wraps); no separate server process was started for this run. A stale unrelated `learning_core` server (port 8760) found running was killed at the end per instruction.

Artifacts: `results.json`, `curves.md` (ASCII curves + tables), `audit.json`, `transcripts.jsonl` (every raw answer, both sides), `state.json` (per-iteration checkpoints), `domain{1,2,3}/` (fresh DBs + adapter registries + `disjointness.json`), `run.log`.
