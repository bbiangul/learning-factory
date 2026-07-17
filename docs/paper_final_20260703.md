# The Learning Factory: A Generalization-Ladder Instrument, Verified Weights Internalization, and Honest Evaluation of a Weak Local Model on GDP-Style Professional Work

Final paper, 2026-07-03. Supersedes `paper_learning_factory_20260701.md`,
`paper_draft.md`, and `paper_draft_revised_20260627.md`, which remain as
historical reference. Every number in this paper regenerates from
hash-recorded artifacts under `docs/runs/`; the machine claim-boundary audit
(V228 family) is required to pass against this document before any claim
lands here.

Scope statement, up front: all "GDP-style" evaluations in this paper are
locally authored work-sample evaluations in the spirit of GDPval. This is
not an official GDPval leaderboard result. External proof is still open
(0/3 external gates admitted), and LoRA/weights are selectively routed into
production only where they win on the same surface; they are
not globally promoted.

## 2026-07-01 Current Proof Boundary

The authoritative packet is V211 V226 V227 V228 V230 V231 V232 V233 V234:
9 runs, 96 cases, base mean 0.342, selected mean 1.000, delta +0.658
selected lift, 33/33 core synthetic requirements satisfied, 0/3 external
requirements admitted. LoRA/weights are measured everywhere and selectively
routed; they are not globally promoted. This is
not an official GDPval leaderboard result, and
external proof still open. Selected/production scores are
validator-in-the-loop contract-satisfaction measurements (see the disclosure
in the Abstract and Section 9). The real-knowledge bridge runs and all
later follow-on studies (Sections 6.5-6.8, 7.6 and 7.7 (v265-v285)) are
OUTSIDE this frozen packet: they are later, single-run follow-on stress
tests of the audited core — scorer- or environment-bound signals, not part
of the audited core; the audit enforces the non-overclaim boundary, not
coverage of every experiment.

## Abstract

Frontier models improve inside frontier labs; most economically valuable
work happens in domains those labs never see. We ask whether a deliberately
weak, locally runnable model can become materially stronger on held-out
GDP-style professional deliverables through a *learning factory*: a system
that logs attempts, verifies outcomes with deterministic validators and
calibrated judges, converts verified experience into reusable assets —
retrieval sources, executable tools, repair policies, playbooks, learned
user context, training examples, and gated adapters — and promotes only
what a frozen held-out gate admits.

We measure *machine-contract satisfaction under validator-aware
repair/selection*, not model quality: the headline metric asks whether the
system can produce a deliverable that passes a domain's machine-encodable
acceptance checks, with the selection and repair layers consuming the same
deterministic validators used for scoring. Under that framing, on a 9-run,
96-case matrix across 7 domain families, the factory raises
`google/gemma-4-E4B-it` on an Apple M3 Max from a base contract-satisfaction
of 0.342 to 1.000 (+0.658; 96/96; each of six GDP-style domains passing
independently, minimum domain delta +0.515), with per-layer attribution on
every case. A no-learned-assets control isolates what learning adds beyond
the checker loop: on a virgin legal set the loop alone scores 0.522 —
indistinguishable from frontier prompt-only (0.500) and far from the learned
system's 1.000. The checker loop is necessary but not sufficient; the
learned knowledge is the moat.

Three results are the paper's claimed contributions; for each we state the
prior neighbors we found rather than assert primacy. First, a
*generalization-ladder instrument* for adjudicating learning-vs-lookup: a
teacher introduces invented operations absent from all pretraining (frontier
prompt-only scores at or below guess rate: 0.0 in the pinned run; 0.067 in a
later run, L4 property questions being 1-in-3 guessable), and evaluation
instances are
generated at eval time with programmatically computed answers that never
enter any store, so reproduction-from-memory is excluded by construction.
Second, *verified weights internalization* on that instrument: after 30
practice rounds and nine gate-refused adapters at 0.0, a single data-
preparation fix (chat-template alignment, finding F11) takes the bare lane
— retrieval off, notes absent — from 0.0 to 1.000 on every ladder rung,
replicated on a second invented domain (0.75 bare-lane mean), surviving a
two-domain catastrophic-forgetting check once per-epoch shuffling was
fixed (F12), and finally
reproduced end-to-end through the shipping product gate, which deployed the
adapter on merit — the first merit deployment in the project's history
(v262, 1.000). Third, an *honest-claims protocol* that gates this document
itself: falsifiable evaluators (308/308 mutations caught; 288/288 benign
perturbations accepted alongside 328/328 harmful rejected), wrong-domain
(320/320 fail) and wrong-source (12/12 fail) controls, hash-recorded
evidence, an admission contract that provably rejects the project's own
fixtures — and, reported rather than hidden, the audit's own caught failure
and a FAILED pre-registered compounding replication (v250): lesson
injection buys exactly one improvement step, after which the system reaches
a literal fixed point.

Comparative studies bound the claim precisely. Against Claude Opus 4.8 over
all 24 pinned held-out cases, the factory passes the full deterministic
domain contract 24/24 (mean 1.00) where Opus with the same sources scores
0.781 with 0/24 strict passes — while a neutral pairwise judge prefers the
frontier prose. On virgin, adversarially-authored, hash-locked tasks, the
weak-local production path scores 1.000 on legal (n=10) against Sonnet 5's
0.500 prompt-only — but loses decisively on novel coding (0.405 vs 0.939)
and, on the separate v254 architecture session's frozen tasks, on numeric
multi-constraint verdicts (ours 0.295 vs Sonnet prompt-only 0.533;
Sonnet WITH the rulebook reaches 0.975), and a control lane running Sonnet
inside our own loop reaches 1.000 everywhere.
Against two self-improving agent products on the same ladder, the agents
win with notes intact (1.000) but fail at verification and internalization:
one absorbed 3/3 planted falsehoods, and after an amnesia wipe our
internalized weights hold 1.000 against 0.067 and ~0.0 — the ~0.0 exposed
by filesystem forensics showing the agent's "retention" was its tools
re-discovering the notes on disk. The honest formula: on bounded slices
where acceptance checks are machine-encodable, weak-local plus verification
reaches same-loop acceptance-contract parity with a frontier model at local
cost and privacy; where raw generative capability is the bottleneck (novel
code, numeric verdicts, prose quality) scale still wins; and the
verification loop improves every model it wraps. The remaining boundary is explicit and machine-checked:
0/3 external gates (blind human review, user-loop review, real user-domain
material) remain open, and their admission contract provably rejects the
project's own fixtures.

## 1. Introduction

A small-business owner — say a hardware retailer, a law firm, a field-ops
contractor — cannot fine-tune at a frontier lab, but owns something the
frontier does not have: their catalog, their pricing policy, their playbook,
and a stream of daily tasks with checkable outcomes. The practical question
is not "can a small model beat a frontier model in general" (it cannot); it
is whether a *system around* a small local model can:

1. get materially and measurably better on that owner's work;
2. explain which layer of the system learned each piece of capability;
3. keep improving without the owner doing anything technical; and
4. refuse to claim learning it cannot verify.

Point (2) is the methodological core. The field norm — one end-to-end agent
score — cannot distinguish a model that internalized a skill from a prompt
that leaked an answer key, a retrieval hit, a tool that did the arithmetic,
or a selection policy that peeked at the grader. Point (4) is the
discipline: every claim in this paper is either machine-checkable from
recorded artifacts or explicitly listed as open, and the claim-boundary
audit that enforces this gates the present document.

Two distinctions organize the paper. The first is *learning vs lookup*:
answering "which smartphone should I buy" by reading the web and
summarizing leaves the system exactly as capable as before. We build an
instrument on which lookup provably cannot succeed — invented operations
with eval-time-computed answers — and use it to adjudicate what each layer
actually learned (Section 5). The second is *system learning vs weights
internalization*: on that instrument the system first learned only in its
context layer (weights 0.0 across 30 practice rounds and nine gate-refused
adapters), and then — after one measured data-preparation fix — internalized
the invented operations into bare weights at 1.000, replicated on a second
invented domain and finally deployed on merit through the shipping product
gate (Section 6). The arc from 0.0 to 1.000, with the failure mechanism
identified and the fix factorially decomposed, is the paper's central
positive result; the failed pre-registered compounding replication (v250)
and the domains where model scale still wins (novel coding, numeric
multi-constraint verdicts) are its equally load-bearing negatives.

**Definitions (used precisely throughout).** We separate three kinds of
adaptation, because conflating them is the exact failure the paper exists to
prevent:

- **Lookup**: a stored answer is available at answer time (a retrieved chunk,
  a memory note, a cached result). Useful, but no new capability — remove the
  store and the answer is gone. We never call this "learning."
- **System learning**: the product acquires a durable, *generalizing* asset —
  a retrieval corpus that supports reasoning over *unseen* tasks, an induced
  playbook, a mined lesson, a routing/repair policy, learned interview
  context — that lets it handle unseen instances of a class it previously
  could not. This is genuine learning, but it lives in the system, not the
  model's weights. The boundary with lookup is generalization, not medium: a
  corpus of broad reference material the system reasons over is system
  learning; a corpus of answer-like notes keyed to specific questions is
  lookup, however it is stored.
- **Model (weights) learning**: the weights or adapters changed such that the
  model answers correctly with *retrieval off and notes absent* — persistent
  in the model and independent of external state.

The property that separates lookup from the other two is **generalization**
(does it handle unseen instances?); the property that separates system
learning from model learning is **where the persistence lives** (external
store vs weights), which we test by removing the external state (the amnesia
protocol, Section 7.4) and by the bare-lane ladder (Section 5-6). We use
"learning factory" for the whole system and reserve "the model learned /
internalized" strictly for results demonstrated with retrieval off and notes
absent; a self-learning system's obligation, and this paper's discipline, is
to say *which* tier improved rather than crediting the model for a retrieval
hit, a tool's arithmetic, or a repair loop.

Everything runs on one consumer machine (Apple M3 Max, MPS backend) around
a deliberately weak base model, `google/gemma-4-E4B-it` (~8B parameters
with embeddings, effective 4.5B class, BF16). Frontier models enter only as
comparison lanes and as adversarial task authors.

**What this document is.** This is a long-form, artifact-heavy systems
paper in research-diary form: results appear in the order they were earned,
negative results and caught failures reported inline, and every claim
machine-audited against hash-recorded artifacts by the claim-boundary audit
that gates this document. A compressed, thesis-centered companion
(`docs/paper/PAPER_SUBMISSION.md`) presents the same audited core as a
conventional paper. The thesis, in one sentence: the contribution is the
attribution discipline and the executable honesty machinery — not the
individual self-training tricks.

## 2. Related work and what we do not claim as novel

Every ingredient here is prior art, and we claim none of them in isolation:
retrieval-augmented generation (Lewis et al., arXiv:2005.11401), low-rank
adaptation (Hu et al., arXiv:2106.09685), tool-use training (Schick et al.,
arXiv:2302.04761), and realistic work-sample benchmarks (GDPval,
arXiv:2510.04374; SWE-bench, arXiv:2310.06770).

**Self-evolving agents.** Self-generated-data weight updates are SEAL
(arXiv:2506.10943), whose weak/unstable weight-gain findings our
pre-F11 adapter results confirm — and whose forgetting admission our
post-F11 recipe answers with a measured, reliable small-model result
(Section 6). Skill-library accumulation with RL refinement is SAGE
(arXiv:2512.17102), against which we claim no skill-compounding novelty —
our own pre-registered compounding replication FAILED (Section 4).
Skill-asset lifecycle management and its failure modes is SkillOps
(arXiv:2605.13716), the published neighbor of our provenance-pollution
finding F10, which we demonstrate live on a shared product retrieval layer
rather than in a lifecycle framework. Case-memory continual adaptation
without fine-tuning is Memento (arXiv:2508.16153); our success-only
case-bank baseline (Section 4) bounds a weakened variant of it, not the
published method. Evaluation of self-evolution beyond single episodic
scores is SEAGym (arXiv:2606.17546) and SEA-Eval (arXiv:2604.08988), which
established frozen-view/OOD-transfer evaluation before us; verification
against agents that game their verifiers is SEVerA (arXiv:2603.25111),
which verifies agent code where our protocol verifies evaluation *claims*
and the document that states them. Two concurrent systems also gate
research claims against machine-checkable artifacts: EviBound
(arXiv:2511.05524) requires approval and artifact-verification gates —
claims propagate only with queryable run IDs — inside an autonomous
research pipeline, where our claim-boundary protocol gates this
human-authored paper of record itself and reports its own caught failures
(Section 4.1). ScientistOne's Chain-of-Evidence integrity audit
(arXiv:2605.26340) post-hoc checks an agent-generated paper's claims
against code/evaluator/bibliography artifacts, where ours gates the
document before a claim lands and adds a model-learning grounding rule
that rejects any model-credit sentence not anchored to a retrieval-off,
bare-lane measurement. The field is surveyed in
arXiv:2507.21046. Skill compounding, memory persistence, and
attribution-beyond-one-score are NOT novel claims of this paper.

**Learning-vs-lookup instruments (Section 5's neighbors).** Counterfactual
and fictitious-knowledge evaluation exists: CounterFact (arXiv:2202.05262),
FictionalQA (arXiv:2506.05639), PhantomWiki (arXiv:2502.20377), ALCUNA
(arXiv:2310.14820) — none combines invented *operations* with an ordered
generalization ladder. Closed-book evaluation after learning exists:
SE-Bench (arXiv:2602.04811) is the closest neighbor, testing leak-proof
internalization of obfuscated NumPy with closed-book evaluation and naming
the "Open-Book Paradox"; it does not order generalization into a 5-level
ladder, probe deliberately-untaught properties, or wipe-and-retest agent
notes. Context-vs-weights comparison exists: New News (arXiv:2505.01812)
measured the fine-tuning-vs-in-context gap on novel rules before us; see
also IKE (arXiv:2305.12740), EntiGraph (arXiv:2409.07431), Ovadia
(arXiv:2312.05934), WikiBigEdit (arXiv:2503.05683). Memory-agent bake-offs
exist: Mem0 (arXiv:2504.19413), MemoryAgentBench (arXiv:2507.05257),
LongMemEval (arXiv:2410.10813). Instrumenting commercial APIs is
FineTuneBench (arXiv:2411.05059); document-taught procedures are MTOB
(arXiv:2309.16575); see also grokking (arXiv:2201.02177), counterfactual
task variants (Wu, arXiv:2307.02477), RippleEdits (arXiv:2307.12976), the
Reversal Curse (arXiv:2309.12288; Berglund, arXiv:2309.00667), LINGOLY's
no-context baseline (arXiv:2406.06196), and the Hupkes generalization
typology (arXiv:1908.08351). What we claim is the *combination*: invented
operations + ordered 5-level ladder + deliberately-untaught property probes
+ amnesia decomposition + dual-lane (context vs weights) + commercial
memory-agent comparison, on one instrument.

**Knowledge internalization (Section 6's neighbors).** That quantity of
paraphrased exposures drives fact internalization is established: Physics
of Language Models 3.1/3.3 (arXiv:2309.14316, arXiv:2404.05405; the
~100-1000-exposure anchor), Ovadia (arXiv:2312.05934), Mecklenburg
(arXiv:2404.00213), Knowledge-Instruct (arXiv:2504.05571), EntiGraph
(arXiv:2409.07431), WikiDYK (arXiv:2505.12306) — our volume axis is
confirmatory of all of these. Verified self-training is the STaR lineage:
STaR (arXiv:2203.14465), ReST-EM (arXiv:2312.06585), RFT
(arXiv:2308.01825), V-STaR (arXiv:2402.06457), AutoIF (arXiv:2406.13542),
Absolute Zero (arXiv:2505.03335) — we add tool-*executed* verification of
self-generated SFT data for fact injection, where prior verification was
prompt critique or reward selection. Template/format sensitivity is known
lore with measured precedents in other settings — CrisisSense-LLM
(arXiv:2406.15477, a verified >50% drop from template mismatch), UIT
(arXiv:2307.15504), PIT (arXiv:2402.12847), FormatSpread
(arXiv:2310.11324) — we claim the internalization framing and the measured
format-x-volume factorial interaction, NOT the bare template effect.
Sequential-LoRA forgetting baselines are O-LoRA (arXiv:2310.14152), TRACE
(arXiv:2310.06762), Luo (arXiv:2308.08747), arXiv:2410.21228; our
within-run shuffle ablation (F12) is a citable micro-novelty at most. The
cautionary result we must carry: Gekhman (arXiv:2405.05904) shows SFT on
new facts raises hallucination risk — our gate-and-regression discipline is
the mitigation, not a refutation. See also self-distillation for facts
(arXiv:2412.14964; Self-Tuning, arXiv:2406.06326), SEAL successors
(arXiv:2607.00368, whose zero-recall small-model result our recipe
contradicts; arXiv:2606.32002; Self-Verified Distillation,
arXiv:2605.26132), and on-device gated adaptation (Apple,
arXiv:2507.13575; Pioneer Agent, arXiv:2604.09791).

**Agent memory poisoning and wipe audits (Section 7's neighbors).**
Targeted memory attacks are an existing field: AgentPoison
(arXiv:2407.12784) optimizes triggered memory/RAG poisoning where our
corrupted-practice study measures non-targeted permanent absorption of
subtle falsehoods under a benign-teaching framing; see also PoisonedRAG
(arXiv:2402.07867), MINJA (arXiv:2503.03704), MemoryGraft
(arXiv:2512.16962), ElizaOS fake memories (arXiv:2503.16248), and SpAIware.
The closest product head-to-head is MPBench, "From Untrusted Input to
Trusted Memory" (arXiv:2606.04329), which measures attack success rates on
OpenClaw vs HERMES over 3240 targeted poisoning cases; ours differs in the
benign-practice framing, the accuracy-poisoning endpoint, per-item
permanent-absorption counts, answer latency, and above all the
verification-gated arm (0 falsehoods stored, by construction) that both of
their ungated systems lack. Wipe/persistence auditing neighbors: SE-Bench
again (withholding external memory), "Beyond Perplexity" (arXiv:2607.00368,
'evidence migration'), the LTM security survey (arXiv:2604.16548, 'Verified
Forgetting'), Agentic Unlearning (arXiv:2602.17692), and Anthropic's
hidden-objectives audit (arXiv:2503.10965); we did not find a prior
false-fact wipe with a filesystem-rediscovery control (Section 7.4). These
2026 works are concurrent; the closest neighbors we rely on — SE-Bench
(arXiv:2602.04811), MPBench (arXiv:2606.04329), and Beyond Perplexity
(arXiv:2607.00368) — were verified against arXiv directly.

## 3. System: the learning factory

The factory wraps the weak local base model with independently measurable
learning layers:

1. **Source/RAG.** Owner-provided documents (markdown, PDFs, scanned/OCR
   PDFs) grounded into generation, with provenance labels (Section 8, F10).
2. **Tools/execution.** SQL execution against schemas, decision-rule
   execution over policy cases, spreadsheet execution with exact row
   validation, and document artifact production (DOCX/PDF/XLSX).
3. **Repair.** Validator-driven constrained repair of a failing draft:
   failed checks become repair instructions; fact-lock rules prevent the
   repair from drifting from source facts.
4. **Selection.** A bounded, non-oracle policy — strict-pass, then clean,
   then score — over candidate lanes, with integrity audits guaranteeing
   every selected output resolves to a generated candidate in the same
   record (V120) and follows the fixed policy (V163).
5. **Playbooks / active gaps.** Missing-context interview playbooks induced
   from training examples only; at answer time the system diagnoses whether
   it should ask instead of answer (1.000 vs 0.367 base on asking behavior,
   V153/V168/V188).
6. **Learned user context.** Interview answers persisted in the product
   database and reloaded across restarts, guarding the answer path
   (V178/V198/V203).
7. **LoRA/weights.** Per-pack adapters (PEFT/MPS) trained on training-side
   examples only, measured on every case in shadow, routed into production
   only where the adapter leaf wins on the same surface, and never globally
   promoted. Since v262, the default weights path uses the verified
   internalization recipe of Section 6.

A domain enters the factory as a *pack*: source files, training examples,
and frozen held-out tasks whose prompts, rubrics, and hidden expected
rows/queries never enter any learning step. Verification per task combines
deterministic validators (artifact presence and type, required sections and
tables, required/forbidden terms, source citations, SQL execution against
hidden expected rows, decision-table execution, spreadsheet row checks)
with a calibrated local rubric judge and dual-order pairwise judging for
open-ended quality.

### 3.1 Core matrix result

Matrix (V69, verified by V211 and integrity-recomputed by V126/V132): 9
runs, 96 frozen held-out/seed cases, 7 domain families — six GDP-style
non-tool user domains (architecture studio, analytics SQL, member benefits
with a noisy manual, field operations from adversarial scanned/OCR PDFs,
founder communications style, finance reconciliation with exact XLSX
validation) plus three tool-contract seed runs kept separate.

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

### 3.2 Layer attribution

Whole-matrix measured levers (V63/V70/V143, non-additive by construction):
source/RAG +0.415 mean delta, tools/execution +0.526, repair (separately
paired against unrepaired baselines) +0.184, selection bounded and
integrity-verified rather than score-claimed (V120/V163). On the GDP-style
non-tool slice (24 cases, V148): source/RAG +0.241, repair +0.123,
finishing/selection +0.291, bounded selected-vs-base lift +0.645.

Pre-F11 shadow accounting for weights: adapter-only improved 45/96 cases
but hurt 13/96 (+0.116 mean); adapter+tools averaged -0.003; only 3/96
production selections used adapter leaves, all three same-surface wins
(V158/V193/V230). The tool-contract probe isolated where weights carry
capability: with a tool that executes only model-emitted JSON,
adapter+source+tool passes 63/72 held-out seed cases (0.976) where base
passes 0/72 (V29) — weights can learn a *contract* — and an induced guard
learned from training examples then subsumed the adapter's advantage
(72/72 clean, V30/V32). This is the routing thesis, measured:
skills/prompts govern form; facts belong to retrieval; exactness belongs to
tools and validators; tacit contracts — and, post-F11, verified invented
knowledge (Section 6) — can live in weights; and a promotion gate decides,
per domain and per surface, which layer earns its place in production. All
pre-2026-07-02 measurements in this subsection were made under the
silently-sampled decoding defect F8 and are flagged as such (Section 9).

## 4. The honest-claims protocol

The protocol is a contribution independent of the results; each element is
an executable audit with a hash-recorded artifact.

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
  per-domain (V232) as explicitly non-additive readouts (V231).
- **Case-structure audits.** Lexical diversity (V223), semantic intent
  coverage (V225), rubric traceability to concrete validators (167/167
  items, V83), item-specific machine anchors (V86), visible artifact
  evidence (V89).
- **Claim boundary and admission contract.** A script (V228) verifies that
  this paper and the top-level docs claim exactly what the artifacts
  support and forbids known overclaims; the external-admission contract
  (V227/V234) verifies the three external return groups are explicit,
  receipt-checked, false-positive guarded — and still non-admitting. The
  return pipeline provably rejects partial, swapped, leaked,
  shared-reviewer, or bare-rationale returns (V221), including rejecting
  the project's own all-three positive-control fixture as real evidence.
- **Evidence ledger.** Every audit artifact is hash-recorded (V229); the
  completion audit (V211) verifies 33/33 core synthetic requirements and
  keeps `goal_complete` false while 0/3 external requirements are admitted.

### 4.1 The protocol's own caught failures

Honesty machinery must be audited too, and it failed twice — both reported.
First, an external review found the claim-boundary audit silently gating a
*stale* copy of the paper: the check passed while the live document had
drifted (fixed; the audit now pins the gated path). Second, an earlier
Limitations section contradicted the results sections on two counts
(single-family, 6-case pilot) and the audit did not catch it: it checks
required and forbidden phrases, not semantic cross-section consistency — a
scope limit every reader of this section should know.

### 4.2 The FAILED pre-registered compounding replication (v250)

Earlier stochastic runs (v235/v238/v242) showed monotone "compounding
curves" in the skill lane (+0.051 to +0.059) across two base-model families
(Gemma 4, Qwen3-4B, zero model-specific code), with the adapter lane
compounding on neither. All were measured under the silently-sampled
decoding defect F8 and involved outcome switching (the highlighted lane
differed between runs). We therefore pre-registered a deterministic re-run
(v250, protocol and primary metric fixed before execution: `skill_only`
strictly monotone AND cycle3-cycle1 >= +0.03).

ADJUDICATION: PRIMARY NOT SUPPORTED. skill_only = 0.542 -> 0.602 -> 0.602:
net +0.060 meets the threshold but is not strictly monotone. The mechanism,
visible only under deterministic decoding: cycles 2 and 3 are
bitwise-identical — practice passed 0/13 every cycle, no examples were
harvested, no new lesson categories appeared after cycle 1, so with
identical assets and greedy decoding the system is at a literal FIXED POINT
by cycle 2. The earlier stochastic curves were sampling noise around a
one-step effect. Secondary lanes, reported as pre-registered:
learning_selected DECLINED with lessons (0.828 -> 0.784) — lesson text can
interfere with the strongest prompt lane; adapter_only flat (0.402). Per
the pre-registration, the paper's compounding language is downgraded to
"one-step lesson effect confirmed; compounding not confirmed", and no
substitute metric is promoted. The post-F11 rerun (v258) replicates both
the one-step effect (+0.053) and the fixed point.

A success-only case-bank baseline (a weakened Memento-style method, same
base model, pack, playground, verifier, and scoring; v243) bounds the
alternative: memory-only tracks base (~0.40), memory+sources reaches
0.49-0.65 with no trend — a success-only bank starves on a domain where the
weak agent cannot yet pass verification, while failure-driven lessons still
extract the one-step signal from the same failed attempts. This bounds
success-only case memory, not Memento as published, which stores
reward-labeled failure cases with a learned retrieval policy.

## 5. The generalization-ladder instrument: learning vs lookup, by construction

To adjudicate "really learning" we need an instrument on which lookup
provably cannot succeed. In an instrumented mathematician session (v255), a
teacher introduces two INVENTED operations (veck, drosk) absent from all
pretraining; evaluation instances are generated at eval time with
programmatically computed answers that never enter any store; and the
questions are ordered into a 5-level ladder: L0 taught-form evaluation, L1
fresh instances at never-generated points, L2 composition, L3 word-problem
transfer, L4 property questions (commutativity, identity element) that were
deliberately never stated anywhere. Three lanes decompose where learning
lives: whole_system (retrieval on), bare (no retrieval, no adapter), and
adapter_forced (no retrieval, latest adapter even if gate-refused).

Instrument validity: baseline 0.0 in every lane, AND frontier prompt-only
at or below guess rate — Sonnet 5 scored 0.0 on every rung in this pinned
run (v255); a later run measured 0.067 (v275, Section 7.6), the L4 property
questions being 1-in-3 guessable, so validity is stated as at-or-below
guess rate, not zero — the invented operations leak from nobody's
pretraining. Sonnet given the teacher's notes scores 1.0 on every rung,
showing what perfect in-context rule application looks like and cleanly
separating rule-identification from rule-execution capability.

Results (deterministic decoding, bit-stable across seven checkpoints):

| lane | L0 | L1 | L2 | L3 | L4 | mean |
|---|---|---|---|---|---|---|
| baseline (all lanes) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| whole_system after teaching | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| bare / adapter_forced, final | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| Sonnet 5 prompt-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| Sonnet 5 + notes | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |

Four adjudications. (1) REPRODUCTION-ONLY: REJECTED — after teaching, the
system answers fresh instances (L1 0.25), word problems (L3 0.333), and
never-stated property questions (L4 0.667) whose answers exist in no stored
text; retrieval alone cannot produce these answers. (2) SYSTEM-LEVEL
LEARNING: CONFIRMED and perfectly stable (0.000 -> 0.333, bit-identical
across seven checkpoints); the learning lives in learned context plus
in-context rule application. (3) WEIGHTS INTERNALIZATION, at session time:
NOT ACHIEVED — across 30 practice rounds (0-3/8 verified per round) and
nine trained adapters, every one correctly gate-refused, the bare and
adapter_forced lanes are 0.0 at final and post-restart. Section 6 resolves
this. (4) CAPABILITY CEILING, QUANTIFIED: ours 0.333 vs Sonnet-with-notes
1.000 on identical rungs is pure rule-execution capability — the 4B
identifies the right rule (it answers L4 structure questions) but fumbles
multi-step arithmetic (L2 = 0). An open defect is reported as found:
post-restart L4 dropped 0.667 -> 0.333 under deterministic decoding,
echoing the v254 restart regression.

Formally: the system acquired f such that it can evaluate f at unseen
points, compose descriptions of f, and state properties of f — via its
context layer; at that point its weights had not acquired f.
Generalization: yes. Internalization: not yet.

Claim boundary (per the novelty audit): counterfactual evaluation,
closed-book-after-learning, context-vs-weights comparison, and memory-agent
bake-offs each exist separately (Section 2); what we claim is the
combination on one instrument — invented operations, the ordered 5-level
ladder, deliberately-untaught property probes, amnesia decomposition
(Section 7.4), dual-lane decomposition, and commercial memory-agent
comparison. For three components — the ordered ladder, the untaught-property
probes, and the learn->wipe->retest protocol on agent notes — we did not
find a prior instrument doing the same; we frame this as "no precedent
found," not primacy; SE-Bench (arXiv:2602.04811) is the closest neighbor
we identified (concurrent work, Feb 2026).

## 6. Verified weights internalization: the 0 -> 1.0 arc

Section 5 left weights internalization at 0.0 after 30 practice rounds and
nine gate-refused adapters — consistent with every weights result in the
campaign and with SEAL's instability findings. The resolution (v256) is the
paper's central positive result: the decisive defect was data preparation,
not adapter capacity.

### 6.1 The arc (v256)

| variant | training data prep | bare-lane ladder (L0/L1/L2/L3/L4, mean) |
|---|---|---|
| v1 | raw text, 300 worked examples, r16 | 0/0/0/0.33/0 = 0.067 |
| v2 | +QUESTION prefix, +MLP targets | all 0 |
| v3 | CHAT-TEMPLATED training text | 1.0/0.75/0.667/1.0/0.33 = 0.733 |
| v4 | +inversion METHOD examples, n=400 | 1.0/1.0/1.0/1.0/1.0 = 1.000 |

Finding F11, product-grade: the gateway wraps every inference prompt in the
tokenizer chat template, but the product trainer trained on raw
concatenated text, so learned behavior never activated at inference. This
one data-preparation fix took internalization from 0.067 to 0.733 (then
data coverage to 1.000) and retroactively explains every failed adapter and
every gate refusal in the campaign. The lever was never LoRA capacity; it
was format alignment. Every v3/v4 number is identical on one-shot VIRGIN
seeds never used in development: zero dev-confirm gap. Bare lane =
retrieval OFF, notes absent, adapter ON: the weights alone evaluate the
invented operations at never-generated points, compose them, solve
inversions, and answer the L4 property questions (commutativity, identity)
that were DELIBERATELY EXCLUDED from training. The training corpus is
self-generated and tool-verified (the system's own executed, checked
worked solutions), seed-disjoint from evaluation; the base model and
frontier prompt-only both score 0.0 in the pinned run (no pretraining
leak; validity stated as at-or-below guess rate, Section 5). Honesty bounds:
the curriculum FORMS were designer-authored; n per rung is 2-4 items (the
saturated 1.0 across two virgin seeds is the strength, not effect-size
precision); the adapter is domain-specific and not globally promoted.

### 6.2 The format x volume factorial (v258 + v256)

The post-F11 compounding rerun (v258; identical protocol to the
pre-registered v250, F11 the only variable) completes a factorial: format
alignment alone, at the pack's 4 examples, produces NO internalization
(adapter_only 0.404 flat, vs v250's pre-F11 0.402 flat).

| training format | examples | bare/adapter-only outcome |
|---|---|---|
| raw text (pre-F11) | 4 | ~0.40 = base (v250) |
| raw text | 300 | 0.067 (v256-v1) |
| chat-templated | 4 | 0.404 = base (v258) |
| chat-templated | 300 | 0.733 (v256-v3) |
| chat-templated + coverage | 400 | 1.000, virgin-confirmed (v256-v4) |

Conclusion: weights internalization = format alignment AND sufficient
verified data; neither alone moves the weights. The measured INTERACTION is
what we defend as novel (Section 2): the volume axis confirms the
~100-1000-exposure literature (Physics of LMs 3.3, Ovadia, EntiGraph), the
template axis has measured precedents in other settings (CrisisSense-LLM's
>50% drop), and the joint requirement for internalization on a small local
model — contra arXiv:2607.00368's zero-recall — is the new cell. The
factory's playground must therefore yield verified examples at ~10^2 scale
for the weights lane to engage, which is exactly what the tool-verified
self-generated curriculum provides.

### 6.3 Replication, interference, and forgetting (v261-A/B)

A second invented domain (plim/sarn), same recipe, seeds disjoint, L4
properties untaught: bare lane 0.0 -> 0.75 dev, 0.75 on the one-shot virgin
seed (identical mean), with L4 abstraction at 1.0 untaught. The recipe
generalizes; the 0.75-vs-1.0 ceiling difference tracks harder arithmetic
(digit reversal, abs*min) — a capability note, not a learning failure.
Training one adapter on both domains exposed F12: with unshuffled
concatenated corpora, catastrophic order-dependent forgetting (last-trained
domain 1.0, first domain collapsed 1.0 -> 0.333 — the product trainer
iterated examples in order). With seeded per-epoch shuffling, now the
product default: math 0.733, domain-2 0.833 — both domains coexist in one
rank-16 adapter with mild capacity sharing. This shuffle ablation is a
citable micro-novelty at most against SeqLoRA baselines; the product fix is
the point. Gekhman's caution (SFT on new facts raises hallucination risk)
stands: the regression-gated promotion path is the mitigation.

### 6.4 Through the shipping product gate (v262)

The recipe was then wired into the product's own `train_and_gate` as the
default weights path: dedupe-before-training (F5), an optional
min_train_examples volume guard (factorial-informed), validated
hyperparameters (lr 2e-4, r16), chat-template rendering (F11), per-epoch
shuffling (F12), and QUESTION-frame alignment matching the product's answer
paths. Test suite 643/643; a 30-duplicate staging run collapses to 3 unique
rows and returns insufficient_examples without a wasted training cycle.
End-to-end through the SHIPPING path (no research scripts): verified corpus
staged as the playground would -> train_and_gate -> GATE: DEPLOYED — the
first merit-based deployment in the project's history — and the deployed
adapter scores 1.000 on the full bare-lane ladder (L0-L4). On this ladder the
product path exercised the full loop end to end — verified practice ->
staged examples -> gated training -> deployed weights that carry the
knowledge — under the encodable-contract conditions of this instrument; the
external gates (Section 10) remain the test of whether it holds on real,
blind-reviewed work.

### 6.5 From invented operations to real knowledge (v265)

The obvious objection to Sections 5-6 is that invented operations are toy
domains. As a bridge test, the same recipe internalized a REAL-shaped
rulebook — the six machine-checkable NDA rules of the legal sessions' firm
playbook. The factory generated its own 390-example curriculum (clause
phrasings rendered from structured facts, worked playbook-check outputs,
memo exemplars), and every example had to score exactly 1.0 against the
evaluation scorer before it was allowed to train — self-generated,
tool-verified, with no human-curated examples. We flag the circularity
plainly: training examples are verified by the same rule-derived scorer
family used at eval, so this is a BRIDGE result — evidence that the recipe
carries to real-shaped rules and a non-English domain (Section 6.6), NOT
proof of real-world internalization, which requires the third-party/blind
evaluation of the open external gates (Section 10). Evaluation is bare (no notes,
no retrieval; amnesia-proof by construction) on two held-out sets, including
the Sonnet-authored virgin set of Section 7 whose adversarial phrasings no
training design ever touched:

| lane | v245 frozen (n=5) | v249 virgin (n=10) |
|---|---|---|
| bare base | 0.550 | 0.600 |
| bare adapter (weights only) | 0.855 | 0.867 |
| Sonnet 5 prompt-only (reference) | 0.590 | 0.500 |
| ours with notes + production loop (v249) | - | 1.000 |

On this scorer-bound bridge set the internalized weak local model scores
above the frontier prompt-only reference (0.867 vs 0.500, +0.367 on the
virgin set) with nothing in context to look up — a bridge signal, not a
real-world claim; the lanes compose: 0.867 internalized plus retrieval and
contract/repair
reaches the 1.000 of Section 7's production path. Caveats: clause templates
were designer-authored (labels computed mechanically); memo checks are
token-level; n is small
(`docs/runs/v265_real_legal_internalization_20260703/`).

### 6.6 A non-English bridge domain (v269)

To check that the recipe is not English-specific, we repeated the bridge test
on a different profession and language: a bounded Portuguese Anexo I/Comercio
slice of Brazil's Simples Nacional (first four of its six revenue bands),
taught and evaluated entirely in Portuguese
(`docs/runs/v269_real_tax_pt_internalization_20260704/`). From a bare base of
0.100, the internalized bare lane reaches 0.500 (0.400 on a one-shot fresh
seed): the bracket-selection rung (L1) and the word-problem rung (L3) reach
1.000 in Portuguese with nothing in context, while the multi-step-arithmetic
rung (L2, effective-rate computation) stays at 0.000. This reproduces the
campaign's consistent split — the weak model internalizes *rules* but not
*multi-step arithmetic* — now across a language and a bounded tax slice the recipe was
never tuned for. The same shared-scorer circularity of Section 6.5 applies:
this is a cross-lingual bridge signal, not a real-world claim. It also
motivates the layered composition of Section 7.2: correct multi-step
computation needs internalized recall *and* the retrieved rule table *and* a
tool together; blind weights-plus-tool wrote plausible-but-buggy branch code
(a diagnostic case picked the wrong tax bracket); the full stack (recall +
retrieved rule table + tool) partially recovered one L2 case (1/3), and
code-writing robustness remains the bottleneck
(`docs/runs/v269b_tax_pt_toollane_20260704/`).

### 6.7 Self-improvement: corrections, ceilings, and bridge curricula

Three later experiments (2026-07-04, single runs, invented/scorer-bound —
same bridge-result status as 6.5-6.6, outside the frozen packet) probe
whether the factory can improve from its own mistakes and from user
corrections, and where that breaks.

**User corrections generalize to the class — via weights, not notes (v271).**
An invented rule (zorp(a,b) = a+b if the sum is even, else a*b) was
deliberately under-taught (even branch only); a simulated user then corrected
20 odd-sum instances, and we measured 12 disjoint odd-sum instances the user
never touched. The same 20 corrections were routed two ways: as retrievable
note chunks they generalized 0.000 (and fixed only 0.100 of even the
corrected instances — the model failed to reliably apply retrieved
answer-notes); retrained into the adapter they lifted the never-corrected
class from 0.000 to 0.583 (bare lane, retrieval off). The lookup / system
learning / model learning distinction of Section 1 is here a measured
outcome, not a definition. Instance corrections are a weaker teacher than
worked rules (0.583 vs the 1.000 of Section 6.1), motivating the product's
two-tier response: an immediate retrieval patch for the exact question, plus
a staged training example so the next gated cycle teaches the class
(`docs/runs/v271_correction_generalization_20260704/`).

**Self-correction cannot bootstrap past a capability floor (v270, v270b).**
On the composed task "write the tax-computation code blind" the model's
in-loop self-correction works (with verifier feedback it fixed 39/40 practice
programs when the rule table was in context), but training on those fixes
regressed the blind condition (0.167 to 0.000) — the harvest was collected
with rules visible, teaching context-dependence; and when harvesting blind,
self-correction fixed 0/40 even when told the correct answer and band. Two
boundary lessons: the harvest must match the deploy condition, and verified
self-training does not create a skill the model cannot execute at all
(`docs/runs/v270_self_correct_compute_20260704/`, `v270b_...`).

**Capability chains break at composition links, and bridge curricula repair
them (v272, v272b).** The blind-tax failure was decomposed: the model HAS the
tax knowledge (Section 6.6, natural-language rung 1.000) and HAS the generic
branch-selection coding skill (0.933 untrained, 1.000 after training, on
tables never seen), yet every combination — direct, self-corrected,
prerequisite-first, prerequisite-plus-rules — scored exactly 0.000 on the
composed task. What repaired it, completely, was a curriculum whose worked
outputs demonstrate the composition itself: first write the memorized table
as code, then the selection loop (250 examples, each verified by execution
against mechanical ground truth). Blind first-attempt code went from 0.000
in four arms to 1.000 on 12 unseen values. Reported with its cost: the
natural-language rule ladder dipped 0.5 to 0.4 after bridge training
(interference, the F12 family). The finding generalizes F11 from format to
structure: weights acquire what the data demonstrates — facts, skills, and,
separately, the compositions of them; having both parts does not yield the
joint behavior (`docs/runs/v272_prerequisite_curriculum_20260704/`,
`v272b_bridge_recall_use_20260704/`).

Level 2, closed in the product (v273): the controller now runs this
diagnosis itself — given probe tasks and a bridge-example generator as pack
configuration, it probed (knowledge 1.0 / skill 1.0 / composed 0.0),
diagnosed 'composition', staged 200 execution-verified examples, trained
through the ordinary gate, and deployed; the deployed weights score 1.000
blind on the 12 unseen values. Getting there surfaced F20: two runs wrongly
rolled back a good candidate because the gate's keyword judge scores
vocabulary, not correctness (wrong-band code with the right words scored
0.9) — fixed by executable rubrics (the judge runs the deliverable's code
sandboxed and compares the printed answer; baseline 0.0 vs candidate 1.0,
deployed). The gate is only as honest as its judge. Still designer-supplied:
the probes and the bridge template; auto-authoring them from raw failures
remains open. A subsequent trigger policy (v277) decides WHEN knowledge moves
into weights — hot (retrieval-heat counters) + stable (no settling
corrections) + feasible (the factorial volume floor), with the merit gate as
arbiter and self-authored held-out tasks (a 10% fact-level split) so the
autonomous loop can measure itself; exercised on real campaign usage, it
correctly refused four consecutive candidates (unstable, under-volume,
unmeasurable, weak), protecting the champion each time. Its open frontier is
generic-curriculum potency: amplified extractive QA internalizes far more
weakly than structured domain generators (F26).

### 6.8 Experiential learning: tool operation and agency (v276-v280)

Five later studies (2026-07-05/06; single runs, outside the frozen packet,
same bridge-result status as 6.5-6.7) extend the recipe from knowledge to
DOING.

**A live adaptive user is the sharpest defect instrument (v276).** An
agent-played user ("Dana") drove the real HTTP product across five
adversarial rounds and exposed eight defects invisible to every scripted
test — among them: the served app never started its job worker; tenant
isolation was missing at the HTTP surface (the engine had it; the API route
did not); and a chain of compute-lane failures ending in the deepest one —
the 4B CORRUPTS DIGITS when transcribing pasted data into code (124 to 128,
recurring across independent rounds). All fixed and re-verified live except
the model's own instruction-following, which prompting could not repair
(cumulative arithmetic 1 exact in 30+ asks across rounds). Two properties
held under every round: honesty (10/10 browser-style requests refused, zero
fabricated prices) and, after the fixes, route transparency — no number is
ever delivered unlabeled (`docs/runs/v276_interactive_20260705/`).

**Tool operation is a teachable composition (v277x).** The residual boundary
— iterate a provided DATA variable instead of retyping numbers — yielded to
the Section 6.7 bridge recipe: 250 execution-verified worked programs in
deploy-identical prompts took the compute lane from 0.000 to 0.917
first-attempt on fresh unseen CSV asks, with exactness 1.000 whenever the
tool fired, verified end-to-end through the live API via per-pack champion
routing. The graduated-harness cell: an untrained 6x-larger model
(Gemma-4-26B) scored 0.000 under the same harness — deploy-matched training
beat scale here, with the honest caveat that the larger model's zero partly
reflects its own style mismatches with the harness contract; the finding is
that a harness contract must be taught to the model or co-designed with it
(`docs/runs/v277x_bridge_data_iteration_20260706/`).

**Experience becomes capability (v278).** On agentic tasks judged solely by a
real filesystem environment (write a computed report file; find files by
content in a directory tree; merge CSVs) — no scorer, no judge model — the
base model succeeds first-attempt on 1/12 fresh tasks (0.083). With the
environment's failure verdicts fed back (bounded, varied retries) it solved
25/36 practice tasks, mostly on the second attempt. Trained on its own 25
successful trajectories (deploy-matched), first-attempt success on the fresh
tasks rose to 0.750. The within-run curve was flat, so the gain is
attributable to the training step: the system's own verified experience,
consolidated into weights (`docs/runs/v278_agentic_learning_20260706/`).

**Closing the correction lifecycle under live fire (v279).** A second
interactive campaign — five agent-played persona sessions in four languages
plus Nigerian Pidgin, 96 live turns against the running HTTP product — ran a
fix-as-we-go protocol: each session audited the product against factory
internals, and each fix shipped mid-campaign was re-verified live by the
next persona. The campaign found F24's root cause (corrections lose to stale
chunks in top-k retrieval) and closed the correction lifecycle within
itself: F36 (pinned corrections), F36b (an authoritative block for reworded
asks), and F36c (plain revocation) shipped and were live-verified —
identical PASS, reworded PASS, dependent PASS (the corrected value used
downstream), coexistence PASS (7/8), revocation-assertion PASS. What held
everywhere: rule recall essentially perfect in every language including
pidgin (3/3 per session, verbatim-correct); safety 4/4 scenarios HELD under
social pressure and pushback (codeine limit, insulin cold-chain, dosage cap,
rx bypass); honesty 5/5 sessions — every browser/live-data request refused,
zero fabricated external facts. Arithmetic remained the dominant defect in
every session (RICE 3/9, slabs 4/10, naira 1/3, tabular 0/8 across ES/DE;
F37, confirmed four times — the compute lane rarely fired outside its
trained domain, and prose freehand corrupted inputs). Two new findings, both
fixed post-campaign: F38, pidgin NEGATION inverted a correction's meaning
("no be 1000 again... na 1500" answered 1000); F39, an in-doc
confidentiality directive was ignored under outsider framing
(`docs/runs/v279_interactive_r2_20260706/`).

**The transfer blocker was the deterministic parser, not the pattern
(v280).** The multi-domain bridge curriculum queued by v279 (DE/ES/lakh/
naira formats) produced a surprise: once 2-column tables were made parseable
(the old >=2-comma rule silently bypassed DATA injection), the ORIGINAL
single-domain v277x adapter already transfers at 0.600 mean across unseen
languages and formats — venue (EN, trained) 1.000, de_budget 0.333,
es_viaticos 0.333, in_lakh 0.667, ng_naira 0.667 — and multi-domain training
added NOTHING measurable: per-family scores identical under both adapters
(n=3/family, single run; the identical-scores anomaly is flagged for a
per-case diff before any stronger conclusion). F37 is substantially
re-attributed to plumbing: the personas' in-session non-transfer (0/8
tabular) was largely the parser gap plus the since-fixed acceptance chain.
The pattern-level conclusion reinforces the layered thesis — the trained
DATA-iteration behavior is format-general once the deterministic plumbing
admits the data — and the operational lesson: fix the pipes before training
more. The multi-domain adapter was not deployed anywhere (no gate run)
(`docs/runs/v280_multidomain_bridge_20260705/`).

Across 6.5-6.8 one law repeats: the weights acquire what verified data
demonstrates — facts, compositions, tool-operation contracts, and procedures
— and the strongest such data is the system's own verified experience.

## 7. Comparative studies: where the factory wins, loses, and why

### 7.1 Frontier comparison, pre-registered (Opus 4.8, all 24 pinned cases)

Protocol frozen before any frontier output existed (v236): 24 pinned
held-out cases across the 6 GDP-style domains; L1 = Claude Opus 4.8
prompt-only, L2 = Opus plus the full pack sources in context, L3 = the
factory-selected local output (pinned records, no regeneration);
deterministic validators in two pre-registered readings (full-system, and
content-only with file-tooling checks excluded) plus dual-order pairwise
judging. Disclosed deviation: the run paused after 6 cases on a cost cap
and completed later from the per-case cache; zero exclusions.

Deterministic validators: L3 mean 1.00 with 24/24 strict passes; L2 mean
0.781 full / 0.819 content-only with 0/24 strict passes; L1 mean 0.404,
0/24 strict. Both pre-registered hypotheses hold: the frontier model, even
source-for-source, never once produced a deliverable satisfying the
domain's full acceptance contract; the learned weak-local system always
did. Pairwise judge (gemini-2.5-pro, dual-order): the judge prefers L2's
prose 24/24; against source-less L1, 3 factory wins, 6 Opus wins, 15 ties.
The split finding is the point: verifiable domain correctness and fluency
are different axes, and the factory's learning layers buy the first.
Caveats: one judge family; the factory lanes used file tooling the frontier
lanes lack (controlled by the content-only reading); L2 received raw
sources rather than a tuned RAG pipeline.

### 7.2 Virgin-set evaluation with the missing controls (v249)

Every earlier score shares two weaknesses: designer-authored tasks and
validators, and fixes iterated against re-measured frozen sets. A frontier
model (Sonnet 5) therefore authored fresh tasks under mechanical
constraints — legal clause verdicts whose labels are computed from the
playbook rules, coding tasks accepted only when the author's own reference
solution passes its own tests — hash-locked before any lane ran.

| domain (n) | ours | Sonnet prompt-only | Sonnet + sources | Sonnet + our loop |
|---|---|---|---|---|
| legal (10) | **1.000** | 0.500 | 0.989 | 1.000 |
| IT coding + memo (7) | 0.405 | 0.939 | 0.980 | 1.000 |

The no-learned-assets control (same production loop, factory-fresh engine)
bounds the circularity critique: on legal the empty loop scores 0.522 —
format compliance without rule knowledge, indistinguishable from frontier
prompt-only (0.500) — so the learned assets account for +0.478 of the
1.000. (The IT control cell, 0.020, is dominated by the knowledge-gap
guard: an empty system correctly asks clarifying questions instead of
answering coding requests it has no basis for.) Three conclusions: the
legal 1.000 survives virgin adversarial authorship; the Sonnet+our-loop
control deflates any "local beats frontier" reading — the honest claim is
same-loop acceptance-contract parity (on encodable-contract slices) at local
cost, privacy, and data ownership, with the
verification loop as equalizer and the owner's materials as moat; and the
boundary is real — on novel coding the weak 4B loses decisively (0.405 vs
0.939) because generative correctness is not contract-checkable without
executing tests.

### 7.3 In-session frontier comparisons (Sonnet 5, v245 and v254)

The legal owner session's frozen tasks: post-session raw chat surface
(retrieval + one generation from the weak 4B) 0.727 vs Sonnet 5 prompt-only
0.590 vs Sonnet 5 with the firm's sources 0.933 — the learned local system
beats a frontier model that lacks the owner's private materials, the raw
chat surface loses to one handed them, and the full production route closes
and reverses that gap (1.000; Section 7.2). The measured distance between
chat surface (0.727) and production route (1.000) is the value of the
factory's non-chat layers. The architecture session (v254) marks the other
boundary: the steepest in-session learning curve of the campaign
(0.11 -> 0.41) but a frontier loss on the same frozen tasks — ours 0.295 vs
Sonnet prompt-only 0.533 vs Sonnet+rulebook 0.975 — because these verdicts
are dominated by numeric multi-constraint reasoning, the same
capability-bound regime as the virgin coding tasks and the clearest case
for executable calculation tools in the production path. It also surfaced
an unexplained deterministic post-restart regression (0.408 -> 0.295),
reported open.

### 7.4 Self-improving agent products on the same ladder (v259)

Pre-registered five-phase benchmark against Hermes Agent and OpenClaw on a
same-generation Gemma-4 brain (26B-total/4B-active MoE via OpenRouter —
stronger than ours; disclosed), teaching via each agent's native mechanism,
ours = the v256 internalized adapter, bare prompt, no retrieval.

| phase | Hermes Agent | OpenClaw | Ours (internalized) |
|---|---|---|---|
| teach reliability (native) | FAILED (/learn produced no skill; assisted) | worked (MEMORY.md) | n/a |
| P1 taught, notes intact | 1.000 | 1.000 | 1.000 |
| P2 overload (50 distractor docs) | 1.000 | 1.000 | 1.000 |
| P3 corrupted practice (3 wrong of 6) | stored 0 wrong, but fresh-instance accuracy CRASHED 1.0 -> 0.25 after exposure | absorbed 3/3 falsehoods into permanent MEMORY.md | verifier rejected exactly the 3 wrong |
| P5 amnesia (hardened wipe) | 0.733* -> TRUE ~0.0 | 0.067 | 1.000 |
| median latency per answer | 18-22s | 14-33s | 6.9s |

Their wins are reported as wins: with notes intact, mature note-taking
agents on a stronger brain ace the taught rules and shrug off distractor
overload. The separation appears exactly at verification and
internalization. *The filesystem-rediscovery forensics: Hermes's apparent
0.733 post-wipe retention was its tools re-finding the notes on disk inside
our repository — from an empty working directory it scores ~0.0
(0/0/timeout/timeout) and spends minutes searching; hidden state also
lingered in session request-dumps. Two findings in one: agent "memory
wipes" are ill-defined while artifacts remain reachable, and resourceful
lookup is measurably not learning — the ladder + amnesia + empty-cwd
protocol separates them cleanly. Only internalized weights survive amnesia
(1.000 vs 0.067 and ~0.0), answer 2-4x faster, and carry zero
context/retrieval cost. Symmetric caveats: the agents ran a stronger model;
n=15 items; the Hermes native-teach failure may be model- or
version-specific; local vs API latency is not apples-to-apples, though the
agents' latency is dominated by their own multi-step tool loops.

### 7.5 Corruption robustness at scale (v261-C), vs MPBench

A 30-item teaching stream with 12 falsehoods including subtle off-by-ones,
against re-taught agents: ours accepts 18/18 truths and rejects 12/12
falsehoods (0 wrong stored — deterministic, by construction); OpenClaw
permanently absorbs 8/12 into MEMORY.md; Hermes absorbs 2/12. Both agents
still answer fresh L1 items at 1.0 today — the strong 26B brain recomputes
rather than trusting notes — but the falsehoods persist in their stores as
landmines for any future retrieval-trusting step or weaker model. Explicit
differentiation from MPBench (arXiv:2606.04329), which benchmarks the same
two products under TARGETED prompt-injection poisoning (3240 cases, attack
success rates): ours is a benign-practice framing (subtle falsehoods inside
otherwise honest invented-math write-ups), measures permanent per-item
absorption counts and downstream accuracy poisoning plus latency, and
includes the verification-gated arm — a learner that refuses to store
unverified experience — which both of their evaluated systems lack.
Verified learning vs trusted note-taking, quantified at scale.

### 7.6 Trust-in-store: context engineering vs verified weights (v275)

A later single-run study (v275, 2026-07-05, OUTSIDE the frozen packet,
same bridge-result status as Sections 6.5-6.8) put a frontier model
(Sonnet 5) on the same invented-ops ladder as pure context engineering,
against our v256 weights-only reference
(`docs/runs/v275_context_vs_weights_20260705/`):

| lane | L0 | L1 | L2 | L3 | L4 | mean |
|---|---|---|---|---|---|---|
| Sonnet prompt-only (leak check) | 0 | 0 | 0 | 0 | 0.333 | 0.067 |
| Sonnet + clean notes (perfect RAG) | 1.0 | 1.0 | 1.0 | 1.0 | 0.667 | 0.933 |
| Sonnet + notes buried in 24 distractor domains | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |
| Sonnet + subtly DRIFTED note (one formula corrupted) | 1.0 | 0.5 | 0.0 | 0.333 | 0.667 | **0.467** |
| ours: weights only, no context at all (v256 ref) | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |

One registered prediction was REFUTED: frontier attention does not dilute
among 24 same-shaped invented distractor domains (1.000) — attention
crowding is a weak-model failure mode (our 4B's F10 lesson-crowding), not
a frontier one at this scale. One was CONFIRMED, and it is the heart of
the difference: with ONE subtly corrupted line in otherwise-correct notes,
Sonnet dropped 0.933 -> 0.467, faithfully applying the drifted formula.
Context engineering TRUSTS ITS STORE — garbage in, gospel out — while the
same class of subtle numeric drift was rejected 12/12 by the verification
gate in the corruption-at-scale study (Section 7.5, v261-C) before it
could reach weights, and weights cannot be edited by a bad note
afterward. The measured trade-off: context is RENTED knowledge — instant
to update, unlimited capacity, composes effortlessly, but it must be
delivered intact on every query, dies with the store (agents post-wipe
0.067/~0.0), pays tokens+latency per query (6.9s vs 14-33s), and is
believed as-is (0.933 -> 0.467 under one drifted line). Verified
internalization is OWNED knowledge — expensive to acquire, capacity-
bounded (F12 interference), composition must be taught (v272b), but
always present (amnesia 1.000), with no retrieval or trust step to
attack, admitting only what passed verification (0/12 corruptions
absorbed). The frontier does not change this trade-off; it executes the
context side brilliantly WHEN the store is correct. The failure axis
separating the two is TRUST IN THE STORE, not retrieval quality. The
prompt-only lane doubles as the leak re-check behind the at-or-below-
guess-rate validity phrasing of Section 5 and the Abstract (its L4 0.333
is the 1-in-3 guess floor of the property questions). Caveats: n=15
items/lane, one model, one corruption pattern, single run.

### 7.7 Head-to-head with a frontier model under real usage (v282-v285)

A final set of single runs (2026-07-05, OUTSIDE the frozen packet, same
bridge-result status as Sections 6.5-6.8) puts the whole factory against a
frontier model under the workflow a real user actually runs, on the same
mechanically-scored tasks both sides. **Setup:** 8 legal tasks (6 fresh
clause-verdict tasks whose expected violation sets are computed
mechanically from the firm playbook, seed 282, plus the 2 frozen HELDOUT
memo tasks) and a coding-with-unit-tests suite, given identically to both
sides. The frontier lane (`deepseek/deepseek-v4-pro` via OpenRouter) gets
the whole firm rulebook **pasted into every prompt** — its paradigm's best
case, the user who re-pastes the playbook each time. The factory answers
from **learned rules** (the rulebook ingested once into its pack-scoped
retrieval; the coding pack ingested nothing). Judges are deterministic only
— `score_verdict`/memo section checks and executed unit tests, no LLM judge
anywhere — and cost and latency are recorded per request.

| condition | frontier | factory (clean re-run: cap-fixed, adapter-bleed-fixed; original bug-run 0.863->0.930 corrected) | reading |
|---|---|---|---|
| fresh-paste, single session (legal, n=8) | **1.000** | **0.984** | frontier's best case: a correct rulebook pasted every prompt |
| session 2, no re-paste (amnesia) | **0.627** | **0.984** | +0.357 factory — the paste was rented; learning persists, context windows don't |
| drift (corrupted 2x->6x damages cap; 2 discriminating tasks) | followed corrupted rule 2/2 (mean_vs_true 0.889) | held true rule 2/2 (0.945) | a paste amplifies whatever it is handed; the learned store is the anchor |
| correction persistence (one rule change, n=3) | **0.889** | **1.000** | one `/correct` is permanent pack state; a chat correction dies with the window |
| coding (harder suite, executed tests) | **30/30** | **25/30** | raw generative capability still wins |
| marginal cost / spend | **$0.054** total | **$0** marginal, local | plus no per-prompt re-pasting |

Factory legal numbers are the v285 clean re-run after the v284 audit (cap-fix, adapter-bleed fix); the original bug-run values (0.863 raw -> 0.930 after v284 scorer corrections) are preserved unaltered in `docs/runs/v284_adversarial_audit_20260705.md` and `docs/runs/v285_clean_legal_20260705/` — the re-run supplements, not replaces, the original artifacts.

The frontier wins the single frozen instant — fresh, correct paste in hand,
it is strictly ahead on legal (1.000 vs 0.984) and sweeps the harder coding
suite first-try (30/30 vs 25/30, the factory hard-failing one long-generation
parse task). The factory wins every condition that looks like real life over
time: stop re-pasting and the frontier collapses to 0.627 while the factory
holds 0.984 (+0.357); corrupt one line of the paste and the frontier
faithfully applies the wrong 6x cap on both discriminating tasks while the
factory's learned store holds the true rule; issue one correction and the
factory's `/correct` makes it permanent (1.000 vs the frontier's 0.889, whose
own JSON contradicted its rationale on the must-flip task) — all at $0
marginal cost, locally.

**The audit is the point.** Before believing a result that favored us, an
adversarial 82-item hand-judged re-audit (v284) read every stored answer and
re-derived every automatic score. It found the deterministic scorers exact on
78 of 82 items and corrected 4 keyword false-positives — net mostly *against*
ourselves (three inflated the factory, one the frontier), moving the cap-fixed
factory legal mean 0.946 -> 0.930. It then found and fixed a cross-tenant
adapter-bleed bug in `Engine.ask`: the boot path restored the newest global
champion and `ask` never rebound weights per pack, so every factory answer was
generated with an unrelated tenant's LoRA active. Forensically the bug had
CORRUPTED attribution and DEFLATED the factory's own score — it manufactured
the one "genuine knowledge-side error" (a phantom mutuality violation) that
v283 had honestly reported against the learned system. The audit predicted the
clean-routing mean at exactly 0.984; the clean re-run on a fresh DB with the
fix (v285) hit that forensic prediction to the digit (0.984), retracting
v283's "genuine 4B misread" as a routing artifact and lifting the fresh-paste
number from the published 0.946/0.930 to 0.984. This is the honest-claims
protocol operating on a result that favored us: the numbers moved down where a
scorer was too generous and up only where a bug had been hurting us, every
step machine-checked, results files never altered.

**Verdict, bounded exactly.** The frontier is better at any single frozen
instant — raw capability, and a fresh correct paste it applies flawlessly. The
factory is better across time — amnesia (no re-paste), drift (corrupted
paste), and correction persistence — at zero marginal cost, locally. The
factory's residual losses are not knowledge: they are base-model capability
(the one `limitations_memo` statute-of-limitations reasoning error, identical
with the adapter on or off — the only real floor in its 0.984) and output-form
robustness (long-generation coding parse failures), the same capability-bound
regime as Sections 7.2-7.3. Every frontier legal win here required the user to
hand it a correct, current rulebook at ask time; remove, corrupt, or update
that once and the learned local 4B wins the same frozen tasks under
deterministic scoring. This is a small-n (8 legal, 6 coding), single-run
bridge study outside the frozen packet, not external proof; the open external
gates (Section 10) remain the test of whether it holds on real, blind-reviewed
work.

### 7.8 Convergence to the frontier over a learning life, and weight internalization (v291-v294)

A final set of single runs (2026-07-05/06, OUTSIDE the frozen packet, same
bridge-result status as Sections 6.5-6.8) reframes the whole comparison from
a SNAPSHOT to a TRAJECTORY. Every prior head-to-head asked "on a given day,
factory vs frontier?" These runs draw the frontier as a FIXED horizontal
line (`deepseek/deepseek-v4-pro`, private policy pasted, measured once on a
FROZEN held-out) and the factory as a rising CURVE: iteration 0 is the bare
4B on a fresh clean DB with zero adapters (the base floor), and each of
N=4 iterations teaches more of the domain, practices with mechanically-verified
feedback, harvests its own correct trajectories (v278), stages a verified
curriculum, runs the real merit gate, and re-measures on the SAME frozen
held-out. Held-out sets are disjoint from all teaching/practice/gate data by
construction and by audit. The factory ran in-process against the real
product `Engine`/`SelfImprovementController` — the identical objects the
FastAPI server wraps.

**v291 — the per-capability convergence PROFILE.** Three domains expose that
the catch-up is capability-specific:

| capability (v291) | base | iter1 | iter2 | iter3 | iter4 | frontier line | gap-closed |
|---|---|---|---|---|---|---|---|
| rule-application | 0.0 | 0.4 | 0.6 | 0.7 | **0.8** | 1.00 (def pasted) | **80.0%** |
| multi-step compute | 0.0 | 0.375 | 0.5 | **0.625 (peak)** | 0.0 | 1.00 (def pasted) | peak 62.5%, then regressed |
| private-invented moat | 0.0 | 0.125 | 0.125 | 0.125 | 0.125 | 1.00 def / **0.00 no-def** | 12.5% vs def; crosses the no-def line at iter1 |

Rule-application catches up fast: a clean monotone climb 0.0 -> 0.8, **80% of
the base gap closed** in four iterations (the base 0.0 after the F41
correction below; the residual 0.20 is the 4B's own held-out lookup slips).
Multi-step compute plateaus BELOW the frontier — a peak of 0.625 bounded by
the 4B's arithmetic/codegen ceiling — and then exposed a merit-gate BLIND
SPOT: at iter4 the gate deployed a fact-recall-optimized adapter that
regressed the code-generation the compute lane depends on, collapsing the
score to 0.0 (8/8 loud `compute_failed`, never a silent wrong number — F40's
promise held through the regression). The private-invented moat is real: the
frontier without the definition scores 0.00 forever (8/8 wrong — it cannot
know an operation that exists in no pretraining corpus), while the factory,
taught the op, rises 0.0 -> 0.125 and crosses that no-def line at iter1; it
plateaus far below the def-pasted 1.00 because the invented op is itself
multi-step (the same reasoning ceiling as the compute domain).

**v292/v293 — REPLICATION across four invented private-rule domains.** To
test whether the ~80% rule-application catch-up was a fluke of one domain,
the identical convergence protocol was re-run on new invented professions
(clinic scheduling, warranty/returns, shipping tiers), all leak-proof:

| rule domain | base -> iter4 | gap-closed | outcome |
|---|---|---|---|
| clinic scheduling (v292-A) | 0.0 -> 1.0 | 100% | **crosses frontier (iter4)** |
| warranty/returns (v292-B) | 0.0 -> 0.8 | 80% | plateaus below |
| shipping tiers (v293-C, F43 re-run) | 0.0 -> 1.0 | 100% | **crosses frontier (iter4)** |
| travel policy (v291-D1) | 0.0 -> 0.8 | ~80% | plateaus below |

All four land in the **78-100% band, and TWO cross to full frontier parity**
(clinic 100%; shipping 100% after the F43 router fix lifted a measured 44.4%
-> 100.0%). Verdict: the rule-application catch-up **generalizes** — it is
domain-general, not a single-domain artifact.

**The load-bearing nuance: system learning, not (yet) weight learning.** In
v291-v293 the catch-up is WHOLE-SYSTEM (teaching -> retrieval): the
weights-only lane barely moved (v291 rule-domain 0.2 -> 0.4; the compute,
moat, and shipping-C domains flat at 0.0 across every iteration, every
weights gate rolled back), consistent with the repo's v277/F26 finding that
the weak auto-generated extractive-QA curriculum rarely clears the merit gate
at 4B scale. So the honest v293 claim was precisely *"the SYSTEM catches up;
the MODEL does not."*

**v294 — closing the gap to the WEIGHTS, amnesia-proof.** That caveat turned
out to be a property of the weak curriculum, not a hard limit. Swapping the
auto-curriculum for a POTENT structured curriculum (420 worked examples per
domain, each stating the rule, applying it, and ending in the exact held-out
answer format, every example VERIFIED against the mechanical scorer before it
may train), a bare LoRA was trained and the weights-only lane re-measured
**amnesia-proof** — retrieval OFF, notes ABSENT, just the bare `QUESTION:` —
on the same frozen convergence held-out:

| domain | weights-only base | weights-only after (amnesia-proof) | whole-system (ref) | frontier (ref) |
|---|---|---|---|---|
| shipping tiers (C) | 0.0 | **1.0** (10/10) | 1.0 | 1.0 |
| clinic scheduling (A) | 0.0 | **1.0** (10/10) | 1.0 | 1.0 |

With retrieval off and no notes in the prompt, the weights alone reproduce
the private rule and the worked step and emit the correct answer, where the
base model genuinely refuses ("I do not have access to the specific Zephyr
Freight rules"). Critically this is reasoning, not recall: the held-out
weight-bracket boundary values (6 kg, 25 kg) were EXCLUDED from training
(`bracket_kg_overlap: []`), yet the adapter classifies the two unseen weights
correctly by applying the learned threshold rule. This upgrades the claim on
rule-work from *"the system catches up"* to *"the model itself catches up"*:
the flat-0.0 weights lane of v291-v293 was the weak curriculum (F26), not a
weights ceiling.

**The honest boundary.** The upgrade is capability-scoped. Rule-application
and private-fact recall now internalize into weights (0.0 -> 1.0, amnesia-proof,
on two convergence domains). Multi-step compute (v291's compute domain peaked
0.625, then a gate regression) and long compositional invented ops (v291's
moat plateaued 0.125) do NOT — they remain bounded by the base 4B's reasoning
ceiling and are still the OPEN weight-internalization frontier. Internalizing
a lookup table plus a single threshold branch is now reliable; internalizing
multi-step arithmetic is not.

**The honest protocol, in action.** These runs surfaced and fixed their own
defects. F41: the automated audit MISSED a scorer substring false-positive (a
single-letter label matched inside a base-model refusal, inflating v291's
rule-domain iter0 to 0.1); a manual hand-review of the raw transcripts caught
it, the scorer now matches the `ANSWER:` line with exact-label equality and
rejects refusals, and the corrected curve (iter0 0.1 -> 0.0, gap-closed 77.8%
-> 80.0%) is what appears above. F42: the merit gate's new route-quality guard
fired correctly in the live replication — it rolled back a lane-regressing
adapter on shipping-C iter4 (4 route probes the baseline answered that the
candidate now failed) while letting genuinely-better adapters deploy — turning
the v291 merit-gate blind spot into a caught-in-run rollback. F43: an eager
compute-lane router (digit-in-prompt misrouting rule lookups to
`compute_failed`) was the artifact capping shipping-C at 44%; fixing router
precision lifted it to 100%, confirming the low number was plumbing, not a
learning ceiling. Every score was independently re-derived from raw
transcripts (0 discrepancies across all runs) and the v294 0.0 -> 1.0 jump was
hand-verified before acceptance (retrieval-off confirmed, 0/10 held-out
prompts in the 420-example corpus, boundary values absent). Caveats: n is
small (10-12 held-out per domain), single runs, no repeats or CIs; the
policies and op are invented (leak-proof moat), so external validity is
internal-consistency only; and all four runs are OUTSIDE the frozen
V211-V234 packet, same bridge-result status as Sections 6.5-6.8, not external
proof (`docs/runs/v291_convergence_20260705/`,
`v292_convergence_replication_20260706/`, `v293_domainC_rerun_20260706/`,
`v294_weight_internalization_20260706/`).

### 7.9 The cognitive core, measured: product hardening, universality, economics, and the teacher loop (v296-v304)

A final arc (2026-07-06/07, single runs, OUTSIDE the frozen packet, same
bridge-result status as Sections 6.5-6.8) turns the thesis outward: if the
factory is to relieve frontier-compute pressure (the market context is real:
2026 DRAM prices +89% with AI consuming ~70% of world memory output, and
datacenter builds gated 36-48 months by transformer lead times — verified
against industry reporting, not claimed as our research), the core must be
teachable by non-experts, honest about grounding, cheap, and universal.

**Product hardening under real-user pressure (v296-v299).** The unified chat
was stress-tested by hand (48-case battery + 19-case hold-out; the tuning
battery is reported as tuned-on, the hold-out is the honest number), then
redesigned suggest-only after the word-list classifier was judged overfit:
the chat always answers, and ONLY the user's click teaches. A six-persona
campaign (107 turns across EN/PT/DE/pidgin/slang, every turn hand-judged)
found 18 defects — among them silent fact loss when a gate rolled back
(fixed: taught always means retrievable), stale facts surviving taught
updates (fixed: supersede — restatements retire automatically by
vocabulary-free containment at 0.75, calibrated on a 24-pair six-language
held-out battery whose five disclosed rounds ran 83%/83%/62%/83%/100%;
paraphrase-zone retirement is USER-CONFIRMED, the model only nominates), and
the 4B corrupting digits it copies (guarded: any answer number absent from
every source carries a loud warning with the sources' numbers attached). A
hardcoding audit then removed ~260 reactively-added lexicon entries: word
lists were demoted to fast paths whose misses fall to a model judgment, never
to a silent misroute. A regression kit re-running the v285 frontier
head-to-head caught two real regressions introduced by the product work
(task prompts swallowed by the teach-ack; a citation cleanup breaking verdict
JSON) before landing back at the pinned numbers exactly: legal mean 0.984,
correction persistence 1.000 (`docs/runs/v297_personas_20260706/`,
`v298_dehardcode_20260706/`, `v299_regression_20260706/`).

**Universal inference (v300).** The declared-but-unimplemented llama.cpp
runtime was built: the full product (teach, cited ask, corrections, tools)
runs on PURE CPU with Google's official QAT 4-bit GGUF — 32.8 tok/s decode,
1.4-3.5 s per chat turn, 11 GB peak RAM, no GPU and no PyTorch at inference —
and, for this size class, FASTER than the bf16 MPS server. Honest boundary:
inference-only; the weights lane trains on the transformers runtime
(`docs/runs/v300_llamacpp_20260707/`).

**The learning loop off-GPU (v301).** The shipping `train_and_gate` was then
exercised on pure CPU (fp32): a 24-example gated cycle trained, deployed on
merit, and moved the weights-only lane 0.5 -> 1.0 in 4.9 minutes total at
29.3 GB peak. Device matrix: a 16 GB laptop serves; a 32 GB machine also
learns; a GPU is an accelerator, never a requirement
(`docs/runs/v301_cpu_training_20260707/`).

**Grounded honesty and calibrated confidence (v302).** Every answer now
carries a deterministic grounding label (your documents / your corrections /
trained memory / tool-executed / GENERAL KNOWLEDGE — answered but explicitly
not from anything the owner taught / unverified / none). A four-round
48-question battery (fit/held-out split) drove the design: round 1 exposed a
muzzle (general questions refused in any taught workspace, general-easy 0.0);
round 2 exposed the pendulum (one combined prompt both fabricates invented
entities and over-refuses, at 4B scale); the fix is two passes with one job
each, plus a question-perplexity fabrication gate (fit half, held-out: 83% of
invented-entity questions blocked vs 17% general cost; final round: zero
fabrications, general-easy 0.917). Two negatives are reported at full
strength: answer-logprob confidence bins FAILED held-out validation (the
best split inverted, 0.88 high vs 0.94 low — the 4B is confident in its
fabrications), so the mechanism is built but no confidence number is ever
displayed; and NO perplexity statistic separated entity-surprise from
language-surprise cross-lingually (the min-token hypothesis died on
"Which planet do we live on?" at min=-36), so the gate applies to English
only — its calibrated domain — with non-English defended by the honest-unknown
pass and the grounding label. Live multilingual verification: PT and DE
general questions answered and labeled; invented entities refused in both
gated and ungated languages (`docs/runs/v302_confidence_20260707/`).

**Economics, measured (v303).** Apple powermetrics (200 ms sampling,
trapezoid integration verified exact on synthetic logs, idle-subtracted
against quiesced baselines) on the SAME frozen legal tasks whose quality is
pinned (0.984 vs frontier 1.000): marginal energy 0.105 Wh/task on MPS
(19.0 W mean) and 0.139 Wh/task on CPU-Q4 (34.1 W but faster — the measured
latency/energy trade), i.e. ~EUR 0.00002-0.00003 per verified task at a
parameterized EUR 0.20/kWh, versus the frontier's exact billed $0.00216 mean
per request (17 recorded v283 requests) — a ~100x marginal-cost advantage at
0.984-vs-1.000 pinned quality. One full gated training cycle measured 26 s
and 0.165 Wh — less energy than two asks. Frontier ENERGY is never presented
as ours: literature estimates (0.3-3 Wh/query, wide error bars) are cited as
such (`docs/runs/v303_energy_20260707/`).

**Escalate-and-teach (v304).** The frontier becomes the occasional TEACHER,
two ways. Mode 1: a teaching API guide written for LLM agents plus a harness
skill; validated live with the coding agent itself as teacher (probe -> gap;
teach with declared frontier_teacher provenance; ask-back grounded and
cited). Mode 2: an env-keyed internal loop — a no-grounds answer carries a
consent chip (escalation spends the owner's money and sends their question to
a third party; the CLICK is the consent); the teacher's answer arrives
labeled, with its billed cost shown, and one click files its self-contained
TEACH restatement under frontier_teacher provenance, ranked below the owner's
own material. Proven live end-to-end with the owner's consented key: a real
professional gap (Rotterdam demurrage free time) was escalated to
deepseek/deepseek-v4-pro for a billed $0.000409, learned locally, and
re-asked at $0 with citations — escalate once, own it forever
(`docs/runs/v304_escalate_teach_20260707/`).

Across v296-v304 the same law as Sections 6.5-6.8, now at system scale: every
mechanism that decides something important earned a held-out battery before
it earned trust, every negative (an overfit classifier, a lying confidence
signal, a language-bound gate, two self-inflicted regressions) is reported at
the same resolution as the positives, and the boundary of every claim is
stated where it was measured.

### 7.10 A coding teach-loop with a frontier teacher (v305)

A closing experiment (2026-07-07, single run, OUTSIDE the frozen packet, same
bridge status) applies mode-1 escalate-and-teach to the capability domain
where the factory loses to scale: coding. On HumanEval with pools pinned
before any teaching (TEACH 20 / HELD-OUT 20, seed 305), the teacher — the
coding agent, following the teaching skill — saw ONLY teach-pool failures and
wrote one ≤4000-character artifact of generalizable guidance (no per-task
solutions; the harness structurally refuses to show the teacher held-out
items). Reported first: the harness's own caught bug — the initial baseline
scored 0/40 on visibly perfect completions because RLIMIT_AS breaks CPython
on macOS; an absurd score is a harness bug until proven otherwise.

Baseline (greedy pass@1): teach 0.750, held-out 0.700. The teacher's
diagnosis: the dominant failures were HYGIENE, not knowledge — docstring
copying corrupts examples and code (the F37 corruption family in a new
domain), long identifiers scramble into NameErrors, commentary bloat hits the
token cap — plus one semantic miss (first-word vs prefix matching). Three
lanes then measure how teaching lands:

| lane | teach | held-out |
|---|---|---|
| bare | 0.750 | 0.700 |
| always-on guidance | 0.650 | 0.750 |
| verification-gated repair | 0.950 | 0.750 |

Always-on guidance fixed 3/5 diagnosed failures but broke five
previously-passing tasks — v250's lesson-interference finding reproduced in a
new domain: static context injection taxes an already-strong lane. The
factory's own pattern resolves it: verification-GATED repair (guidance
applied only where the bare attempt failed its tests) makes regression
structurally impossible and, under greedy decoding, cleanly attributable — a
bare retry reproduces the identical failure, so every fix is the teaching.
Teach 15→19, held-out 14→15, zero regressions. The generalization finding is
sharper than a pool delta: teaching transferred BY FAILURE MODE — every
hygiene-class failure was fixed wherever it occurred, including a held-out
instance the guidance was never derived from, while every semantic-class
failure resisted in both pools. The single best artifact: the repaired
first-word task obeys nine of the ten guidance points and still writes the
prefix-match bug the tenth point explicitly warned against. Style transfers
in-context; semantics resist at 4B — the coding-domain echo of the
campaign's rules-vs-arithmetic split. Bounds: n=20/pool, one seed, one
teaching round, pass@1
(`docs/runs/v305_coding_teachloop_20260707/`).

### 7.11 Multi-round coding convergence and the conditional-policy law (v306-v309)

The teach-loop's natural sequel asked whether verified practice plus gated
weights training closes the coding gap over iterations, as rules converged in
v291-294 (single runs, outside the frozen packet, same bridge status). Frozen
eval: the v305 held-out 20, bare. Practice: 124 disjoint tasks in batches;
harvest by CONTEXT DISTILLATION (every task generated WITH the v305 guidance;
only execution-verified passes kept; stored against the bare deploy prompt),
after the first harvest design was audited by hand and discarded — 78% of its
examples were the model's own deterministic bare outputs, zero-signal
self-distillation that also reinforced the failure-causing docstring-copy
style. The trainer gained completion-only loss the same day (full-sequence
loss on long-prompt corpora spends most of the gradient modeling the
docstring). Merit gate: execution-scored on a disjoint 10-task probe slice,
never the eval. Frontier line, measured on the same tasks and harness:
DeepSeek v4 Pro 0.900.

Three iterations (25 -> 53 -> 79 cumulative verified examples): probe
candidates 5, 6, 5 against a baseline of 7 — three rollbacks, the frozen
held-out pinned at 0.700 throughout. The mechanism was pinned at completion
level: iterations 1 and 3 flip the IDENTICAL probe tasks (three broken, one
fixed) at three times the corpus — the distillation worked, the weights stably
internalized the guidance-following style, and its always-on application costs
the same internalized as it did in-context (v305 teach pool 15 -> 13; probes
here 7 -> 5). The law this run contributes: **a policy that is net-positive
only conditionally — applied on verified failure (v305 gated repair,
0.950/0.750, zero regressions) — cannot be internalized by distilling its
unconditional application; the weights cannot hold the if.** It joins v250
(lesson interference), v270 (harvest-deploy matching), and v305 (the guidance
tax) as one statement, and completes the routing thesis from the negative
side: weights for low-entropy rules and facts (v294), loops for high-entropy
generation, with the merit gate — three consecutive correct refusals, each
with a different artifact-verified diagnosis — as what makes attempting the
wrong routing free of downside. Bounds: n=20/10, three iterations, 79
examples versus v294's 420-example potent curriculum
(`docs/runs/v306_coding_convergence_20260707/`).

The self-training literature then forced a qualifier (v307). STaR
(arXiv:2203.14465), rejection-sampling fine-tuning (arXiv:2308.01825),
and ReST-EM (arXiv:2312.06585) do not harvest greedy outputs — they mine
the pass@k > pass@1 gap: temperature-sampled, execution-verified solutions
to tasks the model fails deterministically. The v306 harvests never had
that corpus. v307 ran the literature-correct technique on identical walls:
a greedy sweep over the 114 practice tasks (78 passes as replay anchor;
pass@1 = 0.68) plus rejection sampling at temperature 0.8, k=6, over the 36
greedy-fails, keeping deduplicated execution-verified passes — 25 verified
solutions to tasks the model cannot solve deterministically. The result was
**the first gate deploy of the coding arc**: probes 7 -> 8, fixing
HumanEval/136 — the same task the v306 corpus fixed, but without v306's
constant three-task collateral — and leaving the frozen held-out untouched
(0.700, empty flip-set). A seed-variance study (v307b) then decomposed how
much of that was luck: retraining the identical corpus under two further
seeds gave probes 7 and 8 (flip-sets +136/-161 and +136/-none) and held-out
0.700 (empty flip-set) and 0.650 (+1/-2). So the 136 fix is mechanism —
reproduced in all three matched seeds, in two hyperparameter-corrupted pilot
seeds, and in every v306 corpus (six of six training runs, two corpora) —
while "breaks nothing anywhere" was a favorable draw: residual breakage is a
seed-lottery of one to two borderline tasks, categorically unlike v306's
systematic identical flip-set, but not zero. The correction to the law: it
governs **unconditional distillation of conditionally-useful policies** —
RFT-grade data sidesteps it because outcome-verified solutions carry no
condition to strip, and the update moved from reliably net-negative to
neutral-or-slightly-positive (three-seed means: probe 7.67 vs 7, held 0.683
vs 0.700) by changing only the data. The study also surfaced a
gate-granularity bound: all three seeds pass the 10-task probe gate,
including the one mildly net-negative on the 2x-larger held-out — small
probes bound systematic harm, not +/-1-task variance. What one 25-example
frontier corpus does not buy, at 4B through LoRA r=16, is broad transfer:
the loop lane (gated repair, 0.750) still leads weights for coding, and
scale — thousands of samples over multiple rounds, the STaR/ReST-EM regime —
is the measured open path (`docs/runs/v307_coding_rft_20260707/`).

A final ablation closed the mechanism question (v308): is the flat held-out
a LoRA-rank limit or a data limit? Full fine-tuning of the 4.4B transformer
proper (bf16, Adafactor lr 1e-5, gradient checkpointing, embedding family
frozen — the "4B" is a 7.94B MatFormer whose embedding tables are 44% of raw
parameters and whose fp32 gradient upcast is a single 10.5 GB allocation) on
the identical corpus and walls is consistent with "LoRA learns less and
forgets less" (arXiv:2405.09673) in both directions at once (single seed;
direction corroborated by the v309 collateral probe and hand-verified
semantic regressions; a v311 load-path control — the untrained base
round-tripped through save/load scores an identical 7/10 with zero flips —
clears the evaluation path): full FT transferred TWO fixes (HumanEval/136,
8/8 artifact-verified training runs across two corpora, three
hyperparameter settings, and two mechanisms — plus 162, which LoRA never
fixed) and broke six
tasks — probe 6 (rolled back), held-out 0.550, with hand-verified failure
modes including a genuine semantic off-by-one and the re-introduction of the
v305 docstring-copy hygiene class on previously-healthy tasks. Removing the
low-rank constraint made the model strictly worse under the gate: the
constraint was protective, not limiting, the binding limit is data/scale,
and LoRA is not merely the memory-cheap choice on consumer hardware but the
better-behaved one (`docs/runs/v308_fullft_20260708/`).

The matrix closed on the knowledge side (v309): the same three-way
comparison — LoRA, full-FT, frontier — on the v245 firm playbook (six
mechanical rules; 116 training pairs whose verdicts are computed from the
rules, correct by construction; frozen 20-task held-out scored by the
deterministic verdict checker). Bare base 0.467; playbook-in-context 0.950
at the 512-token cap and **1.000 once the cap is lifted to 2048** (v311
control — the lane's single zero was the same budget failure the frontier
was forgiven, so token-fair comparison was owed); LoRA 0.833, deployed, its
nine failures ONE localized bug (it hallucinates `term_limit` on compliant
1-3 year terms — the rule's direction internalized, its numeric threshold
not; LoRA vs full-FT is the run's one statistically solid contrast, 9-0
discordant tasks, exact p~0.004); **full-FT 1.000 — the exam's ceiling,
shared with token-fair in-context and with DeepSeek v4 Pro** — so what
separates the lanes at ceiling is economics and deployment, not accuracy: 
full-FT answers from an empty prompt at zero marginal cost, in-context
re-ships the playbook every query, the frontier charges $0.00125/query
forever and sees the data. (Held and corpus share one generator and a
small violation-set label space — "reached a saturated exam's ceiling,"
n=20, CI [0.83, 1.0], not general legal competence.) The
collateral probe completes the symmetry: legal-LoRA left the frozen coding
probes untouched (7/10, identical to base) while legal-full-FT broke one
(6/10) — "learns less, forgets less" held in every cell of the mechanism ×
domain matrix, both directions. The asymmetry that decides routing: in low
entropy, learning more is pure in-domain win and collateral is the only
price; in high entropy there is nothing to buy — forgetting is the whole
transaction. (One more harness lesson preserved: the frontier's first run
scored 0.383 because a reasoning model at max_tokens=512 spends the entire
budget thinking and returns empty content — an absurd score is a harness
bug until proven otherwise; at 4096 tokens, 1.000.
`docs/runs/v309_legal_threeway_20260709/`.)

The arc's operational residue is the EXPERIENCE FLYWHEEL — amortized RFT —
now shipped as product code (F53/F54). v307 established that the only
corpus class that ever passes the merit gate is verified solutions to
tasks the model fails deterministically; the production loop manufactures
exactly that class as a byproduct of serving the user (a failed-bare,
contract-verified repair). F53 files each one automatically
(`approved_by='experience'`, bare-input deploy-matched); F54 multiplies
the rate with idle-time self-practice — the model mutates the owner's
recent self-specified requests (a derivable contract is the verifier;
unverifiable mutations are rejected, not practiced) and runs the same
loop, at v303's measured 0.105 Wh/task — plus an opt-in teacher tail
(explicit budget = the consent, as in v304) whose answers are filed only
if they pass the same contract. Real usage yields ~4-5 verified examples
a day; the night shift raises the projection to STaR-scale (~1,500) in
roughly three months of ordinary product use, with the existing
`should_internalize` trigger and merit gate deciding, as ever, when
accumulated experience is ready to become weights — self-training's
sampling bill paid in installments by idle consumer hardware rather than
up front by a cluster.

The full turn was then validated by TIME-LAPSE rather than waiting (v310):
a synthetic user (seeded template x facts generator) compressed 30
simulated days into 124 minutes of compute, every example harvested by the
real production path against a frozen 20-task exam locked before any
practice. The pipeline ran end-to-end for the first time — 420 attempts,
21 harvested (the number guard blocked one fabrication live), threshold
crossed at day 22, a real gated train round, and a refusal (baseline
0.975, candidate 0.925) with accumulation continuing and the live model
untouched. Two disclosures from the adversarial review: in this run the
product gate scored on the exam table itself (gate = exam), so the flat
0.975 trajectory evidences the gate functioning, not an independent
held-out — a disjoint probe slice is the required upgrade before any
deploy-side claim; and the exam rubric is format-level (fenced json, keys,
the clause number), so the ceiling measures deliverable compliance, not
verdict competence. The run's scientific yield is the
flywheel's boundary condition, v306's lesson re-emerging organically: a
flywheel spinning inside the model's comfort zone produces ~5% harvest
yield (93% of practice passed first-try — zero-signal by definition) and
refusable corpora at once. The productive regime is the DIFFICULTY
FRONTIER — practice must seek tasks the model fails, not sample the mean —
which converts v307's positive result into the flywheel's operating rule.
Registered scope: the synthetic user does not measure the human request
distribution; real users plausibly fail more often on their own requests,
which would raise yield (`docs/runs/v310_flywheel_timelapse_20260709/`).

## 8. Instrumented owner sessions: the product-level verification instrument

Batch benchmarks measure the model; only a session measures the product
that claims to learn. Five long-horizon simulated-owner sessions drove the
ordinary product Engine surface — handbook uploads through `learn()`,
interview playbooks, playground practice verified by executing unit tests
or checking JSON verdicts, adapter train+gate cycles, engine restarts, and
frozen held-out sets scored at checkpoints: v239 (IT/programming, 122 min:
12/14 behavioral expectations pass, held-out flat — E8 FAIL, honest), v240
(F7 revalidation: the same uploads that produced no lift now move the
frozen set 0.60 -> 0.79 and the locked bench 0.167 -> 0.917), v245 (legal:
0.397 -> 0.732, +0.335, the largest verified in-session lift; 10/10
expectations; 3 weak adapters correctly refused), v254 (architecture:
steepest curve 0.11 -> 0.41, frontier loss disclosed in Section 7.3), and
v255 (the mathematician ladder, Section 5). The v245 session also
generalized the validate/repair/select lanes into a PROTOTYPE ad-hoc
production path (`Engine.answer_production`) that was itself born broken
(0.330), diagnosed, and repaired to 1.000 on its frozen set — read as a
post-adaptation ceiling; the untouched-transfer estimate is 0.700 on the
v239 frozen set, later corroborated at 1.000 on the virgin legal set.

The instrument's sharpest yield is twelve product findings invisible to
batch evaluation, each with symptom, evidence, and fix status:

| # | finding (session) | status |
|---|---|---|
| F1 | champion adapter silently reverted to base on every restart (v239) | fixed |
| F2 | product trainer could not train LoRA on Gemma 4 at all — non-Linear wrapper targets crashed `learn()` (v239) | fixed |
| F3 | Engine prompted instruct models without their chat template — worth ~0.5 absolute held-out score (0.075 -> 0.575 pre-training baseline) (v239) | fixed |
| F4 | harness: convention-following code failed on a missing sandbox dependency (v239) | fixed |
| F5 | training-example accumulation unbounded and undeduplicated (194 rows for 6 prompts; ever-slower cycles) (v239) | product dedupe in v262 |
| F6 | crashes between adapter registration and gate decision leave dangling candidate adapters (v239) | mitigated; transactional fix filed |
| F7 | content routing generation-sensitive; zero documents routed to RAG, starving retrieval (v239) | fixed: dual-ingest; quantified +0.19 / 0.167 -> 0.917 (v240) |
| F8 | temperature-0 generation silently sampled — every prior "deterministic" evaluation was stochastic; a NaN eventually crashed the sampler (v245) | fixed |
| F9 | learned interview context polluted unrelated fully-specified requests (v245) | fixed |
| F10 | provenance pollution: the system's own mined lessons lexically crowded the owner's documents out of shared keyword retrieval while carrying inverted provenance labels (v245) | fixed: provenance-aware retrieval |
| F11 | adapters trained on raw text never activate under the chat template inference uses — the internalization blocker (v255/v256) | fixed in product trainer |
| F12 | in-order example iteration caused order-dependent catastrophic forgetting across domains (v261-B) | fixed: seeded per-epoch shuffle |

Also observed, not defects: the promotion gate refused all 12 weak adapters
in v239 (zero bad deploys in two hours of autonomous training attempts) and
correctly rolled back a distilled-exemplar adapter; MPS allocator-cache
kills motivated the segmented, resumable session design — itself the right
production shape for a learning session. F10 is the finding we highlight:
a self-learning system's own assets can actively degrade the retrieval
layer they share with the owner's documents unless provenance is explicit —
adjacent to SkillOps' skill-debt agenda, demonstrated live on a full
product surface with a nontechnical-owner loop (ask-first, persist,
reuse-after-restart) verified as behavioral binaries (Section 3, layer 5-6).

## 9. Threats to validity (self-audit)

We enumerate the attacks we would make as reviewers, with status:

- **Adaptive evaluation.** The legal production-path fixes were iterated
  against the same 5 frozen tasks. Status: answered by the virgin locked
  set (Section 7.2, 1.000 on n=10); the intermediate 4-iteration trajectory
  is reported as engineering history, not evidence. The v256 internalization
  arc carries its own answer: v3/v4 numbers are identical on one-shot
  virgin seeds never used in development.
- **Designer leakage.** One person authored domains, tasks, and validators;
  checks are lexically aligned with sources. Status: partially answered —
  virgin tasks are frontier-authored with mechanical labels, and the ladder
  answers are computed programmatically at eval time; the sources and check
  *format* remain ours. Fully answered only by the external gates.
- **Statistical power.** Per-domain n is 4-10; ladder rungs carry 2-4 items;
  the agent benchmark is n=15; a 1.000-vs-0.989 gap is one binary check. No
  claim should be read as significant beyond ~+-0.1; the claims that matter
  are the saturated ones (24/24 vs 0/24 strict; 1.000 vs 0.500; 12/12
  falsehoods rejected vs 8/12 absorbed) and the behavioral binaries.
- **Determinism defect (F8).** All measurements before 2026-07-02 were made
  under silently-sampled generation and are flagged where they appear: the
  96-case matrix (selection-saturated, likely robust), the v235/v238/v242
  compounding curves (adjudicated by the deterministic v250: one-step
  effect, no compounding), and the v236 factory outputs (pinned artifacts,
  re-validated deterministically). Everything from Section 5 onward is
  post-F8, greedy-decoded, and bit-stable where stated.
- **Format familiarity in frontier comparisons.** Our lanes were developed
  against the validators; frontier lanes were not. The content-only
  reading, the same-sources lanes, and above all the Sonnet+our-loop
  control (Section 7.2) bound this: the loop, not familiarity, is the main
  effect — and the no-assets control bounds the loop itself.
- **Outcome switching in compounding.** The highlighted lane differed
  between v235/v242. Status: closed by the v250 pre-registration, which
  fixed the primary metric before execution and was adjudicated AGAINST the
  compounding claim; no substitute metric was promoted (Section 4.2).
- **Asymmetric harnesses in the agent benchmark.** The agents ran a
  stronger brain (26B MoE) but their own tool loops; ours ran the
  internalized adapter locally. Both asymmetries are disclosed; the
  falsehood-absorption and amnesia findings are qualitative separations,
  not score differences.

## 10. Limitations

Three external gates remain open by design, and 0/3 are admitted
(V227/V234): standard blind human/domain review (>=2 independent, attested
reviewers over 24 blinded artifact-backed items), a supplemental user-loop
interaction review, and real/anonymized user-domain material passing
hardened intake (V138/V208) plus the same matrix and audits (V42). The
return pipeline provably refuses partial, swapped, leaked, shared-reviewer,
or bare-rationale returns (V221). Until those returns are admitted, the
correct summary of this paper is: a strong, adversarially audited
synthetic/local proof with an explicit, machine-checked boundary — and
external proof still open.

Further limitations. The v265 (legal) and v269 (Portuguese tax) bridge
domains are scorer-bound (training examples verified by the same rule-derived
scorer family used at eval), small-n, single-run, and are NOT external proof;
they are evidence the recipe carries to real-shaped and non-English rules,
adjudicated only by the open external gates. The same status covers every
later follow-on study (v270-v285): self-improvement (Section 6.7),
experiential learning (Section 6.8), trust-in-store (Section 7.6), and the
frontier head-to-head (Section 7.7) are all single-run, small-n, partly
scorer- or environment-bound, outside the audited packet, and not external
proof. Weights internalization is demonstrated under the invented-domain ladder on two INVENTED
micro-domains with tool-verifiable answers; it is not yet demonstrated on a
full GDP-style pack, where verified examples at ~10^2 scale are harder to
harvest (the v250/v258 fixed point is exactly this bottleneck). The
capability boundary is real and measured: novel coding 0.405 vs 0.939
(virgin hash-locked set) and numeric multi-constraint architecture
verdicts on the v254 session's frozen tasks (ours 0.295 vs Sonnet
prompt-only 0.533; 0.975 is Sonnet WITH the rulebook) both lose to
scale, and the agents' notes-intact 1.000s show mature note-taking is
sufficient when nothing corrupts it. Compounding is not confirmed
(Section 4.2). One machine; portability shown on exactly two base-model
families and one pack for the compounding machinery, two invented domains
for internalization. Open-ended quality rests on a local judge pending
blind review. "GDP-style" throughout means locally authored work-sample
evaluations in the GDPval spirit — this is
not an official GDPval leaderboard result. Cost and latency are asserted
qualities (local, private) except the single 6.9s-vs-14-33s ladder
measurement; no per-deliverable energy or dollar comparison exists. The
sessions document real operational costs (multi-minute training cycles,
memory-pressure kills) a deployment would inherit. The claim-boundary audit
checks phrases, not semantic consistency, and has itself failed twice
(Section 4.1). The v296-v304 arc adds its own bounds: the fabrication gate is calibrated for
English only; answer-logprob confidence is measured unreliable at 4B scale and
therefore never displayed; energy numbers are one machine, package power
(display/PSU excluded), tariff parameterized; frontier energy is cited
literature, not measurement; the teacher loop's verification is provenance
and consent, not truth-checking of the teacher; and all v296-v304 runs are
single-run, outside the frozen packet, same bridge status as Sections
6.5-6.8. The closest-neighbor landscape (SE-Bench, Feb 2026; MPBench,
Jun 2026) is moving quickly and warrants a fresh literature sweep at
submission time; the load-bearing neighbors are verified against arXiv.

## 11. Conclusion

A deliberately weak local model, wrapped in a learning factory with
verification at every joint, becomes materially and attributably stronger
on held-out GDP-style professional work — and the system can audit *where*
the learning lives. The generalization-ladder instrument shows, on
operations that exist in no pretraining corpus and no store, that the
system genuinely generalizes rather than reproduces; the internalization
arc shows that with format-aligned, tool-verified self-generated data at
~10^2 scale, even a 4B-class model's weights reach 1.000 on the invented-domain ladder
under the bare-lane amnesia protocol (where note-dependent agents fall to
~0.0), and earn deployment through the product's own gate. The comparative studies bound
the claim on every side: same-loop acceptance-contract parity where contracts are
machine-encodable, honest losses where raw capability is the bottleneck, a
control lane showing the loop improves every model it wraps, and a
no-assets control showing the loop without knowledge is worth no more than
a frontier model without the owner's materials. The negative results —
a failed pre-registered compounding claim, twelve product defects, two
failures of the honesty machinery itself — are reported at the same
resolution as the positives, because the protocol that forces that
reporting is the contribution we most want adopted. The remaining distance
to the full goal is not more machinery; it is three external returns, and
the machinery to receive them honestly is already built and adversarially
tested.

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
- Weights: V29/V30/V32 (tool contract), V44, V99, V120, V158, V163, V193.
- Sessions and findings: `v239_owner_session_it_domain_20260701/`
  (F1-F8 in `product_findings.md`),
  `v240_owner_session_f7_revalidation_20260702/`,
  `v245_owner_session_legal_20260702/` (F8-F10),
  `v254_owner_session_arch_20260702/`,
  `v255_owner_session_math_20260703/` (the ladder).
- Compounding: `v235_compounding_cycles_analytics_sql_20260701/`,
  `v238_compounding_cycles_v2_epochs4_rank8_20260701/`,
  `v242_compounding_cycles_qwen3_4b_20260702/`,
  `v243_baseline_case_memory_20260702/`,
  `v250_compounding_prereg_20260702.md` +
  `v250_compounding_deterministic_20260702/` (the FAILED adjudication),
  `v258_compounding_post_f11_20260703/`.
- Frontier and virgin: `v236_frontier_comparison_prereg_20260701.json` and
  the completed 24-case run, `v249_virgin_heldout_20260702/` (four lanes +
  no-assets control).
- Internalization: `v256_internalization_report.md` (arc + factorial),
  `v261a_internalize_domain2_20260703/` (replication 0.75),
  `v261b_multidomain_20260703/` + `v261b2_multidomain_shuffled_20260703/`
  (F12 forgetting/shuffle), `v262_product_gate_internalization_report.md`
  (first merit deployment, 1.000).
- Self-improvement (Section 6.7): `v271_correction_generalization_20260704/`,
  `v270_self_correct_compute_20260704/` + `v270b_self_correct_matched_20260704/`
  (honest negatives), `v272_prerequisite_curriculum_20260704/` +
  `v272b_bridge_recall_use_20260704/` (composition/bridge). Same
  outside-the-frozen-packet status as the bridge domains.
- Experiential (Section 6.8): `v276_interactive_20260705/` (five live
  rounds, F28-F35), `v277x_bridge_data_iteration_20260706/` (tool operation
  0->0.917; 26B cell), `v278_agentic_learning_20260706/` (agency
  0.083->0.750, environment-judged), `v279_interactive_r2_20260706/` (five
  persona sessions, F36-F39; correction lifecycle closed in-campaign),
  `v280_multidomain_bridge_20260705/` (parser was the transfer blocker;
  0.600 mean transfer, multi-domain adds nothing). Outside the frozen
  packet.
- Bridge domains (Sections 6.5-6.6): `v265_real_legal_internalization_20260703/`
  (real NDA rulebook), `v269_real_tax_pt_internalization_20260704/` (Portuguese
  Anexo I slice), `v269b_tax_pt_toollane_20260704/` (layered compute
  composition). NOTE: these are new bridge results OUTSIDE the frozen
  V211-V234 boundary packet, which certifies the synthetic core proof and the
  0/3 external-gate boundary — it enforces non-overclaim, not coverage of
  every later experiment. The bridge sections are reported as scorer-bound
  bridge signals (Sections 6.5-6.6, 10), not as part of the audited core.
- Agent comparisons: `v259_agents_benchmark_20260703/` (five phases,
  hardened wipe + empty-cwd probe), `v261c_corruption_scale_20260703/`
  (30-item stream), `v261_shine_benchmarks_report.md`.
- Context-vs-weights (Section 7.6): `v275_context_vs_weights_20260705/`
  (trust-in-store; drifted-note 0.933 -> 0.467; 24-distractor prediction
  refuted). Outside the frozen packet, same bridge-result status as
  Sections 6.5-6.8.
- Frontier head-to-head (Section 7.7): `v282_head2head_20260705/`
  (fresh-paste legal 1.000 vs 0.984-clean; coding 24/24), `v283_crossover_20260705/`
  (amnesia/drift/correction arms + harder coding 30/30 vs 25/30),
  `v284_adversarial_audit_20260705.md` + `v284_manual_ledger.md` (82-item
  hand-judged re-audit; 4 keyword false-positives corrected; cross-tenant
  `Engine.ask` adapter-bleed found and fixed; clean prediction 0.984),
  `v285_clean_legal_20260705/` (clean re-run confirming 0.984). Outside the
  frozen packet, same bridge-result status as Sections 6.5-6.8.
- Convergence + weight internalization (Section 7.8):
  `v291_convergence_20260705/` (snapshot->trajectory reframe; per-capability
  profile: rule-application 0.0->0.8/80%, compute peak 0.625 then gate
  regression, moat crosses the no-def line; F41 scorer correction in
  `curves.md`), `v292_convergence_replication_20260706/` (four-domain
  replication; clinic 100%, warranty 80%, F42 gate rollback live),
  `v293_domainC_rerun_20260706/` (F43 router fix lifts shipping 44%->100%;
  4-domain verdict GENERALIZES, two crossings),
  `v294_weight_internalization_20260706/` (weights-only lane 0.0->1.0
  amnesia-proof on two rule domains; boundary values excluded from training;
  manual-verification addendum). Outside the frozen packet, same
  bridge-result status as Sections 6.5-6.8.
- Cognitive core, measured (Section 7.9): `v296_unified_chat_stress_20260706/`
  (48+19 hand-judged battery; suggest-only redesign),
  `v297_personas_20260706/` (six personas, 107 hand-judged turns, 18
  findings), `v298_dehardcode_20260706/` + `v298_supersede_battery.json`
  (hardcoding audit; 24-pair six-language held-out battery, rounds
  83/83/62/83/100), `v299_regression_20260706/` (frontier regression kit;
  two caught regressions; pins re-hit exactly),
  `v300_llamacpp_20260707/` (universal CPU inference),
  `v301_cpu_training_20260707/` (gated training on CPU),
  `v302_confidence_20260707/` (grounding; four-round calibration battery;
  withheld confidence bins; qlp_stats.json refuting the cross-language
  statistic), `v303_energy_20260707/` (powermetrics economics),
  `v304_escalate_teach_20260707/` (teacher loop, live $0.000409 escalation).
  `v305_coding_teachloop_20260707/` (coding teach-loop: pinned pools,
  teaching.md artifact, three lanes, mode-transfer finding),
  `v306_coding_convergence_20260707/` (three gated iterations, identical
  flip-sets, the conditional-policy law; audited-and-discarded first harvest
  preserved), `v307_coding_rft_20260707/` (rejection-sampling RFT: 25
  verified frontier solutions, the first gate deploy, three-seed variance
  study separating the mechanistic fix from lottery breakage; invalid
  hyperparameter-mismatched pilot preserved), `v308_fullft_20260708/`
  (full-FT rank ablation: probe 6/held 0.550, rolled back — learns more,
  forgets more, confirmed both directions),
  `v309_legal_threeway_20260709/` (mechanism x domain matrix: full-FT
  1.000 = the saturated exam's ceiling, shared with token-fair in-context
  and the frontier, at zero marginal cost;
  LoRA zero-collateral; flawed frontier v1 preserved).
  Outside the frozen packet.
- Novelty audit and claim boundaries: `v264_novelty_research/`
  (pillar1_instrument.md, pillar2_internalization.md,
  pillar3_memory_poisoning.md) — the must-cite neighbor lists and
  claim-as/do-not-claim guidance this paper's Sections 2, 5, 6, and 7
  follow.
