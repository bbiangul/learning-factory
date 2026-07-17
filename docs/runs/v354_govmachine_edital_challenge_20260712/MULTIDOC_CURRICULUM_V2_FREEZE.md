# Multi-document procurement curriculum v2 freeze

Frozen: 2026-07-14, after round 9 was refused and before any v2 example was
imported or trained.

Purpose: reinforce the unchanged GovMachine extraction contract across
independent non-H1 source families while preserving initial-tool,
continuation-tool, final-answer, and ordinary replay states.

## Boundary

- Sources are still only the previously approved federal TIC, SEBRAE, and
  FUNDEP curriculum excerpts. No H1 value, sentence, line reference, prompt,
  target, or tool result appears in these files.
- H1 remains evaluation-only. H2 and the sealed edital remain unopened and are
  the independent confirmation/final sets.
- The schema field names are part of the unchanged GovMachine harness, not
  edital-specific code. Python and Go contain no procurement value or rule.
- Every row uses the existing generic `search` tool, ends in a checked final
  answer, has exactly six top-level fields including `fontes`, and stays below
  384 Qwen3.5 target tokens.
- This is a new curriculum version; the refused v1 files and adapter6 remain
  immutable audit evidence.

## Frozen lessons

| ID | Source | Contract reinforced | Target tokens | Prompt tokens | Preprocess at 1536 |
|---|---|---|---:|---:|---|
| T4-TIC-IDENTITY | federal TIC | identity/regime/conflicting number | 164 | 559 | unchanged |
| T4-FUNDEP-IDENTITY | FUNDEP | identity/special regime | 140 | 538 | unchanged |
| T4-SEBRAE-DATES | SEBRAE | portal and separated dates | 170 | 548 | unchanged |
| T4-FUNDEP-DATES | FUNDEP | portal/dates with explicit absence | 159 | 521 | unchanged |
| T4-TIC-ITEMS | federal TIC | grouped adjudication and regime | 192 | 534 | unchanged |
| T4-FUNDEP-ITEMS | FUNDEP | portal LOTE versus item adjudication | 188 | 592 | unchanged |
| T4-SEBRAE-QUALIFICATION | SEBRAE | financial/technical/certification schema | 183 | 532 | unchanged |
| T4-TIC-QUALIFICATION | federal TIC | independent financial thresholds | 196 | 572 | unchanged |
| T4-SEBRAE-CONTRACT | SEBRAE | SRP and conflicting contract term | 144 | 533 | unchanged |
| T4-TIC-CONTRACT | federal TIC | contract versus guarantee timing | 126 | 530 | unchanged |
| T4-SEBRAE-RISK | SEBRAE | safe conflict classification | 173 | 497 | unchanged |
| T4-FUNDEP-RISK | FUNDEP | placeholder/absence risk classification | 193 | 522 | unchanged |

All prepared sequences are unchanged; maximum prepared length is 784 tokens.
Prompt grounding is 439-691 content characters.

## Preregistered round 10

- Parent: champion adapter4, never refused adapter6.
- New cohort: exactly the 12 v2 rows after visible UI import.
- Replay: deterministic structural selection across plain, initial call,
  continuation call, and final answer.
- Training: two complete epochs. Set the update ceiling to 64; the exact
  structurally balanced dataset size is determined before launch and therefore
  yields at most 64 updates. Memory settings, rank, learning rate, trainable
  layers, tokenizer limit, and every gate remain unchanged.
- Promotion remains fail-closed. No exact GovMachine harness run unless the
  frozen H1 gate passes.

Round 9 supplied the rationale without contributing training content: one
schema-sensitive H1 answer moved semantically after a single exposure, while
zero exact leaves improved and one continuation-call task regressed due to
stage-skewed replay. Round 10 tests the generic remedies—structural replay and
two full passes—not H1 memorization.

## Integrity manifest

Ordered manifest digest:

`c245cc401528a6befe575bd044426e365fd0c3faf70d641ff496ae3942894dde`

```text
76e5177aaa0c839b0fc133ef4018fe1e1676418408745a541572b88818930fab  01_tic_identity_schema.json
d710b5a354866520daa36be5842bc083b02c8ca345caaec30b31fd870cca0297  02_fundep_identity_schema.json
fdf6f2de76559194f24d7dffdb9323cf70b09b5ecff406c539948ec209543d19  03_sebrae_dates_schema.json
430a10cfa4a5f691cb4ba51e3fa4a460523dedbb6e05a671a80ad3e6ede683d1  04_fundep_dates_schema.json
6eaa7e0cf19021313baf31f50acc61c564ffaaeeca67692f89dfc71765830d4e  05_tic_items_schema.json
6b2eafeb679c2547bf87bc9e557c03aced1d9a7b28cfbaa9062e80d28eb990d5  06_fundep_items_schema.json
f16b40deebe10840ec30a96f7d793a594e606896d80c9f376ef026e6a385ea51  07_sebrae_qualification_schema.json
52c0c100b91c9933a690cc88bb22266ba99a136329b63ae394b131dab6ec4996  08_tic_qualification_schema.json
41c09c2812992f31ec1547a4bcd71a8231acd540928cd332d939d87540690a2f  09_sebrae_contract_schema.json
20027e80883bc618b8a2d89a14674d7851bfdc1b82c138e6827c30eaf2dce785  10_tic_contract_schema.json
fb3c6408627983d1dde3a9452bc4269bdeccf3f86b80733fa32716b978d5dc06  11_sebrae_risk_schema.json
d1227725b6c1b12119eb48ed128bf804e6a5e27df530eb8fb822b106d9379728  12_fundep_risk_schema.json
```

