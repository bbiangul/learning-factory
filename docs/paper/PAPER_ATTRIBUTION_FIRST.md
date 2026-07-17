# When Does an Assistant Actually Learn?
## Attribution-First Continual User Teaching for a Small Local Language Model

**Bruno Cezario Santos Biangulo**  
Independent Researcher  
`biangulo43@gmail.com`

*Working manuscript, 2026-07-12. This manuscript supersedes neither the paper
of record nor its frozen versions. It is a new, claim-narrowed rewrite based on
the v319–v351 cognitive-core experiments. Quantitative claims are linked to
machine-readable artifacts in Appendix A.*

## Abstract

Language-agent products commonly describe persistent notes, retrieved
conversations, and reusable prompts as “learning.” These mechanisms can improve
future behavior, but they do not establish that an underlying model acquired a
capability. We present an attribution-first protocol for continual user teaching
and implement it in **Learning Factory**, a local system that routes teaching
into four separately reported states: retrieved notes, exact corrections,
verified executable skills, and scoped low-rank model adapters. The protocol
defines learning as a persistent behavior change caused by teaching that
generalizes to disjoint inputs. Parametric learning receives the stronger label
only when the gain survives retrieval-off evaluation. Candidate adapters are
promoted against frozen probes and are rolled back when they fail improvement,
retention, or routing checks.

Experiments with a roughly 4B-parameter local model show both the utility and
the boundary of this approach. A bounded symbolic compiler learned private
numeric and classification rules, verified 240 admission examples across
two domains, and solved 48/48 disjoint cases after sequential installation; a
source coefficient change made the old skill fail 24/24 cases and the replacement
pass 24/24. Parametric adaptation learned a private executable operator language,
raising 36-task exact accuracy from 0 to 0.389 and hidden-test score from 0.012
to 0.571, but failed its full reliability and general-retention gate. In a more
regular private repository family, 20 corrections raised a frozen 18-task
promotion set from 0.278 to 1.000 and a locked 30-task heldout set from 0.233 to
1.000; the unchanged adapter then solved 11/12 tasks after file layout, wrappers,
and response schema were changed. The same recipe did not transfer to sparse
real-repository fixes: three independent seeds produced 0/3 promotion and 0/4
heldout success and were rolled back. A denser single-repository continuation
also produced no later-heldout transfer.

The contribution is not a new optimizer or a claim of domain-general continual
learning. It is a system and evaluation protocol that makes the location,
strength, and failure of adaptation explicit—and prevents retrieval or an exact
correction from being reported as model learning.

## 1. Introduction

An assistant can appear to improve in several ways. It can retrieve a fact the
user supplied yesterday. It can replay a corrected answer for the same question.
It can call a newly installed procedure. It can also change its parameters such
that it solves new instances without seeing the teaching material again. These
behaviors are useful, but they are not equivalent.

The distinction matters most for assistants that claim to learn continually
from their owners. A product may store a preference in a text file and accurately
say that it will remember the preference. It should not thereby claim that its
model learned a general preference concept. Similarly, retrieval-augmented
generation can ground a model in private documents without changing its weights
[1]. Episodic reflection can improve repeated attempts without fine-tuning [2],
and skill libraries can preserve executable procedures outside the model [3].
All are valuable forms of system adaptation. None alone answers the question:
**what capability changed, where does it now live, and does it transfer?**

This paper studies that question in a deliberately constrained setting: one
small local language model, a stream of owner-provided material and corrections,
and tasks whose outputs can be checked by deterministic execution. We introduce
an attribution-first protocol and a reference implementation, Learning Factory.
The system stores each acquired asset with a type and exposes different evidence
for retrieved notes, exact corrections, verified symbolic skills, and LoRA
adapters. A model update is not deployed merely because training completed. It
must improve a frozen promotion set, avoid material regressions, retain earlier
capabilities, and activate only within an induced scope.

The evaluation intentionally crosses an easy-to-hard boundary. First, private
rules are compiled into bounded executable skills. Second, a local model learns
compositions in a fictional Python operator language. Third, it learns regular
two-file feature edits in a fictional repository and is tested on longer
compositions and a counterfactual layout. Finally, the same training recipe is
applied to chronological fixes from real public Python repositories. The first
three settings provide positive evidence at increasing generalization distance;
the final setting fails. Reporting the failure in the main result is necessary:
without it, the synthetic success could be misread as evidence of broad software
engineering acquisition.

We make three contributions:

1. **An attribution protocol for user teaching.** We define evidence levels
   that separate retrieval, exact correction, verified system capability, and
   parametric learning. Retrieval-off disjoint evaluation is required before a
   weight update is credited with learning.
2. **A gated local learning system.** The implementation compiles safe symbolic
   skills, trains scoped LoRA adapters, evaluates executable hidden cases, checks
   collateral retention and routing, and automatically deploys or rolls back a
   candidate.
3. **A boundary-seeking empirical study.** We demonstrate exact symbolic
   acquisition and bounded parametric transfer, then show that sparse corrections
   across real repositories are insufficient for the tested 4B model and recipe.

We do **not** claim that the system learns arbitrary domains, compounds
monotonically, beats frontier models generally, or has solved catastrophic
forgetting. The supported conclusion is narrower: a small local core can acquire
some structured private capabilities from teaching, and an attribution-first
gate can discriminate those gains from retrieval, replay, regression, and
failure.

## 2. What Counts as Learning?

### 2.1 Operational definition

Let a system have behavior \(B_0\) before receiving teaching material \(D\) and
behavior \(B_D\) afterward. For a disjoint evaluation set \(H\), we call the
change **learning** when:

1. **Causality:** the persistent change was produced by processing \(D\);
2. **Persistence:** the change survives the teaching interaction;
3. **Transfer:** performance improves on inputs in \(H\) that were not included
   in \(D\); and
4. **Attribution:** the persistent mechanism responsible for the change is
   identified.

This definition admits system-level learning as well as model-level learning.
The label must name the layer. A verified program can clearly acquire a new
domain capability without modifying an LLM. A parametric claim requires an
additional intervention: remove source retrieval and other authoritative answer
stores while preserving the candidate weights.

### 2.2 Evidence levels

| State after teaching | Persistent mechanism | Evidence shown | Label used here |
|---|---|---|---|
| The supplied passage can be retrieved | indexed source or note | source is found and cited | retrieval, not learning by itself |
| The same wrong answer is replaced | exact correction mapping | corrected prompt passes a saved check | correction, not transfer |
| A rule works on new inputs | verified bounded expression or procedure | all admission examples and disjoint cases execute correctly | verified system capability |
| New inputs improve with sources disabled | scoped model adapter | frozen retrieval-off probes improve without unacceptable retention loss | parametric learning |

This ladder prevents two common category errors. First, the presence of durable
memory is not evidence of changed model parameters. Second, successful training
is not evidence of useful learning: a trained candidate may fail transfer or
damage existing behavior.

### 2.3 Promotion, not completion

For a champion \(C\), candidate \(A\), promotion set \(P\), collateral set \(G\),
and prior capabilities \(K\), a deployment decision is conceptually:

\[
\operatorname{deploy}(A) =
\Delta_P(A,C) > \tau
\land \operatorname{loss}_G(A,C) \leq \epsilon
\land \operatorname{retain}_K(A)
\land \operatorname{scope}(A).
\]

The concrete gates vary with the experiment and are fixed in preregistration
artifacts. They include mean and median gains, wins and losses, minimum exact
accuracy, general-task loss, prior-tool retention, target activation, and
unrelated-scope false activations. If a candidate fails, the active champion is
left unchanged.

## 3. Related Work

### 3.1 Memory and skill-accumulating agents

Hierarchical agent memory can extend effective context across sessions without
updating the base model. MemGPT treats context management as an operating-system
problem [4]. Reflexion stores textual feedback in episodic memory to improve
subsequent trials [2]. Voyager combines an automatic curriculum with an
ever-growing executable skill library and environment feedback [3]. These works
demonstrate meaningful adaptation, but their persistence principally lives in
external memory or code. Learning Factory adopts those mechanisms as legitimate
system assets while reserving a separate label for parameter change.

### 3.2 Continual adaptation and model editing

LoRA makes parameter-efficient adaptation practical by training low-rank updates
while freezing base parameters [5]. Continual fine-tuning can nevertheless forget
prior knowledge [6], motivating orthogonal adapters, replay, routing, checkpoint
monitoring, and other stability mechanisms [7, 8]. Lifelong model-editing systems
such as WISE explicitly balance reliability, generalization, and locality through
separate parametric memories and routing [9]. RECIPE combines retrieval with
continuous prompts for lifelong factual editing [10]. Learning Factory does not
introduce a new update rule. Its contribution is the surrounding causal and
deployment protocol: source-off evaluation, executable task checks, frozen
promotion sets, collateral controls, scope tests, and user-facing attribution.

### 3.3 Evaluation of acquired capability

Knowledge-editing work distinguishes edit success from paraphrase generalization
and locality [11, 12]. SWE-bench evaluates repository patches against tests from
real issues [13]. Counterfactual and fictional domains help reduce contamination
when measuring acquisition [11, 14]. Our study combines these principles:
externally authored private domains establish clean headroom; executable hidden
cases measure behavioral transfer; counterfactual structure tests scaffold
dependence; and chronological public-repository issues test whether the same
recipe crosses into less regular work.

We are not aware of a prior owner-facing system that reports retrieval,
correction, verified executable capability, and retrieval-off parametric gain as
four separate promises while using the latter evidence to control deployment.
This is a claim about the combination and interface, not priority for any
individual component.

## 4. Learning Factory

### 4.1 Layers

The system organizes owner teaching inside a **domain pack**. A pack contains
source material, corrections, verified examples, evaluation tasks, trained
adapters, and an evidence ledger. At answer time, the engine can use:

1. **Source retrieval.** Relevant owner material is returned with provenance.
2. **Exact corrections.** A correction overrides a known bad response and creates
   a repeatable saved check.
3. **Verified skills.** A proposed symbolic expression is validated and executed
   by a bounded interpreter.
4. **Scoped weights.** A LoRA adapter is activated only when the request matches
   scope terms induced from its approved training inputs.

The product does not collapse these into one “learned” counter. Its current UI
reports workspace notes, active corrections, checked tools, and practiced
abilities separately. This paper does not claim that the resulting interface has
been validated in a user study; the UI is an operational expression of the
attribution protocol.

### 4.2 Verified symbolic compilation

For suitable numeric, boolean, and classification rules, an LLM may propose a
JSON expression. The proposal has no deployment authority. A deterministic
validator restricts the expression to 21 operations, 96 nodes, depth 16, and
typed owner-defined fields. It rejects unknown fields, invalid arity, mixed or
non-finite values, and formulas that omit required inputs. No generated Python,
`eval`, or `exec` is used.

Every owner-approved example must pass before installation. On later requests,
the engine extracts typed inputs, evaluates the accepted expression, and marks
the response as tool-executed. Names, constants, field schemas, units, labels,
and route triggers live in the learned specification rather than production
branches. Replacing a source rule creates a new proposal that must independently
pass admission.

### 4.3 Parametric teaching loop

The parametric path converts verified corrections into supervised examples. In
the experiments reported here, the local model is `google/gemma-4-E4B-it`, run
in BF16 on Apple MPS. LoRA rank is 16, learning rate is \(2\times10^{-4}\), and
training uses completion-only loss. Training and inference share the tokenizer's
chat template. Seeds, epochs, context limits, decoding parameters, splits, and
gates are recorded in each execution manifest.

The core loop is:

```text
Input: champion C, approved examples D, frozen promotion tasks P
1. Measure C on P and on collateral controls.
2. If P has no headroom, refuse ordinary improvement training.
3. Train candidate A from the approved cumulative examples.
4. Hot-swap A and remeasure the identical P and controls.
5. Evaluate transfer, retention, prior skills, and routing scope.
6. If all preregistered gates pass, deploy A; otherwise restore C.
7. Record scores, decisions, hashes, and the active adapter.
```

The system distinguishes promotion probes from untouched heldout tasks. Probes
control deployment; heldouts estimate transfer after the deployment decision.
This avoids repeatedly selecting against the final reported set.

### 4.4 Scope and collateral control

A specialist that answers its target tasks but activates on unrelated requests
has not safely learned a bounded capability. Scope terms are induced from the
original approved inputs and stored with the adapter. Target tasks must activate
the specialist, while general questions and unrelated fictional domains must not.
General accuracy and previously installed symbolic skills are remeasured around
candidate evaluation.

When a request names a proper-noun policy absent from learned material, a
domain-neutral guard refuses to invent its definition. This guard does not know
benchmark domain names or supply answers; it only checks whether an explicitly
named rule was taught or defined inline.

### 4.5 Executable evaluation

Three evaluator families are used:

- **Formula evaluator:** executes the validated expression on typed cases.
- **Pure-function evaluator:** accepts one bounded Python function, rejects
  imports, dynamic calls, dunders, and unsafe syntax, then runs data-only hidden
  cases in an isolated resource-limited subprocess.
- **Repository evaluator:** accepts full replacements only for allowlisted files,
  validates every module AST, restricts imports and calls, and runs hidden
  integration cases in a fresh resource-limited subprocess.

Real public-repository patches are applied inside locked, network-disabled Docker
environments with read-only filesystems, bounded resources, dependency-only
images, and historical regression tests. The production evaluator canonicalizes
mechanically repairable unified-diff headers and hunk counts before testing; it
does not alter candidate edits.

## 5. Experimental Design

### 5.1 Research questions

The study asks:

- **RQ1:** Can the system acquire a new executable rule without domain-specific
  production code?
- **RQ2:** Can a small model internalize a private compositional capability and
  apply it with retrieval disabled?
- **RQ3:** Does parametric learning transfer beyond the exact training scaffold?
- **RQ4:** Does the same recipe transfer from regular synthetic families to
  sparse real-repository corrections?
- **RQ5:** Do promotion and rollback decisions track the evidence rather than
  the desired narrative?

### 5.2 Private-domain construction and locking

The central private domains were authored after the system implementation by an
external frontier model and reviewed by a separate model. Their packets define
fictional names, semantics, generators, and evaluation contracts. The accepted
packets and corpus splits were hash-locked before local-model evaluation. Invalid
author attempts were retained. Training, promotion, and heldout signatures are
disjoint.

Fictional domains reduce pretraining contamination but can create regularity that
overstates real-world transfer. We therefore treat them as controlled acquisition
instruments and follow them with public-repository tasks.

### 5.3 Experiment groups

**E1—Verified rules.** A private numeric tempering rule has 144 verified
admission examples and 24 disjoint evaluation cases. The source is then mutated
by changing a coefficient from 0.35 to 0.41. A second private classification rule
has 96 admission examples and 24 disjoint cases. Both skills are installed in one
engine and retested.

**E2—Private executable coding.** Six fictional operators transform integer
sequences. Training contains 120 correction tasks, promotion contains 18 tasks,
and untouched heldout contains 36 tasks with nine executable cases each.
Signatures are disjoint. Three cumulative 40-example rounds are product-gated.

**E3—Private repository family.** A fictional package requires coordinated
two-file feature edits. Twenty verified length-2 corrections train the first
candidate. Eighteen promotion tasks are used for deployment; 30 untouched tasks
use longer length-4/5 compositions. A counterfactual set moves primitives and
service code to new files, changes wrapper suffixes, and changes the response
schema. Its 12 signatures are new.

**E4—Real repositories.** Five chronological corrections precede three promotion
issues and four heldout issues from `python-nameparser`, `oemof-solph`, and a
Python dashboard project. All task snapshots must fail before the historical fix
and pass afterward. The same completion-only LoRA recipe is run at three seeds.
An evaluator-repair study rescored all saved local outputs and four same-material
frontier outputs.

**E5—Dense real-repository continuation.** Seventeen chronological corrections,
two promotion tasks, and two heldouts are admitted inside `python-nameparser`.
Training proceeds from low to medium to high cumulative entropy. This experiment
tests whether greater density within one repository repairs the sparse result.

### 5.4 Metrics

Exact accuracy requires all hidden cases for a task to pass. Mean hidden-test
score gives partial credit by executed case. General controls are exact-match or
small deterministic checks unrelated to the specialist domain. We additionally
measure target adapter activations, unrelated false activations, prior symbolic
skill accuracy, candidate deployment status, and wall-clock training time.

### 5.5 Anti-hardcoding controls

The production audit checks six concrete contamination paths: built-in playbooks
must be empty; inference may use only persisted playbooks; the engine may contain
no known-domain switch; production files may contain no audit-domain or evaluation
tokens; named domains receive no cold-start privilege; and renamed unseen domains
must receive equivalent learned behavior. The audit first failed when two private
benchmark names appeared only in a trainer comment. After that comment was
removed, all six checks passed. This demonstrates sensitivity to a concrete form
of contamination but cannot prove the absence of every possible overfit mechanism.

## 6. Results

### 6.1 Overview

| Experiment | Teaching | Frozen evaluation | Before | After | Decision |
|---|---:|---:|---:|---:|---|
| Numeric verified skill | 144 examples | 24 cases | no capability | 24/24 direct; 24/24 through engine | install |
| Mutated numeric rule | replacement source | 24 changed-rule cases | old skill 0/24 | new skill 24/24; engine 24/24 | replace |
| Sequential classification + numeric skills | 96 + 144 examples | 24 + 24 cases | numeric 24/24 | classification 24/24; numeric remains 24/24 | retain both |
| Private operator language | 120 corrections | 36 heldouts × 9 cases | exact 0; mean 0.012 | exact 0.389; mean 0.571 | full proof gate failed |
| Private repository family | 20 corrections | 30 heldouts × 9 cases | exact/mean 0.233 | exact/mean 1.000 | deploy |
| Counterfactual repository | no new training | 12 tasks × 9 cases | exact 0; mean 0 | exact 0.917; mean 0.972 | pass bounded transfer audit |
| Three public repositories | 5 corrections, 3 seeds | 3 probes + 4 heldouts | all 0 | all 0 | roll back all seeds |
| Dense `python-nameparser` | 17 cumulative corrections | 2 probes + 2 heldouts | all 0 | best probe mean 0.25; heldout exact 0 | deploy low stage, roll back later stages; proof open |

### 6.2 RQ1: exact acquisition through a verified symbolic layer

The numeric compiler admitted all 144 approved examples. It then solved 24/24
disjoint natural-language cases directly and 24/24 through the ordinary engine
route. The result establishes system-level acquisition: the rule did not exist
in production code, its fields and constants live in the learned specification,
and it computes rather than retrieves heldout answers.

The source mutation provides a stronger causal test. Changing 0.35 to 0.41 made
the old specification score 0/24 on the new cases. The newly compiled
specification and the engine both scored 24/24. This discriminates an actual
source update from an evaluator that would accept either rule.

After a separately compiled classification skill was installed, classification
scored 24/24 and the numeric skill remained 24/24. This is zero immediate
interference across two independently authored capabilities, not evidence of
unbounded lifelong capacity.

These results count as verified system learning, not weight internalization. The
distinction is a feature: deterministic rules should not be forced into an LLM
when a safer executable representation is available.

### 6.3 RQ2: partial private-language internalization

The clean model solved 0/36 untouched operator-composition programs exactly and
1.2% of hidden cases. After 40 corrections, the promotion mean rose from 0.006
to 0.481 and the candidate deployed. After 80 cumulative corrections it rose to
0.852 and deployed again. A third round reached 0.889 in aggregate but had
insufficient distributional improvement and was rolled back.

The round-2 champion solved 14/36 heldout tasks exactly and 57.1% of hidden
cases. This is genuine parametric transfer: retrieval was disabled, signatures
were disjoint, code was executed, and the model had no access to heldout answers.
However, the preregistered full gate required at least 60% exact heldout accuracy
and no more than five percentage points of general loss. Exact accuracy was only
38.9%, and the general control fell from 91.7% to 75.0%. The experiment therefore
failed its full proof gate.

A later routing repair kept the same adapter weights but sent unrelated requests
to the clean base. General accuracy returned to 91.7%, all 36 coding requests
activated the specialist, 18 unrelated scope probes produced zero false
activations, and all coding completions were byte-identical to the original
champion. This repairs deployment isolation; it does not retroactively satisfy
the original adapter's intrinsic general-retention result.

### 6.4 RQ3: strong within-family repository transfer

The private repository family is the strongest parametric result. Before
training, the base solved 5/18 promotion tasks (0.278). One candidate trained on
20 verified length-2 corrections raised the promotion set to 18/18 with no
losses and was deployed by the ordinary gate. Training took 175.67 minutes on
MPS.

Only after the deployment decision was the 30-task heldout lane scored. The same
adapter improved exact accuracy and mean hidden-test score from 0.233 to 1.000.
All 30 completions were byte-identical to independently generated ideal edits.
General accuracy remained 0.833, all repository tasks activated the specialist,
six unrelated fictional-domain prompts produced zero activations, and the two
earlier symbolic skills remained at 1.000.

The counterfactual audit tested whether the adapter merely memorized the original
`policy.py`/`service.py` scaffold. Without additional training, the package layout,
wrapper suffix, and output schema were changed. The clean base scored 0/12. The
adapter scored 11/12 exact and 0.972 mean hidden-test accuracy. No passing edit
mentioned an old path, and the adapter weight hash was unchanged. The one failure
was semantic: a parameter was copied as -1 instead of -4 and passed 6/9 cases.

This is compelling adjacent transfer, but it remains within one highly regular
fictional feature family. Twenty repeated corrections supplied far denser and
cleaner structure than ordinary user debugging.

### 6.5 RQ4: the same recipe fails on sparse real repositories

The public-repository experiment falsified the straightforward generalization of
E3. Across seeds 33901, 33902, and 33903, clean promotion was 0/3 and candidate
promotion remained 0/3. Candidate heldout accuracy remained 0/4 at every seed.
Each candidate was rolled back. Training took 28.12, 28.98, and 26.33 minutes.
General accuracy stayed 0.833, prior symbolic skills stayed at 1.000, and false
scope activations stayed at zero because no failed candidate was deployed.

Many generated outputs were diff-shaped but malformed or semantically wrong. A
post-hoc recount diagnostic did not rescue them. After the production evaluator
was repaired to canonicalize conventional headers and hunk counts, all 21 saved
local probe/heldout outputs still applied 0/21 and passed 0/21. Four same-material
frontier outputs applied 3/4 and passed 2/4. Thus, evaluator strictness was not the
cause of the local result, and the task family was not uniformly impossible.

The proper conclusion is not that small-model continual learning cannot work on
repositories. It is that five mixed corrections—only one to three per
repository—were insufficient for this model, representation, and training
recipe.

### 6.6 RQ4 continued: density yields a narrow probe gain, not heldout transfer

The dense `python-nameparser` continuation admitted 17 chronological corrections
after rejecting 18 unsuitable candidates for bounds, pre-passing tests, or failed
historical replay. Training used cumulative low-, medium-, and high-entropy
stages. The low stage raised the two-task promotion mean from 0 to 0.25 and was
deployed. Medium and high cumulative candidates regressed to zero and were rolled
back. Neither the final high candidate nor the deployed low-stage champion solved
either of two later heldouts.

Only one seed completed, so the preregistered multiseed protocol remains open.
The current evidence supports a narrow low-entropy probe improvement, not
transferable repository learning.

### 6.7 RQ5: the gate contradicts the desired story when required

The sequence of decisions is informative:

- exact verified rules were installed;
- a changed rule replaced an obsolete one;
- two symbolic domains coexisted;
- two operator-language candidates deployed and a nominally higher third score
  rolled back;
- the operator-language experiment was labeled a failed full proof despite a
  large gain;
- the regular private repository candidate deployed;
- all three sparse real-repository candidates rolled back;
- a low-stage dense candidate deployed, while larger cumulative candidates
  rolled back.

These outcomes are inconsistent with a gate hardcoded to report monotone
progress. They do not prove the absence of all benchmark overfitting. They show
that the deployed controller can preserve failures and refuse candidates the
project would prefer to succeed.

## 7. Discussion

### 7.1 The central result is a boundary, not a universal learner

Across the experiments, task structure predicts learnability better than the
word “domain.” Bounded formulas are readily compiled and verified. Repeated
operator compositions can partially enter weights. Highly regular repository
edits transfer strongly, even under adjacent structural change. Sparse real
issues across repositories do not transfer under the same recipe. Denser
single-repository exposure provides only a small probe gain.

This suggests a practical entropy curriculum. Low-entropy deterministic rules
should become verified tools. Repeated patterns with enough examples may justify
parametric practice. High-entropy, open-ended work should remain tool-assisted or
escalated until the system accumulates a coherent family of verified corrections
and an independent challenge set.

### 7.2 Why the layered core matters

The goal of a cognitive core need not be to encode every fact in weights. A local
assistant benefits from choosing the safest persistence mechanism:

- retrieval for changing reference material;
- exact correction for immediate owner control;
- verified execution for deterministic procedures;
- weights for patterns whose latency, privacy, or repeated use justify
  internalization.

The novelty is therefore less “one model learns everything” and more “one system
knows what kind of learning occurred.” This reduces both epistemic confusion and
operational risk.

### 7.3 Comparison with memory-first agents

Memory-first agents can feel more adaptive because every useful observation may
be stored and retrieved immediately. Learning Factory deliberately creates more
friction before making a stronger claim. A fact receipt may say it is usable with
notes but not proven in memory-only answers. A correction receipt says the exact
check passes but similar questions remain unproven. A practice receipt says
whether a candidate was kept or refused.

This evidence discipline is complementary to, rather than a replacement for,
good memory and agent usability. A mature product should combine broad assistant
capabilities with explicit attribution instead of calling every persistence event
“self-learning.”

### 7.4 Implications for evaluation

End-to-end scores alone are insufficient for continual agents. At minimum,
evaluations should report:

1. what information is present at inference time;
2. whether outputs are exact replays or disjoint transfer;
3. which persistent asset changed;
4. whether the final set influenced model selection;
5. what prior capabilities regressed;
6. where the specialist activates; and
7. which failed candidates were retained in the record.

Without these controls, retrieval quality, evaluator repair, routing, and model
adaptation can be credited to the wrong component.

## 8. Threats to Validity and Limitations

**No new learning algorithm.** The system uses standard supervised LoRA. Its
contribution is attribution, gating, evaluation, and integration. A venue seeking
a new optimizer may reasonably consider the work a systems or measurement paper.

**Synthetic regularity.** The strongest parametric result uses a fictional,
highly regular repository family. External authorship, disjoint signatures,
hidden execution, hardcoding audits, and a counterfactual layout reduce several
confounds but do not make it representative of open-ended software engineering.

**Small samples.** Several critical sets are small: 18 promotion and 30 heldout
tasks in the private repository experiment; three promotion and four heldout
issues per seed in the public-repository experiment; two and two in the dense
continuation. Results should be treated as proof-of-concept measurements, not
population estimates.

**Single main model and machine.** The cognitive-core sequence centers on one
Gemma 4 E4B model and one Apple M3 Max machine. The system supports other models
by configuration, but the reported learning boundary is not established across
architectures or hardware.

**Training cost.** The strongest private-repository candidate took almost three
hours and high memory on MPS. The current product lacks robust restart recovery,
durable per-stage checkpoints, and calibrated time estimates for final users.

**Routing is not intrinsic retention.** Scope routing restored unrelated general
behavior by selecting the clean base. This is a valid deployment strategy but
must not be reported as the adapter itself retaining general ability.

**Evaluator evolution.** The real-repository evaluator initially rejected
conventional diffs missing a redundant header. The repair was isolated, all saved
outputs were rescored, and the negative result remained. Nevertheless, evaluator
changes create analytic degrees of freedom and must remain versioned and
hash-bound.

**No longitudinal user study.** The UI was exercised end to end by the research
team, including a mobile viewport, but no nontechnical-user cohort has yet tested
whether learning receipts improve comprehension or trust calibration.

**No universal-domain result.** The repository does not prove learning “whatever
domain” the owner supplies. It demonstrates bounded capability acquisition and a
protocol that exposes when broader transfer fails.

## 9. Conclusion

An assistant that retrieves yesterday's note has remembered something useful.
An assistant that executes a newly verified rule has acquired a system
capability. An assistant whose parameters solve new cases without the lesson in
context has learned in a stronger, parametric sense. These outcomes should not
share one undifferentiated label.

Learning Factory implements this distinction as a continual teaching system. It
can compile private rules, apply owner corrections immediately, train scoped
local adapters, test them against frozen executable tasks, retain earlier
capabilities, and roll back failures. The evaluation demonstrates exact symbolic
acquisition, partial private-language internalization, strong within-family
repository transfer, and a clear failure on sparse real-repository corrections.

The failure is part of the result. It constrains the cognitive-core hypothesis to
what the artifacts currently support: structured private capabilities can be
acquired by a small local system, but general open-ended learning from ordinary
day-to-day corrections remains unsolved. The immediate contribution is an
instrument for pursuing that goal without confusing lookup, replay, routing, and
learning.

## References

[1] Lewis, P., Perez, E., Piktus, A., et al. “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.” *NeurIPS*, 2020. arXiv:2005.11401.

[2] Shinn, N., Cassano, F., Berman, E., et al. “Reflexion: Language Agents with Verbal Reinforcement Learning.” *NeurIPS*, 2023. arXiv:2303.11366.

[3] Wang, G., Xie, Y., Jiang, Y., et al. “Voyager: An Open-Ended Embodied Agent with Large Language Models.” 2023. arXiv:2305.16291.

[4] Packer, C., Wooders, S., Lin, K., et al. “MemGPT: Towards LLMs as Operating Systems.” 2023. arXiv:2310.08560.

[5] Hu, E. J., Shen, Y., Wallis, P., et al. “LoRA: Low-Rank Adaptation of Large Language Models.” *ICLR*, 2022. arXiv:2106.09685.

[6] Luo, Y., Yang, Z., Meng, F., Li, Y., Zhou, J., and Zhang, Y. “An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning.” 2023. arXiv:2308.08747.

[7] Wang, X., et al. “Orthogonal Subspace Learning for Language Model Continual Learning.” 2023. arXiv:2310.14152.

[8] Paula, T. S., Kupssinskü, L. S., and Barros, R. C. “Continual Learning for Sequential Personalization of Small Language Models: A Stability Monitoring Analysis.” 2026. arXiv:2606.27634.

[9] Wang, P., Li, Z., Zhang, N., et al. “WISE: Rethinking the Knowledge Memory for Lifelong Model Editing of Large Language Models.” 2024. arXiv:2405.14768.

[10] Chen, Q., Zhang, T., He, X., et al. “Lifelong Knowledge Editing for LLMs with Retrieval-Augmented Continuous Prompt Learning.” 2024. arXiv:2405.03279.

[11] Meng, K., Bau, D., Andonian, A., and Belinkov, Y. “Locating and Editing Factual Associations in GPT.” *NeurIPS*, 2022. arXiv:2202.05262.

[12] Cohen, R., Biran, E., Yoran, O., Globerson, A., and Geva, M. “Evaluating the Ripple Effects of Knowledge Editing in Language Models.” 2023. arXiv:2307.12976.

[13] Jimenez, C. E., Yang, J., Wettig, A., et al. “SWE-bench: Can Language Models Resolve Real-World GitHub Issues?” *ICLR*, 2024. arXiv:2310.06770.

[14] Yin, X., Huang, B., and Wan, X. “ALCUNA: Large Language Models Meet New Knowledge.” 2023. arXiv:2310.14820.

## Appendix A. Artifact Map

All paths are repository-relative.

| Claim | Primary artifacts |
|---|---|
| Numeric verified skill, 24/24 | `docs/runs/v319_cognitive_core_formula_compiler_20260710/results.json` |
| Source mutation, 0/24 → 24/24 | `docs/runs/v320_cognitive_core_formula_update_20260710/results.json` |
| Sequential skills, 24/24 + 24/24 | `docs/runs/v322_cognitive_core_sequential_tools_20260710/results.json` |
| Private operator language | `docs/runs/v323_external_coding_domain_20260710/`, `docs/runs/v324_cognitive_core_private_coding_20260710/results.json` |
| Scope/UI parity repair | `docs/runs/v329_cognitive_core_ui_swap_repair_20260710/results.json` |
| Hardcoding audit | `docs/runs/v330_cognitive_core_hardcoding_audit_20260710/REPORT.md` |
| Private repository authorship | `docs/runs/v331_external_repository_20260710/` |
| Private repository training gate | `docs/runs/v332_cognitive_core_private_repository_20260710/round1.json` |
| Thirty-task untouched transfer | `docs/runs/v333_cognitive_core_repository_saturation_20260710/results.json` |
| Counterfactual layout/schema | `docs/runs/v334_cognitive_core_repository_counterfactual_20260710/results.json` |
| Expanded hardcoding audit | `docs/runs/v336_cognitive_core_hardcoding_audit_20260710/REPORT.md` |
| Three-seed public-repository failure | `docs/runs/v342_real_issue_multiseed_20260711/results.json` |
| Repaired product evaluator, local vs frontier | `docs/runs/v346_real_issue_product_reeval_20260711/results.json` |
| Dense corpus admission | `docs/runs/v347_nameparser_structured_corpus_20260711/`, `docs/runs/v348_nameparser_compact_corpus_20260711/` |
| Dense staged result and recovery | `docs/runs/v349_nameparser_staged_learning_20260711/`, `docs/runs/v351_nameparser_recovery_final_20260711/results.json` |
| Consolidated evidence boundary | `docs/cognitive_core_evaluation_20260710.md` |

## Appendix B. Claim Checklist

| Potential statement | Status | Allowed wording |
|---|---|---|
| The system can use supplied private facts | supported | retrieval/correction capability |
| The system can learn verified deterministic rules | supported in two private domains | verified system capability |
| The 4B model acquired a private operator language | partially supported | bounded retrieval-off parametric transfer; full gate failed |
| The 4B model learned the private repository family | supported within the locked synthetic family | strong within-family transfer from 20 corrections |
| The result survives a changed scaffold | supported adjacently | 11/12 counterfactual tasks; not arbitrary repositories |
| The model learned real repository debugging | unsupported | three-seed and later-heldout tests failed |
| Learning compounds monotonically | unsupported | later candidates regressed and rolled back |
| The system beats frontier models | unsupported generally | frontier passed 2/4 real heldouts; local passed 0/21 saved outputs |
| The core works in any domain | unsupported | open research objective |
| The final-user UX improves trust calibration | untested | requires a comparative user study |
