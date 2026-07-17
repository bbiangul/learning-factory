# Multi-document procurement curriculum freeze

Frozen: 2026-07-14, before opening H1.

Purpose: teach transferable source-grounded edital extraction and finalization without training on PE17, H1, H2, or the sealed edital. The unit of learning is a small evidence-backed decision, not a complete memorized SIMPLE response.

## Boundary

- Training sources only: SEBRAE PE09 bundle, federal TIC PE 390004-78 bundle, FUNDEP health/materials edital, and the already-frozen GovMachine KB.
- Diagnostic PE17 example 177 is withdrawn. Its byte-matched challenge 46 is also withdrawn and cannot count as transfer.
- H1, H2, and S1 remain evaluation-only forever.
- No curriculum example contains more than six top-level target fields.
- No target exceeds 384 tokens.
- No application-specific rule was added to Python or Go code. Domain knowledge exists only in user-approved practice data.
- Each lesson uses tool names already present in the unchanged GovMachine harness (`get_bundle_index`, `search`, `read_lines`, or `get_monetary_values`).

## Frozen lessons

| ID | Source family | Ability | Target tokens | Prompt tokens | Preprocess at 1536 |
|---|---|---|---:|---:|---|
| T1-SEBRAE-01 | SEBRAE | own regime vs general-law inference; portal | 125 | 727 | unchanged |
| T1-SEBRAE-02 | SEBRAE | alternative certifications; technical/financial qualification | 200 | 856 | unchanged |
| T1-SEBRAE-03 | SEBRAE | preserve 12/24-month document conflict | 188 | 754 | unchanged |
| T1-SEBRAE-04 | SEBRAE | distinguish proposal/opening/dispute dates | 178 | 542 | unchanged |
| T2-TIC-01 | federal TIC | preserve cover/body number conflict; group obligation | 151 | 843 | unchanged |
| T2-TIC-02 | federal TIC | DEMO regime, value, term, 5% guarantee | 184 | 577 | unchanged |
| T2-TIC-03 | federal TIC | LG/LC/SG, CCL 16.66%, PL 10%, period base | 167 | 803 | unchanged |
| T2-TIC-04 | federal TIC | literal CCT baseline; do not invent Portaria 750 | 223 | 567 | unchanged |
| T3-FUNDEP-01 | FUNDEP | Decreto 8.241 special regime; dates | 185 | 694 | unchanged |
| T3-FUNDEP-02 | FUNDEP | portal `LOTE` label is not grouped adjudication | 177 | 841 | unchanged |
| T3-FUNDEP-03 | FUNDEP | do not invent an atestado percentage | 204 | 577 | unchanged |
| T3-FUNDEP-04 | FUNDEP | distinguish R$0 template placeholder; ANVISA obligation | 197 | 695 | unchanged |

`prepare_mlx_chat_record` audit: all rows `changed=false`; prompt grounding retained from 604 to 1,213 content characters per row. Target range is 125–223 Qwen3.5 tokenizer tokens.

## Integrity manifest

The ordered SHA-256 manifest digest for the 12 JSON files is:

`3fc2ef67de199953ec2008201b89976906f67702fa07b24f4e27a31bb39c8556`

Individual hashes:

```text
ffb7d493feb0eeeb71cdfa459b655d6ae955cb7eb35cb0f6765877496357c0f8  01_sebrae_regime_portal.json
4e1eea2771ddf40c068a5cbcac25e4836e7fe2834fd46ce6fd84dd6c3f84e168  02_sebrae_habilitacao.json
62da8e36ee198e28dd53f3f2baecc2dc68082cab727ae3d5bbafecc5e0cf71b1  03_sebrae_vigencia_conflito.json
31e49988e09a5f4b5f69f52410f97accf71cc065f13079fc46caed75c1c6705c  04_sebrae_datas_objeto.json
77d7e69d8d6a359606ee5c00b9640f542cf2099b2995fcf2170ece2de8b2774a  05_tic_identidade_grupo.json
30356365ec6e4b7a351815926aff5bd93aea5c692e8efbfdc5a452975b45ba31  06_tic_contrato_garantia.json
7da9598f509867e33821aa8101774fa1cec883ba6c1d2280c30a43d582cc9214  07_tic_financeiro.json
9b43f86583f85a8c4577823944477d89319bad1ae08d3dc6f753fc1b6df3070e  08_tic_baseline_atestados.json
94e726a0dd122e039bb8aceb13754451d4c0c8ed76e9a0b1f557e3fb23b0f016  09_fundep_regime_datas.json
4d8c214bf080d57d6e2a931c28dd482811e5bedb795a642e867eae6aecb431b6  10_fundep_lote_nao_grupo.json
340785c4d0f2acc8f79bff9610589706e4227fc314d55a914f255d2c69f0fbb1  11_fundep_habilitacao_vigencia.json
bc00172dda604f844806d00bf371974fc92d195c6ad278b79b0976262933d6ef  12_fundep_entrega_valor_template.json
```

The curriculum is frozen now. Any later change creates a new version and invalidates comparisons made under this manifest.
