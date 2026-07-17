# Multi-document procurement curriculum v3 atomic freeze

Frozen: 2026-07-14, after round 12 was refused and before importing or training
any V3 example.

Purpose: test a low-entropy curriculum step after two high-entropy V2 passes
produced partial but never exact direct fit. The lessons keep the same source
grounding and GovMachine field vocabulary while reducing each final target to
three or four top-level fields.

## Boundary

- Sources remain only the previously approved federal TIC, SEBRAE, and FUNDEP
  excerpts. No H1 prompt, target, value, line reference, or tool result is
  present.
- H1 remains evaluation-only; H2 and the sealed edital remain unopened.
- All lessons use the unchanged generic `search` tool and end in a checked final
  JSON answer.
- Targets have 3-4 top-level fields and 85-131 Qwen3.5 tokens.
- Full prepared rows have 533-625 tokens and require no preprocessing at the
  frozen 1,536-token limit.
- This is not duplicated V2 data: prompts and answer contracts are new atomic
  subtasks. It tests curriculum entropy, not benchmark memorization.

## Frozen lessons

| ID | Source | Atomic ability | Target tokens | Full tokens |
|---|---|---|---:|---:|
| T5-TIC-IDENTITY-ATOMIC | federal TIC | conflicting identifier + buyer | 104 | 588 |
| T5-FUNDEP-REGIME-ATOMIC | FUNDEP | identifier + special regime | 85 | 543 |
| T5-SEBRAE-DATES-ATOMIC | SEBRAE | URL + three distinct times | 131 | 618 |
| T5-FUNDEP-DATES-ATOMIC | FUNDEP | session + dates + explicit absence | 97 | 573 |
| T5-TIC-ITEMS-ATOMIC | federal TIC | group rule + value | 86 | 561 |
| T5-FUNDEP-ITEMS-ATOMIC | FUNDEP | portal lot vs item adjudication | 111 | 625 |
| T5-SEBRAE-FINANCE-ATOMIC | SEBRAE | indices + equity | 94 | 533 |
| T5-TIC-FINANCE-ATOMIC | federal TIC | independent thresholds | 120 | 600 |
| T5-SEBRAE-CONTRACT-ATOMIC | SEBRAE | SRP + term conflict | 110 | 592 |
| T5-TIC-CONTRACT-ATOMIC | federal TIC | contract + guarantee | 103 | 579 |
| T5-SEBRAE-RISK-ATOMIC | SEBRAE | safe conflict clarification | 115 | 582 |
| T5-FUNDEP-RISK-ATOMIC | FUNDEP | placeholder + absent percentage | 129 | 598 |

## Preregistered round 13

- Parent remains champion adapter 4.
- The new cohort must be exactly the 12 V3 files after visible UI import.
- Keep Round 12's one trainable tail layer, rank 8, learning rate `1e-5`,
  3 requested passes capped at 96 updates, 1,536-token limit, and 13 GiB guard.
- Structural replay/action balancing and every promotion/H1 gate remain
  unchanged.
- Exact GovMachine SIMPLE remains forbidden unless the frozen H1 gate passes;
  MEDIUM and DEEP remain downstream of SIMPLE.

Visible-UI import produced exactly database examples `202-213`; their parsed
`messages` and `tools` values match the 12 frozen files. The preregistered
selector chooses exactly those 12 zero-attempt examples, replay IDs
`1, 40, 70, 71, 72, 144, 171, 176`, and 13 global structural copies cycling
over `71, 72, 148, 151`. The resulting training set is 33 rows: 3 plain,
15 tool-call targets, and 15 final-answer targets.

Frozen implementation hashes:

- Config: `e5489bd1163118e1a788142ab49ea01d9ae42e43976996fcfef54291e90fb502`
- Controller: `a1a83fe5407b81b368d36355004d9a10e8198e1b97d9136af02ef56a6e2de31d`

## Integrity manifest

Ordered manifest digest:

`546f072e1a4a80c875929ab31005020aa426ce0fe3b134d489c37fc7d30c00d0`

```text
07ac079445053e511d8dd2bb1c356fbea6b57fb9778650de554140490b0ace74  01_tic_identity_atomic.json
0b3c3bdb173c56dfdfa8c3a71eecd4e835b20aebf50f68c78267465ef3814e78  02_fundep_regime_atomic.json
7209a384f091828128f369fd8bcce142044dcd69a8caf45b5bd4a09df97cb29e  03_sebrae_dates_atomic.json
394b12a6ef311771ef0a63fd8f74cfbbc1df14240152a52c2f651b48bfb8bb5c  04_fundep_dates_atomic.json
fd638f08f63498bc1ec2c0ec3a1db60218f5db9501fae9a01049800709fdeb23  05_tic_items_atomic.json
1a1c0cdf1836fdec137427f0ab63ae4c61d33403595245e54de68407b517c6f0  06_fundep_items_atomic.json
b6f30131a2c9b0d97a72ec30991ca4e2cd727011b570c5c924c93eb2f0a11a25  07_sebrae_finance_atomic.json
b74f96549f109d481afcf94b97623e00772bf4913d618e28880c2e73ed31a8ea  08_tic_finance_atomic.json
fb13fe4d95de66fe6b88359b62ce943b004d267d5e26499812be62ceb667ac4d  09_sebrae_contract_atomic.json
f6bdaa9fbea8474d5bc87138a8bc56388aa0674582f2aac0dd9abfee1805b761  10_tic_contract_atomic.json
339cf02fbbaa556c848195b287531fe27831f5df4d62d4a3b2765a5a4944aa7f  11_sebrae_risk_atomic.json
b0edafa8d72be14dca9a23a28dd0624e0c9af321403c5e0f54ac02117745059a  12_fundep_risk_atomic.json
```
