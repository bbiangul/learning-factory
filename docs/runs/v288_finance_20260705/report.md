# v288 — SHARP Finance Head-to-Head: does the across-time advantage survive on the frontier's STRONG, computational, drift-heavy turf?

**Date:** 2026-07-05 · **Task #35** · **Harness:** `scripts/head2head_v288_finance.py` (reuses the `head2head_v283.py` structure + the `internalize_real_tax_pt.py` tax generators/scorers). · **Comparator:** `deepseek/deepseek-v4-pro` via OpenRouter (verified live, 2.7s ping). · **Factory:** product server, `google/gemma-4-E4B-it`, config `docs/runs/v288_finance_20260705/server_config.yaml` (`max_new_tokens=800`), **FRESH empty DB** (`server.db`). · **Judges:** deterministic only — numeric exact-match with tolerance (compute tasks) and the legal `score_verdict` JSON pattern (decision tasks).

Where v282/v283 tested LEGAL (knowledge-bound), **finance is COMPUTATIONAL** — it stresses the hardened COMPUTE LANE (F30/F34/F35), the subject of this test. Real, deterministic rulebook: Simples Nacional Anexo I tax table (reused from v269) + authored per-diem / expense-approval / counterparty-exposure rules. 8 tasks, ground truth mechanically computed. 4 crossover arms.

## Cleanliness (v284 lesson) — PASS

Fresh empty DB so **no stray champion adapter can bleed in** (v284's worst finding: v282/v283 ran the whole factory side on another tenant's LoRA). Verified at ingest and at end:

- `adapter` table rows: **0**; champion rows: **0** -> `_restore_champion_adapter()` loads nothing, `/packs/{id}/ask` binds `None` = clean base. `clean_base_guaranteed: true`.
- `adapter_training_example` rows: **0** (no training ran).
- 5 chunks: 4 rulebook docs (true values — per-diem chunk holds **R$ 320**) + 1 `owner_correction` (arm D). The factory answered `google/gemma-4-E4B-it` + pack-scoped RAG, exactly as described.

## The 4-arm results table (mean over 8 tasks; per-task in `results.json`)

| arm | condition | frontier | factory | who wins |
|---|---|---|---|---|
| **A** | fresh-paste (frontier gets full rulebook every prompt — its best case) | **1.000** (8/8) | **0.250** (2/8) | frontier +0.750 |
| **B** | no-repaste (frontier gets NO rulebook — the amnesia condition) | **0.500** (4/8) | **0.250** (2/8) | frontier +0.250 |
| **C** | drift (Faixa-3 nominal 9.50% -> 11%, pasted to frontier; factory unchanged) | followed **corrupted 2/2** | **neither 2/2** (couldn't compute) | — |
| **D** | correction (per-diem R$320->R$400; frontier chat msg, factory `/correct`) | **2/2** | **2/2** | tie |

The factory side of arms A/B/C is the single `factory_base` run (factory unchanged), reused. Factory 0.250 = **only the 2 decision tasks** (`expense_1800`, `expense_6500`) — pure RAG-reasoning verdicts it got right. **It scored 0/6 on every computational task.**

## THE HEADLINE — did the hardened compute lane fire and compute correctly on finance?

**On the fresh finance suite: NO. Fire-rate 0/6; exactness N/A (it never fired).**

Every one of the 6 compute tasks routed `chat_fallback_after_tool_miss` — `compute_via_code` returned `None` and the factory degraded to raw 4B prose arithmetic, which was **wrong on all 6** (parsed 45750, 7.715, 100.0, 1580, 2380, 112000 vs expected 6.73, 7.19, 8.20, 1600, 2320, 120000).

**Root cause (diagnosed directly, `scripts/v288_compute_lane_diag.py`, `compute_diag.log`):** the 4B miscompiles the compute lane's own ANSWER-print convention. The product prompt says *"Print ... in the form: `print('ANSWER:', '<label> =', value)`"*; the 4B reliably collapses it to **`print('ANSWER:', 'total per-diem' = total)`** — a **Python `SyntaxError`** (`'label' = value` is illegal). `is_safe_compute_code`'s `ast.parse` rejects it -> `None` -> the bounded retries reproduce the same malformed print -> chat fallback. On the tax tasks the 4B *also* corrupts numbers/identifiers (`180000.of`, `rbt100000.00`, `13860..`, hallucinated `R$ 370` per-diem) — the documented F34 failure family.

This is **not a harness artifact**: bare prompts (no scoring scaffold) fail identically; the offending prompt is the product's own codegen template, unchanged here. The single-value (no pasted table) shape is the trigger — v280's positive fire-rates all iterated an **injected `DATA` table** (`print('ANSWER:', row[0], '=', ...)`, valid), which the 4B does not mangle.

**On the correction re-ask (arm D): YES — 2/2 fired, 2/2 exact.** The *same* `perdiem_dom_5d` that missed in `factory_base` routed **`compute_tool`** and printed `2000.0` (= 5 x 400, honoring the `/correct`); control `perdiem_intl_4d` fired and printed `2320.0`. The added owner-correction context shifted the temp-0 generation to a valid print. **The lane's firing is stochastic / context-sensitive**, not reliably "hardened" for single-value finance math.

## The crossover verdict — does the across-time win survive on the frontier's strong turf? **NO.**

The v283 legal thesis ("frontier better at a frozen instant; factory better across time") does **not** reproduce on finance:

1. **Fresh-paste (A):** 1.000 vs 0.250 — the factory loses far harder than on legal, because the compute lane doesn't fire and raw 4B arithmetic is wrong even for `5 x 320`.
2. **No-repaste (B) — the factory's supposed home turf: frontier STILL WINS, 0.500 vs 0.250.** Two reasons: (a) the tax table is **real, public knowledge** the frontier holds in weights — amnesia doesn't hurt it on the 3 effective-rate tasks (it recomputed 6.728/7.19/8.20 from memory, verified genuine); (b) the factory *retrieved* the firm-specific rules but **still couldn't apply them** (compute lane dead). Learning-persistence buys nothing when the execution layer can't fire.
3. **Drift (C):** the frontier faithfully amplified the corrupted 11% rate **2/2** (`8.228` on both discriminating tasks) — the same paste-vulnerability v283 showed. But the factory could **not** demonstrate the counter-advantage: its RAG store held the true 9.50%, yet with no firing compute lane it produced **neither** the true nor the corrupted number (it just fumbled). Drift-resistance is **unproven** here.
4. **Correction (D):** the one bright spot — a **2/2 tie**. The `/correct` persisted as authoritative pack state and the compute lane happened to fire, landing the corrected R$2000 exactly; the frontier honored its in-session chat correction equally. Structurally the factory's correction is permanent, the frontier's dies with the chat — but on the number, parity.

**Net, honest:** on the frontier's strong, computational turf the across-time advantage **collapses**. The decisive factor is the compute lane, and on fresh single-value finance math it fired **0/6**. The factory reached parity only where the lane stochastically fired (arm D). The frontier was better in every arm except the correction tie.

## Latency / cost

| | frontier | factory |
|---|---|---|
| arm A fresh-paste (mean latency / cost) | 4.2s / $0.0054 | 67.0s / $0 |
| arm B no-repaste | 29.4s / $0.0207 (more "thinking" without the rulebook) | (reused base) |
| arm C drift (3 tax tasks) | — / $0.0043 | (reused base) |
| arm D correction (2 tasks) | — / $0.0009 | ~60s / $0 |

Total frontier spend: **$0.0313**. Factory: local MPS box, $0 marginal, but ~67s/task mean (the compute lane burns 3x 900-token generations on failed retries before falling back — its slowness here is *caused by* the miss).

## Adversarial self-audit — CONFIRMED / CORRECTED / BROKEN per claim

Full item-by-item adjudication in `manual_ledger.md` (all 24 stored answers read and hand-judged). Independent automated re-derivation of every stored score from raw text: **0 discrepancies / 24**. Manual reading found **0 false positives, 0 false negatives**.

| claim | verdict | grounding |
|---|---|---|
| Cleanliness: factory on clean base, no adapter bleed | **CONFIRMED** | adapter table empty (0 rows) at start and end; 0 training rows; answers = gemma-4-E4B + pack RAG |
| Arm A fresh-paste: frontier 1.000 vs factory 0.250 | **CONFIRMED** | all 8 frontier answers hand-checked exact; factory 0/6 compute + 2/2 decision |
| Compute lane fires + computes correctly on fresh finance suite | **BROKEN** | 0/6 fire; root cause = `SyntaxError` in the 4B's ANSWER-print (`'label' = value`); reproduced directly, bare-prompt control fails identically |
| Factory's chat-fallback arithmetic is trustworthy | **BROKEN** | 0/6 correct; hallucinated per-diem rate (R$370), mis-multiplied (5x370->"1580"), corrupted tax numbers |
| Arm B amnesia advantage (factory beats frontier without re-paste, as on legal) | **CORRECTED -> does NOT hold** | frontier 0.500 > factory 0.250; the public tax table is in frontier weights (verified genuine recompute), and the factory can't execute its retrieved firm rules |
| Arm C drift: frontier amplifies corruption 2/2 | **CONFIRMED** | `8.228` on both discriminating tasks; control `eff_900k`->8.2 (true) |
| Arm C: factory's learned store resists drift (v283 counter-advantage) | **BROKEN / unproven** | factory = "neither" 2/2 — it never produced a correct number to resist with |
| Arm D correction: factory 2/2 with `/correct` persistence | **CONFIRMED** | route=`compute_tool`, printed 2000.0 (=5x400) and 2320.0; correction chunk id 5 persisted |
| Decision tasks (score_verdict pattern): factory 2/2 | **CONFIRMED** | both emit correct JSON verdict with correct reasoning; genuine, not keyword false-pos |

**Worst audit finding:** the "hardened" compute lane fails **silently** on single-value finance math — the 4B miscompiles the lane's own ANSWER-print into a `SyntaxError`, so the lane fires 0/6 and falls through to chat, where the API surface reports `route=chat_fallback_after_tool_miss` but the **user receives a confident, wrong number** (e.g. R$1580 for a 5-day domestic trip). It is a genuine product-behavior finding (bare-prompt control excludes a harness artifact), and it is the single reason the across-time thesis does not survive on finance. A one-line prompt hardening (or accepting the model's own printed number as v276-F33c already does for label:number lines) would likely recover most of the miss — left unpatched here because patching the lane mid-test would change the subject under measurement.

## Caveats

- **n is tiny:** 8 tasks (6 compute, 2 decision), 2 discriminating drift tasks, 2 correction tasks; single run, no repeats, no CIs.
- **The tax rules are REAL/PUBLIC** (Simples Nacional Anexo I) — this is deliberate (deterministic ground truth) but it hands the frontier a legitimate no-paste advantage the firm-specific rules (per-diem, thresholds, exposure) do not. The firm-specific rules are the clean test of learned-vs-pasted; there the factory still lost only because it could not compute.
- **Compute-lane fire is stochastic** (0/6 fresh, 2/2 post-correction on the same task family) — treat the fire-rate as a small-sample point, not a fixed property.
- **Arm C factory rows reuse `factory_base`** (identical protocol, temp 0.0, unchanged state) — marked `reused_from: factory_base`.
- Frontier latency/cost via OpenRouter (incl. provider queueing); factory on a loaded local MPS box, and its latency is inflated by the failed compute retries.

Artifacts: `results.json`, `factory_base.json`, `arms.json`, `transcripts.jsonl` (every raw answer, both sides), `ingest_check.json`, `compute_diag.log` (+ `scripts/v288_compute_lane_diag.py`), `manual_ledger.md`, `server.log` / `server2.log`.
