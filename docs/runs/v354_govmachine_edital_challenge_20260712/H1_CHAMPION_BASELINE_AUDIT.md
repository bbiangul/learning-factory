# H1 champion baseline audit

Measured: 2026-07-14, after the six H1 challenges were frozen and before the
multi-document curriculum was trained.

## Identity and isolation

- Model: `mlx-community/Qwen3.5-4B-MLX-4bit`
- Champion: `pack1-adapter4`
- Champion training-example IDs:
  `[1, 11, 21, 31, 40, 50, 60, 70, 71, 72, 101, 130, 144, 148, 151, 152, 169, 170, 171, 172, 173, 174, 175, 176]`
- Evaluation surface: native `/v1/chat/completions`, with each frozen challenge's
  unchanged messages, tools, target, deterministic decoding, and exact native
  trajectory scorer.
- H1 challenge IDs: `47` through `52`.
- None of the six H1 prompts, tool results, or targets was present in the
  champion lineage or in an active training example.

## Exact baseline

| Challenge | Ability | Exact score |
|---:|---|---:|
| 47 | identity and principal regime | 0.0 |
| 48 | portal and operational dates | 0.0 |
| 49 | item/adjudication structure | 0.0 |
| 50 | technical and financial qualification | 0.0 |
| 51 | SRP, terms, guarantee, subcontracting | 0.0 |
| 52 | contradictions and safe risk judgment | 0.0 |

Mean: `0.0`. Wins available: all six. The gate is therefore not saturated.

## Semantic error audit

- **47:** Several facts were recognizable, but the answer used incompatible
  keys (`certame`, `órgão`, `regime_principal`, `modalidade`, `objeto`) and did
  not provide the required literal sources.
- **48:** Several dates were recognizable, but the schema paths were wrong and
  exact source support was absent.
- **49:** Quantity and unit value were largely recovered, but the answer did not
  preserve the required avulso-versus-group/adjudication structure and did not
  satisfy the schema or source contract.
- **50:** Most substantive requirements were recognizable, but the answer
  mislabeled `PL` as *Plano de Liquidação*, used incompatible keys, and omitted
  the required sources.
- **51:** A material semantic error conflated the insurance-guarantee timing
  (90 days after contract end) with the registration-record term, producing an
  unsafe `vigência_ata` claim.
- **52:** The answer missed the literal Annex A/Annex E contradiction and emitted
  a bloated, duplicate-key treatment of the quantity/adhesion ambiguity rather
  than a bounded clarification flag.

This is a clean transfer baseline: the champion has useful generic extraction
behavior, but it does not satisfy any frozen H1 structured decision. Any later
gain must come from transferable curriculum learning because H1 remains
evaluation-only.

