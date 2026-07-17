# Proof-to-Paper Plan

Date: 2026-07-01
Status: active plan; supersedes the "Immediate next steps" of
`docs/learning_factory_proof_plan.md` for sequencing. Old paper drafts
(`docs/paper_draft.md`, `docs/paper_draft_revised_20260627.md`) are reference
material only; the final paper will be written fresh against the current
boundary.

## Where we are (verified boundary, V228/V234)

Complete and machine-verified (core synthetic/local proof):

- V211: 33/33 core requirements. 9 runs, 96 held-out/seed cases, 7 domain
  families. Base mean 0.342 -> selected mean 1.000, +0.658, 96/96 selected
  wins, 96/96 production-clean.
- V226/V232: all 6 non-tool GDP-style domains pass independently (min domain
  delta +0.515); no aggregate masking; 72 tool-contract seed cases accounted
  separately.
- V231: layer attribution is non-additive and measured: source/RAG and
  tools/execution are the big levers, repair and bounded selection are
  finishing levers, LoRA/weights are sparse conditional evidence.
- V153-V209: the self-learning user loop is proven synthetically: the system
  detects knowledge gaps, induces specialist interview playbooks from training
  examples only, asks before answering, persists the user's answers as learned
  context, reuses that context after restart, and exposes a per-answer learning
  plan a nontechnical user can read.
- V222/V45: evaluator calibration and falsification pass (benign perturbations
  accepted, harmful corruptions rejected); V47/V70 split hygiene; V54-V61
  wrong-domain and wrong-source generation controls.
- Weights lane (honest state): LoRA measured on every case, selectively routed
  (3/96 production adapter wins, same-surface), never globally promoted. A real
  positive adapter signal exists only on the tool-contract slice (V28-V30)
  and disappears after deterministic guards. The 4B facts-augmentation result
  was walked back (n=10, not confirmed).

Open (`goal_complete` = false), exactly three external gates:

1. `real_or_anonymized_user_domain_material` — every proof pack so far is
   synthetic.
2. `blind_human_or_domain_expert_review` — the V81 packet is ready; zero
   reviews returned.
3. `user_perspective_interaction_review` — the V214/V216 supplemental packet
   is ready; zero reviews returned.

Also not yet demonstrated (not gated, but core to the project pitch):

- Beating a frontier model in-domain. The only frontier data point is
  `docs/skill_vs_frontier.md`: Opus-class won 6/6 vs a skill-augmented 12B.
  That test gave the frontier lane no handicap and our lane no factory (no
  RAG/tools/repair/selection) — it measured skills alone, not the factory.
- Compounding over time (Gate 4): the current matrix is one-shot
  learn -> evaluate. We have not shown cycle 2 beating cycle 1 on the same
  frozen held-out set with less intervention.

## Strategic pivot

Stop building internal audit machinery. The chain is at V234 and every check is
green; the marginal internal audit no longer strengthens the claim. From now
on, work counts only if it produces one of: (a) external evidence, (b) a
learning-over-time curve, (c) a frontier comparison, or (d) paper text.

## Phase A — Close the three external gates (highest priority)

This is the only path to `goal_complete`. It is also the only phase that
requires Bruno personally; nothing here can be simulated (V227/V234 will
correctly reject fixtures).

A1. Real/anonymized user pack.
- Bruno picks ONE real domain he can source material for. Candidates, in order
  of practicality: (1) a real small-business domain he has access to (e.g. the
  hardware-seller scenario: product catalog, pricing/discount policy, quote and
  recommendation workflows), (2) Brazilian public procurement (public editais,
  strongly verifiable), (3) an anonymized pack from his own professional work.
- Build it through the existing path: `v53` pack builder -> `v138/v208`
  hardened intake (real identities, source-origin attestation, >=40 words per
  text source, >=8 training examples, >=16 held-out tasks, frozen split, no
  PII, no train/held-out overlap).
- Run the SAME matrix and audit gates on it (V42 same-pack admission): weak
  base, material lift, production cleanliness, layer isolation including
  source/RAG, tools, and gated LoRA.
- Exit: `real_user_proof_admission` passes on a non-template pack.

A2. Blind human/domain review (standard track).
- Recruit >=2 independent reviewers with domain familiarity (not the author,
  not LLMs — V41 attestations enforce this). Each scores all 24 blinded items
  in the V81 six-domain bundle via the V216 static form.
- Exit: V114 consensus audit passes (>=0.60 factory decisive win rate, no
  domain where humans prefer base).

A3. User-loop interaction review (supplemental track).
- Same recruitment, distinct reviewer IDs from A2 (enforced), using the
  V214 user-perspective packet: reviewers judge whether the ask-first ->
  learn-context -> answer-later loop is real learning versus lookup.
- Exit: the V219/V220 return pipeline admits the return.

Then run the V220 wrapper once: if all three returns admit, the completion
audit flips and the headline claim upgrades from "synthetic core proof" to
"externally reviewed proof on real user material."

## Phase B — Compounding-over-time proof (Gate 4; the "it evolves" claim)

The user-facing thesis is "the system gets smarter by itself over time." Prove
it as a curve, not a delta:

- Take one domain (ideally the Phase A real pack; else `member_benefits` or
  `field_ops`). Freeze the held-out set once.
- Run >=3 full factory cycles. Cycle N+1 may consume only what cycle N
  produced automatically: mined failure lessons, induced playbooks, learned
  interview context, new training examples, eval cases, adapter data (V233
  flywheel assets). No manual repairs between cycles.
- Report per cycle: held-out score, production-clean count, number of manual
  interventions, which layer absorbed each new piece of knowledge.
- Also record the nontechnical view: the V92-style decision card per cycle, so
  a domain owner sees "cycle 1: 0.42 -> cycle 3: 0.86, learned 12 rules, asked
  4 questions, promoted 0 adapters" without reading JSON.
- Exit: monotone (or honestly reported non-monotone) held-out improvement
  across cycles with decreasing intervention. This is the paper's Figure 1.
- 2026-07-01 result: ran 3 cycles on `analytics_sql_v1`
  (`docs/runs/v235_compounding_cycles_analytics_sql_20260701/`). Flywheel
  machinery proven end to end with 0 interventions; skill lane compounds
  monotonically (+0.059); adapter lane does not at 4-5 examples; selected
  pure-generation route near its no-tools ceiling from cycle 1.
- 2026-07-02 ablation (v238, epochs 4 / rank 8 / 13-item playground): skill
  compounding REPLICATES (+0.051 monotone); aggressive LoRA still does not
  compound and degrades practice to 0/13 (overfitting). Next lever: larger,
  more diverse verified-example pool, not more optimization pressure.
- 2026-07-01/02: v239 instrumented 122-min owner session (IT domain, product
  Engine surface): 12/14 expectations pass live incl. interview persistence
  across restart and 12/12 gate rejections; held-out flat (honest E8 fail);
  SEVEN product defects found and fixed/filed
  (`docs/runs/v239_owner_session_it_domain_20260701/product_findings.md`).

## Phase C — Frontier comparison lane ("better than Opus in that domain")

Pre-registered, three lanes on the same frozen held-out domain tasks:

- L1 frontier prompt-only (e.g. Opus-class via OpenRouter, prompt only) — the
  "ask a general model" baseline the user described.
- L2 frontier + raw sources dumped in context — the fair "RAG-ish" control, so
  a win is not just "we hid the documents from the frontier model."
- L3 our factory-selected lane on the weak local base.
- Judge: dual-order pairwise with a neutral judge family (not the 12B used in
  training, not the frontier contestant), plus the deterministic validators —
  the frontier lanes must satisfy the same artifact/fact/execution checks.
- Expected honest outcome: L3 beats L1 on domain-specific verifiable work
  (private policies, exact spreadsheet execution, tool contracts); L2 is the
  interesting fight. Any result is publishable: if L3 only beats L1, the claim
  is "a learned local system beats an unlearned frontier model in-domain";
  if L3 also beats L2, that is the headline.
- Exit: a pre-registered manifest, >=24 cases, both comparisons reported with
  win/loss/tie and validator pass rates.

## Phase D — Weights lane (stretch; do not block the paper on it)

The 12B-grows north star stays open. Bounded next attempts:

- GPU run (`docs/gpu_run.md`, `docs/weights_lane_4b.md`): DPO on
  learn-from-failure pairs and larger-rank SFT on verified factory outputs,
  gated by the same frozen held-out sets.
- Success is adapter-only held-out lift with clean controls (V44 thresholds).
  Failure is also a paper finding: "in this regime, weights internalization
  lags system learning; selective routing is the honest deployment policy."

## Phase E — The paper (fresh draft)

Fresh draft started: `docs/paper_learning_factory_20260701.md` (core results
written in; [PENDING] slots for compounding, frontier, and external returns).
Old drafts are reference only. Working title: "The Learning Factory: verified,
layer-attributed self-learning of a weak local model on GDP-style professional
work."

Novelty claims (per `docs/runs/learning_factory_novelty_position_20260630.md` —
integration novelty, not ingredient novelty):

1. End-to-end verified self-learning loop for nontechnical domain owners: the
   system detects its own knowledge gaps, interviews the user, persists the
   answers, and provably reuses them — learning distinguished from lookup by
   construction (ask-once/answer-later, restart persistence, guarded answer
   path).
2. Layer-attributed lift on held-out GDP-style deliverables: source/RAG,
   tools/execution, repair, bounded selection, and gated LoRA measured
   separately per case and per domain, with an explicitly non-additive budget —
   against the field norm of one bundled agent score.
3. Machine-checkable claim-boundary methodology: falsifiable evaluators
   (calibration + mutation controls), wrong-source/wrong-domain generation
   controls, anti-masking domain balance, hash-recorded evidence ledger, and an
   external-admission contract that rejects its own fixtures — a reproducible
   protocol for honest agent-learning claims.
4. Honest weights accounting: adapters exercised everywhere, promoted nowhere
   globally, routed selectively only on same-surface wins; a positive
   weights-with-tools contract result isolated and bounded.
5. (If Phase B lands) compounding: verified experience becomes reusable assets
   that make cycle N+1 better with less intervention.
6. (If Phase C lands) the frontier result.

Paper skeleton: Motivation -> Factory architecture (layers, verifiers, gates)
-> Proof protocol (splits, calibration, falsification, claim boundaries) ->
Core results (V211 matrix, V226 per-domain, V231/V232 attribution) ->
Self-learning user loop (V153-V209) -> Compounding curve (Phase B) -> Frontier
comparison (Phase C) -> Weights lane honest negative/selective result ->
External review results (Phase A) -> Limitations (synthetic origin, local
judge, single machine) -> Protocol release.

## Sequencing and effort

| Order | Item | Depends on | Bruno needed? |
|---|---|---|---|
| 1 | A1 pick domain + gather material | — | yes (only he can) |
| 2 | B compounding cycles (start on synthetic domain now) | — | no |
| 3 | C frontier lanes (pre-register + run) | — | API keys/budget |
| 4 | A2/A3 recruit reviewers, collect returns | packets ready | yes |
| 5 | A1 run real-pack matrix + admission | 1 | no |
| 6 | E paper draft v1 (core + B + C) | 2,3 | review |
| 7 | D weights GPU attempt | budget | approval |
| 8 | E final paper with external evidence | 4,5 | yes |

## Rules while this plan is active

- No new internal audit versions unless an external reviewer or a real-pack
  run exposes a gap.
- Every new run keeps the existing gates: frozen splits, no per-case repairs,
  claim-boundary audit before any doc claims change.
- Anything negative gets reported in the paper, not deleted; the walk-back
  culture (4B facts result) is part of the methodology claim.
