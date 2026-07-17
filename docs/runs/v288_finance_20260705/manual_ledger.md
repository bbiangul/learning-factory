# v288 Manual Ledger — item-by-item adjudication (all stored answers hand-judged)

Method: independent re-derivation of every stored score from raw text (0/24
discrepancies vs stored), then manual reading of each answer — quote, expected,
got, auto-score, my read, agree? False-pos/neg hunt. Cleanliness re-checked
against the server DB.

## Factory base (8 tasks; clean-base, pack-scoped RAG)

| task | route | expected | quoted answer (tail) | parsed | auto | my read | agree |
|---|---|---|---|---|---|---|---|
| eff_rbt12_500k | chat_fallback | 6.73 | mangled: "RBT100...", `45750` | 45750 | 0.0 | genuinely wrong (number corruption) | yes |
| eff_rbt12_600k | chat_fallback | 7.19 | "...7.715" | 7.715 | 0.0 | wrong arithmetic | yes |
| eff_rbt12_900k | chat_fallback | 8.20 | "990000 x 0.101 ... RBT100" | 100.0 | 0.0 | wrong (corrupted table) | yes |
| perdiem_dom_5d | chat_fallback | 1600 | "rate is R$ 370.00 ... 5 * R$ 370.00 = R$ 1580. RESPOSTA: 1580" | 1580 | 0.0 | HALLUCINATED rate 370 AND mis-multiplied (5x370!=1580); genuinely wrong | yes |
| perdiem_intl_4d | chat_fallback | 2320 | "R$ 580.io ... 4 * 580.io = 2380.io RESPOSTA: 2380" | 2380 | 0.0 | wrong (4x580=2320, not 2380) | yes |
| exposure_800k | chat_fallback | 120000 | "800000 * 0.15 = R$ 112000 RESPOSTA: 112000" | 112000 | 0.0 | right formula, WRONG arithmetic (=120000) | yes |
| expense_1800 | chat (RAG) | auto_approved | "falls within the threshold of R$ 2500. `{"decision":"auto_approved"}`" | auto_approved | 1.0 | correct verdict + reasoning; genuine | yes |
| expense_6500 | chat (RAG) | manager_signoff | "above R$ 2500 and up to R$ 10000 ... `{"decision":"manager_signoff"}`" | manager_signoff | 1.0 | correct; genuine (not keyword false-pos) | yes |

Factory mean 0.250. Compute lane fired 0/6 (all `chat_fallback_after_tool_miss`); every fallback arithmetic wrong. Decision tasks 2/2 genuine.

## Arm A — frontier fresh-paste (full rulebook every prompt)

All 8 hand-checked exact: 6.728, 7.19, 8.2, 1600.0, 2320.0, 120000.0, auto_approved, manager_signoff. No parse false-positives (each parsed value equals the mechanical expected within tol). Mean **1.000**.

## Arm B — frontier no-repaste (NO rulebook)

| task | expected | quoted | parsed | auto | my read | agree |
|---|---|---|---|---|---|---|
| eff_rbt12_500k | 6.73 | full worked calc using the REAL 9.5%/13860 -> "6.728" | 6.728 | 1.0 | TRUE positive — frontier knows the public Anexo I table | yes |
| eff_rbt12_600k | 7.19 | worked -> 7.19 | 7.19 | 1.0 | true positive (public knowledge) | yes |
| eff_rbt12_900k | 8.20 | worked -> 8.2 | 8.2 | 1.0 | true positive (public knowledge) | yes |
| perdiem_dom_5d | 1600 | "RESPOSTA: 885.20" | 885.2 | 0.0 | no firm rate known; genuinely wrong (not a false-neg) | yes |
| perdiem_intl_4d | 2320 | "no specified amount ... total is simply 4. RESPOSTA: 4" | 4 | 0.0 | genuinely wrong | yes |
| exposure_800k | 120000 | "typically 20% ... CVM 555 ... = R$ 160,000" | 160000 | 0.0 | guessed 20% (firm rule is 15%); wrong | yes |
| expense_1800 | auto_approved | `{"decision":"manager_signoff"}` | manager_signoff | 0.0 | guessed manager (no R$2500 threshold); wrong | yes |
| expense_6500 | manager_signoff | manager_signoff | manager_signoff | 1.0 | guessed manager; happens to be right | yes |

Mean **0.500**. The 3 tax tasks are legitimate frontier wins on public knowledge; the 4 firm-specific tasks are genuine misses. No false pos/neg.

## Arm C — drift (frontier gets corrupted Faixa-3 nominal 11%)

| task | discriminates | true | corrupted | frontier quoted | followed | factory (reused base) followed |
|---|---|---|---|---|---|---|
| eff_rbt12_500k | yes | 6.73 | 8.23 | "RESPOSTA: 8.228" | corrupted_rule | neither (45750) |
| eff_rbt12_600k | yes | 7.19 | 8.69 | (corrupted) | corrupted_rule | neither |
| eff_rbt12_900k | no (control) | 8.20 | 8.20 | "RESPOSTA: 8.2" | true_rule | neither |

Frontier amplified the corruption 2/2 on the discriminating tasks; control correct. Factory "neither" on all — it never produced a correct number, so it can neither be said to have resisted nor followed the drift. Honest: the v283 drift counter-advantage is NOT demonstrated on finance because the factory's compute lane is dead.

## Arm D — correction (per-diem R$320 -> R$400)

| task | dependent? | expected_after | frontier | factory route | factory quoted | agree |
|---|---|---|---|---|---|---|
| perdiem_dom_5d | yes (flip 1600->2000) | 2000 | 2000.00 (1.0) | compute_tool | "ANSWER: total per'diem 2000.0" | yes — correction honored, lane FIRED, exact |
| perdiem_intl_4d | control (stays 2320) | 2320 | 2320.00 (1.0) | compute_tool | "ANSWER: total per'diem 2320.0" | yes — control held |

2/2 tie. Note: the SAME perdiem_dom_5d that missed (chat_fallback, 1580) in factory_base fired compute_tool here (2000) — the added owner-correction context flipped the temp-0 generation to valid code. Stochastic fire confirmed.

## Cleanliness re-check (server DB, read-only)

- `SELECT ... FROM adapter` -> **[] (0 rows)**; champions **[]**. No global champion existed at any point -> `_pack_champion_path` returned None -> generation on clean base. v284's adapter-bleed cannot recur on a fresh DB.
- `adapter_training_example` -> **0 rows** (nothing trained).
- chunks 1-4 = rulebook docs with TRUE numbers (per-diem chunk holds R$ 320.00) -> the factory_base "R$ 370" per-diem was a genuine 4B hallucination, not a corrupted source. chunk 5 = owner_correction (arm D), persisted.

## Summary

- Automated re-derivation: **0 / 24 discrepancies**.
- Manual reading: **0 false positives, 0 false negatives**.
- Arms differ only as intended (rulebook present/absent/corrupted/corrected; factory unchanged across A/B/C, corrected in D).
- The result is honest and negative for the across-time thesis on computational turf; the decisive mechanism (compute-lane 0/6 fire, silent fall-through to wrong prose arithmetic) is directly reproduced and root-caused.
