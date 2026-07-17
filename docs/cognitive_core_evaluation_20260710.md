# Cognitive Core Evaluation — 2026-07-10–11

## Verdict

The repository now proves a useful but bounded cognitive-core concept:

> The system can acquire private operational rules that were absent from its
> model and production code, persist them as reusable capabilities, apply them
> to disjoint unseen inputs without retrieving or replaying the source, update
> them when the source changes, and retain two independently authored skills in
> one running core.

It does **not** yet prove “works in whatever domain.” The exact symbolic learner
is still the most reliable path. The earlier post-authored private-SDK experiment
showed genuine 4B weights learning but reached only 14/36 untouched programs. A
newer repository feature-edit experiment is much stronger: after 20 verified
two-file corrections, a scoped adapter solved 30/30 locked heldout tasks with
longer operator compositions, and then solved 11/12 tasks after the repository
layout and output schema were changed. That is compelling within-family transfer,
not proof of arbitrary debugging, dependencies, tool use, or broad engineering.
Months-long retention and general frontier-model superiority also remain unproven.
Most importantly, the 2026-07-11 real-repository continuation failed: five
chronological corrections across three recent public Python repositories produced
**0/3 promotion and 0/4 heldout in all three LoRA seeds**. The gate rolled every
candidate back. The repository success therefore remains a synthetic, tightly
repeated feature-family result and must not be generalized to real bug fixing.
A denser follow-up inside one public repository removed unified-diff syntax as a
confound and admitted 17 chronological corrections. Its first seed found a narrow
low-entropy improvement on the promotion probes (mean **0 → 0.25**) but **0/2**
transfer to later heldouts; the 13- and 17-example cumulative candidates regressed
to zero and were rolled back. The process-isolated recovery is complete, but the
preregistered three-seed protocol is not. The proof goal is therefore still open.

## What is actually learning

Learning is defined here as a persistent behavior change caused by teaching
material that generalizes to inputs not present in the teaching set. Merely
searching or quoting a source does not qualify.

The core currently has three distinct memory/capability layers:

| Layer | Role | Counts as learning here? |
|---|---|---|
| Source retrieval | Finds and cites supplied material | No, by itself |
| LoRA weights | Changes local-model behavior | Yes, when retrieval-off holdouts improve |
| Verified symbolic skill | Compiles a rule once, verifies every approved example, then computes unseen cases | Yes, as system-level capability learning |

For verified skills, a local or explicitly consented external model may propose
a JSON expression. The proposal has no deployment authority: a bounded
interpreter validates it and every owner-approved example must pass. No generated
Python, `eval`, or `exec` is used. Fields, constants, labels, conditions, units,
and routing triggers live in learned data rather than domain-specific branches.

## Evidence

| Run | Test | Result | Decision |
|---|---|---:|---|
| v312/v314 | Virgin Neral rule in real Gemma 4 E4B weights, retrieval off | 0.438 → **0.958** (46/48); controller scope 16/16 | positive single-domain weights result |
| v315 | Production hardcoding audit | **6/6** | pass, finite-audit caveat |
| v316 | Independent virgin-domain authorship and review | 3 domains; effective packet SHA `8687087f…0131` | frozen before local evaluation |
| v317 | One combined 4B LoRA across classification, numeric, and artifact domains | 0 → **0.792**; 0 → **0.000**; 0 → **0.843**; general 0.95 → 0.95 | overall gate **failed** |
| v318 | Existing per-request prose-to-Python tool, base/adapter × source/no-source | **0/12** in every accuracy lane | failed; interface was too brittle |
| v319 | Compile Brenwick numeric rule from source + 144 TRAIN examples | 144/144 admission; **24/24** direct and **24/24** through Engine | pass |
| v320 | Change source coefficient 0.35 → 0.41 and replace skill | old skill **0/24**, new skill **24/24**, Engine **24/24** | pass; source update discriminated |
| v321 | Same 24 cases: learned local skill vs frontier with full source every call | both **24/24** | quality tie; local wins repeated-use cost/latency |
| v322 | Install numeric skill, then independently compiled classification skill, then retest both | classification 96/96 admission and **24/24** holdout; numeric **24/24 → 24/24** | pass; zero immediate interference |
| v323 | Post-authored fictional coding SDK; Sonnet 5 author, DeepSeek v4 Pro reviewer | reviewer PASS; packet SHA `1911d5d8…a5` | frozen before local model evaluation |
| v324 | 4B LoRA learns private operator compositions from 120 corrections; 36 untouched executable tasks | exact **0/36 → 14/36**; hidden tests **0.012 → 0.571**; general **0.917 → 0.750** | meaningful learning, full gate **failed** |
| v325 | Replay-anchor repair of v324 champion | retention probes **9/12 → 12/12**, coding probe **0.852 → 0.667** | correctly rolled back |
| v326 | Retrain same specialist with induced scope | coding probe **0.852 → 0.815** | correctly rolled back; retraining is not bit-stable on MPS |
| v327/v328 | Metadata scope repair, then scored-decoding repair | general restored to **0.917**, but UI coding stayed below gate path | failures preserved; isolated last-mile state churn |
| v329 | Same verified champion, metadata-only scope + canonical UI decoding + no redundant LoRA reload | UI coding **0.389 / 0.571**, byte-identical to gate; general **0.917**; false activations **0/18** | all frozen gates pass; weight hash unchanged |
| v330 | Expanded hardcoding audit including Ashvane and all six SDK tokens | **6/6** | pass, finite-audit caveat |
| v331 | External repository family authored by Sonnet 5 and reviewed by DeepSeek v4 Pro | reviewer PASS; packet SHA `58de4317…e6bf6` | frozen before local evaluation; invalid first author attempt retained |
| v332 round 1 | 20 verified two-file corrections; 18 locked promotion probes | exact/mean **0.278 → 1.000**; 13 wins, 0 losses; general **0.833 → 0.833** | deployed; original three-round protocol remains incomplete |
| v333 | Same adapter on 30 untouched repository tasks with length-4/5 pipelines | exact/hidden **0.233 → 1.000**; general **0.833**; false activations **0** | pass; weights unchanged |
| v334 | Counterfactual file layout, wrapper suffix, and response schema; 12 new signatures | exact **0 → 0.917**; hidden **0 → 0.972**; 12/12 routed | pass; one real parameter-copy error |
| v335/v336 | Expanded production-token hardcoding audit | v335 **failed** on benchmark names in a comment; v336 **6/6** after removal | demonstrates the audit detects even comment-only contamination |
| v337 | First real-issue corpus: 3 public repositories, chronological train/probe/heldout | 12 admitted tasks; one candidate rejected because new tests already passed base | protocol rejected before model call: one promotion patch exceeded practical decode envelope |
| v338/v339 | Feasible corpus plus clean real-model baseline | probe **0/3**, heldout **0/4**; general **0.833**; prior tools **1.000** | real headroom established; v339 seed runner stopped before training on staging API mismatch |
| v340 | Same protocol with staging compatibility only | reached first forward pass, MPS OOM at **63.46 GiB / 63.65 GiB** | failed before epoch 1; no adapter saved |
| v341/v342 | Verified training-only patch compaction; 1,792-token, 3-seed run | every seed promotion **0→0**, candidate heldout **0/4**, general **0.833**, prior tools **1.000** | all three rolled back; aggregate gate failed |
| v343 | Post-hoc `git apply --recount` diagnostic over 21 candidate patches | **3/21 applied; 0/21 passed** | serialization repair does not rescue semantics; cannot alter v342 verdict |
| v344 | Sonnet 5, same four bounded heldout prompts, 2,048-token cap | raw evaluator **0/4** | exposed that conventional diffs without `diff --git` were rejected pre-test |
| v345/v346 | Canonical header + hunk-recount ablation, then repaired product re-evaluation | local **0/21 applied, 0 passed**; frontier **3/4 applied, 2/4 passed** | benchmark is solvable; local does not match frontier; v342 verdict unchanged |
| v347 | Dense chronological `python-nameparser` corpus with exact search/replace grading | **17 train, 2 probe, 2 heldout** admitted; every base fails and historical edit passes | frozen; 18 candidates honestly rejected for bounds, pre-passing tests, or failed replay |
| v348 | Unique-FIND-preserving context compaction | all **21/21** compact historical answers pass unchanged hidden tests; largest train answer 1,810 tokens | semantics unchanged; corpus lock `d6c06925…accf6` |
| v349 | Low → medium → high cumulative learning, seed 34901 | probe mean **0 → 0.25 → 0 → 0**; decisions deploy/rollback/rollback; final process terminated during post-eval | partial low-entropy transfer; three-seed protocol incomplete |
| v350/v351 | Hash-locked, process-isolated measurement recovery; no retraining in recovery | high candidate heldout **0/2**; deployed low champion UI heldout **0/2**; general **0.833**, false activations **0**, prior tools **1.000** | seed result negative on later transfer; proof goal not reached |
| v352 | Rendered final-user learning UX on a fresh disposable workspace | note receipt, correction receipt, 1/1 saved check, honest practice rollback, capability ledger, `Not measured` independent score; 390 px no overflow; 0 console errors | nontechnical state model passes; no new model-learning claim |

### Private executable-coding result

The Ashvane Loom domain did not exist when the base model was trained. Sonnet 5
invented six operator names and their semantics, and DeepSeek v4 Pro independently
reviewed the machine-readable packet. The handbook was mechanically rendered from
that packet. Before loading the local model, the audit froze 120 correction tasks,
18 promotion probes, and 36 untouched heldout tasks. Pipeline signatures were
disjoint, each task had nine executable hidden tests, and every reference solution
was verified before the split was opened.

The clean 4B base solved 0/36 heldout programs and only 1.2% of hidden tests. The
first 40 corrections raised the locked probe mean from 0.006 to 0.481; 80 cumulative
corrections raised it to 0.852. Both candidates deployed through the ordinary
product gate. A third 40-example round reached 0.889 in aggregate but had a zero
median gain, five wins, and two complete losses, so it was rolled back. This is
direct evidence of learning and compounding, as well as evidence that more training
is not monotonically better.

Only after those decisions did the untouched lane open. The round-2 champion rose
from 0/36 to 14/36 exact and from 0.012 to 0.571 mean hidden-test score. That clears
the preregistered gain gate but misses the 0.60 exact-reliability gate. It also
reduced a separate general control from 0.917 to 0.750. Therefore v324 is an honest
failed full proof, not a success relabeled after the fact.

The production evaluator executes candidate functions in an isolated, resource-
limited subprocess and accepts only a bounded pure-function AST: no imports,
dunders, dynamic calls, or unbounded code/test size. Hidden test data is data-only,
and the gate records full-answer hashes and truncation provenance.

### Forgetting repair and specialist scope

A replay candidate recovered all 12 promotion-retention probes but reduced the
coding probe from 0.852 to 0.667, so the new mandatory retention guard rejected it.
This shows that replay dilution alone did not solve the stability/plasticity tradeoff.

The successful repair keeps the verified coding weights unchanged and induces
scope terms from their original approved training inputs. Requests mentioning
Ashvane or one of its learned operators use the specialist; unrelated questions
use the clean base. The final v329 audit hash-bound the same champion weight file
(`b5ebf844…ac3da`), ran general questions first, then all 36 coding tasks through
the same closed-book API used by the UI, and required per-task parity with v324.
All 36 completions were byte-identical, general accuracy matched the clean base at
0.917, every coding request activated, and 12 general plus six unrelated invented-
SDK requests had zero specialist activations. Prior formula skills stayed at 1.0.

Two failed intermediate audits are retained. v327 revealed that UI scored decoding
changed two answers; v328 fixed one part but still diverged because the request path
unloaded and reconstructed an already-active LoRA before and after every prompt.
Canonical decoding plus a no-op same-adapter bind removed the discrepancy in v329.

### Private repository feature-edit result

An independent external author created a new fictional Python package, five
private operators, and a two-file feature-edit contract. A separate frontier
model reviewed the packet. The first author response was rejected because it
violated token constraints and collided with an earlier benchmark; that failure
is preserved. The accepted packet was hash-locked before local evaluation.

The local audit then froze 92 training tasks, 18 promotion probes, and 30 heldout
tasks. All 140 endpoint names and pipeline signatures were disjoint. Every task
had nine hidden integration cases and every reference patch was mechanically
verified before the model ran. The execution manifest also fixed the model and
700-token output cap before baseline measurement.

The clean base scored 5/18 (**0.278**) on the promotion set and 7/30 (**0.233**)
on the untouched heldout set. Round 1 used only 20 corrections, all length-2
operator pipelines. It raised the promotion set to 18/18, with 13 wins, zero
losses, median gain 1.0, and no retention regression (11/12 general checks both
before and after). The ordinary product gate deployed that candidate.

The original v332 preregistration specified three cumulative rounds. It is not
claimed complete: the first round took **175.67 minutes** on MPS and saturated
the promotion set. Training another candidate against an all-perfect promotion
set could not satisfy a positive mean-and-median improvement gate. A separately
frozen v333 audit therefore evaluated the already-deployed adapter without more
training. On 30 untouched length-4/5 tasks, it improved exact accuracy and mean
hidden-test score from **0.233 to 1.000**. All 30 completions were byte-identical
to independently generated ideal patches. General accuracy stayed **0.833**,
all repository requests selected the specialist, six unrelated scope probes had
zero false activations, both prior symbolic skills stayed at 1.0, and the adapter
weight SHA-256 remained unchanged.

This result could still have depended on the original `policy.py`/`service.py`
scaffold. v334 tested that counterfactual after freezing it: primitives moved to
`core.py`, policy to `workflow.py`, service to `facade.py`, wrapper names changed,
and the response schema changed from `endpoint/values/count` to
`route/payload/size`. Twelve new length-4/5 signatures were disjoint from every
v332 task. The base scored 0/12; the same adapter through the UI-equivalent path
scored **11/12 exact** and **0.972** mean hidden-test score. Passing patches did
not mention the old paths. The sole failure was substantive—the model copied one
`YUNTRAPEL` parameter as `-1` instead of `-4` and passed 6/9 cases—not a harness
or formatting artifact.

The repository evaluator accepts only allowlisted full-file replacements,
validates every resulting module AST, restricts imports and calls, and executes
data-only hidden cases in a resource-limited subprocess. This is substantially
closer to repository work than a single generated function, while remaining a
synthetic pure-Python feature family rather than arbitrary issue resolution.

The run also exposed a serious ergonomics limit: peak process sampling was about
58 GB and round 1 took almost three hours. MPS cache cleanup now runs after each
batch, but no follow-up benchmark proves that change improves time or memory.
The controller now refuses futile weights-only training when every promotion
task is already perfect and asks for a new holdout; replay-anchor repair remains
available when regression repair is actually requested.

### Real public-repository result: failed

The next audit deliberately moved beyond fictional operator composition. It
selected recent, public, post-training-window issues from three unrelated Python
repositories: human-name parsing, energy-model numeric sequence semantics, and
server transaction/file-operation ordering. Training corrections preceded probe
and heldout issues chronologically within each repository.

Each task used the exact pre-fix commit, only the PR's hidden regression-test
changes, and a dependency-only Docker image. Admission required the untouched
snapshot to fail and the historical production patch to pass. Candidate patches
could touch only allowlisted files and ran with no network, no Linux capabilities,
a read-only container filesystem, bounded CPU/memory/PIDs, and a locked image ID.
One candidate was rejected because its added tests already passed before the fix.

The first locked corpus revision was rejected before any model call because a
promotion patch required 13,878 output characters. A subsequent runner failed
before training because it assumed an obsolete integer staging return; that
failure is preserved. The corrected runner then exposed an MPS OOM at a 2,560-
token sequence. The safety watermark was not disabled. A new training-only corpus
removed three documentation hunks from one correction while keeping its three
executable hunks byte-for-byte; the compact patch passed all 102 tests in its
unchanged hidden test file. Probe and heldout hashes, seeds, generation settings,
and success gates did not change.

The final v342 protocol trained five corrections at three independent seeds with
completion-only loss, rank 16, three epochs, and a 1,792-token window. Training
took **28.12, 28.98, and 26.33 minutes**. Results were identical:

- clean promotion: 0/3;
- candidate promotion: 0/3;
- untouched candidate heldout: 0/4;
- decision: rolled back;
- general: 0.833 before and after;
- prior symbolic skills: 1.000 before and after;
- unrelated scope activations: zero.

The model learned to emit diff-shaped text, but most hunks had incorrect context
or line counts. A post-hoc `git apply --recount` diagnostic tested all 21 candidate
probe/heldout patches. Only three applied, and all three still failed their hidden
tests. This rules out a claim that strict hunk counting alone hid successful code.

A same-material frontier control then called Sonnet 5 independently on the four
heldouts with the same bounded prompt and 2,048-token cap. The original evaluator
reported 0/4 because three otherwise conventional unified diffs omitted the
redundant `diff --git` line. A separately labeled canonicalization added that
header, allowed repeated allowlisted sections, and recounted hunks without changing
the edits. Under unchanged hidden tests, the frontier applied 3/4 and passed **2/4**;
the 21 saved local probe/heldout patches applied **0/21** and passed **0/21**. The
frontier calls cost **$0.063653** total with **7.558 s** mean latency.

The production Docker evaluator now performs that mechanical canonicalization.
Re-scoring all saved outputs through the repaired product path reproduced the same
local 0/21 versus frontier 2/4 result. This repair improves future user-facing
patch acceptance but does not retroactively change v342's preregistered failure.

This is a valuable negative result. It falsifies the hypothesis that five mixed,
atomic corrections—only one to three per repository—are enough for this 4B LoRA
recipe to acquire transferable real-repository bug fixing. It does not falsify
the narrower synthetic result, which used 20 highly regular corrections from one
feature family. It also does not test an agent that navigates files or uses tools:
the prompt supplied bounded source excerpts selected from historical diff hunks.
It also establishes that the current core did not beat or tie the same-material
frontier on these real issues.

### Dense single-repository structured-edit result: partial then failed

The next continuation addressed two plausible confounds directly. First, it
replaced freehand unified diffs with a domain-neutral exact edit language:
allowlisted file, exact unique FIND text, and replacement text. The evaluator
retained the same hash-locked fixtures, locked Docker image, network/capability
restrictions, and hidden tests. This removes hunk line numbers, counts, and
redundant headers from the ability being measured without weakening semantic
grading.

Second, it mined one chronological repository rather than spreading five
corrections over three repositories. Thirty-five public `python-nameparser` PRs
were preselected across train, probe, and heldout chronology. Mechanical admission
accepted **17 training, 2 probe, and 2 heldout** cases. Every accepted pre-fix tree
failed at least one changed test, and its mechanically translated historical edit
passed all changed tests. Eighteen candidates were rejected rather than forced:
some tests already passed, some edits exceeded the fixed bounds, and some partial
production replays did not pass. Exact edit context was then shortened only while
FIND remained unique at that sequential step; all 21 compact answers passed their
unchanged hidden tests.

The v349 protocol froze three seeds and cumulative entropy stages before baseline:
10 low, then 3 medium, then 4 high corrections; one epoch per stage, completion-
only loss, rank 16, and a 1,856-token window. The clean baseline was probe **0/2**,
heldout **0/2**, general **0.833**, and prior tools **1.000**.

Seed 34901 produced a real but narrow low-stage behavior change. Probe exact stayed
0/2, but one of probe 253's two hidden commands passed, raising mean hidden-test
score from **0.00 to 0.25**. The ordinary score gate deployed it. The cumulative
13-example candidate then scored 0.00 and was rolled back. The cumulative 17-
example candidate also scored 0.00 and was rolled back. Thus more and harder
material was not monotonic; the gate correctly retained the smaller champion.

Repeated training and adapter swapping in one process then drove macOS swap to
14.7/16 GiB and the process terminated while beginning final UI measurement.
The DB had already persisted the three stage decisions and all adapter weights.
v350 hash-locked those artifacts and evaluated the final high candidate and the
deployed low champion in separate fresh processes, adding no training steps.
Both scored **0/2** on the two later heldouts. The low champion routed correctly
on 2/2 repository requests, had zero unrelated false activations, preserved
general accuracy at 0.833, and preserved prior tools at 1.000. v351 aggregated
the immutable outputs after v350's finalizer correctly noticed that UI interaction
had changed the evaluation DB hash.

This result is not a complete v349 multiseed result and cannot establish seed
repeatability. It does establish that structured output syntax was not enough to
turn the current recipe into real bug-fix transfer. Low-entropy corrections caused
a small promotion-set gain, but neither the deployed low specialist nor the full
curriculum solved a later issue. It also falsifies, for this seed, the assumption
that adding medium/high whole-PR corrections necessarily builds on low-entropy
learning.

### Real-model weights result

The real 4B multi-domain run is deliberately reported as a failure of its full
gate. The adapter learned substantial classification behavior and most artifact
structure, but did not learn reliable arithmetic. Classification over-triggered
one side of conjunctions. Artifact answers reproduced headings, citations,
schema, risk, and stability behavior but frequently miscomputed torque and coil
density. The general control stayed at 0.95.

This is evidence that weights can absorb fresh behavior, not evidence of robust
multi-domain continual learning. It also explains why exact operational math was
moved to a verified execution layer.

### Verified-skill result

The Brenwick skill was proposed from its private handbook plus TRAIN examples,
verified 144/144, hash-locked before opening the heldout rows, and evaluated on
24 disjoint natural-language prompts. It scored 24/24 with retrieval off because
it computed each new case from extracted inputs.

The Varnholt classification skill used the same production expression language,
with a text result instead of a number. It verified 96/96 TRAIN examples and
scored 24/24 on disjoint prompts. Both skills were installed in the same Engine
and routed by learned names/triggers. Installing Varnholt caused no loss on
Brenwick: 24/24 before and 24/24 after.

This is immediate two-domain retention for bounded symbolic rules. It is not a
delayed-retention or weights-interference result.

### Frontier comparison

Gemini 2.5 Pro with the full Brenwick source pasted into every request also
scored 24/24. The local learned skill therefore did not beat frontier answer
quality; it tied it.

For repeated use, the learned skill was materially cheaper and faster:

- frontier, 24 calls: **$0.115656**, mean **5.252 s** per task;
- one-time compiler: **$0.01053**, **8.07 s**;
- local execution: median **0.0717 ms**;
- estimated cost break-even: **2.19 tasks**.

This supports “learn once, reuse locally” for this numeric domain. It does not
support general superiority over frontier intelligence. Human time spent making
verified examples was not measured, and provider caching or a long-lived chat
could reduce the frontier cost.

## Why this is not replay or benchmark hardcoding

The following controls address the most plausible leakage and overfitting paths:

- Sonnet 5 independently invented three fictional domains; DeepSeek v4 Pro
  reviewed them; Gemini repaired contradictory heldout templates.
- The effective packet, TRAIN corpus, and heldout set were hash-locked. TRAIN and
  heldout input tuples do not overlap and use separate prompt templates.
- The production source contains none of the audit domain names or labels,
  including Varnholt, Brenwick, Quenlith, VERELITH, KRENDAL, Ashvane, or any
  of the six private SDK operator names.
- The production hardcoding audit passes six checks: empty cold-start playbooks,
  persisted-only induced behavior, no known-domain switch, no evaluation tokens,
  no named-domain privilege, and equivalent behavior under arbitrary renaming.
- The expression runtime is domain-neutral. Learned specs carry field names,
  constants, conditions, labels, units, and triggers.
- An undefined named formula is refused instead of being routed through a generic
  overlapping word such as “temperature.”
- Retrieval and source text were disabled for weights-only evaluation.
- The coding domain was authored after model pretraining, train/probe/heldout
  pipelines were disjoint, and evaluation executed outputs against hidden cases
  rather than matching phrases or replaying references.
- The repository domain was independently authored after the prior experiments;
  140 endpoint names and operator signatures were split-disjoint, and the learned
  length-2 corrections were tested on length-4/5 compositions.
- A counterfactual changed filenames, wrapper suffixes, and response keys while
  retaining only the learned domain semantics. Accuracy remained 11/12 and passing
  edits contained no old-layout paths.
- Scope terms are induced from approved training inputs and pass an arbitrary-
  renaming test; no Ashvane term exists in production code. Eligible terms are
  repeated all-caps identifiers or repeated mid-sentence proper names, so ordinary
  lowercase task instructions cannot become scope keys.
- v329 changes no adapter weight: its before/after SHA-256 is identical.
- The old formula failed every changed-source case while the updated formula
  passed every case, ruling out a static answer path.
- Invalid/truncated authoring calls, the invalid first repository packet, a
  short-token evaluation, compiler failures, failed training candidates, the
  incomplete v332 protocol, and the failed tool ablation are preserved rather
  than discarded.
- v335 intentionally failed when production comments named two audit domains;
  v336 passed only after those names were removed. This does not prove the absence
  of all hardcoding, but shows the check is capable of failing this codebase.

No finite audit can prove the absence of every possible overfit. Also, the
bounded expression language is intentionally hand-built infrastructure. Its
allowed operations define the current capability frontier; that alone prevents
an honest “whatever domain” claim.

## User-path evaluation

The in-app browser was used from a clean workspace. The Train surface now has an
ordered path—read the rule, match every example, install the tool—with explicit
success and rejection states.

Two end-to-end UI cases passed:

- a numeric `days × rate` rule verified 3/3 and returned an unseen `540 USD`;
- a text decision rule verified 3/3 and returned `GREEN` for an unseen case.

The real v329 champion was also served through the browser UI. With closed-book
enabled, `What is 7 + 8?` returned `15` and visibly showed `Base model · specialist
out of scope`. An Ashvane-token coding request visibly showed `From trained memory`.
The UI was fixed to expose this distinction; previously all closed-book answers had
one generic memory badge. The ad-hoc single-operator coding answer was incorrect,
which is consistent with the 38.9% exact heldout result and prevents a misleading
claim that correct scope routing equals reliable coding.

The real v334 repository champion was then served through the rendered in-app UI,
not only called through a test client. A counterfactual-layout request visibly
showed `From memory (closed-book)` and `From trained memory`. Its raw logged answer
was byte-identical to the locked audit completion and passed all 9/9 hidden cases,
editing `workflow.py` and `facade.py` rather than the trained layout.

The UI supports number, decision-label, and yes/no results. External-teacher use
is an explicit unchecked-by-default switch that warns that the rule/examples
leave the machine and may cost money; verification remains local. A tool-backed
answer shows which skill ran and “Computed live,” and no longer offers a
misleading “Learn this” action for an already installed capability.

The v352 browser continuation then rebuilt the primary learning vocabulary for a
nontechnical owner. “Learned” is no longer one ambiguous state: the interface
separately reports workspace notes, active corrections, checked tools, and
practiced abilities. Saving a fact, correcting an answer, and finishing practice
each produce a receipt explaining what changed, how it was checked, what works
now, and what remains unproven. “Train” is presented as “Practice”; technical
weights/adapter/gate language is absent from the primary flow.

The browser verified one saved note, one active correction, one saved check, a
practice attempt that correctly kept the previous version, and zero practiced
abilities. With no independent challenge questions, both performance scores now
say **Not measured** instead of the former misleading 0%. Practice history also
refuses to draw a fake zero-score curve. The same view had no horizontal overflow
at 390×844 and produced no console errors. This improves the feeling and honesty
of cumulative learning, but does not change the negative real-repository result.

## Supported claim boundary

Supported now:

- real local weights can acquire at least one fresh private rule family;
- real local weights can acquire and compound a post-authored private executable-
  coding capability, with a large heldout gain over a zero-exact baseline;
- real local weights can learn one synthetic repository feature-edit family from
  20 verified corrections, transfer from length-2 to disjoint length-4/5 pipelines,
  and mostly survive a counterfactual layout and response schema;
- a domain-neutral verified compiler can acquire exact numeric and classification
  rules from private material and approved examples;
- learned rules generalize to disjoint values and prompt templates without
  retrieving the source;
- a changed source can replace an obsolete learned rule;
- two independently authored symbolic skills coexist with zero immediate loss;
- repeated local use can tie frontier quality at far lower marginal cost and
  latency for a bounded task;
- unknown named skills are refused, failed candidates are not deployed, and
  external teaching is opt-in.
- learned specialists can be conditionally routed so unrelated work stays on the
  clean base, without changing the verified specialist weights.
- failed real-repository candidates are consistently denied deployment across
  three seeds while unrelated behavior and prior skills remain intact.
- exact search/replace structured edits can be learned and executable-scored
  without unified-diff bookkeeping; one real-repository seed showed a partial
  low-entropy promotion gain while preserving routing and retention controls.

Not supported yet:

- universal or “whatever domain” acquisition;
- reliable broad coding, arbitrary repository debugging, dependency/API changes,
  tool-using issue resolution, or engineering improvement from day-to-day work;
- few-correction transfer across real repositories with the current LoRA recipe
  (explicitly failed 0/3 promotion and 0/4 heldout in three seeds);
- later-issue transfer inside one real repository from the current 17-correction
  whole-PR curriculum (seed 34901 heldout remained 0/2; multiseed is incomplete);
- open-ended professional artifact quality verified by blind experts;
- three-seed robust multi-domain LoRA learning;
- autonomous discovery from low-entropy to high-entropy curricula;
- weeks/months of retention and compounding without interference;
- general quality superiority over frontier models.

## Next proof

The next experiment should not add still larger whole-PR corrections or loosen the
grader. v349 shows that low material can produce a partial signal while cumulative
medium/high material erases it. The next proof should isolate and densify the
useful unit of learning:

1. decompose real historical fixes into small, independently verified concepts
   (for example validation, state ownership, normalization, and formatting), with
   multiple paraphrased tasks per concept and no heldout PR content in training;
2. freeze same-concept, same-subsystem, and later chronological heldouts separately,
   and require gain in that order before opening adjacent-subsystem evaluation;
3. run each stage and evaluation in a fresh process, checkpoint every gate, and
   measure peak memory, decode length, wall time, and human teaching effort;
4. repeat the low-entropy stage across the two remaining seeds before claiming its
   0.25 probe signal is repeatable; do not spend the high-entropy budget unless the
   low stage reaches exact heldout gain;
5. only after later-issue transfer succeeds, add repository navigation/tool use,
   repeat across unrelated repositories, and compare with a same-material,
   same-time-budget frontier baseline;
6. separately test a professional non-code artifact family scored blind by domain
   experts.

Run at least three seeds, keep authors and evaluators independent, measure human
teaching effort, add delayed checks, and identify by ablation whether gains live
in weights, retrieval, symbolic skills, or orchestration. A credible
domain-general milestone should require meaningful heldout gain in at least three
unrelated domains with no material regression on earlier domains.

## Reproduction

```bash
.venv/bin/python -m pytest -q
.venv/bin/python scripts/cognitive_core_hardcoding_audit.py
.venv/bin/python scripts/cognitive_core_formula_compiler_audit.py --phase eval
.venv/bin/python scripts/cognitive_core_formula_update_audit.py --phase eval
.venv/bin/python scripts/cognitive_core_sequential_tools_audit.py --phase eval
.venv/bin/python scripts/cognitive_core_coding_ui_swap_repair_audit.py --phase run
.venv/bin/python scripts/cognitive_core_repository_saturation_audit.py
.venv/bin/python scripts/cognitive_core_repository_counterfactual_audit.py
.venv/bin/python scripts/cognitive_core_real_issue_multiseed_audit_v342.py --phase final
.venv/bin/python scripts/cognitive_core_real_issue_recount_ablation.py
.venv/bin/python scripts/cognitive_core_real_issue_product_reeval.py
.venv/bin/python scripts/cognitive_core_nameparser_structured_corpus_v347.py
.venv/bin/python scripts/cognitive_core_nameparser_compact_edits_v348.py
.venv/bin/python scripts/cognitive_core_nameparser_recovery_finalize_v351.py
```

Primary evidence is under `docs/runs/v312_*` through `docs/runs/v351_*`. Compiler
phases are intentionally fail-closed once their locked specs exist.

Final verification: **902 tests passed** with one upstream Starlette/httpx
deprecation warning; v336's expanded production-token and renamed-domain
hardcoding audit passed 6/6.
