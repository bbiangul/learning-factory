# Practice round 8 audit — exact production-context lesson

## Frozen inputs

- Base model: `mlx-community/gemma-4-e4b-it-4bit`.
- Candidate: `pack1-adapter8`, trained fresh from the base over the cumulative
  approved set.
- Approved rows: 97, including 33 native tool trajectories.
- New intervention: one checked development-only post-index trajectory captured
  from the unmodified GovMachine SIMPLE harness.
- Rendered trajectory: 14,373 tokens; 14,330 prompt tokens and 45 supervised
  target tokens.
- Maximum training length: 16,384. This was the first round in which the exact
  target was not removed by MLX's right-side sequence truncation.
- Train JSONL SHA-256:
  `ec2db8fdd14a7a888f9be6c10d68698a3e66954a5649f9823182d8903c399792`.
- Final adapter SHA-256:
  `2b70fd970e40b91a0aa530e39e6fb5c429393fc02071d32dc1f074f24649fbf6`.
- Exact scan of adapter examples found zero references to the second sealed
  edital filename or its hash prefix.

## Training result

- 194 optimizer iterations, two epochs, learning rate `7.5e-6`.
- Loss: 2.364 at iteration 97; 0.988 at iteration 194.
- MLX-reported peak memory: 45.253 GB on the 48 GB Mac.
- The process completed without throttled VM pages or a host restart.

## Locked-gate result

| Lane | Baseline | Candidate | Delta | Gate |
|---|---:|---:|---:|---|
| Whole system | 0.378174 | 0.402334 | +0.024161 | pass |
| Weights only | 0.321867 | 0.303235 | -0.018632 | **fail** |
| Inner checks | 36 | 38 | +2 | informational gain |
| Retention | 11/12 | 11/12 | 0 | no new regression |

Whole-system wins/losses were 6/2. Weights-only wins/losses were 2/4. The
weights-only no-regression veto correctly rejected the candidate. Adapter 7
remained the deployed champion; adapter 8 is recorded as `rolled_back`.

The principal weights-only regressions were task 27 (invented tool name), task
32 (canonical `garantia_contratual` key drifted to `garantia_execucao`), and
task 33 (focused payment search became a broader contract search). Task 36's
grounded final JSON improved from 0.667 to 0.917.

## Isolated exact SIMPLE probe

The rejected candidate was loaded in a cloned evaluation database on a separate
endpoint. This did not alter the champion registry. The GovMachine production
integration test was then run unchanged on development PDF
`Edital_PE_17-2026.pdf`, changing only the OpenAI-compatible model endpoint.

- Round 1: correct `get_bundle_index`.
- Round 2: correct valid `search` in 54 completion tokens. This fixes adapter
  7's 2,048-token malformed/degenerate completion at the same state.
- Rounds 3–10: relevant searches and one `get_monetary_values` call, but no
  `read_lines` transition.
- Rounds 11–15: deterministic repetition of the same
  `search("garantia caução 5%")` despite the tool result already containing the
  exact 5% clause at lines 1021–1026.
- Prompt grew from 12,937 tokens at round 1 to 35,502 at round 15.

The probe was stopped after the fifth identical repeated search instead of
waiting for the 60-round forced cutoff. No SIMPLE JSON was produced. Request
captures are preserved in `captures/dev_exact_adapter8_probe/`.

## Decision

Round 8 proves that a single full-context checked trajectory can change the
model's behavior at the exact production state: the malformed completion became
a correct native tool call. It does **not** prove production competence. The
candidate regressed locked weights-only tasks and entered a tool loop after
retrieval. Rollback was therefore the correct decision.

