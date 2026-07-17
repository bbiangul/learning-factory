# v307 — Rejection-sampling RFT for coding: the first gate deploy, and what it does and does not buy

**Question (Bruno's challenge to the v306 conclusion):** did v306 prove coding
can't be self-improved in weights, or did it only prove the corpus was wrong?
The literature (STaR, Zelikman et al. 2022; RFT, Yuan et al. 2023; ReST-EM,
Singh et al. 2024) says successful self-training mines the **pass@k > pass@1
gap** — temperature-sampled, execution-verified solutions to tasks the model
fails deterministically. The v306 harvest was greedy (zero-signal by
construction) and condition-stripped. v307 runs the literature-correct
technique on the same walls.

## Protocol

Same pools as v306 (seed 306): frozen eval = the v305 held-out 20 (bare,
never gates); merit gate = the disjoint 10-task probe slice (never trained
on); practice = 114 disjoint tasks. Harvest in two stages:

1. **Greedy sweep** over all 114 practice tasks: passes become corpus
   (replay anchor), fails define the signal frontier — 78 passes,
   36 fails (pass@1 = 0.68).
2. **Rejection sampling** at temperature 0.8, k=6, on the 36 greedy-fails
   only. Keep execution-verified passes, dedupe by normalized code,
   ≤2 distinct solutions per task: **25 verified solutions to tasks the
   model cannot solve deterministically** — the corpus v306 never had.

Training: product PeftTrainer, completion-only loss, 103 examples, 3 epochs,
LoRA r=16, lr 2e-4 (the settings-driven defaults the product uses). (The run surfaced an infrastructure bug worth recording: the MPS
allocator caches freed blocks per size-class and never converges under
variable-length sequences — the process ballooned to 52 GB of Metal memory on
a 48 GB machine and swap-thrashed. Fixed in the product trainer with a
periodic `torch.mps.empty_cache()` every 16 steps; footprint then oscillated
27–43 GB instead of growing monotonically.)

## Result

| | probe (10) | frozen held-out (20) |
|---|---|---|
| base | 7 | 0.700 |
| RFT adapter | **8** | 0.700 |

**GATE: DEPLOYED** — the first deploy in the entire coding arc, against
v306's three consecutive rollbacks (5/6/5 vs 7).

Flip-set analysis (hand-verified at completion level):

- **Probe: fixed HumanEval/136, broke nothing.** HumanEval/136 is the same
  task the v306 corpus fixed — but v306 fixed it at the cost of breaking
  77/38/66 every time (net −2). RFT-grade data delivered the same gain with
  zero collateral (net +1). 136 was never trained on; the fix is transfer,
  not memorization.
- **Held-out: the empty flip-set.** All 20 tasks identical pass/fail to
  base (14/20 both sides). Zero regressions, zero transfers.

Corpus spot-check (manual): sampled solutions are genuine algorithms with
chain-of-thought comments (anti_shuffle, starts_one_ends, closest_integer),
not degenerate or test-hardcoded.

## What this corrects in the v306 law

The v306 statement — "the weights cannot hold the if" — was about distilling
a conditionally-useful *style* unconditionally, and it stands **with a
qualifier the literature demanded**: it is a law about *unconditional
distillation of conditional policies*, not about weights-learning for coding
per se. RFT sidesteps the law entirely: outcome-verified solutions carry no
condition to strip — competence is unconditionally useful. The update moved
from reliably net-negative (three rollbacks, systematic flip-set) to
neutral-or-better (deploy; the seed study below gives the precise
decomposition) by changing **only the data**, on identical walls, trainer,
and budget.

## What it does not buy

+1 probe is one task (n=10; ±1 is the noise floor the gate itself uses —
though the zero-breakage flip-set is not noise, and v306's identical
flip-sets showed these small pools produce stable, mechanistic signals).
The frozen held-out did not move: 25 frontier examples through LoRA r=16 at
4B do not measurably lift broad generalization. The honest reading:

- **RFT-grade data is, so far, the only corpus class that has made
  weights-training for coding safe and non-negative** (v306's greedy
  distillation was reliably harmful; other classes remain untested —
  'necessary' would overclaim from one failed alternative);
- **it is not sufficient, at this budget, to close the gap to the loop**
  (gated repair holds the system lane at 0.750; frontier 0.900).

The routing thesis survives intact but sharpened: weights for low-entropy
rules and replayable competence, loops for high-entropy generation — and
when weights ARE attempted for coding, rejection sampling is the only
harvest that passed the gate.

## Seed-variance study (v307b — "just one more could be luck, right?")

Bruno's challenge to the +1: greedy eval is deterministic, so the remaining
luck lives in training stochasticity (LoRA init, dropout, shuffle). Retrained
the identical 103-example corpus under seeds 1307 and 2307 with the trainer
constructed exactly as the deployed run built it (epochs 3, lr 2e-4, r 16).
(A first attempt used the class-default hyperparameters — lr 1e-3, 5× hotter,
r 8 — and produced held-out scores of 0.45/0.30; caught by comparing trainer
construction paths before believing it, archived as `*_INVALID_hpmismatch`.
Even those destructive runs fixed 136.)

| seed | probe (base 7) | probe flip-set | held (base 0.700) | held flip-set |
|---|---|---|---|---|
| deploy | 8 | +136 | 0.700 | — |
| 1307 | 7 | +136, −161 | 0.700 | — |
| 2307 | 8 | +136 | 0.650 | +160, −153, −87 |

What reproduces and what was luck, separated:

- **The 136 fix reproduces without exception**: 3/3 matched-hyperparameter
  seeds, 2/2 destructive-hyperparameter seeds, plus the artifact-verified
  v306 iterations — every training run on these corpora fixed it.
  Interpretation cap (adversarial review): HumanEval is plausibly in the
  base model's pretraining, so "reliably re-elicits latent 136-class
  competence" is as supported as "teaches" — a post-cutoff benchmark
  replication is the discriminating test.
- **"Broke nothing anywhere" was partly luck**: seed 1307 breaks one probe
  task, seed 2307 breaks two held tasks (net −1 there). Breakage is a
  seed-lottery of ±1–2 borderline tasks — categorically unlike v306, which
  broke the same three tasks at every corpus size (systematic harm), but not
  the flat zero the deploy run drew.
- **The direction improvement over v306 is real**: no seed reproduces
  v306-style net damage. Aggregate over three seeds: probe mean 7.67 vs
  base 7; held mean 0.683 vs 0.700 — statistically neutral (probe slightly
  up, held slightly down; net +1 task across 90 evaluations), versus
  v306's reliably net-negative.
- **A gate-granularity finding**: the 10-task probe gate would deploy all
  three seeds (8/7/8 ≥ 7), including seed 2307, which is mildly net-negative
  on the 2×-larger frozen held-out. Small probes admit seed-lottery
  candidates; the gate bounds systematic harm, not ±1-task variance.

## Open path

Scale is the untested axis: 25 frontier examples ≪ STaR/ReST-EM budgets
(thousands of samples, multiple rounds). A LEMA-style repair-trajectory
corpus (condition-in-input: failing attempt + error → fix) remains the
literature's other lane and was deferred — Phase B — pending evidence this
lane saturates.

Artifacts: state.json (103 examples: 78 greedy_pass + 25 sampled_pass, 36
greedy-fail IDs), result.json (per-task probe/held rows with completions),
adapters/rft/, train_gate.log.
