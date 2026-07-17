# Qwen3.5 multi-document procurement transfer freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before semantic inspection of any
new training or holdout PDF listed below.

## Objective

Teach a small, local, model-agnostic cognitive core transferable Brazilian
procurement extraction behavior, then measure it in the unchanged GovMachine
SIMPLE / MEDIUM / DEEP harness against `deepseek/deepseek-v4-flash`.

This campaign must not count exact-answer memorization, retrieval replay, a
filename route, or an application-specific postprocessor as learning. The model
is the only harness component that may differ in the final comparison.

## Existing diagnostics excluded from transfer claims

- `Edital_PE_17-2026.pdf` remains a development diagnostic source only.
- Checked trajectory example 177 is withdrawn. Its 3,191-character complete
  PE17 answer was paired with context that the 1,344-token preprocessor reduced
  to empty strings. It is not eligible for future Practice.
- Locked challenge 46 is byte-matched to that correction. It may describe
  correction fit, but it is not an independent holdout and cannot support a
  generalization claim.
- The retired PE07 source
  `/Users/brunobiangulo/Downloads/PE 07-2026 - Desenvolvimento de IA.pdf`
  must not be trained or re-run.

## Training-only source families

Only these sources and the two frozen GovMachine knowledge files may contribute
text, labels, examples, or corrections to the multi-document curriculum.

### T1 — SEBRAE PE 09/2026 bundle

- `Edital_PE_09-2026.pdf` — `ffe6ddf3985610b518c7d92233fbcd0435e552f254e2f8c903b86a3c7c6e5d7c`
- `Anexo_I_Termo_de_Referência.pdf` — `5f64776eba3f7ed277facd63691d5c491264ceecf5e2359ceb93337b62103bf0`
- `Anexo_II_-_Declaração_de_ME-EPP.pdf` — `5698fc1e6f3fd682c9103405b35a4bd8e3dd5895da112454d28a687be692a697`
- `Anexo_III_-_Modelo_de_Proposta_de_Preço.pdf` — `7aee8406c82cf2c54e15b7b3b819d5eb4827cbeb71781b5775fc19559e1ba7ff`
- `Anexo_IV_-_Modelo_de_Declarações.pdf` — `0f27f01da6d6b0ee9da5ea15c794a88b44596a78712f7b8af504c2f164abf417`
- `Anexo_V_-_Minuta_Ata_de_RP.pdf` — `2b8c11ba50a269e638e77032a1292d878297d02b3fc5e81ca13dbddf5b61ff3b`
- `Anexo_VI_-_Minuta_Contratual.pdf` — `006df60ec28617114b585a67893ca9f53f6ee179e9ca074f3f1bc22ae0ec0e94`

### T2 — federal TIC-governance PE 390004-78/2026 bundle

- edital — `3cb396a4dd4adedeebf4aa25e4b95bf03d6a7b639a2bee6aa9eeacccca7a60cb`
- estudo técnico preliminar — `73cd669929d224a07c088b8fbc852432c9ae3dc66787f0d057b0f8a7e5b4b8bf`
- termo de referência — `919a7fd42c54194f8b53ac72398bc7fb710c676c0d513be591a211cb4c4a9d2c`
- minuta de contrato — `4f410239dcaea0659740b6012490c4c68de8683d99955eb90ed120b187c8b39d`

### T3 — FUNDEP health/material registration-price edital

- `EDITAL SP RP-5 2026-SEDE ... pdf-D4Sign.pdf` —
  `5403ab5c6650c99f393bb3cd31cd1369099ab7b8274c14aad49f73ca2580d6d4`

### K1 — frozen generic GovMachine knowledge

- `knowledge_index.json` — `34cfb20f72c7fc3df59ee3bece3bfb0573cc5bd3244534dd9668e9b96d5ada18`
- `legislacao_oficial.json` — `58556cd3b80b894114510ba856d868c194f7f0a3ebba3b72787b6e43092a9ca1`

## Evaluation-only sources

These sources must never contribute training text, examples, corrections,
retrieval notes, or hyperparameter decisions.

### H1 — development transfer holdout (ordinary ComprasNet bundle)

May be opened only after the curriculum examples and evaluation rubric are
frozen. It is used first for SIMPLE; MEDIUM and DEEP remain gated on SIMPLE.

- `P.E. 90057_2026 - ED. 11109.pdf` — `230365a931887051ce09617786da534c60e81525eb6fe69d585776c712c1ec8d`
- `RelacaoItens92774405900572026000.pdf` — `71792e4662f3a16870a1ca7bb8d5de9935c618573d9509c65ba0b2b3a81c2a92`

### H2 — validation transfer holdout (CPSI bundle)

Must remain semantically unread until a candidate beats the DeepSeek baseline
on H1 SIMPLE without regression.

- edital — `d16add8e1ce9fde34c6d67e31c82ef6db5c3c011b74ad76d1d41fee73b3c4f2d`
- termo de referência — `ef7db1c23d473d8f32ca53bdd7f85ede4f710f998d5158e1de7eefa5214fdd8c`
- modelo de proposta — `0b55cc8ec02bf8fcd2a4fef001d06646b9577765b64d0700d587a4911d306c77`
- demais anexos — `378701daee24fc898af631a5bf826a9494da123312c755db637c8ca8f7f4d3f1`
- relação de itens — `98364500f64b15e8e75aece4ad65ee71a9c12cb8c436b58ea6d77889bb963cf6`

### S1 — final sealed holdout

`/Users/brunobiangulo/Downloads/bcb71a997f524a3ba46f62abe03a3489Edital+e+Anexos.pdf`
remains unread and unexecuted. Its SHA-256 begins `385679`. It may be opened
only after H1 and H2 gates authorize the final test.

## Curriculum contract

1. Author examples only from T1–T3 and K1.
2. Use at least three source families and at least two contrasting examples for
   each important structural decision (for example grouped vs ungrouped items,
   electronic vs physical session, ordinary Lei 14.133 vs a special regime).
3. Decompose training into evidence-grounded field groups. No one training
   target may copy a complete GovMachine SIMPLE answer or contain more than six
   top-level extraction fields.
4. Target completions are capped at 384 tokens so meaningful instructions and
   evidence survive the 1,536-token training sequence.
5. Every trajectory must preserve at least 128 characters of pre-target
   grounding; the trainer now fails closed below that boundary.
6. Tool names, schemas, and choices come from the trace. No code branch may
   inspect a procurement domain term, source filename, edital identifier, or
   expected value.
7. All lesson import and Practice starts use the visible Learning Factory UI.
8. Training remains bounded to four active LoRA layers with only the last layer
   updated, rank 8, batch 1, gradient checkpointing, and a 13 GiB watchdog.
9. A rejected candidate is never run in the exact GovMachine harness.

## Evaluation order

1. Add independent, non-byte-matched structural transfer challenges before
   Practice.
2. Practice through the UI; promotion requires the existing locked score,
   working-task, retention, and inner gates.
3. Run H1 SIMPLE with the exact GovMachine harness for DeepSeek and the promoted
   local candidate. Manually adjudicate both against source lines.
4. Run H1 MEDIUM/DEEP only if the candidate beats DeepSeek at SIMPLE and passes
   regression checks.
5. Open H2 only after H1 authorization; repeat the same gated order.
6. Open S1 only after both transfer holdouts authorize it.
7. GLM is reserved for unresolved gold disagreements, at most one adjudication
   call per authorized level unless a new freeze explicitly changes the cap.

No claim is reached until source-grounded correctness, schema validity,
coverage, latency, memory, and cost are reported for both models under the same
harness.
