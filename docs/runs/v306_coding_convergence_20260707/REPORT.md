# v306 — Multi-round coding convergence: three gate refusals and the law they revealed

**Question:** does verified practice + gated weights training close the coding
gap over iterations, as rules did (v291–294)? **Answer: no at this scale — and
the mechanism, pinned by identical flip-sets across corpus sizes, is a finding
stronger than a curve.**

## Protocol
Frozen eval: the v305 held-out 20 (bare, adapter-on, guidance-free). Practice:
124 disjoint HumanEval tasks, batches of 35/iteration. Harvest: CONTEXT
DISTILLATION — every task generated WITH the v305 guidance, only
execution-verified passes kept, stored against the BARE prompt (deploy-matched,
v270). Training: product PeftTrainer, cumulative corpus, completion-only loss
(prompt masked — added this run after finding full-sequence loss spends most
gradient modeling the docstring). Merit gate: execution-scored on a disjoint
10-task probe slice (never the eval). Frontier line: DeepSeek v4 Pro measured
on the same 20 tasks, same harness: 0.900.

## The methods lesson first (Bruno's manual-review question caught it)
The first harvest design (bare passes + repaired failures) was audited by hand:
**78% of examples were the model's own temp-0 bare outputs** — zero-signal
self-distillation that also reinforced docstring-copying, the style that CAUSES
failures. Discarded (archived as state_v1_flawed), redesigned as distillation.
Second lesson: the trainer's full-sequence loss was masked for long-prompt
corpora. Both flaws were invisible in aggregates and found only by opening
artifacts.

## Results (redesigned technique)

| iter | cumulative examples | probe base→cand | gate | frozen held-out |
|---|---|---|---|---|
| 1 | 25 | 7 → 5 | rolled back | 0.700 |
| 2 | 53 | 7 → 6 | rolled back | 0.700 |
| 3 | 79 | 7 → 5 | rolled back | 0.700 |

Frontier line 0.900; v305 system lane (gated repair) 0.750; held-out bare
pinned at 0.700 by the gate throughout.

## The mechanism (hand-verified at completion level)
Iterations 1 and 3 — 25 vs 79 examples — break the **identical** three probe
tasks and fix the **identical** one (net −2). The small-corpus degeneration
(a 25×-repeated-line collapse at iter 1) disappeared with volume; the flip-set
did not. The distillation therefore WORKED: the weights stably internalized
the guidance-following style. And internalized always-on guidance costs what
in-context always-on guidance cost in v305 (probes 7→5 vs teach-pool 15→13):
**the same behavior has the same net-negative value regardless of whether it
is delivered by prompt or by weights.**

**The law:** the only net-positive use of this guidance is CONDITIONAL —
applied on verified failure (v305 gated repair: 0.950/0.750, zero
regressions). A conditional policy cannot be internalized by distilling its
unconditional application; the weights cannot hold the `if`. This connects
v250 (lesson text interferes with a strong lane), v270 (harvest must match
deploy), and v305 (the guidance tax) into one statement.

## What the experiment demonstrates positively
- **The merit gate makes self-training safe to attempt repeatedly**: three
  consecutive correct refusals, each with a different artifact-verified
  diagnosis (zero-signal corpus; overtraining degeneration; stable
  net-negative style), and the frozen eval never moved off 0.700. Iterating
  was free of downside BECAUSE the gate exists — the thesis in miniature.
- **The routing thesis, confirmed from the negative side**: for coding at this
  scale, the learning belongs in the LOOP (gated repair, +5 pp held-out, zero
  risk), not the weights — complementing v294 where rules belonged in the
  weights. Weights for low-entropy rules and facts; loops for high-entropy
  generation; the gate decides.

## Bounds and the open frontier
n=20 eval / n=10 probes (±1 task is noise on probes — but the identical
flip-sets across corpus sizes are not); 3 iterations, 79 examples ≪ the 420 of
v294's potent curriculum: a structured, larger, style-consistent coding
curriculum remains untested and is the honest open path — though the flat
5/6/5 trend gives no encouragement that volume alone crosses. Single machine,
single seed, single benchmark.

Artifacts: state.json (all examples + per-iteration records),
state_v1_flawed.json + adapters_v1_flawed (the audited failed design),
probe_inspection_iter{1,3}.json (completion-level evidence), frontier.json.
