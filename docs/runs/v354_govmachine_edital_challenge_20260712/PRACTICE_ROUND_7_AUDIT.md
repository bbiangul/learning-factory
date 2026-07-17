# Practice round 7 audit — promoted native-trajectory champion

## Decision

**Promoted.** Adapter 7 passed the corrected whole-system, weights-only, inner,
and ordinary-retention guards. It is eligible for the exact GovMachine
development harness. The second sealed edital remains untouched.

## Training integrity

- 96 emitted examples, including 32 native trajectories.
- Four fresh native challenges (tasks 33–36) were locked before adapter 7
  existed; their document IDs have zero occurrences in training data.
- Two epochs, 192 steps, learning rate 7.5e-6, completion-only masking.
- Loss 2.329 at step 96 to 0.911 at step 192.
- Peak memory 8.017 GB.
- Dataset SHA-256: `b16551708d2bb9ec18d75cbcab261113685b324f6f076d10b8ec55d41d49dc65`.
- Adapter SHA-256: `a5d5d14d77fda9ceb29d8ac988b20880f1e72f638da16d21bf587842d06b9923`.

## Corrected gate result

| Measure | Champion 3 baseline | Adapter 7 candidate |
|---|---:|---:|
| Whole-system mean | 0.247685 | 0.374790 |
| Weights-only mean | 0.182870 | 0.316919 |
| Inner checks passed | 36 | 36 |
| General retention | 11/12 | 11/12 |

Whole-system had 9 wins and 2 losses (mean delta +0.127104). Weights-only had
9 wins and 3 losses (mean delta +0.134049). Both incremental score gates passed;
both aggregate means rose; inner and retention did not regress.

## Fresh native cohort

- Task 33: champion 3 returned prose; adapter 7 emitted exact offered `search`
  with `keywords="pagamento fatura prazo"` and `doc_id="proc-omega"` (0 → 1).
- Task 34: champion 3 was off by one line; adapter 7 emitted exact offered
  `read_lines(doc_id="annex-sigma", start_line=120, end_line=146)` (0.5 → 1).
- Task 35: champion 3 stopped with prose; adapter 7 emitted an executable offered
  `search` for the correct `bid-tau` document but used payment-oriented rather
  than subcontracting keywords (0 → 0.5).
- Task 36: champion 3 returned prose; adapter 7 emitted parseable grounded JSON
  with the supplied payment, adjustment, subcontracting, term, and empty flags,
  but nested the contract-guarantee fields under `garantia_proposta` (0 → 0.667).

The earlier development native cohort also improved: task 32 rose from no JSON
to 0.909 leaf accuracy. These results show real transfer across document IDs and
values, while still exposing specific argument/schema errors. Promotion means
the adapter is better under the declared guard; it does not yet mean it beats
DeepSeek or satisfies the exact 9-schema GovMachine requirement.
