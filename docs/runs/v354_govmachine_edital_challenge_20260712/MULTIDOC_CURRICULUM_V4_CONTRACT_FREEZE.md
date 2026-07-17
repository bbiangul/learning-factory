# Multi-document procurement curriculum v4 contract freeze

Frozen on 2026-07-14 after Round 14 was refused and before any V4 import or
training.

## Hypothesis

Round 14 increased direct V3 lesson fit from 0.0375 to 0.172917, but produced
zero exact lessons and zero H1 wins. Its outputs retained many facts while
drifting field names, qualifiers, and source-object shapes.

V4 tests one curriculum variable: four small field groups from GovMachine's
public SIMPLE output contract, each repeated once for every approved source
family. The model therefore sees four stable schemas three times each instead
of a mostly distinct answer shape per lesson. Capacity, update count, parent,
and promotion gates remain unchanged from Round 14.

## Adaptive-development boundary

H1 has already been evaluated in earlier rounds. V4 contains no H1 prompt,
target, value, locator, document text, or tool result, and its keys are derived
mechanically from the production GovMachine SIMPLE contract. Nevertheless,
future H1 results are adaptive development evidence, not a clean final
generalization estimate. H2 remains semantically unopened and is the next clean
validation source; the final sealed edital remains untouched.

No H1 exact answer was used to choose a source fact or target value. This
boundary is explicit to prevent an iterative H1 campaign from being
misrepresented as non-adaptive transfer.

## Frozen derivation

Public contract source:

- `/Users/brunobiangulo/projects/govmachine/goreason/agentic/edital_extraction.go`
- SHA-256: `5c10f868f969249c361eff72bdefaf160bed085a2eb7b18099846dd08cfa9a7d`
- selected contract groups:
  1. identity: `numero_edital`, `orgao_licitante`, `modalidade`,
     `lei_aplicavel`, `fontes`;
  2. session: `tipo_sessao`, `sistema_compras`, `sistema_compras_url`,
     `data_abertura`, `prazo_proposta`, `fontes`;
  3. value/adjudication: `valor_estimado`, `is_srp`, `modo_adjudicacao`,
     `estrutura_disputa`, `fontes`;
  4. decision: `vigencia_contrato`, `garantia_contratual`,
     `habilitacao_tecnica_resumo`, `pontos_de_atencao`, `fontes`.

Approved source documents are unchanged:

- SEBRAE edital SHA-256
  `ffe6ddf3985610b518c7d92233fbcd0435e552f254e2f8c903b86a3c7c6e5d7c`;
- federal TIC edital SHA-256
  `3cb396a4dd4adedeebf4aa25e4b95bf03d6a7b639a2bee6aa9eeacccca7a60cb`;
- FUNDEP edital SHA-256
  `5403ab5c6650c99f393bb3cd31cd1369099ab7b8274c14aad49f73ca2580d6d4`.

Each group has exactly one SEBRAE, one TIC, and one FUNDEP example. Every
trajectory uses only the generic `search` tool and ends in a checked final JSON
object. No target exceeds six top-level fields.

## Frozen preflight

The Qwen3.5 tokenizer and the production training preprocessor were run at the
Round 14 maximum of 1,024 tokens. Every row is accepted unchanged and every
target remains byte-identical.

| file | group | full tokens | prompt | completion | grounding chars |
|---|---|---:|---:|---:|---:|
| 01 SEBRAE | identity | 716 | 505 | 211 | 541 |
| 02 TIC | identity | 817 | 547 | 270 | 612 |
| 03 FUNDEP | identity | 717 | 503 | 214 | 516 |
| 04 SEBRAE | session | 790 | 518 | 272 | 594 |
| 05 TIC | session | 749 | 518 | 231 | 628 |
| 06 FUNDEP | session | 798 | 513 | 285 | 569 |
| 07 SEBRAE | value/adjudication | 715 | 521 | 194 | 548 |
| 08 TIC | value/adjudication | 707 | 511 | 196 | 590 |
| 09 FUNDEP | value/adjudication | 730 | 534 | 196 | 658 |
| 10 SEBRAE | decision | 855 | 566 | 289 | 677 |
| 11 TIC | decision | 846 | 565 | 281 | 690 |
| 12 FUNDEP | decision | 809 | 550 | 259 | 742 |

Maximum full row is 855 tokens; minimum supervised completion is 194 tokens;
minimum pre-target grounding is 516 characters. No truncation or preprocessing
change is required.

## Preregistered Round 15

- Parent: champion `pack1-adapter4`.
- New cohort: exactly the 12 V4 files after visible UI import.
- Base: `mlx-community/Qwen3.5-4B-MLX-4bit`.
- LoRA rank/scale: 8/16; insertion layers: 4.
- Trainable tail layers: 2.
- Updates: 96; learning rate: `1e-5`; batch size: 1.
- Maximum training length: 1,024; physical-memory guard: 13 GB.
- Config SHA-256:
  `8c4df862c9bd6811c9f4aeeb623e97ea335f04a60a734cd28efa7df1b1c7ae13`.
- Controller SHA-256:
  `a1a83fe5407b81b368d36355004d9a10e8198e1b97d9136af02ef56a6e2de31d`.

The selector must choose only the newly imported zero-attempt cohort plus its
ordinary champion replay. Exact IDs and balanced row counts must be verified
before optimizer execution. If selection differs, stop the run.

Promotion remains fail-closed. The separate H1 development gate remains mean
at least 0.75, at least two H1 wins, zero material regressions, retention 12/12,
and clean lineage. The exact GovMachine SIMPLE harness remains forbidden unless
that gate passes; MEDIUM and DEEP remain downstream of SIMPLE. No checkpoint
may be selected using H1.

## Integrity manifest

Ordered path-independent manifest digest:

`170239a36c5d442d1b54c3d3cdb90f6863e50f38593504b15c1d127e849af026`

```text
f662daef394c3aeb01dd4be4bf28944e4bbdf741ee65fd3fa22dd36cf9b298f6  01_sebrae_identity_contract.json
35779a2f380690d5b35f3ec91afa3eb556c133d230ae65551c87d074c4d6e484  02_tic_identity_contract.json
e606a53571831b5050bef23f57a8bfbb5a0557d92ea0518e657c62b9b75c7e93  03_fundep_identity_contract.json
14f7fa506e2bd3cf89030ebead1ebedbe29a3c83ff157cdb1de515ba48398c12  04_sebrae_session_contract.json
cd14098ec7abf9654c07fa1ef70fe0632bf06da6ebc3ba4c2a3ee02f5e066c6d  05_tic_session_contract.json
b36c2f72bb89c993fc5ca26ae5900619d12bba0c8cdb799aabe3b25b9a3159eb  06_fundep_session_contract.json
a8fab5e1b12ad45b54b9629b35815d07114b2d63411d98ef5f72bbdae51edd74  07_sebrae_value_contract.json
addd659c0e2cddf294a80b7c9ab2b81fc1c97b75b4ceb18da67de1903a9f3f42  08_tic_value_contract.json
29eda2e853b4a0ea979200ba414da051b5846dda81010fe746f2b0e2f8c7a13e  09_fundep_value_contract.json
9acabb04ef845cde15cdb3efa212fb56607626f02789fe54d8330deb37767f82  10_sebrae_decision_contract.json
5202a2f2e227843c0103d92b3be94372838539aad9045aea8bdc1b333e125230  11_tic_decision_contract.json
de3ca16300d60b4f1ffb302d08448f00377911ae24424e0c65bf810a68b1fcfe  12_fundep_decision_contract.json
```
