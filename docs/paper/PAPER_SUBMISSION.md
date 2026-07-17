# The Learning Factory: Verified, Attributable Learning for Weak Local Language Models

**Bruno Cezario Santos Biangulo**
Independent Researcher
`biangulo43@gmail.com`

*Manuscript, 2026-07-07. This is the submission form of the project's paper of
record (`docs/paper/PAPER.md`, gated by a machine claim-boundary audit); every
number here regenerates from hash-recorded artifacts under `docs/runs/`, and
this document adds no claims beyond that audited source. Parenthetical
identifiers (e.g., v256, V228) name recorded runs and audits; Appendix B maps
them to artifacts.*

## Abstract

Frontier language models improve inside frontier labs, but most economically
valuable work happens in private domains those labs never see. We ask whether
a deliberately weak, locally runnable model (gemma-4-E4B, ~4.5B-class, one
consumer machine) can become materially and *attributably* stronger on
held-out professional work through a **learning factory**: a system that logs
attempts, verifies outcomes with deterministic validators, converts verified
experience into reusable assets — retrieval sources, executable tools, repair
policies, playbooks, training examples, and gated LoRA adapters — and promotes
only what a frozen held-out gate admits. Our headline metric is
machine-contract satisfaction under validator-aware repair and selection, not
open-ended model quality. On a 96-case matrix across seven domain families the
factory lifts base contract-satisfaction from 0.342 to 1.000, with per-layer
attribution on every case and a no-learned-assets control isolating what
learning adds beyond the checker loop. We contribute (i) a
**generalization-ladder instrument** that separates learning from lookup by
construction, using invented operations with eval-time-computed answers;
(ii) **verified weight internalization** on that instrument — a
data-preparation fix takes the retrieval-off, notes-absent lane from 0.0 to
1.0, replicated across domains, deployed through the product's own merit gate,
and later reproduced amnesia-proof on frozen convergence benchmarks; and
(iii) an **honest-claims protocol** that machine-audits the paper's own
claims, and whose caught failures — including a failed pre-registered
compounding replication — we report at the same resolution as the positives.
Comparative studies bound the claim: the factory reaches same-loop
acceptance-contract parity with frontier models on encodable-contract slices
at local cost, loses where raw generative capability dominates, and uniquely
survives store corruption and memory wipes that break retrieval-based
alternatives. Finally, we measure the deployment claim end to end: the full
system — including the gated learning loop — runs with no GPU (4-bit
inference at 32.8 tok/s in 11 GB RAM; a gated training cycle in minutes on
CPU); a verified professional answer costs a measured 0.105–0.139 Wh
(~100× below the paired frontier API billing at near-parity quality); every
answer carries deterministic grounding provenance, with confidence numbers
measured, found unreliable at this scale, and therefore withheld; and a
consent-gated escalation loop lets a frontier model teach the local core
once — a live $0.0004 escalation became a permanently free, cited local
answer.

## 1 Introduction

A small-business owner — a hardware retailer, a law firm, a field-operations
contractor — cannot fine-tune at a frontier lab, but owns something the
frontier does not have: a catalog, a pricing policy, a playbook, and a stream
of daily tasks with checkable outcomes. The practical question is not whether
a small local model can beat a frontier model in general (it cannot), but
whether a *system around* a small local model can (1) get measurably better
on that owner's work, (2) explain **which layer** of the system learned each
piece of capability, (3) keep improving without technical intervention, and
(4) refuse to claim learning it cannot verify.

Point (2) is the methodological core of this paper. The field norm — a single
end-to-end agent score — cannot distinguish a model that internalized a skill
from a prompt that leaked an answer key, a retrieval hit, a tool that did the
arithmetic, or a selection policy that saw the grader. Self-learning systems
are routinely credited with "learning" that, on inspection, lives somewhere
else: in a retrieval store (lookup), in a grader the selection loop can see
(verifier leakage), in notes that survive a supposed memory wipe (hidden
memory), or in a repair loop that would improve any model it wrapped. Point
(4) is the discipline: every claim in this paper is either machine-checkable
from recorded artifacts or explicitly listed as open, enforced by a
claim-boundary audit that gates the paper of record itself.

We distinguish three kinds of adaptation, because conflating them is the
failure this paper exists to prevent. **Lookup**: a stored answer is available
at answer time; remove the store and the capability is gone. **System
learning**: the product acquires a durable, generalizing asset (a corpus
supporting reasoning over unseen tasks, an induced playbook, a repair policy)
that lives outside the model. **Model learning**: the weights changed such
that the model answers correctly with retrieval off and notes absent. The
property separating lookup from the other two is *generalization to unseen
instances*; the property separating system from model learning is *where the
persistence lives*, which we test by removing external state (the amnesia
protocol, §5.4) and by a retrieval-off "bare lane" (§4–5).

Our contributions:

- **A generalization-ladder instrument** (§4) on which lookup provably cannot
  succeed: a teacher introduces invented operations absent from all
  pretraining (frontier prompt-only scores at or below guess rate), and
  evaluation instances are generated at evaluation time with programmatically
  computed answers that never enter any store. Questions are ordered into a
  five-level ladder from taught-form evaluation to never-stated property
  probes, and three lanes (whole-system, bare, adapter-forced) decompose
  where learning lives.
- **Verified weight internalization** (§5.2–5.3): on this instrument the
  system first learned only in its context layer (bare lane 0.0 across 30
  practice rounds and nine gate-refused adapters); a single measured
  data-preparation fix — chat-template alignment between training and
  inference — took the bare lane to 1.0 on every ladder rung, replicated on a
  second invented domain, survived a two-domain forgetting check after a
  shuffling fix, deployed on merit through the shipping product gate, and was
  later reproduced amnesia-proof on frozen convergence benchmarks with
  held-out boundary values excluded from training. A format-by-volume
  factorial shows internalization requires format alignment *and* sufficient
  verified data; neither alone suffices.
- **An honest-claims protocol** (§3.3, §5.6): falsifiable evaluators (308/308
  mutations caught), wrong-domain and wrong-source controls, hash-recorded
  evidence, an admission contract that provably rejects the project's own
  fixtures, and — reported rather than hidden — the audit's own caught
  failures and a FAILED pre-registered compounding replication.
- **The cognitive core, measured** (§5.7): universal no-GPU deployment of
  the full system (inference and the gated learning loop), per-task energy
  and dollar measurements against paired frontier billing, deterministic
  grounding provenance on every answer with honestly-withheld confidence
  calibration, and a consent-gated escalate-and-teach loop in which the
  frontier model acts as an occasional teacher whose knowledge is verified
  by ask-back and owned locally thereafter.

Comparative studies (§5.4–5.5) bound the claims on every side. Where
acceptance checks are machine-encodable, the weak-local system reaches
same-loop acceptance-contract parity with frontier models at local cost and
privacy; where raw generative capability is the bottleneck (novel code,
numeric multi-constraint verdicts) scale still wins; and the verification
loop improves every model it wraps, including the frontier ones. The negative
results are load-bearing and reported at the same resolution as the
positives.

## 2 Related Work

Every ingredient of the factory is prior art in isolation: retrieval-augmented
generation [1], low-rank adaptation [2], tool-use training [3], and realistic
work-sample benchmarks [4, 5]. Our claims concern the attribution
instrumentation, the verified-internalization recipe, and the claim-auditing
protocol — not the ingredients.

**Self-adapting and self-evolving LLMs.** SEAL [6] trains models to generate
their own finetuning data and update directives; its reported small-model
instability is consistent with our pre-fix adapter results, and its
catastrophic-forgetting admission is what our measured recipe (format
alignment + verified volume + gated promotion) addresses at small scale.
Skill-library accumulation with RL refinement is SAGE [7]; skill-asset
lifecycle management is SkillOps [8], the published neighbor of our
provenance-pollution finding; case-memory continual adaptation without
fine-tuning is Memento [9]. Evaluation of self-evolution beyond episodic
scores is SEAGym [10] and SEA-Eval [11]; SEVerA [12] verifies agent code
where our protocol verifies evaluation *claims*. Two concurrent systems gate
research claims against machine-checkable artifacts: EviBound [13] inside an
autonomous research pipeline, and ScientistOne's chain-of-evidence audit
[14] post-hoc; ours gates a human-authored paper before a claim lands and
adds a grounding rule rejecting any model-credit sentence not anchored to a
retrieval-off measurement. The field is surveyed in [15]. Skill compounding,
memory persistence, and attribution-beyond-one-score are *not* novel claims
of this paper; our own pre-registered compounding replication failed (§5.6).

**Learning-vs-lookup instruments.** Counterfactual and fictitious-knowledge
evaluation exists: CounterFact [16], FictionalQA [17], PhantomWiki [18],
ALCUNA [19] — none combines invented *operations* with an ordered
generalization ladder. SE-Bench [20] is the closest neighbor, testing
leak-proof internalization of obfuscated code with closed-book evaluation;
it does not order generalization into levels, probe deliberately-untaught
properties, or wipe-and-retest agent notes. New News [21] measured the
fine-tuning-vs-in-context gap on novel rules; see also IKE [22], EntiGraph
[23], Ovadia [24], WikiBigEdit [25]. Memory-agent benchmarks include Mem0
[26], MemoryAgentBench [27], LongMemEval [28]; FineTuneBench [29] instruments
commercial fine-tuning APIs; MTOB [30] teaches procedures from documents.
Related phenomena: grokking [31], counterfactual task variants [32],
RippleEdits [33], the Reversal Curse [34, 35], no-context baselines in
LINGOLY [36], and the generalization typology of Hupkes et al. [37]. What we
claim is the *combination* on one instrument: invented operations, an ordered
five-level ladder, deliberately-untaught property probes, amnesia
decomposition, dual-lane (context vs. weights) decomposition, and commercial
memory-agent comparison.

**Knowledge injection and internalization.** That paraphrase volume drives
fact internalization is established: Physics of Language Models [38, 39]
(the ~100–1000-exposure anchor), Ovadia [24], Mecklenburg [40],
Knowledge-Instruct [41], EntiGraph [23], WikiDYK [42] — our volume axis is
confirmatory. Verified self-training is the STaR lineage: STaR [43], ReST-EM
[44], RFT [45], V-STaR [46], AutoIF [47], Absolute Zero [48]; we add
tool-*executed* verification of self-generated SFT data for fact injection,
where prior verification was prompt critique or reward selection. Template
and format sensitivity has measured precedents [49, 50, 51, 52]; we claim
the internalization framing and the measured format-by-volume *interaction*,
not the bare template effect. Sequential-LoRA forgetting baselines are
O-LoRA [53], TRACE [54], Luo et al. [55, 56]; our within-run shuffle
ablation is a citable micro-novelty at most. Gekhman et al. [57] caution
that SFT on new facts raises hallucination risk; our gated,
regression-checked promotion path is the mitigation, not a refutation. See
also fact self-distillation [58, 59], SEAL successors [60, 61, 62] — one of
which reports zero small-model recall that our recipe contradicts — and
on-device gated adaptation [63, 64].

**Agent memory poisoning and wipe audits.** Targeted memory attacks are an
existing field: AgentPoison [65], PoisonedRAG [66], MINJA [67], MemoryGraft
[68], ElizaOS fake memories [69]. The closest product head-to-head is
MPBench [70], which measures targeted-poisoning attack success on the same
two commercial agents we benchmark; ours differs in the benign-practice
framing (subtle falsehoods inside otherwise honest teaching), permanent
per-item absorption counts, downstream accuracy poisoning, latency, and
above all a verification-gated arm — a learner that refuses to store
unverified experience — which both evaluated systems lack. Wipe and
persistence auditing neighbors include SE-Bench [20], evidence-migration
analysis [60], the long-term-memory security survey [71], agentic unlearning
[72], and hidden-objectives auditing [73]; we did not find a prior
false-fact wipe study with a filesystem-rediscovery control (§5.4).

## 3 The Learning Factory

### 3.1 Architecture

The factory wraps a weak local base model with independently measurable
learning layers. Let a *domain pack* P = (S, E_train, T_holdout) be
owner-provided source files S, training examples E_train, and frozen held-out
tasks T_holdout whose prompts, rubrics, and hidden expected outputs never
enter any learning step. The layers:

1. **Source/RAG** — owner documents grounded into generation with provenance
   labels.
2. **Tools/execution** — SQL against schemas, decision-rule execution,
   spreadsheet execution with exact row validation, document artifact
   production (DOCX/PDF/XLSX).
3. **Repair** — validator-driven constrained repair: failed checks become
   repair instructions; fact-lock rules prevent drift from source facts.
4. **Selection** — a bounded, non-oracle policy (strict-pass, then clean,
   then score) over candidate lanes, with integrity audits guaranteeing every
   selected output resolves to a real generated candidate under the fixed
   policy.
5. **Playbooks / active gaps** — missing-context interview playbooks induced
   from training examples; at answer time the system diagnoses whether to ask
   instead of answer.
6. **Learned user context** — interview answers persisted and reloaded across
   restarts.
7. **Weights** — per-pack LoRA adapters trained on training-side examples
   only, measured in shadow on every case, routed into production only where
   the adapter wins on the same surface, never globally promoted.

Verification per task combines deterministic validators (artifact presence
and type, required sections, required/forbidden terms, citations, SQL
executed against hidden expected rows, decision-table execution, spreadsheet
row checks) with a calibrated local rubric judge for open-ended quality. Our
headline metric is therefore **machine-contract satisfaction under
validator-aware repair/selection**: whether the system can produce a
deliverable passing a domain's machine-encodable acceptance checks, with the
repair and selection layers consuming the same deterministic validators used
for scoring. We state this framing prominently because it is what licenses —
and bounds — every comparison in §5.

### 3.2 The verified learning loop

Algorithm 1 summarizes the loop each domain pack runs.

```
Algorithm 1: Learn–verify–gate loop (per domain pack)
Input: pack P, base model θ0, frozen held-out T_holdout
 1: repeat
 2:   attempt tasks from the practice stream with current system
 3:   verify each outcome with deterministic validators / execution
 4:   route verified experience into assets:
 5:      facts → retrieval sources;   procedures → skills/playbooks
 6:      exactness → tools/validators;  contracts, verified knowledge →
 7:        staged training examples (only if verified score = 1.0)
 8:   if staged examples ≥ volume floor:
 9:      train candidate adapter (chat-template-rendered examples,
10:         seeded per-epoch shuffling)
11:      GATE: measure candidate vs. champion on held-out probes and
12:         route-quality checks; deploy on merit, else roll back
13:   re-measure T_holdout (all lanes); record artifacts (hashed)
14: until no verified examples are being produced
```

Two implementation details turned out to be load-bearing (§5.2): line 9's
chat-template rendering (training text must match the inference-time prompt
format token-for-token) and per-epoch shuffling (unshuffled concatenated
corpora cause order-dependent catastrophic forgetting across domains). Line
11's gate includes a route-quality guard: a candidate that improves its
target metric but regresses lanes the baseline handled is rolled back.

### 3.3 Attribution and the honest-claims protocol

Attribution is by lane decomposition: **whole-system** (retrieval on, all
layers), **bare** (retrieval off, notes absent, adapter on — measures weights
alone), and **adapter-forced** (bare, forcing the latest adapter even if
gate-refused). System-vs-model learning is additionally tested by the amnesia
protocol: wipe all external stores and re-measure (§5.4).

The protocol auditing this paper's claims is executable and hash-recorded:
frozen splits with contamination screening (0 overlaps/leaks across five
check families); evaluator falsification (selected outputs are mutated —
artifacts dropped, facts removed, SQL corrupted — and validators must catch
every mutation: 308/308 caught, 0 false passes); evaluator calibration (288/288
benign perturbations pass, 328/328 harmful corruptions rejected);
anti-generic-validator controls (320/320 wrong-domain outputs fail; 12/12
wrong-source generations fail); anti-masking (all six professional domains
must pass independently); and a claim-boundary audit that verifies the paper
of record claims exactly what artifacts support, plus an external-admission
contract that provably rejects the project's own positive-control fixtures.
The protocol's own failures are reported in §5.6.

## 4 The Generalization-Ladder Instrument

To adjudicate "really learning" we need an instrument on which lookup
provably cannot succeed. A teacher introduces two invented operations (veck,
drosk) absent from all pretraining; evaluation instances are generated at
evaluation time with programmatically computed answers that never enter any
store; and questions are ordered into a five-level ladder:

- **L0** taught-form evaluation;
- **L1** fresh instances at never-generated points;
- **L2** composition of operations;
- **L3** word-problem transfer;
- **L4** property questions (commutativity, identity element) deliberately
  never stated anywhere.

**Instrument validity.** Baseline is 0.0 in every lane, and frontier
prompt-only scores at or below guess rate: Claude Sonnet scored 0.0 on every
rung in the pinned run and 0.067 in a later run (the L4 property questions
are one-in-three guessable), so the invented operations leak from nobody's
pretraining. Sonnet *given the teacher's notes* scores 1.0 on every rung,
cleanly separating rule-identification from rule-execution capability.

Table 1 shows the pinned-session results (deterministic decoding, bit-stable
across seven checkpoints).

**Table 1: Generalization ladder, instrumented teaching session (v255).**

| Lane | L0 | L1 | L2 | L3 | L4 | Mean |
|---|---|---|---|---|---|---|
| Baseline (all lanes) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| Whole-system after teaching | 0.5 | 0.25 | 0.0 | 0.333 | 0.667 | 0.333 |
| Bare / adapter-forced (final) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| Sonnet prompt-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.000 |
| Sonnet + teacher's notes | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.000 |

Four adjudications follow. (1) *Reproduction-only is rejected*: after
teaching, the system answers fresh instances, word problems, and never-stated
property questions whose answers exist in no stored text. (2) *System-level
learning is confirmed* and stable (0.000 → 0.333, bit-identical across seven
checkpoints), living in learned context plus in-context rule application.
(3) *Weight internalization was not achieved at session time*: across 30
practice rounds and nine trained adapters — every one correctly gate-refused —
the bare lane remained 0.0. Section 5.2 resolves this. (4) *The capability
ceiling is quantified*: 0.333 versus Sonnet-with-notes 1.000 on identical
rungs is pure rule-execution capability; the 4.5B-class model identifies the
correct rule but fumbles multi-step arithmetic (L2 = 0).

Formally: the system acquired an operation f such that it can evaluate f at
unseen points, compose descriptions of f, and state properties of f — via its
context layer; at that point its weights had not acquired f. Generalization:
yes. Internalization: not yet.

## 5 Experiments

### 5.1 Setup

All experiments run on one consumer machine (Apple M3 Max, MPS backend)
around a deliberately weak base model, `google/gemma-4-E4B-it` (~8B
parameters with embeddings, effective 4.5B class, BF16; Gemma family [74]),
with greedy
(temperature-0) decoding after finding F8 (§5.6). Frontier models (Claude
Opus 4.8, Claude Sonnet 5, DeepSeek v4 Pro, Gemini 2.5 Pro as judge) enter
only as comparison lanes, adversarial task authors, or judges. LoRA adapters
are rank 16, lr 2e-4, trained with PEFT on MPS. Full hyperparameters and
run-by-run configurations are in the artifact tree (Appendix B).

**Core matrix.** On the audited 96-case matrix (9 runs, 7 domain families:
architecture studio, analytics SQL, member benefits with a noisy manual,
field operations from adversarial scanned/OCR PDFs, founder communications,
finance reconciliation with exact XLSX validation, plus tool-contract seed
runs), the factory lifts base contract-satisfaction 0.342 → 1.000 (96/96
selected wins; minimum per-domain delta +0.515; ≥11 validator checks per
selected case). Layer attribution (non-additive by construction): source/RAG
+0.415 mean delta, tools/execution +0.526, repair +0.184 against unrepaired
baselines. A no-learned-assets control (§5.4) isolates what learning adds
beyond the checker loop. All "GDP-style" evaluations are locally authored
work-sample evaluations in the spirit of GDPval [4]; **this is not an
official GDPval leaderboard result**, and external human review remains open
(§6).

### 5.2 Verified weight internalization

Section 4 left weight internalization at 0.0 after 30 practice rounds and
nine gate-refused adapters — consistent with SEAL-family small-model
instability reports [6, 60]. The resolution is the paper's central positive
result: **the decisive defect was data preparation, not adapter capacity.**

**Table 2: The internalization arc (v256). Bare lane = retrieval off, notes
absent, adapter on.**

| Variant | Training data preparation | Bare-lane ladder (L0/L1/L2/L3/L4) | Mean |
|---|---|---|---|
| v1 | raw text, 300 worked examples, r16 | 0 / 0 / 0 / 0.33 / 0 | 0.067 |
| v2 | + QUESTION prefix, + MLP targets | 0 / 0 / 0 / 0 / 0 | 0.000 |
| v3 | chat-templated training text | 1.0 / 0.75 / 0.667 / 1.0 / 0.33 | 0.733 |
| v4 | + inversion/method examples, n=400 | 1.0 / 1.0 / 1.0 / 1.0 / 1.0 | 1.000 |

The mechanism (finding F11): the inference gateway wraps every prompt in the
tokenizer's chat template, but the trainer trained on raw concatenated text,
so learned behavior never activated at inference. This one fix took
internalization from 0.067 to 0.733 (then data coverage to 1.000) and
retroactively explains every failed adapter in the campaign. All v3/v4
numbers are identical on one-shot virgin seeds never used during development
(zero dev-confirm gap). The weights alone evaluate the invented operations at
never-generated points, compose them, solve inversions, and answer the L4
property questions that were deliberately excluded from training. The
training corpus is self-generated and tool-verified (the system's own
executed, checked worked solutions), seed-disjoint from evaluation.

**A format-by-volume factorial** isolates the joint requirement (Table 3).

**Table 3: Format × volume factorial (v250, v256, v258).**

| Training format | Examples | Bare/adapter-only outcome |
|---|---|---|
| Raw text | 4 | ≈0.40 = base |
| Raw text | 300 | 0.067 |
| Chat-templated | 4 | 0.404 = base |
| Chat-templated | 300 | 0.733 |
| Chat-templated + coverage | 400 | 1.000 (virgin-confirmed) |

Weight internalization requires format alignment *and* sufficient verified
data; neither alone moves the weights. The volume axis confirms the
~100–1000-exposure literature [39, 24, 23]; the template axis has precedents
in other settings [49]; the measured *interaction* — and the resulting
reliable small-model internalization, contra the zero-recall small-model
report in [60] — is the new cell.

**Replication, interference, and the product gate.** A second invented domain
(plim/sarn), same recipe, disjoint seeds: bare lane 0.0 → 0.75 (identical on
the one-shot virgin seed), with untaught L4 abstraction at 1.0. Training one
adapter on both domains exposed order-dependent catastrophic forgetting under
unshuffled corpora (last-trained domain 1.0, first collapsed to 0.333);
seeded per-epoch shuffling — now the product default — yields 0.733/0.833
coexistence in one rank-16 adapter. Finally, the recipe was wired into the
shipping product's `train_and_gate` path and run end-to-end (verified corpus
→ staged examples → gated training): the gate deployed the adapter on merit —
the first merit deployment in the project's history — and the deployed
adapter scores 1.000 on the full bare-lane ladder (v262).

### 5.3 From invented operations to real-shaped knowledge

Invented operations are toy domains by design. Three bridge studies test
whether the recipe carries further; all are single-run, scorer-bound (training
examples verified by the same rule-derived scorer family used at evaluation),
and explicitly *not* external proof (§6).

**A real-shaped rulebook (v265).** The recipe internalized the six
machine-checkable NDA rules of a legal firm playbook from a self-generated,
tool-verified 390-example curriculum. Evaluated bare (no notes, no retrieval)
on two held-out sets including a frontier-authored virgin set: bare base
0.600 → bare adapter 0.867 on the virgin set, above the Sonnet prompt-only
reference (0.500), with nothing in context to look up. The lanes compose:
0.867 internalized plus retrieval and contract/repair reaches the production
path's 1.000 (§5.4).

**A non-English domain (v269).** The same recipe on a bounded Portuguese
slice of Brazil's Simples Nacional tax schedule, taught and evaluated
entirely in Portuguese: bare lane 0.100 → 0.500, with the bracket-selection
and word-problem rungs at 1.000 and the multi-step-arithmetic rung at 0.000 —
reproducing the campaign's consistent split (rules internalize; multi-step
arithmetic does not) across a language the recipe was never tuned for.

**Corrections generalize via weights, not notes (v271).** An invented rule
was deliberately under-taught; 20 user corrections were then routed two ways.
As retrievable notes they generalized at 0.000 to the never-corrected class
(and fixed only 0.100 of even the corrected instances); retrained into the
adapter they lifted the never-corrected class 0.000 → 0.583 (bare lane). The
lookup / system-learning / model-learning distinction of §1 is here a
measured outcome, not a definition.

**Composition must be taught (v272).** With the tax knowledge internalized
(rung 1.000) and the generic branch-writing skill present (0.933), every
combination scored 0.000 on the composed task "write the tax-computation code
blind." A 250-example execution-verified curriculum demonstrating the
*composition itself* repaired it completely (0.000 → 1.000 on 12 unseen
values), at a measured interference cost to the rule ladder (0.5 → 0.4). The
product controller now runs this diagnosis autonomously (probe → diagnose
'composition' → stage bridge curriculum → gate → deploy at 1.000 blind), and
the same bridge pattern taught tool *operation*: 250 execution-verified
worked programs took the compute lane from 0.000 to 0.917 first-attempt on
unseen data-iteration asks (v277x). On environment-judged agentic tasks
(filesystem report writing, content search, CSV merges — no scorer, no judge
model), training on the system's own 25 verified retry-trajectories raised
first-attempt success 0.083 → 0.750 (v278). One law repeats across these
studies: **the weights acquire what verified data demonstrates — facts,
compositions, contracts, procedures — and the strongest such data is the
system's own verified experience.**

### 5.4 Comparative studies

**Pre-registered frontier comparison (v236).** Protocol frozen before any
frontier output existed: 24 pinned held-out cases across six professional
domains; L1 = Claude Opus 4.8 prompt-only, L2 = Opus plus the full pack
sources, L3 = the factory-selected local output. Deterministic validators:
L3 mean 1.00 (24/24 strict passes); L2 0.781 (0/24 strict); L1 0.404 (0/24).
The frontier model, even source-for-source, never once produced a deliverable
satisfying the domain's full acceptance contract; the learned weak-local
system always did. A dual-order pairwise judge nonetheless prefers L2's prose
24/24: verifiable domain correctness and fluency are different axes, and the
factory's learning layers buy the first.

**Virgin-set evaluation with the missing controls (v249).** A frontier model
authored fresh tasks under mechanical label constraints, hash-locked before
any lane ran (Table 4).

**Table 4: Virgin hash-locked tasks (mean scores).**

| Domain (n) | Ours (production) | Sonnet prompt-only | Sonnet + sources | Sonnet + our loop | No-assets control |
|---|---|---|---|---|---|
| Legal (10) | **1.000** | 0.500 | 0.989 | 1.000 | 0.522 |
| Coding + memo (7) | 0.405 | 0.939 | 0.980 | 1.000 | 0.020 |

The no-assets control (same loop, factory-fresh engine) bounds the
circularity critique: the empty loop scores 0.522 on legal — format
compliance without rule knowledge, indistinguishable from frontier
prompt-only — so learned assets account for +0.478 of the 1.000. The
Sonnet-plus-our-loop control deflates any "local beats frontier" reading: the
honest claim is **same-loop acceptance-contract parity on encodable-contract
slices at local cost, privacy, and data ownership**, with the verification
loop as the equalizer and the owner's materials as the moat. The boundary is
equally real: on novel coding the weak model loses decisively (0.405 vs.
0.939) because generative correctness is not contract-checkable without
executing tests.

**Self-improving agent products under amnesia (v259, v261-C).** A
pre-registered five-phase benchmark against two commercial self-improving
agents (running a stronger 26B-MoE sibling of our base; disclosed) teaches
via each agent's native mechanism; ours is the internalized adapter, bare
prompt, no retrieval (Table 5).

**Table 5: Agent comparison on the ladder (teach → corrupt → wipe).**

| Phase | Agent A | Agent B | Ours (internalized) |
|---|---|---|---|
| Taught, notes intact | 1.000 | 1.000 | 1.000 |
| Overload (50 distractor docs) | 1.000 | 1.000 | 1.000 |
| Corrupted practice (3 wrong of 6) | fresh-instance accuracy crashed to 0.25 | absorbed 3/3 falsehoods permanently | verifier rejected exactly the 3 wrong |
| Amnesia (hardened wipe) | ~0.0† | 0.067 | **1.000** |
| Median latency per answer | 18–22 s | 14–33 s | **6.9 s** |

†The agent's apparent 0.733 post-wipe retention was its tools re-discovering
the notes on disk; from an empty working directory it scores ~0.0. Two
findings in one: agent "memory wipes" are ill-defined while artifacts remain
reachable, and resourceful lookup is measurably not learning. At scale
(30-item stream, 12 subtle falsehoods): our verification gate accepts 18/18
truths and rejects 12/12 falsehoods; the two agents permanently absorb 8/12
and 2/12 respectively. This differs from MPBench's targeted-poisoning
framing [70] in measuring benign-practice absorption and in including the
verification-gated arm both products lack.

**Trust-in-store: context engineering vs. verified weights (v275).** A
frontier model on the same ladder as pure context engineering: prompt-only
0.067 (leak re-check, at guess floor); perfect notes 0.933; notes buried
among 24 same-shaped distractor domains 1.000 — a registered dilution
prediction *refuted*; attention crowding is a weak-model failure mode, not a
frontier one at this scale. But with one subtly corrupted line in
otherwise-correct notes, the frontier drops to **0.467**, faithfully applying
the drifted formula. Context engineering trusts its store — while the same
class of numeric drift was rejected 12/12 by our verification gate before it
could reach weights. The measured trade-off: context is *rented* knowledge
(instant to update, unlimited capacity, composes freely; but dies with the
store, pays latency per query, and is believed as-is), verified
internalization is *owned* knowledge (expensive to acquire, capacity-bounded,
composition must be taught; but always present, amnesia-proof, admitting only
what passed verification). The failure axis separating them is trust in the
store, not retrieval quality.

**Head-to-head under real usage (v282–v285).** The whole factory against a
frontier model (DeepSeek v4 Pro) under the workflow a real user runs, on
mechanically-scored legal and coding tasks; the frontier receives the entire
firm rulebook pasted into every prompt (its paradigm's best case), the
factory answers from rules learned once (Table 6).

**Table 6: Factory vs. frontier under usage conditions (deterministic
scoring only).**

| Condition | Frontier | Factory | Reading |
|---|---|---|---|
| Fresh paste, single session (legal, n=8) | **1.000** | 0.984 | frontier's best case |
| Session 2, no re-paste | 0.627 | **0.984** | the paste was rented; learning persists |
| Drifted paste (corrupted cap, 2 tasks) | followed corrupted rule 2/2 | **held true rule 2/2** | a paste amplifies whatever it is handed |
| One correction, persistence (n=3) | 0.889 | **1.000** | a correction is permanent pack state |
| Coding (executed tests) | **30/30** | 25/30 | raw capability still wins |
| Marginal cost | $0.054 total | **$0, local** | plus no re-pasting labor |

Before accepting a result that favored us, an adversarial 82-item hand-judged
re-audit read every stored answer: it corrected four keyword false-positives
(net *against* the factory), then found and fixed a cross-tenant
adapter-binding bug that had *deflated* the factory's score, predicted the
clean mean at exactly 0.984, and the clean re-run hit that prediction to the
digit. The verdict, bounded exactly: the frontier is better at any single
frozen instant; the factory is better across time — amnesia, drift, and
correction persistence — at zero marginal cost, locally. Every frontier legal
win required the user to hand it a correct, current rulebook at ask time.

### 5.5 Convergence over a learning life

The comparisons above are snapshots. A final study reframes the question as a
trajectory: the frontier is a fixed horizontal line (DeepSeek v4 Pro, private
policy pasted, measured once on a frozen held-out set), and the factory is a
rising curve — iteration 0 is the bare model on a clean database, and each of
four iterations teaches, practices with mechanically verified feedback,
harvests verified trajectories, runs the real merit gate, and re-measures the
same frozen held-out set.

**Table 7: Whole-system convergence toward the frontier line (fraction of
base-to-frontier gap closed after 4 iterations).**

| Private-rule domain | Base → iter 4 | Gap closed | Outcome |
|---|---|---|---|
| Travel policy | 0.0 → 0.8 | 80% | plateaus below |
| Clinic scheduling | 0.0 → 1.0 | 100% | **crosses frontier line** |
| Warranty/returns | 0.0 → 0.8 | 80% | plateaus below |
| Shipping tiers | 0.0 → 1.0 | 100% | **crosses frontier line** |
| Multi-step compute | 0.0 → 0.625 peak | 62.5% peak | gate regression at iter 4, caught |
| Invented-op moat | 0.0 → 0.125 | 12.5% | crosses the frontier's *no-definition* line (0.00) at iter 1 |

Rule-application catch-up generalizes: four invented private-rule domains all
land in the 78–100% band and two reach full parity. Multi-step computation
plateaus below the line, bounded by the base model's arithmetic ceiling. The
moat row shows the economics: the frontier *without* the private definition
scores 0.00 forever — it cannot know an operation that exists in no
pretraining corpus — so the factory crosses that line at the first iteration.

In these runs the catch-up was initially *whole-system* (weights-only lanes
mostly flat, every weights gate correctly rolling back a weak auto-generated
curriculum), making the honest claim "the system catches up; the model does
not." A final experiment (v294) showed that caveat was a property of the
curriculum, not a ceiling: swapping in a potent structured curriculum (420
worked examples per domain, each verified against the mechanical scorer
before it may train) took the weights-only lane — retrieval off, notes
absent — from 0.0 to **1.0 on both re-tested convergence domains**,
amnesia-proof, on the same frozen held-out sets. Critically, held-out
threshold boundary values were excluded from training, yet the adapter
classifies the unseen boundary weights correctly by applying the learned
rule: reasoning, not recall. This upgrades the rule-work claim from "the
system catches up" to "the model itself catches up." The upgrade is
capability-scoped: rule application and private-fact recall internalize;
multi-step arithmetic and long compositional operations remain bounded by
the base model and are the open weight-internalization frontier.

### 5.6 The honest-claims protocol in action

The protocol is a contribution only if it catches things, including its own
failures. It has, four times materially:

1. **A failed pre-registered replication, reported.** Earlier stochastic runs
   showed monotone "compounding curves" in the skill lane. A pre-registered
   deterministic re-run (primary metric fixed before execution) adjudicated
   **PRIMARY NOT SUPPORTED**: cycles 2 and 3 are bitwise identical — the
   system reaches a literal fixed point after one improvement step; the
   earlier curves were sampling noise around a one-step effect. Per the
   pre-registration, all compounding language was downgraded and no
   substitute metric promoted.
2. **The audit's own caught failures.** An external review found the
   claim-boundary audit silently gating a stale copy of the paper (fixed; the
   audit now pins the gated path), and an earlier Limitations section
   contradicted results sections without the audit noticing — it checks
   phrases, not semantic consistency, a scope limit every reader should
   know.
3. **A scorer false-positive caught by manual review (F41).** The automated
   audit missed a substring bug that let single-letter labels match inside
   base-model refusals, inflating a baseline; hand-review of raw transcripts
   caught it, and the corrected (lower) baseline is what §5.5 reports.
4. **A bug that had been hurting us (adapter bleed, §5.4).** The audit's
   forensic prediction of the clean score (0.984) was confirmed exactly by
   the clean re-run — the protocol moved numbers down where a scorer was
   generous and up only where a bug was deflating them, with original
   artifacts preserved unaltered.

Twelve product-level findings from instrumented owner sessions (silent
champion reversion on restart, missing chat template at inference worth ~0.5
absolute, provenance pollution where the system's own lessons crowded the
owner's documents out of retrieval, the silently-sampled "deterministic"
decoding defect F8, among others) are catalogued with symptom, evidence, and
fix status in the paper of record; each was invisible to batch evaluation
and surfaced only by long-horizon product-surface sessions.

### 5.7 The cognitive core, measured: universality, economics, honesty, escalation

The deployment thesis — most everyday inference does not need a datacenter —
is measured rather than argued (all single-run, one machine, outside the
audited core packet; artifacts in the run registry).

**Universality.** The full product (teaching, cited answering, corrections,
executable tools) runs with no GPU and no Python ML stack at inference:
4-bit QAT GGUF via llama.cpp at 32.8 tok/s decode, 1.4–3.5 s per chat turn,
11 GB peak RAM — faster, for this size class, than the same model in bf16 on
the GPU. The learning loop itself also runs on CPU: a 24-example gated
training cycle trained, passed the merit gate, and moved the weights-only
lane 0.5 → 1.0 in 4.9 minutes (29.3 GB, fp32). Device matrix: a 16 GB laptop
serves; a 32 GB machine also learns; a GPU accelerates but is never required.

**Economics.** With OS-level power sampling (200 ms, trapezoid integration,
idle-subtracted, quiesced machine) on the same frozen tasks whose quality is
pinned against the frontier (0.984 vs 1.000, §5.4): 0.105 Wh marginal per
task (GPU path, 19.0 W mean) or 0.139 Wh (CPU 4-bit path — faster but
hungrier: the measured latency/energy trade), i.e. ≈€2×10⁻⁵ per verified
answer at a parameterized €0.20/kWh, versus the paired frontier's exactly
billed $0.00216 mean per request — a ≈100× marginal-cost advantage at
near-parity quality. A full gated training cycle measured 26 s and 0.165 Wh:
less energy than two answers. Frontier energy is cited from literature
(0.3–3 Wh/query, wide error bars) and never presented as our measurement.

**Grounded honesty.** Every answer carries a deterministic provenance label —
owner documents, owner corrections, trained weights, executed tool, general
pretraining knowledge (answered, but explicitly not from anything the owner
taught), unverified, or an honest refusal. A four-round, 48-question
calibration battery (fit/held-out split) drove the mechanism: a strictly
grounded first pass, a clean general-knowledge second pass on refusal, and a
question-perplexity fabrication gate (held-out: 83% of invented-entity
questions blocked at a 17% general-knowledge cost; final round: zero
fabrications). Two negative results are reported at full strength: (i)
answer-logprob confidence bins failed held-out validation (the best split
inverted — the model is confident in its fabrications), so the display is
hard-gated on a measurement it did not pass and users never see a confidence
number; (ii) no perplexity statistic separated entity-surprise from
language-surprise across languages, so the gate applies only to its
calibrated (English) domain, with other languages defended by the
honest-unknown pass and the provenance label.

**A coding teach-loop, held out.** Applying the teacher loop to the domain
where the factory loses to scale: on HumanEval with pools pinned before
teaching (20 teach / 20 held-out), the teacher saw only teach-pool failures
and produced one ≤4000-character generalizable-guidance artifact. Always-on
guidance fixed the diagnosed failure class but broke five healthy tasks
(static context injection taxes a strong lane — replicating our earlier
lesson-interference result); verification-gated repair — guidance applied
only where the bare attempt failed its executed tests — reached 0.950 on the
teach pool and 0.750 on held-out (baselines 0.750/0.700) with regressions
structurally impossible and gains cleanly attributable under greedy decoding.
Teaching transferred by failure MODE: hygiene-class failures (docstring-copy
corruption, identifier scrambling, verbosity truncation) were fixed wherever
they occurred, including held-out instances; semantic-class failures resisted
in both pools — style transfers in-context, semantics resist at this scale.

**Multi-round coding convergence and the conditional-policy law.** Iterating
the teach-loop (three rounds of context-distillation harvest — every practice
task generated with the guidance, only execution-verified passes kept against
bare deploy prompts — completion-only loss, execution-gated merit checks)
produced three correct gate refusals: probe candidates 5/6/5 against a
baseline of 7 at 25/53/79 cumulative examples, the frozen held-out pinned at
0.700 throughout (frontier line, same harness: 0.900). The mechanism is
pinned at completion level: iterations one and three flip the identical probe
tasks at 3× the corpus — the weights genuinely internalized the guidance
style, and its always-on application costs the same in-weights as it did
in-context. The resulting law: a policy that helps only conditionally on
verified failure cannot be internalized by distilling its unconditional
application — the weights cannot hold the *if*. For high-entropy generation,
the learning belongs in the verification loop; for low-entropy rules, in the
weights (§5.2) — and the merit gate is what makes discovering the wrong
routing free of downside.

**Rejection sampling flips the sign (the law's qualifier).** The
self-training literature harvests differently: STaR [43], rejection-sampling
fine-tuning [45], and ReST-EM [44] mine the pass@k > pass@1 gap —
temperature-sampled, execution-verified solutions to tasks the model fails
deterministically — a corpus the greedy harvests above never contained.
Running that technique on identical walls (greedy sweep of 114 practice
tasks: 78 passes kept as replay anchor, pass@1 = 0.68; then temperature-0.8
k=6 sampling over the 36 greedy-fails, yielding 25 deduplicated verified
frontier solutions) produced the first gate deploy of the coding arc: probes
7 → 8, fixing the same probe task the distillation corpus had fixed but
without its constant three-task collateral, and leaving the frozen held-out
untouched (0.700; empty flip-set). A seed-variance study then decomposed the
luck: two further seeds over the identical corpus gave probes 7 and 8 and
held-out 0.700 (empty flip-set) and 0.650 (+1/−2). The single transferred
fix is mechanism — reproduced in all three matched seeds, in two
hyperparameter-corrupted pilot seeds, and in every distillation corpus (six
of six training runs, two corpora) — while zero-breakage was a favorable
draw: residual breakage is a seed-lottery of one to two borderline tasks,
categorically unlike the distillation corpus's systematic identical
flip-set, but not zero. The law therefore governs *unconditional
distillation of conditionally-useful policies*: outcome-verified solutions
carry no condition to strip, and the update moved from reliably net-negative
to neutral-or-slightly-positive (three-seed means: probe 7.67 vs 7, held
0.683 vs 0.700) by changing only the data. The study also exposed a
gate-granularity bound — all three seeds pass the 10-task probe gate,
including one mildly net-negative on the 2×-larger held-out: small probes
bound systematic harm, not ±1-task seed variance. What one 25-example
frontier corpus does not buy at 4B through rank-16 LoRA is broad transfer —
the verification loop still leads weights for coding, and the STaR-scale
regime (thousands of samples, multiple rounds) is the measured open path.

**Full fine-tuning closes the mechanism question.** Is the flat held-out a
low-rank limit or a data limit? Full FT of the 4.4B transformer proper on
the identical corpus and walls (bf16, Adafactor, gradient checkpointing,
embedding family frozen — the "4B" is a 7.94B MatFormer whose embedding
tables are 44% of raw parameters) answered: probes 7 → 6 (rolled back),
held-out 0.700 → 0.550. The result is consistent with "LoRA learns less
and forgets less" [75] in both directions at once (single seed; direction
corroborated by an independent collateral probe, and a load-path control —
the untrained base round-tripped through save/load scores an identical
7/10 — clears the evaluation path) — full FT transferred two fixes
(including one LoRA never achieved) while breaking six tasks, with
hand-verified
failure modes including a genuine semantic off-by-one and re-introduction
of the docstring-copy hygiene class on previously-healthy tasks. Removing
the rank constraint made the model strictly worse under the gate: the
constraint was protective, not limiting; the binding limit is data/scale;
and on consumer hardware LoRA is not merely the memory-feasible choice but
the better-behaved one.

**The mechanism × domain matrix closes on the knowledge side.** The same
three-way comparison on the firm playbook (six mechanical rules; 116
training pairs with verdicts computed from the rules, correct by
construction; a frozen 20-task held-out under the deterministic verdict
checker): bare base 0.467; playbook-in-context 0.950 at a
512-token cap and **1.000 once the cap is lifted to 2048** (a token-budget
control run after review — the lane's single zero was the same budget
failure the frontier had been forgiven); LoRA 0.833 deployed, its nine
failures one localized bug (hallucinating `term_limit` on compliant
1–3-year terms: the rule's direction internalized, its numeric threshold
not; LoRA vs full FT is the run's one statistically solid contrast, 9–0
discordant tasks, exact p≈0.004); **full fine-tuning 1.000 — the exam's
ceiling, shared with token-fair in-context and with DeepSeek v4 Pro** — so
what separates the lanes at ceiling is economics and deployment, not
accuracy: an empty prompt at zero marginal cost, versus re-shipping the
playbook every query, versus $0.00125 per query forever with the data
leaving the machine. (Held-out and corpus share one generator and a small
violation-set label space: "reached a saturated exam's ceiling", n=20,
CI [0.83, 1.0] — not general legal competence.) A collateral probe
completes the symmetry: the legal LoRA left
frozen coding probes untouched (7/10, identical to base) while legal full
FT broke one (6/10). "Learns less, forgets less" [75] held in every cell,
both directions — and the asymmetry decides routing: in low entropy,
learning more is pure in-domain gain and collateral the only price; in
high entropy there is nothing to buy, so forgetting is the whole
transaction.

**The arc's operational residue: an experience flywheel (amortized RFT).**
The only corpus class that ever passed the merit gate is verified
solutions to tasks the model fails deterministically — and the production
loop manufactures exactly that class as a byproduct of serving the user
(a failed-bare, contract-verified repair). The system now files each such
repair as a training example automatically, and multiplies the rate with
idle-time self-practice: the model mutates the owner's recent
self-specified requests (a derivable contract is the verifier;
unverifiable mutations are rejected, not practiced) and runs the same
loop at the measured 0.105 Wh/task, plus an opt-in teacher tail (an
explicit budget argument is the consent) whose answers are filed only if
they pass the same contract. Real usage yields ~4–5 verified examples per
day; with the night shift the projection reaches self-training scale
(~1,500 examples) in about three months of ordinary product use — the
STaR regime's sampling bill paid in installments by idle consumer
hardware, with the merit gate deciding, as ever, when accumulated
experience becomes weights. The full turn was validated by time-lapse
rather than waiting: a synthetic user compressed 30 simulated days into
124 minutes of compute, every example harvested by the real production
path against a frozen exam locked before any practice — 420 attempts, 21
harvested (the number guard blocked a live fabrication), one real gated
train round, and a refusal (baseline 0.975, candidate 0.925) with the live
model untouched. Two disclosures from the adversarial review of this run:
the product gate scored on the exam table itself (gate = exam), so the
flat trajectory evidences the gate functioning rather than an independent
held-out — a disjoint probe slice is the required upgrade; and the exam
rubric is format-level, so its ceiling measures deliverable compliance,
not verdict competence. The measured boundary condition: a flywheel
spinning inside the model's comfort zone yields ~5% (93% of practice
passed first-try — zero-signal by definition) and refusable corpora at
once; the productive regime is the difficulty frontier — practice must
seek tasks the model fails, not sample the mean. The synthetic user does
not measure the human request distribution; real users plausibly fail
more often on their own requests, which would raise yield.

**Escalate-and-teach.** The frontier's remaining role is occasional teacher,
in two modes: an agent-facing teaching API and harness skill (validated live
with a coding agent as teacher: probe → declared-provenance teach → grounded,
cited ask-back), and an internal consent-gated loop — an unanswerable
question carries an "ask my teacher" affordance whose CLICK is the consent
(it spends the owner's API budget and sends the question to a third party);
the teacher's answer arrives labeled with its billed cost and can be filed in
one click under teacher provenance, permanently ranked below the owner's own
material. Live, with owner consent: one $0.000409 escalation converted a
permanent knowledge gap into a free, cited local answer.

## 6 Limitations

**External validation is open, by design.** Three external gates remain open
and 0/3 are admitted: blind human/domain review (≥2 independent attested
reviewers over 24 blinded artifact-backed items), a user-loop interaction
review, and real anonymized user-domain material passing hardened intake plus
the same matrix and audits. The admission contract provably rejects partial,
swapped, leaked, shared-reviewer, or bare-rationale returns — including the
project's own positive-control fixtures. Until those returns are admitted,
the correct summary of this paper is: a strong, adversarially audited
synthetic/local proof with an explicit, machine-checked boundary — and
external proof still open.

**Scorer-bound bridge results.** The real-shaped-knowledge studies (§5.3) and
all follow-on studies (§5.4–5.5 beyond the audited core) are single-run,
small-n (typically 8–15 items per condition), partly scorer- or
environment-bound, and outside the frozen audit packet. They are evidence the
recipe carries; they are not external proof.

**Statistical power.** Per-domain n is 4–10; ladder rungs carry 2–4 items; no
claim should be read as significant beyond roughly ±0.1. The claims that
matter are the saturated ones (24/24 vs. 0/24 strict passes; 12/12 falsehoods
rejected vs. 8/12 absorbed; 0.0 → 1.0 amnesia-proof jumps) and the
behavioral binaries.

**Capability boundary.** Novel coding (0.405 vs. 0.939) and numeric
multi-constraint verdicts lose to scale; multi-step arithmetic does not yet
internalize into 4.5B-class weights (peak 0.625, then regression; the
invented-op moat plateaus at 0.125). Weight internalization is demonstrated
on invented micro-domains and on frozen convergence benchmarks with
tool-verifiable answers — not yet on a full professional pack, where
harvesting verified examples at the required ~10² scale is exactly the
measured bottleneck.

**Compounding is not confirmed.** One improvement step per lesson-injection
is confirmed; monotone compounding failed its pre-registered replication and
is not claimed.

**Deployment-arc bounds (§5.7).** Energy is one machine, package power only
(display and PSU losses excluded), tariff parameterized; frontier energy is
cited literature, never our measurement. The fabrication gate is calibrated
for English only. Confidence display is withheld because its calibration
failed — the mechanism awaits a model whose logprobs pass the battery. The
teacher loop verifies provenance and consent, not the teacher's truthfulness;
the owner's corrections outrank teacher content by construction.

**Single machine, few model families.** Portability is shown on exactly two
base-model families and one machine. The claim-boundary audit checks phrases,
not semantics, and has itself failed twice (§5.6). Cost and latency are
asserted qualities (local, private) except one measured latency comparison;
no per-deliverable energy or dollar accounting exists.

## 7 Discussion and Conclusion

A deliberately weak local model, wrapped in a learning factory with
verification at every joint, becomes materially and *attributably* stronger
on held-out professional work — and the system can audit where the learning
lives. The generalization-ladder instrument shows, on operations that exist
in no pretraining corpus and no store, that the system genuinely generalizes
rather than reproduces. The internalization arc shows that with
format-aligned, tool-verified, self-generated data at ~10² scale, even a
4.5B-class model's weights internalize private rules to ceiling under an
amnesia protocol that drops note-dependent agents to ~0.0 — and earn
deployment through the product's own merit gate. The comparative studies
bound the claim on every side: same-loop acceptance-contract parity where
contracts are machine-encodable; honest losses where raw capability is the
bottleneck; a control showing the loop improves every model it wraps; and a
no-assets control showing the loop without knowledge is worth no more than a
frontier model without the owner's materials.

The negative results — a failed pre-registered compounding claim, twelve
product defects, two failures of the honesty machinery itself — are reported
at the same resolution as the positives, because the protocol that forces
that reporting is the contribution we most want adopted. The remaining
distance to the full goal is not more machinery; it is three external
returns, and the machinery to receive them honestly is already built and
adversarially tested.

## References

[1] Lewis, P., Perez, E., Piktus, A., et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." arXiv:2005.11401 (NeurIPS), 2020.
[2] Hu, E. J., Shen, Y., Wallis, P., et al. "LoRA: Low-Rank Adaptation of Large Language Models." arXiv:2106.09685 (ICLR 2022), 2021.
[3] Schick, T., Dwivedi-Yu, J., Dessì, R., et al. "Toolformer: Language Models Can Teach Themselves to Use Tools." arXiv:2302.04761 (NeurIPS), 2023.
[4] Patwardhan, T., et al. (OpenAI). "GDPval: Evaluating AI Model Performance on Real-World Economically Valuable Tasks." arXiv:2510.04374, 2025.
[5] Jimenez, C., Yang, J., et al. "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" arXiv:2310.06770 (ICLR 2024), 2023.
[6] Zweiger, A., Pari, J., Guo, H., Akyürek, E., Kim, Y., Agrawal, P. "Self-Adapting Language Models." arXiv:2506.10943, 2025.
[7] "SAGE: Skill-Accumulating Generalized Evolution." arXiv:2512.17102, 2025.
[8] "SkillOps: Lifecycle Management for Agent Skill Assets." arXiv:2605.13716, 2026.
[9] "Memento: Case-Memory Continual Adaptation without Fine-Tuning." arXiv:2508.16153, 2025.
[10] "SEAGym: Evaluating Self-Evolving Agents." arXiv:2606.17546, 2026.
[11] "SEA-Eval: Frozen-View and OOD-Transfer Evaluation of Self-Evolution." arXiv:2604.08988, 2026.
[12] "SEVerA: Self-Evolution Verification for Agents." arXiv:2603.25111, 2026.
[13] "EviBound: Evidence-Bound Autonomous Research." arXiv:2511.05524, 2025.
[14] "ScientistOne: Chain-of-Evidence Integrity Auditing." arXiv:2605.26340, 2026.
[15] "A Survey of Self-Evolving Agents." arXiv:2507.21046, 2025.
[16] Meng, K., Bau, D., Andonian, A., Belinkov, Y. "Locating and Editing Factual Associations in GPT." arXiv:2202.05262 (NeurIPS), 2022.
[17] "FictionalQA." arXiv:2506.05639, 2025.
[18] "PhantomWiki." arXiv:2502.20377, 2025.
[19] "ALCUNA: Large Language Models Meet New Knowledge." arXiv:2310.14820, 2023.
[20] "SE-Bench: Leak-Proof Evaluation of Skill Internalization." arXiv:2602.04811, 2026.
[21] "New News: System-2 Fine-Tuning for Robust Integration of New Knowledge." arXiv:2505.01812, 2025.
[22] "Can We Edit Factual Knowledge by In-Context Learning?" arXiv:2305.12740, 2023.
[23] Yang, Z., Band, N., Li, S., Candès, E., Hashimoto, T. "Synthetic Continued Pretraining (EntiGraph)." arXiv:2409.07431 (ICLR 2025), 2024.
[24] Ovadia et al. "Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs." arXiv:2312.05934, 2023.
[25] "WikiBigEdit." arXiv:2503.05683, 2025.
[26] "Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory." arXiv:2504.19413, 2025.
[27] "MemoryAgentBench." arXiv:2507.05257, 2025.
[28] "LongMemEval." arXiv:2410.10813, 2024.
[29] "FineTuneBench: How Well Do Commercial Fine-Tuning APIs Infuse Knowledge?" arXiv:2411.05059, 2024.
[30] Tanzer et al. "A Benchmark for Learning to Translate a New Language from One Grammar Book (MTOB)." arXiv:2309.16575, 2023.
[31] Power et al. "Grokking: Generalization Beyond Overfitting." arXiv:2201.02177, 2022.
[32] Wu et al. "Reasoning or Reciting? Counterfactual Task Variants." arXiv:2307.02477, 2023.
[33] "RippleEdits: Evaluating the Ripple Effects of Knowledge Editing." arXiv:2307.12976, 2023.
[34] Berglund et al. "The Reversal Curse: LLMs Trained on A=B Fail to Learn B=A." arXiv:2309.12288, 2023.
[35] Berglund et al. "Taken Out of Context: On Measuring Situational Awareness." arXiv:2309.00667, 2023.
[36] "LINGOLY: Linguistic Olympiad Benchmark with No-Context Baselines." arXiv:2406.06196, 2024.
[37] Hupkes et al. "Compositionality Decomposed: How Do Neural Networks Generalise?" arXiv:1908.08351, 2019.
[38] Allen-Zhu, Z., Li, Y. "Physics of Language Models: Part 3.1, Knowledge Storage and Extraction." arXiv:2309.14316, 2023.
[39] Allen-Zhu, Z., Li, Y. "Physics of Language Models: Part 3.3, Knowledge Capacity Scaling Laws." arXiv:2404.05405, 2024.
[40] Mecklenburg et al. "Injecting New Knowledge into Large Language Models via Supervised Fine-Tuning." arXiv:2404.00213, 2024.
[41] "Knowledge-Instruct." arXiv:2504.05571, 2025.
[42] "WikiDYK." arXiv:2505.12306, 2025.
[43] Zelikman, E., Wu, Y., Mu, J., Goodman, N. D. "STaR: Bootstrapping Reasoning With Reasoning." arXiv:2203.14465 (NeurIPS), 2022.
[44] Singh, A., Co-Reyes, J. D., Agarwal, R., et al. "Beyond Human Data: Scaling Self-Training for Problem-Solving with Language Models (ReST-EM)." arXiv:2312.06585, 2023.
[45] Yuan et al. "Scaling Relationship on Learning Mathematical Reasoning (RFT)." arXiv:2308.01825, 2023.
[46] "V-STaR: Training Verifiers for Self-Taught Reasoners." arXiv:2402.06457, 2024.
[47] "AutoIF: Self-Play with Execution Feedback." arXiv:2406.13542, 2024.
[48] "Absolute Zero: Reinforced Self-Play Reasoning with Zero Data." arXiv:2505.03335, 2025.
[49] "CrisisSense-LLM." arXiv:2406.15477, 2024.
[50] "Unified Instruction Tuning (UIT)." arXiv:2307.15504, 2023.
[51] "Instruction-Tuned Models are Prompt-Format Sensitive (PIT)." arXiv:2402.12847, 2024.
[52] Sclar et al. "Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design (FormatSpread)." arXiv:2310.11324, 2023.
[53] "Orthogonal Low-Rank Adaptation for Continual Learning (O-LoRA)." arXiv:2310.14152, 2023.
[54] "TRACE: Continual Learning Benchmark for LLMs." arXiv:2310.06762, 2023.
[55] Luo, Y., Yang, Z., Meng, F., Li, Y., Zhou, J., Zhang, Y. "An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning." arXiv:2308.08747, 2023.
[56] "Sequential LoRA Forgetting." arXiv:2410.21228, 2024.
[57] Gekhman, Z., Yona, G., Aharoni, R., et al. "Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?" arXiv:2405.05904 (EMNLP), 2024.
[58] "Self-Distillation for Fact Injection." arXiv:2412.14964, 2024.
[59] "Self-Tuning: Instructing LLMs to Acquire New Knowledge through Self-Teaching." arXiv:2406.06326, 2024.
[60] "Beyond Perplexity: Evidence Migration in Self-Adapting Models." arXiv:2607.00368, 2026.
[61] arXiv:2606.32002, 2026 (SEAL successor).
[62] "Self-Verified Distillation." arXiv:2605.26132, 2026.
[63] "On-Device Gated Adaptation." arXiv:2507.13575, 2025.
[64] "Pioneer Agent." arXiv:2604.09791, 2026.
[65] Chen et al. "AgentPoison: Red-Teaming LLM Agents via Poisoning Memory or Knowledge Bases." arXiv:2407.12784, 2024.
[66] Zou et al. "PoisonedRAG: Knowledge Corruption Attacks on RAG." arXiv:2402.07867, 2024.
[67] "MINJA: Memory Injection Attacks on Agents." arXiv:2503.03704, 2025.
[68] "MemoryGraft." arXiv:2512.16962, 2025.
[69] "Real AI Agents with Fake Memories (ElizaOS)." arXiv:2503.16248, 2025.
[70] "MPBench: From Untrusted Input to Trusted Memory." arXiv:2606.04329, 2026.
[71] "Security of Long-Term Memory in LLM Agents: A Survey." arXiv:2604.16548, 2026.
[72] "Agentic Unlearning." arXiv:2602.17692, 2026.
[73] Marks, S., et al. "Auditing Language Models for Hidden Objectives." arXiv:2503.10965, 2025.
[74] Gemma Team. "Gemma 3 Technical Report." arXiv:2503.19786, 2025.

[75] Biderman, D., Portes, J., et al. "LoRA Learns Less and Forgets Less." arXiv:2405.09673 (TMLR), 2024.

*Reference hygiene: all load-bearing neighbors (SEAL [6], SE-Bench [20],
MPBench [70], Beyond Perplexity [60]) were verified against arXiv directly
during the novelty audit; entries shown title-only reflect the identifiers
recorded in that audit (`docs/runs/v264_novelty_research/`) and should be
re-verified at camera-ready.*

## Appendix A: Experimental details

**Hardware and software.** Apple M3 Max (MPS backend), single machine, no
GPU cluster. Base model `google/gemma-4-E4B-it` (BF16); portability spot-check
on Qwen3-4B for the compounding machinery. PEFT LoRA rank 16, α per product
default, lr 2e-4, seeded per-epoch shuffling; training examples rendered
through the tokenizer chat template (finding F11). Greedy decoding
throughout after the F8 fix; measurements predating it are flagged in the
paper of record.

**Evaluation protocol.** Frozen held-out sets are hash-locked before any lane
runs; virgin sets are frontier-authored under mechanical label constraints.
Deterministic validators score artifact presence/type, required sections,
required/forbidden terms, citations, executed SQL against hidden expected
rows, decision-table execution, and spreadsheet rows; judge-based scoring
(where used) is a calibrated local rubric judge plus dual-order pairwise
judging, and is never used in the weights-internalization or convergence
claims. Contract-satisfaction scores are in [0,1] per case; "strict pass"
means all checks pass.

**The bare/amnesia lanes.** Bare lane: retrieval off, notes absent, adapter
on, prompt = the bare question in the product's answer frame. Amnesia
protocol: all external stores wiped (with a filesystem-rediscovery control —
evaluation from an empty working directory), then re-measure.

## Appendix B: Run and artifact registry

Every number regenerates from hash-recorded artifacts under `docs/runs/` in
the public repository; the machine claim-boundary audit (V228 family) gates
the paper of record against them. Key runs: core matrix and audits
(V69/V211/V226–V234); ladder session (v255); internalization arc and
factorial (v256, v258, v250); replication and forgetting (v261-A/B); product
gate deployment (v262); real-shaped bridges (v265 legal, v269 Portuguese
tax); corrections and composition (v271, v272, v277x, v278); frontier
comparison (v236); virgin sets and controls (v249); agent benchmark and
corruption-at-scale (v259, v261-C); trust-in-store (v275); head-to-head and
adversarial audit (v282–v285); convergence and weight internalization
(v291–v294); product hardening, universality, economics, honesty, and the
teacher loop (v296–v304: persona campaign, de-hardcode + supersede battery,
regression kit, llama.cpp runtime, CPU training, confidence batteries and
qlp statistics, powermetrics energy, escalate-and-teach); the coding arc
(v305–v309: gated teach-loop, the conditional-policy law from three
verified gate refusals, its rejection-sampling qualifier — the first gate
deploy — the full-FT rank ablation, and the mechanism x domain matrix
reaching the legal exam's ceiling alongside the frontier). The paper of
record (`docs/paper/PAPER.md`) reports each of
these in research-diary form with per-run caveats; frozen versions are tagged
`paper-v1/v2/v2.1/v3-freeze`.
