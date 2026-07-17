# Learning Factory Novelty Position

Date: 2026-06-30

Status: researched position, not a final scientific claim

Research refresh: 2026-06-30

## External Context Checked

- GDPval is a current benchmark direction for real-world economically valuable
  professional work. It emphasizes representative professional deliverables
  across 44 occupations and 9 major U.S. GDP sectors:
  https://openai.com/index/gdpval/
- The GDPval paper frames the benchmark around real-world tasks, expert-created
  deliverables, task context, scaffolding, and public grading:
  https://arxiv.org/abs/2510.04374
- Gemma 4 E4B-it is an available lightweight local-capability candidate in the
  Gemma 4 family:
  https://huggingface.co/google/gemma-4-E4B-it
- GGUF quantized Gemma 4 E4B-it variants are available for local inference
  through llama.cpp-style runners:
  https://huggingface.co/bartowski/google_gemma-4-E4B-it-GGUF
- RAG is established prior work, not our invention:
  https://arxiv.org/abs/2005.11401
- LoRA is established prior work, not our invention:
  https://arxiv.org/abs/2106.09685
- Tool-use training is established prior work, not our invention:
  https://arxiv.org/abs/2302.04761
- Agent training frameworks that improve existing agents through RL are active
  work:
  https://arxiv.org/abs/2508.03680
- Reflective prompt/program optimization is also active work:
  https://arxiv.org/abs/2507.19457
- SWE-bench and SWE-Bench Pro show the broader trend toward realistic,
  contamination-resistant, tool/environment-based agent evaluations:
  https://arxiv.org/abs/2310.06770
  https://arxiv.org/abs/2509.16941
- Production agent-evaluation tooling is converging on trace-aware evaluation,
  human feedback collection, judge alignment, and deterministic plus LLM-judge
  gates:
  https://mlflow.org/top-5-agent-evaluation-frameworks/

Research interpretation:

This scan supports a bounded novelty claim, not a world-first claim. The
individual parts are all known: GDP-style work samples, RAG, LoRA, tool use,
agent training, reflective optimization, realistic task benchmarks, and
trace-aware evaluation. What still looks worth proving is the integrated user
system: a nontechnical domain owner can provide material, the factory tests
multiple learning layers on held-out GDP-style deliverables, attributes the
lift layer by layer, promotes only what helps, and keeps external claims blocked
until real/anonymized material plus blind human/domain review are admitted.

## What Is Not Novel

- RAG/source grounding.
- LoRA/PEFT adapters.
- Tool calling and deterministic execution.
- Validator-triggered repair loops.
- GDPval-style work-sample evaluation.
- Blind review, held-out splits, and contamination controls.
- Agent improvement through RL or reflective prompt/program search.
- Trace-aware agent evaluation and human-feedback-aligned judging.

These are known ingredients. We should not claim novelty for any ingredient in
isolation.

## What May Be Novel And Worth Proving

The stronger claim is the integrated product/system loop:

1. Start with a deliberately weak local model, currently
   `google/gemma-4-E4B-it`.
2. Let a nontechnical user provide domain material, examples, and target
   deliverables.
3. Exercise multiple learning layers on the same held-out cases: source/RAG,
   tools, deterministic validators, repair, selection, memory, and LoRA/weights.
4. Attribute the user-visible lift by layer instead of hiding everything behind
   one score.
5. Promote only the layers that actually help; do not force LoRA when source,
   tool, guard, or repair layers beat it.
6. Expose a user-facing learning plan that distinguishes "ask the user",
   source/RAG, tools, repair, selection, and gated weights before answering.
7. Require GDP-style artifacts, not only chat answers.
8. Audit the selected files a user opens, including active workbook sheets, so
   hidden or stale artifact evidence cannot pass.
9. Keep the external claim open until real/anonymized user material and blind
   human/domain review pass.

## Current Evidence

- V69 matrix: 9 runs, 96 held-out/seed cases, 96/96 selected wins vs base,
  96/96 production-clean selected cases.
- V69 eval-surface coverage: 96/96 selected outputs pass validator coverage,
  96/96 base outputs have substantive failures, minimum selected checks are 11,
  and mean selected checks are 17.667.
- V70 attribution: source/RAG, tools, repair, selection, and weights lanes are
  separated and audited; repair now has its own 96/96 paired metric against the
  unrepaired full/source-tool baseline.
- V78 GDP-style audit: 24/24 non-tool held-out cases satisfy GDP-style
  work-sample criteria.
- V83/V86: 167/167 non-tool rubric items are traceable and item-anchored.
- V89: 167/167 non-tool rubric items are visibly evidenced in selected artifact
  files. This audit caught and fixed an XLSX active-sheet false positive.
- V92: 9/9 current domain decision cards explain selected route families,
  measured layers, weights behavior, and artifact visibility.
- V209: 7/7 user-perspective learning plans require missing specialist/user
  context before answering, 7/7 later plans become answerable from learned
  context, 3/3 executable domains mark tools as required, source/RAG alone is
  not treated as self-learning, and weights remain gated.
- V93/V94: the official ledger, dossier, and evidence kit are now gated on both
  visible artifact evidence and the user-facing layer-decision story.
- V95: the requirement-by-requirement completion audit verifies 11/11 core
  synthetic objective requirements and keeps 2/2 external admission requirements
  open.
- V96: the external evidence handoff is gated on the V95 completion split, so
  the collection packet cannot drift into claiming final proof.
- V97: the external evidence inbox now uses the current six-domain V81 answer
  key and V70/V73 defaults, so returned evidence is admitted against the current
  packet rather than stale artifacts.
- V98: the external return pipeline runs inbox discovery, intake/dossier,
  completion refresh, and kit refresh in one auditable path.
- V99: the weights lane is admitted only after checking persisted PEFT adapter
  artifacts, hash-recording adapter identities, enforcing an anti-stub adapter
  model-size floor, split-clean tool seeds, conditional adapter+source signal,
  and GDP gate non-promotion.
- V100/V101: completion and external-return status now depend on the stricter
  weights admission path.
- V102/V105/V106: the external dossier, completion audit, and one-command
  external return path now carry V99 weights admission as a required current
  artifact rather than relying on older contribution accounting.
- V111/V112/V113: the external collection kit, completion audit, and return
  path now include a returned-evidence receipt so partial or ambiguous external
  returns are visible before admission.
- V114: the blind-review consensus gate is hardened against duplicate reviewer
  identities and extreme visible-side choice bias while still waiting for real
  reviewer rows.
- V115/V117/V118/V119: the external dossier, collection kit, completion audit,
  and return pipeline now use that hardened review gate. V118 keeps 11/11 core
  requirements satisfied and 0/2 external requirements satisfied; V119 writes a
  receipt showing no external review rows or real-user proof artifacts have been
  supplied.
- V120/V121/V122/V123/V124/V125: selector integrity was admitted into the
  proof spine. V120 verifies 96/96 selected records resolve to generated
  candidate leaves with no dangling, cyclic, unapproved, or mismatched selection
  references. This chain is now superseded by the V132-V137 matrix-integrity
  chain.
- V126/V127/V128/V129/V130/V131: layer metric integrity was admitted into
  the proof spine. V126 recomputes the recorded V70 layer-isolation metrics from
  raw records, finds zero aggregate diffs and zero per-run diffs, and verifies
  complete 96/96 paired denominators for source/RAG, tools, adapter, selected,
  and repair/selection comparisons. This chain is now superseded by the
  V132-V137 matrix-integrity chain.
- V132/V133/V134/V135/V136/V137: proof matrix integrity is now admitted into
  the proof spine. V132 regenerates the recorded V69 proof matrix from raw run
  records, finds zero aggregate diffs and zero per-run diffs, and verifies no
  missing inputs or proof-critical weak-base/material-lift/production-clean
  issues. V135 keeps 11/11 core requirements satisfied and 0/2 external
  requirements satisfied; V137 was then the waiting return path and is now
  superseded by the V138-V142 real-user GDP-style intake chain.
- V138/V139/V140/V141/V142: the external chain now also requires
  real-user held-out tasks to be GDP-style work samples before the real-user
  lane can count. The template is correctly rejected with zero GDP-style ready
  held-out tasks, V140 keeps 11/11 core requirements satisfied and 0/2 external
  requirements satisfied, and V142 remains a waiting return path.
- V143/V144/V145/V146/V147: the external chain then required a
  layer-contribution decision audit. V143 admits source/RAG, tools/execution,
  repair, selection, and conditional LoRA/weights evidence as separate measured
  layers while forbidding global LoRA promotion. The refreshed V143 split now
  measures repair separately from selection: repair has +0.184 mean delta over
  96/96 paired unrepaired-baseline comparisons, while selection is admitted
  through V120 integrity and V163 bounded-policy checks. The weights layer now
  depends on V158 selective routing and V193 production-vs-shadow provenance,
  so the layer decision records 3 production adapter selections, 96 shadow
  adapter measurements, 3 same-surface wins, and 9 adapter artifact identities
  before LoRA/weights count as isolated evidence.
  V145 keeps 12/12 core requirements satisfied and 0/2 external requirements
  satisfied; V147 is now superseded by the V148-V152 GDP-style layer-coverage chain.
- V148/V149/V150/V151/V152: the external chain then separated the 24
  GDP-style non-tool cases from the 72 tool-contract seed cases before
  admitting layer coverage. On the GDP-style slice, source/RAG is +0.241,
  repair is +0.123 against unrepaired baselines, bounded selected-vs-base lift
  is +0.645, and the stronger adapter-only signal stays isolated on the
  tool-contract seed slice. V150 keeps 13/13 core requirements satisfied and
  0/2 external requirements satisfied; V152 is now superseded by the
  V153-V157 active-gap chain.
- V153/V154/V155/V156/V157: the external chain then added active missing-context
  behavior. V153 verifies that underspecified domain tasks trigger specialist
  clarifying questions rather than shallow list/retrieval answers, while
  sufficient-context controls do not over-ask. V155 keeps 14/14 core
  requirements satisfied and 0/2 external requirements satisfied; V157 is now
  superseded by the V158-V162 weights-routing chain.
- V158/V159/V160/V161/V162: that chain added selective weights routing.
  V158 verifies that the 3 adapter-backed GDP-style selected leaves beat their
  same-surface non-adapter counterparts, while aggregate GDP-style LoRA remains
  non-promoted and the stronger tool-contract adapter-only signal stays
  separated. V160 keeps 15/15 core requirements satisfied and 0/2 external
  requirements satisfied; V162 is now superseded by the V163-V167 bounded
  selection-policy chain.
- V163/V164/V165/V166/V167: that chain added the anti-oracle selection
  policy gate. V163 verifies that materialized selected wrappers follow a fixed
  strict-pass, clean, then score ranking, and that top-level user selection
  follows fixed lane order across 96/96 records. V165 keeps 16/16 core
  requirements satisfied and 0/2 external requirements satisfied; V167 is now
  superseded by the V168-V172 playbook-induction chain.
- V168/V169/V170/V171/V172: that chain added training-example playbook
  induction. V168 verifies that six domain question playbooks are induced from
  training examples only, score 1.000 versus a 0.367 base across 12 probes, do
  not use held-out tasks for induction, and align with held-out requirement
  types at 0.978 mean / 0.870 minimum. V170 keeps 17/17 core requirements
  satisfied and 0/2 external requirements satisfied; V172 is superseded by the
  V173-V177 playbook-activation chain.
- V173/V174/V175/V176/V177: that chain added product-path activation of
  learned question playbooks. V173 verifies that six induced playbooks are
  registered into the ordinary engine state and used through
  `Engine.diagnose_knowledge_gap` / `/knowledge-gap`: 6/6 underspecified probes
  ask learned specialist questions, 6/6 sufficient-context controls do not
  over-ask, and no weights claim is made. V175 keeps 18/18 core requirements
  satisfied and 0/2 external requirements satisfied; V177 is superseded by the
  V178-V182 playbook-persistence chain.
- V178/V179/V180/V181/V182: that chain added persistence and restart
  reactivation for learned question playbooks. V178 verifies that six induced
  playbooks are stored in SQLite, loaded into a fresh engine after restart, and
  still drive the ordinary diagnosis path: 6/6 underspecified probes ask learned
  specialist questions and 6/6 sufficient-context controls do not over-ask.
  V180 keeps 19/19 core requirements satisfied and 0/2 external requirements
  satisfied; V182 is superseded by the V183-V187 unified learning-surface chain.
- V183/V184/V185/V186/V187: that chain made active-gap playbook learning
  reachable through the normal learn surface. V183 verifies that six domain-
  example payloads route through `Engine.learn` / `POST /packs/{pack_id}/learn-content`
  into the `knowledge_gap_playbook` lane, then activate through the ordinary
  knowledge-gap path: 6/6 underspecified probes ask learned specialist questions
  and 6/6 sufficient-context controls do not over-ask. V185 keeps 20/20 core
  requirements satisfied and 0/2 external requirements satisfied; V187 is
  superseded by the V188-V192 answer-guard chain.
- V188/V189/V190/V191/V192: that chain made learned active-gap behavior
  control the user-facing answer path. V188 verifies that six domain-example and
  source payloads route through the normal learn surface, 6/6 underspecified
  requests ask before answering, 6/6 sufficient-context requests proceed to an
  answer, and 6/6 answers are source-grounded. V190 kept 21/21 core
  requirements satisfied and 0/2 external requirements satisfied; V192 is now
  superseded by the V193-V197 weights-selection-provenance chain.
- V193/V194/V195/V196/V197: that chain added weights selection
  provenance. V193 recomputes production-selected adapter leaves from raw
  records and separates them from shadow adapter-selected leaves: 3 production
  adapter selections, 96 shadow adapter-selection records, 3/3 same-surface
  wins, zero count mismatches, zero replayable-artifact issues, hash-recorded
  and size-gated adapter identities, and no global weights promotion. V195 kept 22/22 core requirements satisfied and 0/2
  external requirements satisfied; V197 is now superseded by the V198-V202
  specialist-interview chain.
- V198/V199/V200/V201/V202: the specialist-interview chain added specialist-interview proof.
  V198 verifies seven learned domains, including a learned computer-
  recommendation domain: 7/7 learn-content routes, 7/7 first interviews,
  7/7 generic retrieval/list baselines rejected, 7/7 answers after supplied
  context, 7/7 reuse-on-paraphrase cases, and no weights claim. V200 kept
  23/23 core requirements satisfied and 0/2 external requirements satisfied.
- V203/V204/V205/V206/V207: that chain added durable interview-context
  learning. V203 verifies 7/7 first underspecified requests ask before
  answering, 7/7 interview answer contexts are learned, 7/7 later
  underspecified requests answer from the learned context, 7/7 restart checks
  still use the loaded context, and no generic re-ask occurs after context is
  learned. V205 kept 24/24 core requirements satisfied and 0/2 external
  requirements satisfied; V207 is superseded by the V209-V220 user-perspective
  learning-loop chain.
- V209/V210/V211/V214/V215/V216/V219/V220/V222/V223/V224/V225/V226/V227/V228/V229/V230/V231/V232/V233/V234: the current chain adds the user-perspective
  learning-loop proof. V209 verifies 7/7 first learning plans require missing
  user/specialist context before answering, 7/7 first answer attempts ask before
  answering, 7/7 interview answers become learned context, 7/7 later plans are
  answerable from that context, 7/7 later answers are grounded in learned
  context, 3/3 executable domains mark tools as required, source/RAG alone is
  not treated as self-learning, and LoRA/weights remain gated. V222 adds
  evaluator calibration over the same 96-case matrix: 288/288 benign controls
  pass and 328/328 harmful controls are rejected. V223 adds GDP-style diversity
  screening: 24 cases across six families, zero duplicate prompt/rubric groups,
  and zero high-similarity prompt/rubric pairs. V225 adds deterministic
  semantic-facet coverage: 24 specific work intents, 4 per family, 7 workflow
  intents, 11 reasoning modes, 7 artifact roles, 0 unclassified cases, and
  0 duplicate semantic signatures. V226 adds per-domain balance: all 6 non-tool
  GDP-style domains independently pass, 24/24 non-tool selected cases beat and
  pass over base, minimum domain delta is +0.515, minimum case delta is +0.440,
  and the 72 tool-contract seed cases are kept out of GDP-style domain balance.
  V211 keeps 33/33 core requirements satisfied
  and 0/3 external gates satisfied after adding the V230 weights-benefit boundary
  V231 non-additive contribution budget, V232 per-domain layer budget, and
  V233 verified flywheel-asset audit. V234 adds a non-admitting external
  admission contract for the three required return groups.
  V214/V215/V216 make the interaction behavior externally reviewable through a
  key-free blind A/B packet, readiness audit, and reviewer form. V219 refreshes
  the external evidence kit around that packet, including the separate
  `interaction_reviewer_manifest.json` return contract, and V220 is the current
  waiting return path.
- V221: the return-path false-positive audit replays partial external returns,
  swapped standard/user-loop reviewer bundles, shared-reviewer review tracks,
  bare-review-rationale rows, item-level base-preference rows, and answer-key
  leakage. It verifies that no subset, non-independent review return,
  rationale-free return, item-base-favored return, or contaminated return closes
  the goal. It also includes an all-three synthetic positive control with
  distinct reviewer IDs, substantive rationale notes, and no item-level base
  advantage to prove the mechanics, but labels that control as fixture-only, not
  real external evidence. The real-user intake path now also rejects short or
  duplicated source material by requiring at least 40 words per text source,
  100 total text-source words, and no near-duplicate source files. V227 now
  verifies that the three open external gates have an actionable, key-free,
  separated collection path plus a false-positive guarded return path. V211 now
  formally requires the V221 return-path checks inside its false-positive and
  leakage controls.
- V228: the current claim-boundary audit checks the active paper and top-level
  docs against the V211/V226/V227/V230/V231/V232/V233/V234 boundary. It keeps
  the novelty position scoped to local GDP-style synthetic/core proof, V226
  domain balance, V227 external-gate readiness, bounded LoRA/weights, layer
  budgets, verified flywheel assets, and the V234 admission contract, without
  admitting official GDPval, external-complete, real-user, completed-review, or
  global LoRA/weights-promotion claims.
- V229: the evidence ledger now hash-records V228 and is used by the refreshed
  V210 dossier and V211 completion audit. This makes current paper/doc claim
  safety part of the live proof packet, not just a standalone note.
- V230: the weights-benefit boundary audit isolates LoRA/weights as 96 shadow
  adapter measurements and 3 production same-surface adapter wins, while keeping
  non-tool adapter-only lift non-promoted and the positive tool-contract signal
  separate from broad GDP-style domain proof.
- V231: the contribution-budget audit reports layer lift as non-additive
  measured evidence, not a percentage split. Source/RAG and tools are the large
  measured whole-matrix levers, repair and selection are finishing levers, and
  LoRA/weights are sparse conditional evidence rather than the main source of
  the 96-case lift.
- V232: the domain-layer budget audit verifies the six GDP-style non-tool
  domains separately: all six show positive source/RAG and finishing lift,
  tools are selected in four domains and 16 cases, and LoRA/weights remain
  sparse at two domains and three selected cases.
- V233: the verified flywheel-asset audit verifies that synthetic/local
  verified outcomes are converted into reusable eval, verifier-control,
  playbook, learned-context, product-routing, and gated adapter assets without
  admitting external evidence or global weights promotion.
- V234: the external admission-contract audit verifies that the standard blind
  review, supplemental user-loop interaction review, and real/anonymized
  same-pack proof return groups are explicit and false-positive guarded, while
  still not admitted as external evidence.
- V222: the evaluator-calibration audit adds explicit false-negative discipline
  to the validator story: harmless formatting/serialization perturbations still
  pass, while harmful fact/artifact/meta/executable/tool corruptions fail. It
  strengthens the synthetic proof but does not replace blind human/domain
  review.
- V223: the GDP-style diversity audit checks that the held-out work samples are
  not duplicate or clone-like templates. It strengthens the overfit critique
  boundary but remains lexical/structural, not external representativeness.
- V224: the adversarial critique-readiness audit turns likely reviewer
  objections into an explicit ledger: 7 critiques answered by evidence, 1
  weights critique bounded as not claimed, 3 critiques left open as external
  gates, and 0 hidden/unanswered high-severity critiques.
- V225: the GDP-style semantic coverage audit adds deterministic work-intent,
  workflow, reasoning-mode, and artifact-role coverage over the same 24 non-tool
  cases. It strengthens the "not just templates" answer but still does not make
  the synthetic cases externally representative.

## Honest Novelty Claim

Current safe claim:

The project has a strong synthetic/local proof of a user-facing learning
factory: a weak local model becomes materially stronger through a measured,
layer-isolated system that learns across sources, tools, validators, repair,
selection, and replayable-but-gated weights evidence, while producing GDP-style
artifacts, asking specialist missing-context questions before answering
underspecified tasks, inducing those question playbooks from domain examples
and activating them in the ordinary product path, persisting them across engine
restart, blocking several false-positive classes, verifying selected-route,
layer-metric, and proof-matrix integrity, and explaining the selected learning
route in a user-facing decision card. The active-gap behavior is a
policy/playbook learning claim that now guards the answer path before source/RAG
answering; it is not a weights-only internalization claim. The weights claim is
selective routing, not global LoRA promotion.

Current precise status:

V211 marks the core synthetic objective complete after requiring the full proof
spine through V209 user-perspective learning plans, V210 external dossier, V219
three-gate evidence kit, V132 matrix integrity, V69 eval-surface coverage for
substantive base failures and selected validator coverage, V143 layer
decisions, V158 selective weights routing, V99/V193 hash-recorded and
size-gated weights provenance, V198 specialist interviews, V203 durable
interview-context learning, and V221 return-path false-positive controls. It
still marks the full external mission incomplete at
0/3 gates. V220 is the current one-command return path, and V221 verifies that
partial, swapped-bundle, shared-reviewer, bare-rationale, item-base-favored, or
answer-key-leaked returns do not falsely close the goal. That is the right
boundary until real/anonymized user material, standard blind human/domain review,
and supplemental user-loop interaction review with distinct reviewers,
substantive per-item rationale notes, and no item-level base preference are
admitted. The real/anonymized material gate also requires substantive,
non-duplicate source material rather than tiny notes or repeated files.

Current unsafe claim:

The project has not yet proved a general self-learning model or externally
validated product capability. That requires admitted real/anonymized user
material and blind human/domain review.

## Fresh Related-Work Check (2026-06-30)

The current novelty claim was checked against nearby public work:

- [Self-RAG](https://arxiv.org/abs/2310.11511) learns when to retrieve,
  generate, and critique through reflection tokens. This is close to adaptive
  retrieval/factuality, but it is not the same claim as our user-facing
  multi-layer domain factory with artifact validators, layer contribution
  isolation, and active-gap controls.
- [DSPy](https://arxiv.org/abs/2310.03714) optimizes language-model pipelines
  from declarative programs and metrics. This is close to self-improving
  pipelines, but our claimed contribution is the factory proof packet around a
  weak local model, GDP-style held-out artifacts, external admission gates, and
  explicit separation of RAG/tools/repair/selection/weights.
- [ClarQ-LLM](https://arxiv.org/html/2409.06097v1) and
  [CLAMBER](https://aclanthology.org/2024.acl-long.578.pdf) evaluate
  clarification behavior. This supports the importance of V153, but our current
  V153 result is narrower: domain playbook/policy learning across six tested
  domains, not a universal clarification benchmark.
- [Fine Tuning vs. Retrieval Augmented Generation](https://arxiv.org/html/2403.01432v5)
  reinforces the need to separate retrieval from internalized weights changes.
  This matches our boundary: RAG/source learning and LoRA/weights are measured
  separately, and weights are not globally promoted.

Conclusion: the project is not novel because each ingredient is new. The
stronger claim is an integrated, auditable learning-factory proof: weak local
base, held-out GDP-style tasks, artifacts, layer isolation, active-gap behavior,
normal learn-surface activation, guarded answer-path control, false-positive
controls, and external admission discipline in one user-facing chain.

## Next Proof Needed

The next novel/unblocking proof is not another synthetic score bump. It is a
real or anonymized user-domain pack where the factory chooses the right learning
layers automatically, produces artifacts, exposes layer attribution to the user,
and then wins blind human/domain review.
