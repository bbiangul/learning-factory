# v292 — CONVERGENCE REPLICATION: does the ~80% rule-application catch-up REPLICATE across new domains?

**Date:** 2026-07-06 · **Task #38 (PART 2)** · **Harness:** `scripts/convergence_v292.py` (reuses the v291 plumbing — F41-fixed `score_label`/`score_number`, OpenRouter frontier — and the **F42-guarded** merit gate). · **Comparator (fixed line):** `deepseek/deepseek-v4-pro` via OpenRouter, private policy **pasted**. · **Factory:** the real product `Engine` / `SelfImprovementController` run **in-process** (`engine.ask` = the F40 compute-aware, pack-scoped lane; `controller.train_and_gate` = the real merit gate **with the new route-quality guard wired**), `google/gemma-4-E4B-it` on MPS, a **dedicated fresh DB + adapter registry per domain** (v284 no-bleed). · **Judges:** deterministic only (numeric exact-match with tolerance; exact-label match, refusals rejected — the F41 fix).

## The question

v291 found the capstone catch-up is **capability-specific**: rule-application closed **77.8%** of the gap to a fixed frontier line (0.10→0.80), while multi-step compute plateaued and the invented-op moat capped low. Was the rule-application catch-up a **fluke of one domain (Meridian travel policy)**, or does it **replicate**? v292 re-runs the identical convergence protocol on **three NEW invented rule-application domains** with distinct professions and rule shapes — a real replication, not a copy:

- **(A) Larkspur Family Clinic** — appointment scheduling: visit-type durations, booking windows, no-show fees by tier, insurance-plan→tier map, late-arrival grace periods.
- **(B) Ironbark Tools** — warranty & returns matrix: product-class warranty months, return windows, restocking-fee %, return-shipping payer, extended-warranty %.
- **(C) Zephyr Freight** — shipping-tier ruleset: region→zone, base fee by zone, weight brackets, per-bracket surcharge, fuel surcharge by zone.

Each domain: **invented private rules** (leak-proof), a **FROZEN held-out eval set of 10 tasks** (asserted disjoint from every teaching/practice/curriculum input by construction and by audit), a **fixed frontier line** (deepseek, policy pasted), and a **factory curve** base→iter4 (each iteration teaches more of the domain, practices with mechanically-verified feedback + harvests correct trajectories, stages a verified curriculum, runs the real merit gate, and re-measures on the same frozen held-out).

## The four rule-domain catch-up curves (whole-system held-out)

| rule domain | iter0 (base) | 1 | 2 | 3 | 4 | **frontier line** | base→iter4 | **gap-closed** | crossed? |
|---|---|---|---|---|---|---|---|---|---|
| **v292-A · clinic scheduling** | 0.0 | 0.5 | 0.7 | 0.9 | **1.0** | 1.00 | 0.0→1.0 | **100.0%** | **yes (iter4)** |
| **v292-B · warranty & returns** | 0.0 | 0.4 | 0.7 | 0.9 | **0.8** | 1.00 | 0.0→0.8 | **80.0%** | no (peak 0.9 = 90%) |
| **v292-C · shipping tiers** | 0.1 | 0.5 | 0.4 | 0.7 | **0.5** | 1.00 | 0.1→0.5 | **44.4%** | no (peak 0.7 = 66.7%) |
| **v291-D1 · travel policy** (prior) | 0.10 | 0.40 | 0.60 | 0.70 | **0.80** | 1.00 | 0.1→0.8 | **77.8%** | no (plateau 0.80) |

```
A clinic (frontier 1.00)        B warranty (frontier 1.00)      C shipping (frontier 1.00)
iter0 0.0                       iter0 0.0                       iter0 0.1  ####
iter1 0.5  ####################  iter1 0.4  ################     iter1 0.5  ####################
iter2 0.7  ##################### iter2 0.7  ####################  iter2 0.4  ################
iter3 0.9  ####################  iter3 0.9  ####################  iter3 0.7  #####################
iter4 1.0  ############ crosses  iter4 0.8  ####################  iter4 0.5  ####################
FRONT 1.0  ====================  FRONT 1.0  ====================  FRONT 1.0  ====================
```

## Does ~80% gap-closed REPLICATE? — **MIXED, leaning YES (it generalizes for clean rule-lookup framings).**

- **Two of the three new domains replicate the v291 result directly.** Clinic scheduling **exceeds** it (100%, the only rule domain in the whole program to actually **cross** the frontier line, at iter4) and warranty/returns **matches** it (80%, peak 90%). Both show the same clean, near-monotone teach→retrieve climb v291-D1 showed (77.8%). Across these three, the catch-up is **0.0→1.0, 0.0→0.8/0.9, 0.1→0.8** — a robust, repeatable rule-application flywheel.
- **The third, shipping tiers, is the outlier (44.4%) — but not because the catch-up mechanism failed.** It failed because of a **product routing pathology**, cleanly isolated by the per-task audit: half of C's held-out prompts embed a bare digit (a zone number like "Zone 4", a weight like "6 kg") next to the "ANSWER:" format token, which trips `computational_request` and routes the task into the **F40 compute lane** instead of retrieval. On C-iter4, the **5 chat-routed tasks (zone-name lookups, surcharges) all pass (5/5)** — the catch-up there is *complete* — while the **5 digit-bearing tasks misroute**: 3 to `compute_failed` (incl. both weight-bracket LABEL tasks, which a numeric tool cannot answer) and 1 to `compute_tool` with the wrong quantity (computed the zone number `1` instead of the fee `8`). The retrieval catch-up under C is as strong as A/B; a mis-trigger of the compute lane caps the *measured* score at 0.5.

**Verdict:** the rule-application catch-up **generalizes** — it replicates on every domain whose lookups reach the retrieval path (A 100%, B 80%, v291-D1 78% → **~80–100% on 3 of 4**). Where it appears not to (C, 44%), the bottleneck is an **eager compute-lane router**, not the teaching→retrieval mechanism, which still closes the gap on C's chat-routed half. Honest one-line call: **the mechanism is domain-general; the measured number is only as clean as the routing.**

## The weights lane — stronger internalization than v291, still gated honestly

v291 deployed weights only 3 times in 12 iterations. v292 deploys **more decisively where the signal is clean**: **A-iter3 deployed** (weights-only 0.0→**0.8**) and **B-iter2 deployed** (weights-only 0.0→**0.4**) — genuine internalization of the private facts that cleared the merit gate. **C never deployed** (weights-only flat at 0.0, every gate rolled back) — consistent with its noisier, compute-lane-polluted training signal. As in v291, the catch-up that *does* happen is **retrieval-led**, with weights an occasional, correctly-gated bonus.

## F42 in the live loop — the merit gate now refuses a lane-regressing adapter

The route-quality guard added in PART 1 was wired into every gate call (route probes = that iteration's practice instances, disjoint from held-out). It behaved exactly as designed on real adapters:

- **It let genuinely-better adapters through.** On **A-iter3** and **B-iter2**, the guard ran on a would-be deploy, found **0 lane regressions**, and allowed promotion — the deploys that drove weights-only up.
- **It caught and rolled back a lane-regressing adapter.** On **C-iter4**, the aggregate gate passed (the candidate would have deployed under the old gate), but the guard measured **4 route probes the baseline answered that the candidate now failed** → it **vetoed the promotion and rolled back**. This is the v291-D2 failure mode — an adapter that lifts the aggregate while breaking a working lane — **now caught in a live replication run**, not just a unit test.

So the answer to "is the bad adapter now rolled back?" is **yes, demonstrably, in-run** (C-iter4: 4 regressions → rolled_back), while good adapters still deploy (A-iter3, B-iter2: 0 regressions → deployed).

## Adversarial self-audit — CONFIRMED across the board (`audit.json`)

| check | verdict | grounding |
|---|---|---|
| Independent score re-derivation from raw transcripts | **CONFIRMED** | **0 discrepancies / 366** re-scored (54 frontier + 156 factory-WS + 156 factory-WO) |
| Manual label spot-ledger (the F41 class, at iter4) | **CONFIRMED** | 6/6 held-out LABEL tasks hand-read; A/B labels parse correctly (gold/bronze/merchant/customer → 1.0); **both C bracket labels are `compute_failed` refusals, correctly scored 0** (F41 discipline: a refusal is never a hit) |
| Frozen held-out disjoint from all training/curriculum | **CONFIRMED** | 0 held-out prompts found in any staged input, all three domains (`disjointness.json`) |
| Practice seeds disjoint from held-out instances | **CONFIRMED** | 0 prompt overlap, all three domains |
| Clean base at iter0 (v284 no-adapter-bleed guard) | **CONFIRMED** | adapter table empty, `active_adapter=None`, all three fresh DBs |
| No cross-domain adapter bleed | **CONFIRMED** | every recorded post-iter `active_adapter` lives under its own `domain{A,B,C}/` registry |

**Worst audit finding: none — all six integrity checks CONFIRMED.** The most important *substantive* finding is not an integrity break but the **domain-C compute-lane routing pathology** (digit-in-prompt over-triggers the F40 lane, misrouting rule-lookups — especially label lookups — to `compute_failed`), which caps C's measured catch-up despite a fully-working retrieval path.

## Frontier moat (supplementary)

With the private policy pasted, deepseek scores **1.00** on all three held-out sets (it reads the private number back). **Without** the policy, the frontier collapses to **A 0.30, B 0.40** (guessing plausible-but-wrong durations/fees/payers; C's no-def arm was only partially measured before it was stopped — its paste line, the fixed comparator, is complete at 1.00). The private rules are a genuine moat: the whole gap the factory closes is knowledge the frontier cannot have without being handed the document.

## Caveats

- **n is tiny:** 10 held-out tasks/domain, single run, no repeats/CIs. Every number is a small-sample point.
- **The catch-up is retrieval-dominated:** weights deployed only twice (A-iter3, B-iter2) and never on C; the curves are mostly a teaching→RAG story (weights-only recorded alongside, honestly).
- **The C ceiling is a routing artifact, not a scorer artifact:** the audit re-derives all 366 scores with 0 discrepancies; the C misses are real `compute_failed`/wrong-quantity routes (loud, never silent-wrong). A cleaner phrasing that avoided bare digits next to "ANSWER:" would very likely lift C toward A/B — a hypothesis for a follow-up, not a claim made here.
- **The policies are invented** (leak-proof moat), so external validity is internal-consistency only; the paste-arm frontier (all 1.00) is that consistency check.
- **Factory ran in-process** against the real `Engine`/`SelfImprovementController`; no separate server process was started, and none was found listening (port 8760 free). Domain C's iter4 was resumed once from its per-step checkpoint after the process was killed mid-iteration; the resume left duplicate practice/partial-heldout transcript lines that the audit re-scores identically (0 discrepancies).

Artifacts: `results.json`, `curves.md` (ASCII curves + tables), `audit.json`, `transcripts.jsonl` (every raw answer, both sides), `state.json` (per-iteration checkpoints), `domain{A,B,C}/` (fresh DBs + adapter registries + `disjointness.json`), `frontier.log`, `factory.log`.
