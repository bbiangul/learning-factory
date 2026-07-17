# The Learning Factory: Verified, Layer-Attributed Self-Learning of a Weak Local Model on GDP-Style Professional Work

Working draft v2.1, 2026-07-01. Supersedes `paper_draft.md` and
`paper_draft_revised_20260627.md`, which remain as historical reference.
Every number in this draft regenerates from hash-recorded artifacts under
`docs/runs/`; the machine claim-boundary audit (V228 family) is required to
pass against this document before any claim lands here.

Scope statement, up front: all "GDP-style" evaluations in this paper are
locally authored work-sample evaluations in the spirit of GDPval. This is not
an official GDPval leaderboard result. External proof is still open (0/3
external gates admitted), and LoRA/weights are selectively routed, not
globally promoted.

## 2026-07-01 Current Proof Boundary

The authoritative packet is V211/V226/V227/V228/V230/V231/V232/V233/V234:
9 runs, 96 cases, base mean 0.342, selected mean 1.000, +0.658 selected
lift, 33/33 core synthetic requirements satisfied, 0/3 external requirements
admitted. LoRA/weights are measured everywhere and selectively routed; they
are not globally promoted. External proof still open. Selected/production
scores are
validator-in-the-loop contract-satisfaction measurements (see the disclosure
in the Abstract and Section 11a).

## Abstract

Frontier models improve inside frontier labs; most economically valuable work
happens in domains those labs never see. We ask whether a deliberately weak,
locally runnable model can become materially stronger on held-out GDP-style
professional deliverables through a *learning factory*: a system that logs
attempts, verifies outcomes with deterministic validators and calibrated
judges, converts verified experience into reusable assets — retrieval
sources, executable tools, repair policies, playbooks, learned user context,
training examples, and gated adapters — and promotes only what a frozen
held-out gate admits.

On a 9-run, 96-case matrix across 7 domain families, the factory raises
`google/gemma-4-E4B-it` on an Apple M3 Max from a base mean of 0.342 to a
selected mean of 1.000 (+0.658; 96/96 selected wins; 96/96 production-clean),
with each of six GDP-style domains passing independently (minimum domain
delta +0.515). Unlike single-score agent evaluations, every case carries a
per-layer attribution: source/RAG and tool execution are the dominant
measured levers, repair and bounded selection are finishing levers, and
LoRA/weights — measured on every case — are admitted only as sparse,
same-surface conditional evidence, never globally promoted.

Three further results sharpen the claim. First, in a completed
pre-registered comparison over all 24 pinned held-out cases, the
factory-selected local output passes the full deterministic domain contract
on 24/24 cases (mean 1.00) where Claude Opus 4.8 prompt-only scores 0.404
and Opus given the exact same sources scores 0.781 with 0/24 strict passes —
while a neutral pairwise judge prefers the frontier model's prose. One
disclosure governs how to read every selected/production number in this
paper: the selection and repair layers consume the same deterministic
validators used for scoring, so saturated selected scores measure the
system's ability to satisfy machine-encodable contracts with a
validator-in-the-loop, not validator-blind generation quality. The
no-learned-assets control (same loop, factory-fresh system) bounds this on
the virgin legal set: the loop alone scores 0.522 — indistinguishable from
frontier prompt-only (0.500) and far from the learned system's 1.000 — so
format machinery accounts for roughly half the score and the learned domain
assets for the other +0.478. The checker loop is necessary but not
sufficient; knowledge is the moat. A
four-lane evaluation on VIRGIN, adversarially-authored, hash-locked tasks
(the task author is a frontier model, verdict labels computed mechanically)
then bounds the claim precisely: on domain-verdict and firm-format work the
weak local production path scores 1.000 (n=10) against Sonnet 5's 0.500
prompt-only and 0.989 with sources — while on novel coding tasks it scores
0.405 against Sonnet's 0.939 prompt-only, and a control lane running Sonnet
inside our own verification loop reaches 1.000 everywhere. The honest
formula: where domain acceptance checks are machine-encodable, weak-local +
verification loop reaches frontier parity at local cost and privacy; where
raw generative capability is the bottleneck, model scale still wins; and the
verification loop improves every model it wraps. Second, the autonomous
self-practice flywheel is proven as machinery on two base-model families
(zero human interventions, zero model-specific code) — but its
pre-registered deterministic adjudication FAILED our own compounding claim:
lesson injection from failed practice produces exactly one improvement step
in the skill lane (+0.060), after which the system reaches a literal fixed
point (cycles 2 and 3 bitwise-identical: no practice successes, no new
lesson categories, greedy decoding), and the earlier stochastic "curves"
were sampling noise around that one step. Lessons also slightly degraded
the strongest prompt lane. The honest formula: verified failure-driven
lessons buy a real one-shot gain; continuing compounding requires a
playground that keeps yielding new verified experience, which this weak
model does not achieve on these tasks. The adapter layer compounds on
neither family at this data scale. Third, the evaluation
protocol itself is falsifiable: 308/308 harmful output mutations are
rejected, 288/288 benign perturbations are accepted alongside 328/328
harmful controls rejected, 320/320 wrong-domain validations fail, and 12/12
wrong-source generations fail on source/fact checks — evidence that the
scores measure the domain work, not validator leniency.

A user-facing loop closes the story for nontechnical domain owners: the
system diagnoses its own knowledge gaps, interviews the user, persists the
answers, and provably reuses them after restart — distinguishing learning
from lookup by construction. The remaining boundary is explicit and
machine-checked: blind human/domain review, a user-loop interaction review,
and real/anonymized user-domain material are open external gates whose
admission contract provably rejects the project's own fixtures.

## 1. Introduction

A small-business owner — say a hardware retailer — cannot fine-tune at a
frontier lab, but owns something the frontier does not have: their catalog,
their pricing policy, their workflows, and a stream of daily tasks with
checkable outcomes. The practical question is not "can a small model beat a
frontier model in general" (it cannot); it is whether a *system around* a
small local model can:

1. get materially and measurably better on that owner's work;
2. explain which layer of the system learned each piece of capability;
3. keep improving without the owner doing anything technical; and
4. refuse to claim learning it cannot verify.

Point (2) is the methodological core. The field norm — one end-to-end agent
score — cannot distinguish a model that internalized a skill from a prompt
that leaked an answer key, a retrieval hit, a tool that did the arithmetic,
or a selection policy that peeked at the grader. Point (4) is the discipline:
every claim in this paper is either machine-checkable from recorded artifacts
or explicitly listed as open.

There is also a distinction the system must make visible to its owner:
looking something up is not learning. Answering "which smartphone should I
buy this year" by reading the web and summarizing leaves the system exactly
as capable as before. The factory's learning loop is different by
construction: when it lacks context it *asks*, what it is told it *persists*,
and what it persisted it *reuses* — across restarts, on paraphrased future
requests, without re-asking. Section 7 measures exactly this.

## 2. Related work and what we do not claim as novel

Every ingredient here is prior art, and we claim none of them in isolation:
retrieval-augmented generation (Lewis et al., arXiv:2005.11401), low-rank
adaptation (Hu et al., arXiv:2106.09685), tool-use training (Schick et al.,
arXiv:2302.04761), and realistic work-sample benchmarks (GDPval,
arXiv:2510.04374; SWE-bench, arXiv:2310.06770).

The self-evolving-agent literature is directly adjacent and must bound our
claims. Self-generated-data weight updates are SEAL (arXiv:2506.10943),
whose weak/unstable weight-gain findings our adapter results confirm rather
than discover. Skill-library accumulation and refinement is
Voyager/ExpeL/Reflexion lineage and, with RL, SAGE (arXiv:2512.17102);
skill-asset lifecycle management and its failure modes is SkillOps
(arXiv:2605.13716), the published neighbor of our provenance-pollution
finding. Case-memory continual adaptation without fine-tuning is Memento
(arXiv:2508.16153). Evaluation of self-evolution beyond single episodic
scores — frozen validation views, held-out ID/OOD transfer, replay — is
SEAGym (arXiv:2606.17546) and SEA-Eval (arXiv:2604.08988); verification
against agents that game their verifiers is SEVerA (arXiv:2603.25111); the
field is surveyed in arXiv:2507.21046. Against this literature, skill
compounding, memory persistence, weights-don't-internalize, and
attribution-beyond-one-score are NOT novel claims of this paper, and we
retract earlier framings implying otherwise.

What we defend as contributions (Section 10) is narrower: an executable
claim-boundary protocol that gates this document itself, the bounded
frontier-parity result with a same-loop deflationary control, and the
instrumented owner session as a product-level verification instrument —
including the finding that a system's self-learned assets can degrade the
retrieval layer they share with the owner's documents unless provenance is
made explicit.

## 3. The factory

The factory wraps a deliberately weak local base model —
`google/gemma-4-E4B-it` (~8B parameters with embeddings, effective 4.5B
class), running in BF16 on Apple-silicon MPS — with independently measurable
learning layers:

1. **Source/RAG.** Owner-provided documents (markdown, PDFs, scanned/OCR
   PDFs) grounded into generation.
2. **Tools/execution.** SQL execution against schemas, decision-rule
   execution over policy cases, spreadsheet execution with exact row
   validation, and document artifact production (DOCX/PDF/XLSX).
3. **Repair.** Validator-driven constrained repair of a failing draft:
   failed checks become repair instructions; fact-lock rules prevent the
   repair from drifting from source facts.
4. **Selection.** A bounded, non-oracle policy — strict-pass, then clean,
   then score — over candidate lanes, with integrity audits guaranteeing
   every selected output resolves to a generated candidate in the same
   record (V120) and follows the fixed policy (V163). The owner sees one
   output.
5. **Playbooks / active gaps.** Missing-context interview playbooks induced
   from training examples only; at answer time the system diagnoses whether
   it should ask instead of answer.
6. **Learned user context.** Interview answers persisted in the product
   database and reloaded across restarts, guarding the answer path.
7. **LoRA/weights.** Per-pack adapters (PEFT/MPS) trained on
   training-side examples only, measured on every case in shadow, routed
   into production only where the adapter leaf wins on the same surface, and
   never globally promoted.

A domain enters the factory as a *pack*: source files, training examples,
and frozen held-out tasks whose prompts, rubrics, and hidden expected
rows/queries never enter any learning step. Verification per task combines
deterministic validators (artifact presence and type, required sections and
tables, required/forbidden terms, source citations, SQL execution against
hidden expected rows, decision-table execution, spreadsheet row checks) with
a calibrated local rubric judge and dual-order pairwise judging for
open-ended quality.

## 4. Proof protocol

The protocol is a contribution independent of the results; each element is an
executable audit with a hash-recorded artifact.

- **Frozen splits and contamination screening.** 0 train/held-out ID
  overlaps, 0 exact prompt/title leaks, 0 high-similarity near-duplicates,
  0 hidden answer-row leaks, 0 tool-contract input overlaps (V47/V70).
- **Evaluator falsification.** Selected outputs are mutated — artifacts
  dropped, required facts removed, forbidden/meta text injected, SQL and
  decision JSON corrupted — and the validators must catch every mutation:
  308/308 caught, 0 false passes (V45).
- **Evaluator calibration.** Benign perturbations (whitespace, footers,
  pretty-printed/reordered/numerically-equivalent JSON) must still pass and
  harmful corruptions must still fail: 288/288 benign pass, 328/328 harmful
  rejected (V222).
- **Anti-generic-validator controls.** Every clean output validated against
  every other domain's tasks: 320 wrong-domain controls, 0 passes, max
  wrong-domain score 0.341 (V54). Fresh generations with deliberately wrong
  sources: 0/12 strict passes, 12/12 source/fact/citation failures (V61);
  wrong-source dependency on extracted-decision domains: correct sources
  8/8, wrong/empty sources 0/16 (V55).
- **Anti-masking.** Aggregates cannot hide a weak domain: all 6 GDP-style
  domains must pass independently (V226), and layer budgets are reported
  per-domain (V232) as explicitly non-additive readouts (V231), never as a
  percentage pie chart.
- **Case-structure audits.** The 24 GDP-style non-tool held-out cases are
  checked for lexical diversity (V223), semantic intent coverage (V225),
  rubric traceability to concrete validators (167/167 items, V83), item-
  specific machine anchors (V86), and visible artifact evidence (V89).
- **Claim boundary and admission contract.** A script (V228) verifies that
  this paper and the top-level docs claim exactly what the artifacts
  support and forbids known overclaims; the external-admission contract
  (V227/V234) verifies the three external return groups are explicit,
  receipt-checked, false-positive guarded — and still non-admitting. The
  return pipeline provably rejects partial, swapped, leaked,
  shared-reviewer, or bare-rationale returns (V221), including rejecting the
  project's own all-three positive-control fixture as real evidence.
- **Evidence ledger.** Every audit artifact in the chain is hash-recorded
  (V229); the completion audit (V211) verifies 33/33 core synthetic
  requirements and keeps `goal_complete` false while 0/3 external
  requirements are admitted.

## 5. Core result: a weak base becomes a materially stronger selected system

Matrix (V69, verified by V211 and integrity-recomputed by V126/V132): 9 runs,
96 frozen held-out/seed cases, 7 domain families — six GDP-style non-tool
user domains (architecture studio, analytics SQL, member benefits with a
noisy manual, field operations from adversarial scanned/OCR PDFs, founder
communications style, finance reconciliation with exact XLSX validation)
plus three tool-contract seed runs kept separate.

| metric | value |
|---|---|
| base mean | 0.342 |
| selected mean | 1.000 |
| delta | +0.658 |
| selected wins vs base | 96/96 |
| production-clean cases | 96/96 |
| min per-domain delta (6 GDP-style domains, V226) | +0.515 |
| substantive (non-artifact-only) base failures | 96/96 |
| minimum validator checks per selected case | 11 |

The 33/33 core synthetic requirements and the 0/3 still-open external
requirements are enumerated by the completion audit (V211). On the GDP-style
non-tool slice (24 cases, V148): source/RAG contributes +0.241 mean delta,
repair +0.123 against unrepaired baselines, finishing/selection +0.291, and
the bounded selected-vs-base lift is +0.645, with tools selected on 16/24
executable-workflow cases.

## 6. Layer attribution: which layer learned what

Whole-matrix measured levers (V63/V70/V143, non-additive by construction):
source/RAG +0.415 mean delta, tools/execution +0.526, repair (separately
paired against unrepaired baselines) +0.184, selection bounded and
integrity-verified rather than score-claimed (V120/V163).

LoRA/weights get the most careful accounting because they are the easiest
layer to overclaim. Adapter-only improves 45/96 cases but hurts 13/96
(+0.116 mean); adapter+tools averages -0.003 and adapter-selected -0.001.
After deterministic guards saturate the production route, only 3/96
production selections use adapter leaves — all three same-surface wins,
recomputed from raw records and separated from the 96 shadow measurements
(V158/V193/V230). Adapter artifacts are hash-pinned with an anti-stub size
floor (V99/V193). Global LoRA promotion is not admitted.

The tool-contract probe isolates where weights *do* carry capability: with a
tool that executes only model-emitted JSON and cannot read the prompt,
`adapter+source+tool` passes 63/72 held-out seed cases (mean 0.976) where
base passes 0/72, raw source 41/72, and adapter-only 5/72 (V29). Weights can
learn a *contract* — how to emit what the tool needs — while facts belong to
sources and exactness belongs to tools. An induced guard learned from
training examples only then subsumes the adapter's advantage (72/72 clean,
V30/V32): honest evidence that deterministic layers can replace weight gains
when they exist, and that the promotion gate was right to stay closed.

This is the routing thesis, measured: skills/prompts govern form; facts
belong to retrieval; exactness belongs to tools and validators; tacit
contracts can live in weights; and a promotion gate decides — per domain,
per surface — which layer earns its place in production.

## 7. The self-learning user loop: learning vs lookup, by construction

For a nontechnical owner, "the system is learning" must be observable
behavior, not a training log. The factory's loop (all through the ordinary
product API — `Engine.learn` / `learn-content`, knowledge-gap diagnosis, and
the guarded answer path):

- **It knows when it does not know.** Shallow answer/list behavior scores
  0.300 overall and 0.067 on underspecified tasks; the learned specialist
  question policy scores 1.000, asking on 6/6 underspecified cases and not
  over-asking on 2/2 sufficient-context controls (V153).
- **It learns how to ask from examples alone.** Missing-context interview
  playbooks are induced from training examples only (never held-out tasks):
  1.000 vs 0.367 base, aligned with held-out requirement types at 0.978
  mean (V168); they activate through the normal engine path (V173) and
  persist across engine restart in the product database (V178), reachable
  through the ordinary learn-content surface (V183).
- **What you tell it, it keeps and uses.** Across 7 learned domains
  (including a consumer hardware-recommendation domain), the first
  underspecified request triggers a specialist interview; the answers become
  persisted context; 7/7 later underspecified requests answer from that
  learned context; 7/7 restart checks still answer from the reloaded
  context; paraphrased future requests reuse the learned interview without
  re-asking (V198/V203).
- **It will not answer before it should.** The learned gap policy guards the
  answer path itself: 6/6 underspecified requests ask before answering, 6/6
  sufficient-context requests proceed, 6/6 answers are source-grounded
  (V188).
- **The owner sees the plan.** Before answering, the system exposes which
  layer should learn or act (V209), and per-domain decision cards explain
  which route won, what each layer measured, and how weights behaved (V92).

### 7.1 A 122-minute instrumented owner session (v239)

To verify the loop under realistic, long-horizon use, a simulated dev-team
owner drove the product Engine for 122 active minutes in a fresh
IT/programming domain with every layer instrumented
(`docs/runs/v239_owner_session_it_domain_20260701/`): handbook uploads routed
through `learn()`, an interview playbook induced from three examples, 26
playground rounds (156 coding attempts verified by executing their unit
tests; 89 verified and auto-staged), 12 adapter train+gate cycles, an engine
restart, and a frozen 5-task held-out set scored at checkpoints.

Results, both directions. Mechanism: 12/14 expectations pass live — the
ask-then-answer interview flip, context persistence across restart, lesson
mining from failed episodes, and a promotion gate that refused all 12 weak
adapters (zero bad deploys in two hours of autonomous training attempts).
Honest negatives: the held-out set stayed flat (E8 fail) — 7 deduplicated
examples cannot move a 4B, and a router regression starved the RAG lane —
and the session's largest capability jump came from *fixing the product*,
not training it: the session exposed that the Engine prompted instruct
models without their chat template, worth ~0.5 absolute held-out score
(0.075 -> ~0.6 on identical frozen tasks). In total the session surfaced
seven product defects invisible to batch evaluation (champion adapters not
reloading after restart, a Gemma-4 LoRA-target crash in the product trainer,
MPS training-spike kills in long sessions, unbounded/undeduplicated example
accumulation, dangling candidate adapters after crashes, and
generation-sensitive content routing). The routing defect's fix was then
revalidated with a fresh segment-A session (v240): the same owner uploads
that produced no held-out lift in v239 now move the frozen held-out set from
0.60 to 0.79 whole-system and the locked bench from 0.167 to 0.917 — the
largest in-session learning effect in this campaign, unlocked by one
session-discovered fix (reference documents must always reach the retrieval
store, whatever lane wins routing). A third session (home architecture, v254) completes the boundary
triangulation: the steepest in-session learning curve (0.11 -> 0.41) on the
weakest base, but a frontier loss on the same frozen tasks (ours 0.295 vs
Sonnet prompt-only 0.533 vs Sonnet+rulebook 0.975) because these verdicts
are dominated by numeric multi-constraint reasoning — the same
capability-bound regime as the virgin coding tasks, and the clearest case
for adding executable calculation tools to the production path. It also
surfaced an unexplained deterministic post-restart regression (0.408 ->
0.295), reported open. A fourth session (v255) answers the learning-vs-lookup question with a
generalization-ladder instrument: a mathematician teaches two INVENTED
operations (absent from all pretraining — frontier prompt-only scores 0.0 on
every rung), and evaluation instances are generated at eval time with
programmatically computed answers that never enter any store. Result:
reproduction-only is rejected (the system answers fresh instances, word
problems, and never-stated property questions at 0.25/0.33/0.67 after
teaching, from a 0.0 baseline, bit-stable across seven deterministic
checkpoints), system-level learning is confirmed — and weights internalization,
initially 0.0 across 30 practice rounds and nine gate-refused adapters, was
subsequently ACHIEVED (v256): the decisive defect was data preparation, not
adapter capacity — adapters trained on raw concatenated text never activate
under the chat template inference uses (finding F11, now fixed in the
product trainer). With chat-templated, tool-verified self-generated worked
examples (train/eval seed-disjoint; the L4 property answers deliberately
untaught), the bare lane — retrieval off, notes absent — reaches 1.000 on
every ladder rung, identically on one-shot virgin seeds. The model's weights
evaluate, compose, invert, and state properties of the invented operation.
The recipe was then wired into the product's own train_and_gate as the
default weights path (dedupe, volume guard, validated hyperparameters,
template/frame alignment) and verified end-to-end through the shipping
machinery: the promotion gate DEPLOYED the adapter on merit — the first
such deployment in the project's history — and the deployed weights score
1.000 on the full bare-lane ladder (v262). Sonnet 5 given
the same notes scores 1.0 on every rung, cleanly separating rule-identification vs rule-execution capability from the learning machinery. We propose the
instrumented owner session as a standard verification instrument for
learning systems: batch benchmarks measure the model; only a session
measures the product that claims to learn.

### 7.2 Second session: legal domain, with an in-session frontier comparison (v245)

A second 122-minute session in a fresh legal domain (a firm's
contract-review playbook; playground = clause reviews verified
deterministically as JSON verdicts against the playbook's rule ids;
`docs/runs/v245_owner_session_legal_20260702/`) replicates the methodology's
value on both axes. Learning: with the routing fix in place, the owner's
uploads moved the frozen held-out set 0.397 -> 0.732 (+0.335) — the largest
verified in-session lift of the campaign — with all 10 behavioral
expectations passing and 3 weak adapters correctly refused. Defect-finding:
the session caught an eighth product defect — temperature-0 generation
silently sampled (the model's shipped generation config overrode the
omitted flag), making every prior evaluation stochastic until a NaN reached
the sampler and crashed; the same frozen eval scored 0.492 sampled vs 0.727
greedy after the fix.

The session closed with a frontier comparison on its frozen tasks: the
post-session system (raw chat surface: retrieval + one generation from the
weak 4B) scores 0.727 vs Claude Sonnet 5 prompt-only at 0.590 and Sonnet 5
given the same firm sources at 0.933. Read with Section 9, this bounds the
claim precisely: the learned local system beats a frontier model that lacks
the owner's private materials, while the raw chat surface — without the
repair/selection/tool lanes — loses to a frontier model handed those same
materials; the full production route (Section 9) is what closes and reverses
that gap (1.00 and 24/24 strict vs 0/24). The measured distance between the
chat surface (0.727) and the production route (1.00) is the value of the
factory's non-chat layers.

Acting on that conclusion, we generalized the validate/repair/select lanes
to ad-hoc product requests in a PROTOTYPE production path
(`Engine.answer_production`; regex-derived contracts, one repair pass,
English-only — an existence proof, not shippable engineering): the deliverable
contract is derived from the request and retrieved sources (an explicit JSON
shape, guide-enumerated sections, source citation tags, no-refusal), a
failing draft gets one constrained repair, and the better candidate is
selected. Its first measurement scored 0.33 — worse than chat — and the
instrumentation traced two defects within minutes: learned interview context
polluting unrelated fully-specified requests, and source-derived section
conventions colliding with an explicit JSON contract so that repair pushed
answers away from the requested format. With both fixed (an explicit
machine-readable shape marks a request self-specified), the production path
scores 0.797; two further diagnosed fixes — a real deliverable token budget,
and provenance-aware retrieval after discovering that the system's own mined
lessons had lexically crowded the owner's documents out of keyword retrieval
while carrying inverted provenance labels (owner rag-lane docs untagged,
lessons tagged "reference") — bring the production path to 1.000 on the
frozen legal set, above Sonnet 5 given the same sources (0.933). Because
those fixes were iterated against that same set (adaptive evaluation), the
same-set 1.000 must be read as a post-adaptation ceiling; the primary
generalization estimate is the untouched-transfer number: 0.700 on the v239
IT session's frozen held-out (vs that session's 0.44-0.63 chat-surface
band), later corroborated at 1.000 on the virgin locked legal set of
Section 9.1. The production path was itself born
broken and repaired by the same measure -> trace -> fix -> remeasure loop the
factory applies to domains — including discovering that unlabeled
self-learning artifacts can actively degrade the retrieval layer they share
(finding F10), the clearest evidence yet that a learning system needs
provenance discipline between what the owner taught it and what it taught
itself.

## 8. Compounding cycles: autonomous self-practice (Gate 4)

Setup (`scripts/domain_learning_compounding_cycles.py`, artifacts in
`docs/runs/v235_compounding_cycles_analytics_sql_20260701/`): the
`analytics_sql_v1` pack; a frozen 4-case held-out set never read by any
learning step; per cycle, 10 training-side playground tasks (the 4 original
training prompts plus 6 deterministic month-shift/paraphrase variants).
Practice attempts are verified automatically — the attempt's final SQL must
produce the same result set as the training-side reference SQL on two seeded
synthetic databases, plus structural checks — with no human in the loop.
Verified attempts are harvested as new training examples; failures select
corrective lessons from a library fixed in code before any cycle ran. Each
cycle trains a fresh adapter and re-scores the frozen held-out set on pure
generation lanes (no SQL-tool or repair crutches admitted into this curve).

| cycle | examples | practice pass | base | skill_only | adapter_only | full | full+adapter | selected |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 0/10 | 0.400 | 0.560 | 0.393 | 0.774 | 0.706 | 0.774 |
| 2 | 4 | 1/10 | 0.400 | 0.567 | 0.361 | 0.750 | 0.768 | 0.785 |
| 3 | 5 | 0/10 | 0.400 | 0.619 | 0.431 | 0.722 | 0.760 | 0.770 |

Reading, as-is. The autonomous flywheel works end to end with zero manual
interventions: cycle-1 practice failures mined lessons that removed the
structural failure class (missing memo sections) from later practice; one
attempt was verified and harvested; and the skill lane compounded
monotonically (+0.059 on the frozen held-out set) — verified experience
became text assets that made later generation better. The adapter lane did
not compound reliably: one epoch of rank-4 LoRA over 4-5 short examples is
too little signal, consistent with Section 6's standing weights finding. The
selected pure-generation route was already near its no-tools ceiling (~0.78)
in cycle 1; the residual gap to 1.0 is what the excluded tool/repair layers
cover in the official matrix.

An ablation rerun (v238: 4x epochs, 2x rank, 13-item playground;
`docs/runs/v238_compounding_cycles_v2_epochs4_rank8_20260701/`) both
*replicates* the positive effect and *confirms* the negative: the skill lane
compounds monotonically again (0.534 -> 0.569 -> 0.585, +0.051), while the
aggressive adapter config still does not compound (0.375 -> 0.364) and
degrades practice verification to 0/13 per cycle — the overfitting signature
of naive self-distillation on tiny example sets.

A second base-model family (v242: Qwen3-4B-Instruct-2507, same pack and
protocol, zero model-specific code;
`docs/runs/v242_compounding_cycles_qwen3_4b_20260702/`) establishes
portability and strengthens the curve: from a comparable weak base (0.415),
the *selected production lane itself* compounds monotonically
(0.807 -> 0.849 -> 0.866, +0.059) — on Gemma that lane sat at its
pure-generation ceiling, so compounding surfaced only in the skill lane;
where headroom exists, the production route climbs. The weights negative
replicates across families (adapter-only 0.433 -> 0.371). Across three runs
and two model families: lesson/skill-driven compounding is a repeatable
effect; weights compounding does not appear at 4-example scale under gentle
or aggressive LoRA. The untested lever is a materially larger and more
*diverse* verified-example pool, not more optimization pressure.

### 8.1 Baseline: success-only case bank (a weakened Memento-style method), identical conditions

A simplified reimplementation of memory-based agent self-evolution (episodic
case bank grown by practice, verified-first top-2 retrieval as in-context
exemplars, no weight updates) ran under identical conditions — same base
model, pack, 13-item playground, executable verifier, frozen held-out set,
and scoring (`docs/runs/v243_baseline_case_memory_20260702/`):

| round | practice pass | bank (verified) | memory_only | memory + sources |
|---|---|---|---|---|
| 1 | 0/13 | 13 (0) | 0.421 | 0.489 |
| 2 | 0/13 | 26 (0) | 0.399 | 0.647 |
| 3 | 0/13 | 39 (0) | 0.409 | 0.564 |

Memory-only tracks the base (0.400); memory-plus-sources reaches 0.49-0.65
with no compounding trend — below the factory's pure-generation selected
lane (0.77-0.87 across families) and far below its production route (1.00).
The mechanistic reading applies to THIS weakened variant, not to Memento
proper: a success-only case bank starves on a domain where the weak agent
cannot yet pass verification, while the factory's failure-driven lesson
mechanism still extracts signal from the same failed attempts. Memento as
published stores reward-labeled failure cases with a learned retrieval
policy — precisely the counter-mechanism our variant lacks — so this
comparison bounds success-only case memory, not the published method.
(Further caveats: keyword retrieval, one domain, 4 held-out cases.)

## 9. Frontier comparison (pre-registered, completed over all 24 pinned cases)

Protocol frozen before any frontier output existed
(`docs/runs/v236_frontier_comparison_prereg_20260701.json`): 24 pinned
held-out cases across the 6 GDP-style domains, records hash-pinned; L1 =
Claude Opus 4.8 prompt-only, L2 = Opus 4.8 plus the full pack sources in
context, L3 = the factory-selected local output (pinned records, no
regeneration); dual-order pairwise with a neutral judge family plus the same
deterministic validators in two pre-registered readings (full-system, and
content-only with file-tooling checks excluded). Hypotheses: H1, L3 > L1
in-domain; H2, L3 competitive with L2. Protocol deviation, disclosed: the
run was paused after 6 cases on a cost cap and completed later from the
per-case cache; no case was excluded after seeing results.

The run was completed for all 24 pinned cases (an initial cost cap paused it
at 6; the remainder ran later with per-case caching and zero exclusions).

Deterministic validators: L3 mean 1.00 with 24/24 strict passes; L2 (Opus
4.8 reading the same sources) mean 0.781 full / 0.819 content-only with 0/24
strict passes; L1 (Opus prompt-only) mean 0.404, 0/24 strict. Both
pre-registered hypotheses hold on this reading: the frontier model, even
source-for-source, never once produced a deliverable satisfying the domain's
full acceptance contract (exact rows, executable SQL, required structures,
forbidden-term discipline, artifact checks); the learned weak-local system
always did. Pairwise judge (gemini-2.5-pro, dual-order): the judge prefers
L2's prose 24/24; against source-less L1 the result is 3 factory wins, 6
Opus wins, 15 ties — with the factory winning or tying every
extraction/decision domain and Opus preferred on the two style-centric
domains.

The split finding is the point: the learned local system beats a ~two-orders-
of-magnitude larger frontier model on machine-checkable domain correctness —
*even when the frontier model reads the same sources* — while the frontier
model wins general prose preference. Verifiable domain correctness and
fluency are different axes; the factory's learning layers buy the first.
Which axis matters for paid deliverable work is exactly what the open blind
human/domain review is for. Caveats: one judge family (dual-order
controlled); the factory lanes used file tooling the frontier lanes lack
(the content-only reading controls for this); L2 received full raw sources
rather than a tuned RAG pipeline.

### 9.1 Virgin-set evaluation and the missing control (v249)

Every earlier score in this paper shares two weaknesses: the system's
designer authored the tasks and validators (designer leakage), and several
fixes were engineered while re-measuring the same frozen sets (adaptive
evaluation). To answer both, a frontier model (Sonnet 5) authored fresh
held-out tasks under mechanical constraints — legal clause verdicts whose
ground-truth labels are computed from the playbook rules rather than trusted
from the author, and coding tasks accepted only when the author's own
reference solution passes its own tests — hash-locked before any lane ran
(`docs/runs/v249_virgin_heldout_20260702/`). Four lanes: ours
(post-session weak 4B through the production path), Sonnet 5 prompt-only,
Sonnet 5 + the owner sources, and the control the earlier comparisons were
missing — Sonnet 5 wrapped in our own contract->repair->select loop.

| domain (n) | ours | Sonnet prompt-only | Sonnet + sources | Sonnet + our loop |
|---|---|---|---|---|
| legal (10) | **1.000** | 0.500 | 0.989 | 1.000 |
| IT coding + memo (7) | 0.405 | 0.939 | 0.980 | 1.000 |

Three conclusions, all load-bearing. (1) The legal 1.000 survives virgin,
adversarially-authored tasks — the adaptive-evaluation critique is answered
where the claim matters. (2) The control lane deflates any "local beats
frontier" reading: with the same loop, Sonnet also saturates — the honest
claim is *frontier parity at local cost, privacy, and data ownership*, with
the verification loop as the equalizer and the owner's private materials as
the moat (prompt-only Sonnet: 0.500). (3) The boundary is real and
measurable: on novel coding, the weak 4B loses decisively (0.405 vs 0.939
prompt-only) because generative correctness is not contract-checkable
without executing tests — capability domains still belong to scale. The
factory's value proposition is therefore not model supremacy; it is making
the encodable-contract regime — which is most routine professional
deliverable work — cheap, private, attributable, and self-improving.

### 9.2 Product-agent comparison: Hermes Agent and OpenClaw on the same ladder (v259)

We ran the identical taught-notes + ladder protocol against two popular
self-improving agent products (Hermes Agent, OpenClaw) on a same-generation
Gemma-4 brain (26B-total/4B-active MoE via OpenRouter — stronger than ours;
disclosed). With notes intact they score 1.000 and shrug off 50 distractor
documents — reported as their win. The separation appears exactly at
verification and internalization: fed six practice write-ups of which three
were wrong, OpenClaw permanently absorbed all three falsehoods into its
memory file and Hermes's fresh-instance accuracy collapsed from 1.0 to 0.25
after mere exposure, while our verifier rejected exactly the three wrong
examples; after an amnesia wipe our internalized weights hold 1.000 against
0.067 (OpenClaw) and ~0.0 (Hermes — whose apparent 0.733 retention proved to
be its filesystem tools re-discovering the notes inside our repository, a
two-sided finding: agent memory wipes are ill-defined while artifacts remain
reachable, and resourceful lookup is measurably not learning). Internalized
answers were also 2-4x faster (6.9s vs 14-33s median), carrying zero
retrieval or context cost. (Caveats: n=15 items, one model per harness,
Hermes's native /learn failed and required assisted teaching.)

## 10. What is novel

Not the ingredients, and — after auditing ourselves against the 2025-26
self-evolution literature (Section 2) — not skill compounding (SAGE,
Voyager/ExpeL), not memory persistence (Memento), not
weights-don't-internalize (SEAL), and not attribution-beyond-one-score
(SEAGym, SEA-Eval). Three contributions we defend:

1. **An executable claim-boundary protocol**: falsifiable evaluators
   (300+ mutation-scale falsification, benign/harmful calibration),
   wrong-source and cross-domain generation controls, hash-recorded
   evidence, an external admission contract that provably rejects its own
   fixtures, and a claim-boundary audit that gates this document — beyond
   SEVerA-style program verification, which targets agent code rather than
   evaluation claims. (Its measured limits are also reported: it checks
   phrases, not semantic consistency, and one external review found it
   silently gating a stale document — fixed and disclosed in Section 12.)
2. **The bounded frontier-parity result with a same-loop deflationary
   control**: on machine-encodable domain contracts, a weak local model
   inside a validator-in-the-loop reaches parity with frontier models given
   the same materials (and far exceeds them without those materials), while
   losing decisively where raw generative capability is the bottleneck —
   with the control lane (frontier model inside our own loop) run against
   ourselves so the claim cannot inflate into model supremacy.
3. **The instrumented owner session as a product-level verification
   instrument**, with its sharpest yield: provenance pollution (F10) — a
   self-learning system's own mined assets crowding the owner's documents
   out of shared retrieval under inverted provenance labels — plus the
   quantified routing (F7) and determinism (F8) defects. Adjacent to
   SkillOps' skill-debt and SEA-Eval's beyond-episodic agenda, but
   demonstrated on a full product surface with a nontechnical-owner loop
   (ask-first, persist, reuse-after-restart) verified as behavioral
   binaries.

Demoted from earlier drafts: autonomous self-practice compounding (prior
art, and our own effect sizes await the pending deterministic replication)
and per-layer attribution as a standalone novelty (repositioned as the
deliverable-domain instantiation with shadow-measured weights accounting).

## 11. External validity: the open boundary

Three gates, open by design until real returns land (V227/V234): standard
blind human/domain review (>=2 independent, attested human reviewers over 24
blinded artifact-backed items), a supplemental user-loop interaction review
(distinct reviewer IDs, judging ask/learn/reuse behavior), and
real/anonymized user-domain material passing hardened intake (identity,
attestation, source-depth, PII, and overlap gates; V138/V208) plus the same
matrix and audits on the same pack (V42). The return pipeline receives and
audits returns automatically and provably refuses to admit partial, swapped,
leaked, shared-reviewer, or bare-rationale returns (V221). Until those
returns are admitted, the correct summary of this paper is: a strong,
adversarially audited synthetic/local proof with an explicit, machine-checked
boundary — and external proof still open.

## 11a. Threats to validity (self-audit)

We enumerate the attacks we would make as reviewers, with status:

- **Adaptive evaluation.** The legal production-path fixes were iterated
  against the same 5 frozen tasks. Status: answered by the virgin locked set
  (Section 9.1, 1.000 on n=10); the intermediate 4-iteration trajectory is
  reported as engineering history, not evidence.
- **Designer leakage.** One person authored domains, tasks, and validators;
  checks are lexically aligned with sources. Status: partially answered
  (virgin tasks are frontier-authored with mechanical labels; the sources
  and check *format* remain ours). Fully answered only by the external
  gates.
- **Statistical power.** Per-domain n is 4-10; a 1.000-vs-0.989 gap is one
  binary check. No claim in this paper should be read as significant beyond
  ~+-0.1; the claims that matter are the saturated ones (24/24 vs 0/24
  strict; 1.000 vs 0.500) and the behavioral binaries.
- **Determinism defect (F8).** All measurements before 2026-07-02 were made
  under silently-sampled generation: the 96-case matrix (selection-saturated,
  likely robust), the v235/v238/v242 compounding curves (effect sizes within
  sampling noise — downgraded pending the pre-registered deterministic
  re-run), and the v236 factory outputs (pinned artifacts, re-validated
  deterministically by their validators).
- **Format familiarity in frontier comparisons.** Our lanes were developed
  against the validators; frontier lanes were not. The content-only reading,
  the same-sources lanes, and above all the Sonnet+our-loop control
  (Section 9.1) bound this: the loop, not familiarity, is the main effect.
- **Outcome switching in compounding.** The highlighted lane differed
  between runs. Status: flagged; the v250 pre-registered re-run (primary
  metric fixed before execution, threshold informed by the earlier
  observations — a deterministic replication, not independent
  confirmation) is pending at draft time.

## 12. Limitations

Synthetic-origin domain packs pending the real-user gate; a local judge for
open-ended quality pending blind review; a single machine, with portability
demonstrated on exactly two base-model families (Gemma 4, Qwen3-4B) and one
pack; weights internalization remains unproven at the 4B-8B scale under this
regime — reported as a finding, not hidden; the compounding curves are one
domain at small scale and await the pending deterministic replication; the
frontier comparisons cover 24 pinned cases (Opus) plus 17 virgin cases
(Sonnet); and "GDP-style" throughout means locally authored work-sample
evaluations in the GDPval spirit, not an official GDPval leaderboard claim. Cost and latency are asserted qualities
(local, private) but not yet measured: no per-deliverable wall-clock,
energy, or dollar comparison against frontier API calls exists in this
draft, and the sessions document real operational costs (multi-minute
training cycles, memory-pressure kills) that a deployment would inherit.
An earlier version of this section contradicted Sections 8-9 on two counts
(single-family, 6-case pilot) and the machine claim-boundary audit did not
catch it: that audit checks required and forbidden phrases, not semantic
cross-section consistency — a scope limit readers of Section 4 should know.

## 13. Conclusion

A deliberately weak local model, wrapped in a learning factory with
verification at every joint, becomes materially and attributably stronger on
held-out GDP-style professional work — and the system can prove *where* the
learning lives, keep improving from its own verified practice, refuse to
answer when it should ask, and beat a frontier model on the verifiable core
of in-domain work while explicitly conceding what it has not yet proven.
The remaining distance to the full goal is not more machinery; it is three
external returns, and the machinery to receive them honestly is already
built and adversarially tested.

## Appendix: artifact map

- Completion and boundary: V211 (33/33 core, 0/3 external), V228 (claim
  boundary), V229 (evidence ledger), V230 (weights benefit boundary), V231
  (contribution budget), V232 (per-domain layer budget), V233 (flywheel
  assets), V234 (admission contract), V226 (domain balance), V227 (gate
  readiness).
- Matrix and integrity: V69 (proof matrix), V126/V132 (metric/matrix
  integrity), V148 (GDP-style layer coverage), V83/V86/V89 (rubric
  traceability/anchors/evidence), V222/V45 (calibration/falsification),
  V47/V54/V55/V57/V59/V61 (contamination and wrong-source controls).
- User loop: V153, V168, V173, V178, V183, V188, V198, V203, V209, V92.
- Weights: V29/V30/V32 (tool contract), V44, V99, V158, V163, V193.
- New in this draft: `v235_compounding_cycles_analytics_sql_20260701/`
  (compounding), `v236_frontier_comparison_prereg_20260701.json` and
  `v236_frontier_comparison_20260701/report_pilot.md` (frontier pilot).
