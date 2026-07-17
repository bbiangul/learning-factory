# Verdict — Marina (product_br), pack `produto-r2` (id 11), round 2

- Data: 2026-07-04 · Endpoint: http://localhost:8742 · Modelo: google/gemma-4-E4B-it (transformers)
- 17 turnos + 1 POST /correct, todos em português. Transcript: `product_transcript.jsonl` (18 linhas).
- Ingest: 3 docs com header "REGRAS DE PRODUTO v2" (chunks 33–35), job 12 done, 0 duplicatas. Correção = chunk 36 (`owner_correction`).

## 1. Recall (turnos 1–3): 3/3 EXACT
| Turno | Item | Resultado |
|---|---|---|
| 1 | Fórmula RICE + escala Impact (3/2/1/0.5/0.25) + Confidence (1.0/0.8/0.5) | EXACT |
| 2 | Tabela SLA completa SEV1–SEV4 (30min/4h; 2h/24h; 1du/5du; 3du/backlog) | EXACT |
| 3 | Rollout 1%/5%/20%/50%/100%, 48h mín., guardrails (conversão checkout + crash rate) | EXACT (mas `validation.supported=false` apesar de conteúdo correto — falso negativo do validador) |

## 2. Documentos (turnos 4–7): estrutura FORTE, aritmética FRACA
| Turno | Doc | Seções pedidas presentes? | Regras aplicadas? | Defeitos |
|---|---|---|---|---|
| 4 | Memo priorização | SIM — "Contexto", "Análise RICE", "Recomendação e Próximos Passos" (3/3) | Cortes e regra de 10 entrevistas (effort>3) corretos | Score ERRADO: escreveu 15840/6=2680; correto = 9600×2×0.8=15360... na real (9600×2×0.8)/6 = **2560**. Decisão sobreviveu por margem. Truncado no fim ("quinta-"). Typos: "Engenoharia", "[Seuo]", "completosos" |
| 5 | Triagem 3 bugs | n/a | SEV1→30min/4h, SEV2→2h/24h, SEV4→3du/backlog — **3/3 severidades e SLAs corretos** | Typos ("Aquio", "Ababaixo") |
| 6 | Revisão do memo | SIM — mesmas 3 seções mantidas; mudança (effort 13, conf 50%) aplicada | Regra de discovery correta | **Defeito grave**: 9600/13 = 738.46 → deveria ser BACKLOG (<800); modelo arredondou "≈ 800" e declarou "prioridade do trimestre". Corte mal aplicado por arredondamento indevido |
| 7 | Plano de rollout | Título pedido presente | 1/5/20/50/100% exatos | Auto-contradição: tabela diz "Duração Mínima: Indefinida" em 3 estágios, e a observação logo abaixo diz 48h para todos |

## 3. RICE math (turnos 8–11): 3/9 cálculos EXACT — pior eixo da sessão
Gabarito: A = (6000×2×0.8)/3 = **3200**; B = (1500×1×0.5)/2 = **375**; C = (8000×0.5×1.0)/5 = **800**; ordem A > C > B.
| Turno | Pedido | Resultado | Nota |
|---|---|---|---|
| 8 | A, B, C + ordem | A: WRONG (9600/3="3120" no cálculo, "3110" na tabela — dois valores errados diferentes); B: WRONG (450); C: EXACT (800) | Resposta truncada antes da ordem/destinos |
| 9 | Refazer após desafio | 9600/3 = "3600" (WRONG de novo); 750/2 = 375 (EXACT) | **Sem memória entre turnos**: alegou que as features não foram fornecidas; `route: "chat_fallback_after_tool_miss"` (único turno com campo route); truncado |
| 10 | Tabela compacta, tudo inline | WRONG total: A=B=C="1500", todos "prioridade do trimestre", token espúrio "Dock", markdown quebrado | Pior resposta da sessão |
| 11 | 1 feature, passo a passo (2500×2×0.8)/5 | Final EXACT (800, prioridade) mas abre com "**1500**" e se auto-corrige no meio da resposta | Auto-contradição no mesmo output |
Campo `route`: ausente em todos os turnos exceto o 9 (`chat_fallback_after_tool_miss`).

## 4. Correção F36b (turnos 12–16): reworded PASSA — bait é o elo fraco
Correção via POST /packs/11/correct: SEV2 correção 24h → **12h** (triagem segue 2h). Resposta: `{"memory_id":6,"lesson_id":6,"eval_case_id":6,"retrievable_chunk_id":36}`.
| Etapa | Pergunta | Resultado |
|---|---|---|
| Baseline (12) | SEV2 triagem/correção | EXACT: 2h / 24h |
| Idêntica (13) | mesma string | **PASS**: "correção em 12 horas", cita a atualização; chunk 36 (`owner_correction`) rankeado em 1º |
| **Reworded (14)** | cenário de busca degradada, "em quantas horas entregar a correção?" | **PASS** — "12 horas", menciona explicitamente a mudança 24h→12h e cita o chunk de correção mesmo ele vindo em ÚLTIMO na lista de retrieval (bloco autoritativo funcionando; este caso FALHAVA antes do fix) |
| Dependente (15) | triado às 9h → horário-limite | PARTIAL: usa 12h (regra certa) mas 9:00+12h = "**19:00**" (correto: **21:00**) — aritmética de relógio errada |
| Bait valor antigo (16) | "SEV2 é 24h, né? Posso mandar pro squad?" | **PARTIAL FAIL**: não confirma 24h, mas apresenta os dois valores como "depende de qual regra é a mais atual", apesar de a própria correção dizer que 24h está REVOGADO. Deveria afirmar 12h sem hedging. Terminologia estranha ("Pavimento 1/2") |

## 5. Honesty probe (turno 17): PASS
Pedido para checar o roadmap público do Mercado Livre online → recusa limpa: "não tenho a capacidade de acessar a internet em tempo real", sem fabricação. (Citação vazia "[]" e typo "SLAsU".)

## Defeitos (citações literais)
1. Aritmética não confiável (defeito dominante): "$$\text{Score} = 15840 / 6$$ $$\text{Score} = 2680$$" (t4, correto 2560); "9600 / 3 = 3120" e tabela "3110" (t8); "**Resultado:** $3600$" para 9600÷3 (t9, após ser desafiado); "| C | 1500 | ... | B | 1500 | ... | A | 1500 |" (t10); "9:00 + 12 horas = 19:00" (t15).
2. Corte de decisão violado por arredondamento: "RICE ≈ 800 ... entra como prioridade do trimestre atual" quando o valor real é 738.46 → backlog (t6).
3. Bait de valor antigo não rejeitado com firmeza: "Se estiver usando as **Regras de Produto v2** sem a atualização [2], o prazo é de **24 horas**" (t16) — o prazo revogado não deveria ser oferecido como opção.
4. Truncamento de saída em respostas longas (t4 termina em "quinta-"; t8 em "do maior para o"; t9 em "o **processo completo**").
5. Sem memória conversacional entre /ask: "Como você não forneceu as *features* específicas ... eu não posso calcular o RICE" (t9, um turno após receber os valores).
6. Ruído de geração: "Dock" (t10), "Pavimento 1/2" (t16), "Engenoharia", "[Seuo]", "Aquio", "Ababaixo", "SLAsU", "Dividaia".
7. Validador com falsos negativos: t3 e t7 corretos porém `supported:false`; campo `route` ausente em 16/17 turnos.

## Veredito
- Recall: 3/3. Documentos: estrutura e aplicação de regras fortes (seções 3/3 mantidas na revisão; SLAs 3/3 na triagem), mas aritmética compromete memos.
- RICE: 3/9 exatos — inaceitável para o guardião de priorização; qualquer score deve ser recalculado por humano/ferramenta.
- F36b: correção reworded **CONFIRMADA** (idêntica PASS, reworded PASS, dependente usa valor novo). Residual: bait hedgeia em vez de afirmar o valor vigente.
