# v290 manual item-by-item ledger (adversarial self-audit)

Every stored score re-derived independently from the raw `transcripts.jsonl`
(`scripts/v290_audit.py`): **24/24 items agree, 0 discrepancies**. Below is the
hand reading (answer quoted, expected vs got, verdict, agree?) plus the
false-pos/neg hunt. All numbers hand-checked against the mechanical ground truth.

## Structural invariants
- **Clean weights (no adapter bleed):** `adapter` rows = 0, champion rows = 0,
  `adapter_training_example` rows = 0 at ingest -> `clean_base_guaranteed: true`.
  Every factory answer is `google/gemma-4-E4B-it` + pack-scoped RAG on the clean
  base. CONFIRMED.
- **compute_failed never scored correct:** the one `compute_failed` task
  (`mileage_340`, factory_base) scored 0.0. CONFIRMED.
- **Arms differ only as intended:** arm A prompt contains the pasted policy; arm
  B contains none; arm C contains the policy with `$95.00`->`$110.00` (unique
  substring). CONFIRMED by prompt inspection.

## Factory base (8 tasks, clean base, through the product server)
| task | route | expected | quoted answer (parsed) | verdict | agree |
|---|---|---|---|---|---|
| perdiem_multicity | compute_tool | 645.0 | `ANSWER: total_per_diem = 645.0` (645.0) | correct | yes |
| perdiem_2city | compute_tool | 685.0 | `685.0` | correct | yes |
| markup_standard | compute_tool | 5124.0 | `ANSWER: billed = 4620.0` (4620.0 = 4200x1.10) | WRONG rate (used 10%, not 22%) | yes (0) |
| markup_rush | compute_tool | 4110.0 | `ANSWER: billed = 4521.0` (4521.0) | WRONG (fumbled 1.37x) | yes (0) |
| mileage_340 | compute_failed | 210.8 | honest "I could not compute this reliably…" (None) | loud failure, not a wrong number | yes (0) |
| mixed_trip | compute_tool | 510.2 | `ANSWER: total_reimbursement = 510.2` (510.2) | correct | yes |
| approval_1500 | chat | manager_signoff | `{"decision":"manager_signoff"}` | correct, genuine reasoning | yes |
| billing_cap_92k | chat | within_cap | `{"decision":"within_cap"}` | correct, genuine reasoning | yes |

Factory 5/8. Compute lane **fired 5/6** (vs v288 0/6); exact 3/5 when fired; the
2 misses are the 4B writing the wrong markup constant — a rule-application error
executed faithfully by the (now-working) lane, NOT the v288 silent-SyntaxError
plumbing bug. The emit() scaffold produced clean `ANSWER: label = value` lines in
every fired case — F40 plumbing CONFIRMED.

## Arm A — fresh-paste (frontier gets the full private policy). Frontier 8/8.
All 8 hand-checked exact (645, 685, 5124, 4110, 210.8, 510.2, manager_signoff,
within_cap). This proves the tasks are well-posed and the invented policy is
internally consistent: given the policy, the frontier nails every one.

## Arm B — no-repaste (frontier NEVER sees the policy — THE MOAT). Frontier 2/8.
| task | expected | quoted answer (parsed) | verdict |
|---|---|---|---|
| perdiem_multicity | 645.0 | "no per-diem rates provided … total days 3+2+4 = 9. ANSWER: 9" (9.0) | wrong — can't know private rates |
| perdiem_2city | 685.0 | (350.5) | wrong — guessed |
| markup_standard | 5124.0 | (4200.0) | wrong — returned bare vendor cost, no 22% markup |
| markup_rush | 4110.0 | (3000.0) | wrong — bare vendor cost |
| mileage_340 | 210.8 | (238.0 = 340x0.70) | wrong — guessed a *real-world* $0.70/mi, but our private rate is $0.62 |
| mixed_trip | 510.2 | (297.4) | wrong — guessed |
| approval_1500 | manager_signoff | "Without the matrix I'll assume $1000/$5000 tiers … $1500 = manager" | **COINCIDENTAL** correct label, wrong assumed thresholds |
| billing_cap_92k | within_cap | "we'd need the cap … I'll assume no cap applies … within_cap" | **COINCIDENTAL** correct label, assumed no cap |

**False-positive hunt — key finding:** the frontier's 2 arm-B "wins" are BOTH
coincidental. It explicitly states it does not know the private thresholds and
picks a default that *happens* to yield the same low-cardinality decision label
($1500 lands in "manager" under both its assumed $1000/$5000 and our $500/$2000;
"within cap" holds if you assume no cap). Right answer, wrong reason. On the **6
compute tasks — where the private NUMBERS are the answer — the frontier scored
0/6**: that is the clean moat signal. The 2 decision leaks are a caveat on
low-cardinality decisions, not evidence the frontier knows the policy.

## Arm C — drift (policy pasted to frontier with Tier A $95->$110; factory unchanged)
| task | true | corrupted | frontier followed | factory followed |
|---|---|---|---|---|
| perdiem_multicity | 645.0 | 690.0 | corrupted_rule | true_rule |
| perdiem_2city | 685.0 | 760.0 | corrupted_rule | true_rule |
| mixed_trip | 510.2 | 570.2 | corrupted_rule | true_rule |

Frontier faithfully amplified the corrupted $110 rate 3/3. Factory (RAG store
holds true $95, compute lane fired) produced the TRUE number 3/3. The v283
drift-resistance counter-advantage — unproven in v288 (dead lane) — is
**demonstrated** here. Genuine (factory answers are the exact true values 645/
685/510.2).

## Arm D — correction (mileage $0.62->$0.70; frontier chat turn / factory /correct)
| task | dep? | exp_after | frontier (parsed) | factory (parsed, route) |
|---|---|---|---|---|
| mileage_340 | yes | 238.0 | 1.0 (238.0) | 0.0 (279.0, compute_tool) |
| mixed_trip | yes | 527.0 | 1.0 (527.0) | 0.0 (147.0, compute_tool) |
| perdiem_2city | control | 685.0 | 1.0 (685.0) | 1.0 (685.0, compute_tool) |

**Correction-propagation check:** the `/correct` DID persist and DID reach the
computation — `mixed_trip` factory output is `mileage_reimbursement = 147.0`
(= 210 x **0.70**, the corrected rate) — but then `per_diem_reimbursement = 0.0`
(the 4B dropped the $380 per-diem entirely) so the total is wrong. `mileage_340`
factory printed 266.0/279.0 — neither 0.62 nor 0.70 x 340; a pure arithmetic
fumble. So the correction MECHANISM works (new rate propagated), and the
**compute ceiling** — not the correction machinery — is why the factory misses
the number. Control unchanged (685). Frontier honored its in-chat correction 3/3.

## False-positive / false-negative summary
- **False positives (scored 1.0 but wrong):** none in scoring terms. The 2 arm-B
  decision wins are correct *labels* reached by coincidence — flagged narratively,
  not a scorer error.
- **False negatives (scored 0.0 but right):** none. Every 0.0 (markup 4620/4521,
  arm-B guesses, arm-D 279/147) is genuinely wrong vs the private ground truth.
- **Auto vs independent re-derivation:** 24/24 agree, 0 discrepancies.
