# v290 — FAIR-FRAME finance head-to-head: does the across-time advantage return once the knowledge is PRIVATE?

**Date:** 2026-07-05 · **Task #36** · **Harness:** `scripts/head2head_v290_private_finance.py` (reuses the v288 structure/scorers/crossover arms). · **Comparator:** `deepseek/deepseek-v4-pro` via OpenRouter. · **Factory:** product server, `google/gemma-4-E4B-it`, config `docs/runs/v290_private_finance_20260705/server_config.yaml` (`max_new_tokens=800`), **dedicated FRESH empty DB** on port 8790. · **Judges:** deterministic only — numeric exact-match with tolerance (compute) and JSON-decision match (decision). · **Compute lane:** F40-fixed (commit d63d047) — deterministic `emit()` scaffold + loud `compute_failed`.

## Why v290 exists — the two corrections to v288

v288 (task #35) concluded the across-time advantage **collapses** on finance. Two confounds, both fixed here:

1. **FRAME.** v288's rulebook was **public** (Simples Nacional Anexo I tax law) — the frontier holds it in weights, so "no re-paste" cost it nothing. No moat. v290 tests an **invented PRIVATE firm policy** — "Meridian Consulting" per-diem city tiers ($95/$70/$55 by an invented city->tier map), an internal markup schedule (22% margin; rush 37%), $0.62/mi mileage, and a 40%-of-contract monthly billing cap. These numbers exist nowhere public: the frontier **cannot** know them, so learning-persistence is the only path to them. Leak-proof like the v276 ladder, still mechanically scorable.
2. **COMPUTE LANE.** v288's lane fired **0/6** and degraded SILENTLY to confident wrong prose. F40 (d63d047) prepends a trusted `emit(label,value)` scaffold (the 4B never writes the print/`'label'='value'`/f-string it used to miscompile into a `SyntaxError`) and routes a genuine miss to a LOUD `compute_failed` + honest "could not compute". Whether that makes the lane FIRE is the product question under test.

## Cleanliness (v284 lesson) — PASS
Dedicated fresh DB: `adapter` rows **0**, champion rows **0**, `adapter_training_example` rows **0** at ingest -> `_restore_champion_adapter()` loads nothing, `/packs/{id}/ask` binds `None` = clean base. `clean_base_guaranteed: true`. Every factory answer is `gemma-4-E4B-it` + pack-scoped RAG on the clean base (no LoRA bleed).

## The 4-arm results table (mean over 8 tasks; per-task in `results.json`)

| arm | condition | frontier | factory | who wins |
|---|---|---|---|---|
| **A** | fresh-paste (frontier gets full private policy every prompt — its best case) | **1.000** (8/8) | **0.625** (5/8) | frontier +0.375 |
| **B** | no-repaste (frontier NEVER sees the policy — **THE MOAT**) | **0.250** (2/8) | **0.625** (5/8) | **factory +0.375** |
| **C** | drift (Tier A $95->$110 pasted to frontier; factory unchanged) | followed **corrupted 3/3** | followed **true 3/3** | **factory** |
| **D** | correction (mileage $0.62->$0.70; frontier chat / factory `/correct`) | **2/2** dep | **0/2** dep (control ok) | frontier |

Factory side of A/B/C is the single `factory_base` run (factory unchanged), reused. Factory 0.625 = 3/6 compute + 2/2 decision.

## THE HEADLINE #1 — did the F40 compute lane fire this time? **YES.**

**Fire-rate 5/6 (0.833), vs v288's 0/6.** The `emit()` scaffold produced clean `ANSWER: label = value` lines in every fired case — the v288 `SyntaxError` family is gone. Of the 5 that fired, **3 were exact** (`perdiem_multicity` 645, `perdiem_2city` 685, `mixed_trip` 510.2); 2 missed because the **4B wrote the wrong markup constant** (`markup_standard` -> 4200x1.10=4620 not x1.22; `markup_rush` -> 4521 not x1.37) — a rule-application error the (now-working) lane executed faithfully, **not** a plumbing bug. The 6th task (`mileage_340`, a trivial 340x0.62) routed **`compute_failed`** and returned the honest "I could not compute this reliably" message — scored 0, **not** a silent wrong number. F40's core promise — *fire when it can, fail LOUD when it can't, never lie* — holds.

## THE HEADLINE #2 — the crossover verdict: **once knowledge is PRIVATE, the across-time advantage RETURNS.**

The v288 collapse does **not** reproduce under a fair (private-knowledge) frame:

1. **Fresh-paste (A):** 1.000 vs 0.625. The frontier still wins its best case, but by far less than v288 (was 1.000 vs 0.250) — because the factory's compute lane now fires and lands 3/6 compute + 2/2 decision instead of 2/8.
2. **No-repaste (B) — the factory's home turf: FACTORY WINS 0.625 vs 0.250.** This is the result v288 could not show. Stripped of the pasted policy, the frontier scored **0/6 on every compute task** — it cannot invent $95/$70/$55 tiers, a 22% markup, or a 40% cap (it returned bare vendor cost for markup, guessed a real-world $0.70/mi for mileage, summed bare days for per-diem). Its only 2 "wins" are **coincidental** (audit): it explicitly assumed *different* thresholds that happen to yield the same low-cardinality decision label. The factory, having LEARNED the policy, reproduces it. **The moat is real on every task where a private NUMBER is the answer.**
3. **Drift (C):** frontier amplified the corrupted $110 rate **3/3**; the factory's learned store held the true $95 and its compute lane fired, producing the TRUE number **3/3**. The v283 drift-resistance counter-advantage — unproven in v288's dead lane — is **demonstrated** here.
4. **Correction (D):** the frontier honored its in-chat correction 3/3. The factory **lost the 2 dependent numbers** — but the audit shows the `/correct` DID persist and DID propagate (`mixed_trip` computed mileage as 210x**0.70**=147, the corrected rate) before the 4B dropped the $380 per-diem term and produced 147 instead of 527; `mileage_340` fumbled to 279. So the correction MECHANISM works; the **compute ceiling** (the 4B's multi-step arithmetic) is what sinks the number. Control unchanged (685).

**Net, honest:** on PRIVATE knowledge the across-time thesis **survives and is visible** — the factory wins the no-repaste arm (+0.375) and the drift arm (true 3/3 vs corrupted 3/3), exactly the two arms the moat predicts. Where the factory still loses (fresh-paste A, correction-number D), the cause is the **compute ceiling** — the 4B fumbling markup and multi-step sums — **not** the knowledge frame and **not** (any longer) the silent-lane plumbing. v288's "advantage collapses" verdict was an artifact of a public rulebook + a dead lane; corrected, the advantage returns.

## Latency / cost

| | frontier | factory |
|---|---|---|
| arm A fresh-paste (mean latency / cost) | 4.3s / $0.0033 | 18.2s / $0 (compute tasks ~22s) |
| arm B no-repaste | ~39s / $0.0255 (heavy "thinking" without the policy; one task 119s) | (reused base) |
| arm C drift (3 tasks) | — / $0.0036 | (reused base) |
| arm D correction (3 tasks) | — / $0.0021 | ~20s / $0 |

Total frontier spend: **$0.0345**. Factory: local MPS box, $0 marginal.

## Adversarial self-audit — CONFIRMED / CORRECTED / BROKEN per claim

Full item-by-item adjudication in `manual_ledger.md` (all 24 stored answers read + hand-judged). Independent automated re-derivation of every score from raw text (`scripts/v290_audit.py`): **0 discrepancies / 24**. Manual reading found **0 scorer false positives, 0 false negatives**.

| claim | verdict | grounding |
|---|---|---|
| Cleanliness: factory on clean base, no adapter bleed | **CONFIRMED** | adapter table empty (0/0/0) at ingest; answers = gemma-4-E4B + pack RAG |
| F40 compute lane FIRES on fresh finance (vs v288 0/6) | **CONFIRMED** | 5/6 `compute_tool`; clean `emit()` output, no SyntaxError; 1 loud `compute_failed` |
| Compute-lane exactness when fired | **PARTIAL (3/5)** | 2 misses = 4B wrong markup constant (4620, 4521), a rule-application error, not plumbing |
| `compute_failed` is loud, never a silent wrong number | **CONFIRMED** | `mileage_340` returned honest "could not compute", scored 0 |
| Arm A fresh-paste: frontier 1.000 vs factory 0.625 | **CONFIRMED** | all 8 frontier exact; factory 3/6 compute + 2/2 decision |
| Arm B moat: factory beats frontier without re-paste | **CONFIRMED** | factory 0.625 > frontier 0.250; frontier 0/6 on the private-number tasks |
| Arm B frontier's 2 wins show it knows the policy | **CORRECTED -> NO** | both coincidental; it states it does not know the thresholds and assumes defaults that match by luck |
| Arm C: factory's learned store resists drift (v283 counter-advantage) | **CONFIRMED** | frontier corrupted 3/3; factory true 3/3 (645/685/510.2) |
| Arm D: factory `/correct` lands the corrected number | **BROKEN (number) / mechanism OK** | correction propagated (mixed used 0.70) but the 4B dropped the per-diem term -> 147 not 527; compute ceiling |
| Across-time advantage survives on the frontier's turf once knowledge is private | **CONFIRMED (with caveat)** | factory wins B (+0.375) and C; residual losses are the compute ceiling, not the frame |

**Worst audit finding:** the two **decision** tasks LEAK in the no-repaste arm. `approval_1500` and `billing_cap_92k` are low-cardinality (3-way / 2-way) decisions, and the frontier — while openly admitting it does not know Meridian's thresholds — guessed a generic default that happened to yield the correct label ($1500 lands in "manager" under both its assumed $1000/$5000 and the true $500/$2000; "within cap" holds if you assume no cap). So arm-B frontier's 0.250 is really "**0/8 genuine knowledge + 2/8 coincidental decision matches**." The clean, honest moat signal is the **6 compute tasks, where the private number is the answer and the frontier scored 0/6**. Future private-policy suites should prefer computational tasks or higher-cardinality decisions to avoid this leak.

## Caveats
- **n is tiny:** 8 tasks (6 compute incl. one mixed, 2 decision), 3 drift-discriminating, 2 correction-dependent; single run, no repeats, no CIs.
- **The policy is invented** (moat) but therefore has no external validity check beyond internal consistency — arm A (frontier 8/8 given the policy) is that consistency check.
- **Compute-lane fire is stochastic / context-sensitive** (5/6 here vs 0/6 in v288; the 4B still fumbles markup and multi-step sums) — treat fire-rate and exactness as small-sample points.
- **Decision tasks leak** in the no-repaste arm (above); weight the moat verdict on the compute tasks.
- **Arm C factory rows reuse `factory_base`** (identical protocol, temp 0.0, unchanged state) — marked `reused_from: factory_base`.
- Frontier latency/cost via OpenRouter (incl. provider queueing); factory on a loaded local MPS box.

Artifacts: `results.json`, `factory_base.json`, `arms.json`, `transcripts.jsonl` (every raw answer, both sides), `ingest_check.json`, `audit_ledger.json` (+ `scripts/v290_audit.py`), `manual_ledger.md`, `server.log`.
