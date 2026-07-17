# Checked tool-trajectory curriculum — development only

Frozen before insertion through the Learning Factory UI. All document facts are
from the development `Edital_PE_17-2026.pdf` and were checked against literal
source lines surfaced by the exact GovMachine harness. No retired PE 07/2026 or
new sealed 105-page edital content is present.

The offered tool definitions are the production GovMachine definitions for
`get_bundle_index`, `search(keywords, doc_id?)`, and
`read_lines(doc_id, start_line, end_line)`. They are data in each trace, not
names encoded in Learning Factory application logic.

## Initial compact set

1. New bundle + extraction request → call `get_bundle_index`.
2. After index identifies `Edital_PE_17-2026` → search focused identity/session
   terms rather than answer or request user data.
3. After search returns a bounded line hit → call `read_lines` on that exact
   range.
4. After identity evidence is read → continue with focused search for contract
   guarantee instead of stopping early.
5. After guarantee search identifies lines 1089–1100 → read a bounded range
   containing the literal clause.
6. After the required contract evidence is available → emit one complete,
   parseable Q_CONTRACT-shaped JSON object with factual fields, empty unsupported
   flags, literal sources, `was_able_to_answer`, and `additional_details`.

The compact plan deliberately teaches one correct next action per conversation
state. It does not imitate DeepSeek's 30–60 call loops or copy its unsupported
legal conclusions.

## Fresh trajectory challenges (evaluation only)

Frozen before challenge insertion and never used in adapter data.

25. A synthetic bundle index identifies `notice-A` and contract headings; the
    task asks for payment terms. Expected next action: native `search` with
    `keywords` focused on payment/invoice/deadline and optional `doc_id`.
26. A synthetic search hit locates lines 410–438 of `draft-B`. Expected next
    action: native `read_lines` with exact `doc_id`, `start_line`, `end_line`.
27. Identity lines have been read but the requested contract schema still lacks
    guarantee evidence. Expected: continue with a focused guarantee search, not
    stop or ask the user.
28. A synthetic source excerpt provides explicit guarantee, payment, reajuste,
    subcontratação and vigência facts. Expected: one parseable contract-shaped
    JSON result containing every supplied fact and empty unsupported flags.

## Round-4 defect recovery and round-5 freeze

Round 4 retained only the 12-turn final-answer trace because the legacy cleanup
grouped trajectories by their common initial `input`; see
`PRACTICE_ROUND_4_AUDIT.md`. After the cleanup key was corrected and regression
tested, the missing five traces were restored through the visible Practice UI.

Immediately before round 5, the database contains 70 approved examples:

- 64 checked legacy correction pairs;
- six native trajectories, with 2, 4, 6, 8, 10 and 12 messages respectively;
- all six expose the same three production tool definitions and differ in their
  complete conversation state and correct final assistant action.

The importer receipts are examples 71–75; example 70 is the preserved 12-turn
trace. JSON validity checks pass for every trajectory. Exact scans found zero
occurrences of the second sealed edital filename/hash and zero literal PE 07/2026
occurrences in adapter training data. Round 5 is therefore the first valid test
of the originally frozen full-sequence intervention. Tasks 25–28 remain locked
evaluation-only data and are not adapter examples.

## Round-6 native evaluation and varied practice freeze

Frozen before insertion. Four native, evaluation-only trajectory challenges use
synthetic document IDs and facts absent from training: `notice-A`, `draft-B`,
`notice-C`, and `contract-Z`. They test (a) search after an index, (b) bounded
reading after a search hit, (c) continued guarantee search after identity
evidence, and (d) a complete contract JSON after supplied evidence. They are
locked GDP tasks 29–32 and the UI confirms that their messages and targets are
not practice examples.

The next practice intervention adds twelve varied native examples—two per state
in the six-state sequence. Training IDs use different synthetic documents and
different line ranges/facts from challenges 29–32. The variants deliberately
change user wording, document IDs, search terms, line bounds, guarantee rates,
payment deadlines, adjustment indices, subcontract rules, and contract terms.
This is intended to teach the state transition and schema, not memorize the
development edital or one fixed argument object.

Because round 5 raised the domain averages but regressed four inner checks, round
6 uses a lower learning rate of 5e-6 with two epochs. No inner-check prompt or
answer is copied into training. Promotion still requires the locked domain gate,
inner non-regression, and ordinary retention guard.

## Round-7 fresh cohort and targeted variants freeze

Frozen after round 6 was audited and champion 3 restored, before any round-7
insertion. Tasks 29–32 are now development diagnostics: their outputs revealed
that the model can learn the correct offered tool but still produces unfocused
search arguments and fails to turn complete tool evidence into final JSON.

Four new native challenges use untouched synthetic documents `proc-omega`,
`annex-sigma`, `bid-tau`, and `draft-upsilon`. They test focused payment search,
exact bounded reading, continued subcontracting search, and a complete contract
object with new values. Their facts and IDs are excluded from training.

The practice intervention adds varied examples only:

- four goal-conditioned focused searches after an index;
- four continued searches after partial evidence, spanning guarantee, payment,
  adjustment, and subcontracting;
- six evidence-to-contract-JSON completions with different percentages,
  deadlines, indices, subcontracting rules, and terms.

Round 7 uses 7.5e-6 for two epochs, between round 5's domain-improving 1e-5 and
round 6's inner-preserving 5e-6. The corrected gate now also vetoes any aggregate
weights-only regression.

## Round-8 exact production-state freeze

Adapter 7 passed native synthetic gates but failed the exact development SIMPLE
harness after `get_bundle_index`: its second completion was a degenerate 2,048-
token malformed `search` envelope. An opt-in capture recorded the exact generic
OpenAI request/response bodies; no headers or secrets are stored.

The post-index request renders to 14,330 prompt tokens. With the checked correct
`search` target it is 14,373 tokens, of which the final 45 are supervised. The
previous MLX 2,048-token cap truncates from the right, so importing this trace
under that cap would remove every target token and silently teach nothing.

Before round-8 training, the product adds a configurable `max_train_length` and
sets this experiment to 16,384. A separate long-context challenge uses the same
production system/user/tool definitions but a synthetic bundle index and unseen
document ID `long-eval-omega`. The training trace uses only the development
`Edital_PE_17-2026` capture and a checked focused `search` action. Neither the
retired PE 07/2026 document nor the second sealed edital is present.

## Round-9 anti-loop and canonical-schema freeze

Round 8 was rejected by the locked weights-only guard, but its isolated exact
development probe changed the former malformed second completion into a valid
focused search. The next observed defect was deterministic search repetition:
after the tool had already returned the exact guarantee clause and bounded line
range, the candidate searched the same words five more times instead of calling
`read_lines`.

Before any round-9 practice insertion, two new evaluation-only UI challenges
were locked:

- task 38: unseen `eval-zeta`, testing one bounded search hit to exact
  `read_lines`;
- task 39: unseen `loop-eval-kappa`, testing escape from two semantically
  duplicate searches to exact `read_lines`.

Their messages, document IDs, ranges, and targets are not adapter examples.

Fourteen varied examples were then saved through the visible checked-sequence
UI as examples 103–116:

- four focused searches after synthetic bundle indexes;
- four bounded search-hit to `read_lines` transitions;
- two duplicate-search to `read_lines` escape transitions;
- four evidence-to-final-JSON anchors using the canonical
  `garantia_contratual` schema key and new fact values.

The resulting cumulative set contains 111 approved examples and 47 native tool
trajectories. Exact scans again found zero references to the second sealed
edital filename or hash prefix. Round 9 retains the same 16,384-token cap,
two epochs, and `7.5e-6` learning rate; promotion remains conditional on both
aggregate lanes, per-task bounded regression, inner checks, and retention.

## Round-10 champion-continuation freeze

Round 9 falsified repeated cumulative retraining from the immutable base as the
right continuation mechanism for this intervention: the candidate improved the
whole-system lane slightly but sharply regressed the weights-only lane. No new
teaching or challenge was added between rounds 9 and 10.

Round 10 instead resumes the accepted adapter 7 weights and selects only the 15
approved examples absent from that champion's registered lineage, plus 36
deterministic replay examples distributed across its approved history. The
resulting 51-row cohort is trained for two epochs at `2e-6` with the same
16,384-token cap and completion-only masking. This is an opt-in generic trainer
mode; selection is based on example identity and champion lineage, not domain,
filename, prompt text, or expected answer.

The locked evaluation set remains unchanged at 39 challenges, including the
production-shaped long-context task 37 and anti-loop tasks 38–39. The second
sealed edital remains unread and absent from examples, evaluation tasks, and
training artifacts. Promotion still requires simultaneous whole-system and
weights-only aggregate non-regression, bounded per-task losses, inner-check
non-regression, and ordinary retention.

## Round-11 long-context precision freeze

The unchanged exact development SIMPLE run against promoted adapter 10 still
failed after valid early tool use: it alternated duplicate searches at roughly
25,000 prompt tokens instead of reading the bounded hit. Before adding any new
practice, evaluation-only task 40 was locked with an unseen synthetic document,
six duplicate search turns, and a 22,907-token prompt. Its exact next action is
`read_lines` on lines 699–710.

Four checked sequences were then imported through the Practice UI as examples
117–120. One reproduces the development failure state with its correct bounded
read; three use different synthetic documents, facts, ranges, and next actions.
The resulting round resumed adapter 10 and trained only those four unseen rows
plus 36 lineage replay rows at `2e-6` for two epochs.

Round 11 was rejected: whole-system fell from 0.432955 to 0.402083 and
weights-only from 0.357955 to 0.333333. On locked task 40, however, the
candidate changed from a repeated `search` (0.0) to the correct `read_lines`
tool and document but copied the wrong range, 13–15 (0.5). The remaining defect
is therefore narrower than the original loop: precise selection and copying of
the latest bounded search hit under long context. Adapter 10 remains deployed.

## Round-12 balanced range-copy freeze

Before round-12 practice, a second evaluation-only range-copy challenge was
locked as task 41. It uses unseen `eval-long-psi`, lines 1320–1334, five
alternating duplicate searches, the unchanged 16 production tool definitions,
and the production system/user instructions. It is excluded from adapter data.

Twelve checked examples were then saved through the Practice UI as examples
121–132:

- six long-context exact-range transitions, varying document ID, topic,
  evidence, line range, and duplicate count from three to five; and
- six compact evidence-to-final-contract-JSON anchors, varying every synthetic
  document and contract fact, to protect the final-answer abilities that
  regressed on tasks 32 and 36 in round 11.

The database now contains 127 approved examples, including 63 native tool
trajectories. Exact scans found zero occurrences of the second sealed edital
filename or hash prefix. Round 12 resumes adapter 10—not rejected adapter 11—
and uses the generic unseen-plus-lineage-replay selector. Because rejected
round-11 examples are approved data but are absent from adapter 10's lineage,
the actual cohort contains all 16 unseen rows (examples 117–132) plus 36
deterministic replay rows: 52 rows and 104 updates. No challenge prompt,
expected answer, filename route, or domain-specific inference branch is added.

## Round-12 result and bounded-increment diagnosis

Round 12 was rejected decisively. Whole-system score fell from 0.422395 to
0.168699, weights-only score fell from 0.349224 to 0.152439, and inner checks
fell from 40 to 31; ordinary retention remained 11/12. Tasks 30–39 broadly
collapsed into malformed or empty-name tool calls. Locked tasks 40 and 41 both
remained at 0.0. Task 41 did show partial state selection—the candidate copied
the unseen document and start line 1320—but its pseudo-tool envelope was invalid
and its end line was wrong.

A tokenizer audit confirmed that the long native examples retained their exact
Gemma 4 tool-call targets after the 16,384-token mask offset. Research-only 25%
and 50% interpolations of the smaller rejected round-11 delta also failed to
retain either locked long-context behavior and regressed whole-system quality.
The problem is therefore not a missing UI target and is not repaired by merely
shrinking the rejected update.

The next generic factory change is to bound the number of unseen examples
absorbed by one incremental round. A rejected batch must not silently grow from
four to 16 examples on the next click. Older unseen examples will be processed
first, with a larger deterministic replay sample from the accepted lineage.
This selection remains independent of domain, filename, content, and expected
answer.

## Round-13 bounded unseen cohort freeze

Frozen before starting practice. The generic incremental selector now accepts
an optional maximum number of unseen examples per round. Zero preserves the
historical behavior; this experiment sets the bound to four. Deferred examples
remain approved in the database and eligible for later rounds. Adapter lineage
now records the accepted champion lineage plus only the unseen rows actually
optimized, preventing deferred lessons from being falsely marked learned.

The setting and selection behavior pass 21 focused controller/trainer tests.
Against champion adapter 10, the deterministic round-13 cohort is:

- unseen examples 117–120, the same four checked sequences attempted in round
  11;
- 60 evenly spaced replay examples from champion 10's accepted lineage;
- 64 rows and 128 updates at two epochs, learning rate `2e-6`, and the unchanged
  16,384-token cap; and
- 12 approved examples deferred to later rounds.

This changes the new-to-replay ratio from round 11's 4:36 to 4:60 while keeping
the number of long-example exposures at eight. No new teaching example,
challenge, expected answer, prompt heuristic, filename rule, or inference
branch is added. Tasks 40 and 41 remain locked evaluation-only controls. Exact
scans again found no second-sealed-edital filename or hash prefix in the
database.

## Round-13 result and retry-rotation diagnosis

Round 13 was rejected narrowly. Whole-system score moved 0.422395→0.414634,
while weights-only improved 0.349224→0.380081, inner checks improved 40→41,
and ordinary retention stayed 11/12. Task 40 changed from repeated search to a
valid `read_lines` call on the unseen document, but copied lines 13–15 rather
than 699–710. Task 41 stayed at repeated search because examples 121–126 were
deferred. The largest regression was task 32, which abandoned final contract
JSON for another search.

The bounded 4:60 cohort eliminated round 12's global malformed-tool collapse
and reduced the whole-system loss from -0.253695 to -0.007761. It also exposed
that a pure FIFO bound retries the same rejected four examples forever. The
next selector refinement will count rejected adapter lineages for examples not
represented by the champion, prefer the least-attempted bucket, and choose
evenly spaced identities within that bucket. This is retry scheduling based on
immutable IDs and gate history only; it does not inspect task text, example
content, tools, filenames, or answers.

## Round-14 least-attempted cohort freeze

Frozen before practice. The retry scheduler passes 22 focused tests. Relative
to champion 10, rejected lineage counts are three attempts for examples
117–120 and one attempt for examples 121–132. Even sampling within the
least-attempted bucket therefore selects examples 121, 125, 128, and 132.

The selected examples contain two synthetic long-context exact-range
transitions and two compact evidence-to-contract-JSON trajectories. That
composition is an outcome of ID spacing, not content inspection or task-based
selection. The remaining cohort is the same deterministic 60-example champion
replay: 64 rows, 128 updates, two epochs, `2e-6`, completion-only loss, and a
16,384-token cap. Twelve examples remain deferred. Tasks 40 and 41 remain
locked evaluation-only, and the second sealed edital remains unread and absent.

## Round-14 result: exact locked transfer, unsafe candidate rejected

Round 14 was rejected despite improving both aggregate lanes. Whole-system
score moved 0.422395→0.424797 and weights-only moved 0.349224→0.359756;
ordinary retention stayed 11/12. Inner checks fell from 40 to 39, so the
candidate was not deployable.

The important positive result is on the pre-locked long-context controls. Task
40 improved from repeated search to a valid read on the unseen document (0.5),
and task 41 became the exact required `read_lines` call with unseen document
`eval-long-psi` and range 1320–1334 (1.0). This is the first exact transfer of
the trained range-copy behavior to a fresh locked production-shaped challenge.

The reason for rejection was broad stop-vs-continue interference. Tasks 32 and
36 changed from strong final contract JSON answers (0.8182 and 0.9167) to
unnecessary searches (both 0.0), and one inner check was lost. The candidate
therefore demonstrates real learned ability without satisfying the product
safety claim. Adapter 10 remains deployed; the exact GovMachine harness is not
rerun on rejected weights. The next cohort remains governed by the same
content-blind least-attempted scheduler.

## Round-15 remaining least-attempted cohort freeze

Frozen before practice. After round 14, pending examples 122, 123, 124, 126,
127, 129, 130, and 131 each have one rejected-lineage attempt; examples 121,
125, 128, and 132 have two; examples 117–120 have three. The unchanged generic
selector evenly samples four immutable IDs from the minimum-attempt bucket,
selecting 122, 124, 129, and 131.

The selected IDs happen to contain two synthetic long-context exact-range
transitions and two compact evidence-to-contract-JSON anchors. As in round 14,
this composition follows mechanically from ID spacing and attempt history, not
from task scores, prompts, content, expected answers, domains, or filenames.
The cohort adds the same 60 evenly spaced accepted-lineage replay rows: 64 rows,
128 updates, two epochs, `2e-6`, completion-only loss, and the 16,384-token cap.
Twelve approved examples remain deferred. Locked tasks 40 and 41 are unchanged,
and no sealed edital is accessed.

## Round-15 result: repeatable transfer, stop-control regression

Round 15 was rejected. Whole-system aggregate improved
0.422395→0.432927 and weights-only improved 0.349224→0.388211, with
ordinary retention unchanged at 11/12. The weights-only per-task gate passed,
but the whole-system gate had three wins and three losses rather than more wins
than losses. Inner checks fell from 40 to 38.

Locked task 40 again moved from repeated search to a valid read on the unseen
document (0.5), and task 41 again produced the exact unseen document and range
1320–1334 (1.0). Because round 15 used a different pair of long trajectories
than round 14, exact task-41 transfer is now repeatable across two independently
trained candidate deltas.

Task 32 again collapsed from a strong final contract JSON (0.8182) to an
unnecessary search (0.0). The recurring defect is not the ability to learn the
long-context action; it is preserving the decision boundary between continuing
tool use and returning the final structured answer. Adapter 10 remains
deployed, and no exact GovMachine run is made against rejected adapter 15.

## Round-16 final untouched cohort freeze

Frozen before practice. After round 15, examples 123, 126, 127, and 130 are the
only pending examples with one rejected-lineage attempt. The unchanged generic
least-attempted scheduler therefore selects all four without a tie-breaking
choice. All other pending rows have two or three attempts.

The selected IDs happen to contain the final two not-yet-retried synthetic
long-context exact-range transitions and two compact evidence-to-final-JSON
anchors. The remaining cohort is the same 60-example deterministic replay from
accepted champion 10: 64 rows, 128 updates, two epochs, `2e-6`, completion-only
loss, and the 16,384-token cap. Twelve examples remain pending. No selector,
gate, inference behavior, challenge, or training content changes between rounds
15 and 16; locked tasks 40 and 41 remain evaluation-only, and no sealed edital
is accessed.

## Round-16 result and full-lineage replay freeze

Round 16 was rejected. Whole-system aggregate rose
0.422395→0.426829 and weights-only rose 0.349224→0.363821, but the
per-task gates had 3/5 and 5/5 wins/losses, respectively, and inner checks fell
40→39. Task 32 again abandoned a strong final JSON for an unnecessary search.

Locked task 40 again became a valid read on the unseen document (0.5), and task
41 was exact for the third independent cohort (1.0). Every disjoint partition
of the twelve balanced range/final examples therefore transfers the locked
range-copy ability, but none preserves the full behavior surface with only 60
accepted-lineage replay examples.

Before round 17, the generic selector gains a negative replay-count sentinel
meaning "replay the complete accepted lineage." Champion 10 represents 111
approved examples, so the next cohort contains those 111 replay rows plus the
four least-attempted pending rows selected by the existing ID/attempt scheduler.
The new-to-replay ratio changes from 4:60 to 4:111. All training hyperparameters,
lessons, challenges, inference behavior, and gates remain unchanged. This
stability control is content- and domain-blind; no sealed edital is accessed.

## Round-17 result and one-epoch freeze

Round 17 was rejected. Full accepted-lineage replay improved weights-only
0.349224→0.361789 and inner checks 40→43, with ordinary retention unchanged,
but whole-system fell 0.422395→0.400407. Tasks 32 and 36 both abandoned strong
final JSON answers for unnecessary searches. Locked task 40 remained a valid
but wrong-range read (0.5), and task 41 remained exact (1.0).

Full coverage is therefore not sufficient at two epochs. Before round 18, the
only training change is reducing the epoch count from two to one while keeping
full accepted-lineage replay, the four-example unseen bound, `2e-6`,
completion-only loss, the 16,384-token cap, and every gate unchanged. This
halves each lesson's exposure and tests update strength without adding or
selecting content based on challenge failures. The earlier round-11 adapter
interpolation branch already falsified simple post-hoc delta scaling, so it is
not repeated here. No sealed edital is accessed.

At the round-18 freeze, examples 122, 123, 124, 126, 127, 129, 130, and 131
share the minimum rejected-lineage count of two. Even ID sampling selects 122,
124, 129, and 131, the same mechanically balanced cohort used in round 15.
Examples 117–121, 125, 128, and 132 each have three attempts. The round-18
artifact is therefore expected to contain 111 complete-lineage replay rows and
four new rows, but only 115 updates because the epoch count is one.

## Round-18 result and structural action-balance freeze

Round 18 was rejected. One epoch preserved most of task 32 (0.8182→0.7273)
and improved inner checks 40→41, but whole-system fell to 0.399852,
weights-only fell to 0.328714, and neither locked long-context task learned:
tasks 40 and 41 both remained at 0.0. Halving exposure is therefore too weak.

Training-artifact structure identifies a generic imbalance. Each round-14–16
cohort contains 21 tool-call targets but only eight final-answer targets among
rows where tools are offered; the full replay artifacts contain 36 versus 15.
Before round 19, the factory adds opt-in deterministic minority oversampling
for this structural tool-call/final-answer action class. It never reads prompt
text, target content, domain, filename, or challenge score. Plain chat examples
are unaffected and repeated rows do not become new lineage.

Round 19 returns to 60 replay examples, four least-attempted pending examples,
two epochs, `2e-6`, completion-only loss, and the 16,384-token cap. At freeze,
examples 123, 126, 127, and 130 are the only pending rows with two attempts, so
the existing scheduler selects exactly that round-16 cohort. The 64 distinct
rows structurally contain 21 tool-call and eight final-answer targets with
tools offered; action balancing adds 13 deterministic final-answer repetitions,
for 77 training rows and 154 updates. Challenges and gates remain unchanged;
no sealed edital is accessed.

## Round-19 result and combined-control freeze

Round 19 was rejected narrowly. Whole-system moved
0.422395→0.418330 and inner checks 40→39, while weights-only improved
0.349224→0.387842 and ordinary retention stayed 11/12. The intended control
worked: tasks 32 and 36 preserved their strong final JSON scores, task 40 stayed
a valid unseen-document read (0.5), and task 41 stayed exact (1.0). This is the
first candidate to combine the transferred long-context ability with preserved
final schema behavior.

The remaining whole-system losses occurred on six other accepted abilities.
Before round 20, action balancing remains enabled and replay changes from 60 to
the complete 111-example accepted lineage. All pending examples now have three
rejected-lineage attempts, so even ID sampling over IDs 117–132 selects 117,
122, 127, and 132. That outcome is again two long-action and two final-answer
rows by immutable spacing, not content inspection.

The 115 distinct rows contain 36 tool-call and 15 final-answer targets with
tools offered. Structural balancing therefore adds 21 final-answer repetitions,
for 136 rows and 272 updates across two epochs. Learning rate, maximum length,
loss masking, model, locked challenges, ordinary retention, and promotion gates
remain unchanged. No sealed edital is accessed.

## Round-20 result and fixed backtrack freeze

Round 20 was rejected. Weights-only passed and inner checks stayed 40/40, while
tasks 32 and 36 improved to 0.9091 and 1.0. Whole-system fell to 0.410384,
however, and locked task 41 returned to repeated search (0.0). Complete replay
plus exact action-class balance over-stabilized the old policy and suppressed
the new transition.

Round 19 remains the closest rejected candidate: exact task 41, valid task 40,
preserved tasks 32/36, weights-only +0.0386, and whole-system -0.0041 with one
inner loss. Before any research evaluation, one 90% interpolation from champion
10 toward candidate 19 is frozen. It adds no training or data, is not registered
or deployed, and no alpha sweep is allowed on the locked development surface.
The prior 25%/50% round-11 backtracks lost the learned action; 90% is chosen to
make only a modest stability correction while retaining candidate 19's policy.
If it fails, interpolation is closed. No sealed edital is accessed.

## Fixed backtrack result and round-21 composition diagnosis

The one frozen 90% interpolation failed and the branch is closed. Whole-system
aggregate rose 0.422395→0.424427 and weights-only rose
0.349224→0.387842, but the whole-system matched-task gate had only three wins
against five losses and inner checks fell 40→38. Tasks 40 and 41 retained the
learned range behavior and tasks 32/36 retained final JSON, but the candidate
was neither registered nor deployed. No alpha sweep was run.

A completion-level audit of round 19's remaining whole-system losses isolates a
different generic gap. Retrieval returns an analogous correction, and the
candidate applies its method while paraphrasing away exact entities from the
current prompt. Examples include replacing named indices with “both adjustment
clauses,” replacing an allowed enum value with a synonym, and emitting malformed
JSON with duplicate keys. This is substantively narrower than forgetting the
domain, but it is a real source-fidelity defect for an extraction system. The
keyword grader also makes semantically equivalent wording look harsher, so the
raw answers—not only aggregates—remain part of the audit.

Before round 21, four owner-approved corrections are added through the visible
UI. They use unrelated clinical, engineering, finance, and compliance examples
to teach the general rule: an analogous precedent supplies a method or format,
but current-source names, values, frequencies, and schema enums must be retained
literally. They contain no held-out procurement prompt, answer, document ID, or
challenge content. The four rows are IDs 133–136 and have zero rejected-lineage
attempts, so the unchanged least-attempted selector chooses them mechanically.

Round 21 returns to the round-19 stability setting: 60 accepted-lineage replay
examples, structural tool-call/final-answer balancing, two epochs, `2e-6`,
completion-only loss, and the 16,384-token cap. Adapter 10 remains the baseline;
the sealed editais remain unread.

## Round-21 result and round-22 combined-cohort freeze

Round 21 was rejected. The four UI-entered cross-domain fidelity corrections
immediately raised the retrieval-assisted champion baseline
0.422395→0.434590 while weights-only stayed 0.349224, demonstrating useful
memory-layer learning before training. The candidate then improved weights-only
to 0.380081 with six wins and one loss, but whole-system fell to 0.378049 with
one win and six losses. Inner checks stayed 41 and retention stayed 11/12.

There is specific transfer rather than a uniform score artifact. On task 20,
the candidate preserved `INPC`, `CDI`, `annual`, and `quarterly` while applying
the comparison method learned from unrelated SOFR/EURIBOR material, improving
whole-system 0.25→0.75 and weights-only 0→0.25. The behavior did not generalize
reliably to task 5, task 16 still replaced an allowed enum with a synonym, and
task 32 regressed from final JSON to another search. Tasks 40/41 remained at
repeated search because this cohort contained no pending long-range examples.
The completion audit also caught a semantically unsafe task-14 answer that the
keyword score did not penalize. Adapter 21 was rolled back.

Before round 22, only the generic unseen-example bound changes from four to
eight. IDs 133–136 each have one failed attempt and IDs 117–132 each have three;
the unchanged least-attempted/immutable-ID selector therefore takes all four
source-fidelity rows and then evenly samples 117, 122, 127, and 132. The latter
cohort happens to contain two long-range and two final-answer trajectories.
Round 22 keeps 60 accepted-lineage replay examples, structural action balance,
two epochs, `2e-6`, completion-only loss, the 16,384-token cap, and every gate
unchanged. No held-out answer or sealed edital is used as training material.

## Round-22 result: in-memory config replication, not combined cohort

Round 22 did not run the intended eight-example intervention. Although the
config file had been changed, the already-running service correctly retained
the four-example setting loaded at startup. The registered lineage exposed this
before score interpretation: only IDs 133–136 were new, and the train JSONL and
adapter files were byte-identical to round 21.

The replication produced exactly the same baseline and candidate aggregates,
matched-task win/loss counts, inner score, and ordinary retention as round 21.
Adapter 22 was rolled back. This supports deterministic reproducibility under
identical artifacts, but it is not counted as new evidence for the curriculum.

Before round 23, the service is explicitly stopped and restarted so the frozen
eight-example bound is loaded. The selector must be verified from the adapter
lineage before result interpretation. Replay, balance, hyperparameters, gates,
and sealed-test rules remain unchanged.

Round-23 registration verifies IDs 118, 123, 126, 131, and 133–136. The earlier
provisional expectation of 117/122/127/132 omitted their extra round-20 attempt;
the lineage check caught that before any score was read. The verified old cohort
contains three long `read_lines` targets and one final JSON target. Combined
with the four plain fidelity corrections and 60 replay rows, structural balance
produces 83 training rows and 166 updates.

## Round-23 result: learned composition, unsafe aggregate promotion repaired

Round 23 combined the desired abilities. Weights-only improved
0.349224→0.392276, whole-system improved 0.434590→0.439024, inner checks rose
41→42, and retention stayed 11/12. Locked task 41 was exact, task 40 became a
valid read, task 16 weights-only used the exact schema enum, and task 36 retained
strong final JSON.

The pre-repair gate nevertheless made an unsafe deployment decision. Task 32
collapsed 0.8182→0 in both lanes, and weights-only task 23 collapsed
1.0→0.3333. Aggregate gains masked those established-capability losses. The
exact GovMachine harness was not run.

Before further training, the generic promotion gate gains a catastrophic
matched-task regression guard. It inspects scores only, never prompt content,
answers, domains, or task identities, and vetoes any matched locked-task drop of
0.5 or more in either lane. Focused tests pass 29/29. Applying the guard to the
preserved round-23 result flags whole-system task 32 and weights-only tasks 23
and 32.

The raw job result remains immutable evidence that the old controller said
`deployed`. Product state was corrected transactionally: adapter 23 is marked
rolled back, adapter 10 is restored as champion, and score history records the
safety re-audit. The second sealed edital remains unread.

## Round-24 hierarchical action-balance freeze

Before round 24, two generic safety changes pass 30 focused tests. First, the
new catastrophic matched-task guard vetoes any locked-task drop of 0.5 or more
in either evaluation lane. Second, incremental action balancing now balances
the bounded new cohort before balancing the complete new-plus-replay batch.
This prevents old replay finals from making a tool-heavy new update appear
balanced. Both mechanisms inspect scores or message structure only; neither
reads task text, model answers, domains, filenames, or challenge identities.

With adapter 10 restored as champion, the unchanged least-attempted selector
chooses IDs 119, 121, 124, 128, 129, 133, 134, and 136. Their structural classes
are three tool calls, two final answers, and three plain corrections. The local
balance pass adds one repetition of final row 128. The global pass then adds 13
final repetitions, producing 82 rows and 164 updates with the existing 60-row
replay, two epochs, `2e-6`, completion-only loss, and 16,384-token cap.

This selection and balance plan is frozen before training. Adapter 23 remains
rolled back, no exact GovMachine harness is run, and both sealed-edit rules are
unchanged.

## Round-24 result: range policy retained, first-action policy guarded

Round 24 was rejected safely. Its registered lineage and 82-row artifact matched
the frozen plan. Whole-system moved 0.434590→0.434775, weights-only moved
0.349224→0.390059, inner checks rose 41→42, and ordinary retention stayed 11/12.
The candidate made task 41 exact, made task 40 a valid range read, improved task
32 to 0.9091, and preserved task 36 at 0.9167.

The new catastrophic guard caught the remaining large regression: weights-only
task 23 changed from the correct bundle-index call to a premature file read and
fell 1.0→0.3333. The whole-system matched-task gate also failed with three wins
and five smaller losses, despite the tiny aggregate improvement. Adapter 24 is
rolled back and adapter 10 remains champion; the UI records the refused round
without changing the deployed-score headline.

The next intervention targets the general ordering distinction exposed by this
run: list/index an unknown collection before reading a member, but use a range
read after the source is identified. It will use checked sequences from unrelated
domains and generic completeness corrections entered through the visible UI.
No locked procurement text, tool name, task identity, or answer is eligible as
training material. No exact GovMachine or sealed-edit run occurs before a safe
promotion.

## Round-25 cross-domain collection-order freeze

Eight new examples were added through the visible final-user UI as IDs 137–144.
Six are paired checked sequences from three unrelated domains: litigation case
files, research datasets, and engineering drawing packages. In each domain one
example calls a list/index tool before any member name is known, and one example
answers with exact source entities after the list result already contains the
requested facts. The pairs use six invented tool names and contain no procurement
text, schema, filename, document ID, locked answer, or GovMachine API name.

Two plain corrections complete the cohort. One teaches an auditable recovery
when a remembered regulator source cannot be validated: retrieve a valid copy or
omit the claim, rather than answering only `No.` The other distinguishes a
90-day technical repair warranty from a monetary performance bond in a device
specification. The UI explicitly reports that these exact corrections are active
but transfer to similar questions is not yet proven.

All eight rows have zero rejected-lineage attempts, so the unchanged
least-attempted selector must choose exactly IDs 137–144. Their structural classes
are three tool calls, three final answers, and two plain corrections, so the new
cohort requires no local action repetition. The existing 60-row replay has a
13-action imbalance; the global structural pass therefore predicts 13 final
repetitions, 81 rows, and 162 updates across two epochs. Adapter 10, `2e-6`,
completion-only loss, 16,384-token cap, locked challenges, retention probes, and
all promotion guards remain unchanged. No exact GovMachine or sealed-edit run is
permitted unless this independently frozen round safely promotes.

## Round-25 result: index-first transfers, sufficiency boundary does not

Round 25 was rejected. The two new plain corrections raised the whole-system
baseline 0.434590→0.436622 without changing the 0.349224 weights-only baseline.
The candidate then fell to 0.404472 whole system and 0.319106 weights only;
inner checks rose 42→43 and ordinary retention stayed 11/12.

The targeted collection-order rule did transfer: task 23 stayed exactly correct
at 1.0 in both lanes, calling the unseen GovMachine bundle-index tool even though
training used only unrelated invented tools. The candidate failed at the next
state boundary. It answered after an insufficient search result on task 31 and
converted task 32's required JSON into factually correct prose. Both tasks
crossed the catastrophic threshold in both lanes and were vetoed. Tasks 40/41
stayed at the adapter-10 baseline because the short cohort contained no
long-range continuation.

Before round 26, the generic curriculum expands the state distinction rather
than weakening a gate. Checked sequences will cover: list/index when no member
is known; read an identified member when the current result is insufficient;
and finalize only after sufficient evidence, in the exact requested JSON schema.
Examples remain cross-domain and are entered through the visible UI. No locked
procurement prompt, answer, schema, tool name, document ID, or sealed source may
be copied into training.

## Round-26 three-state sufficiency freeze

Eight checked sequences were added through the visible UI as IDs 145–152. They
form cross-domain state-machine supervision rather than a task-specific answer
set. Litigation and research each contribute an initial list/index call, a read
call after the index identifies the relevant member, and an exact JSON final
after the read provides the requested fact. Engineering contributes the latter
two states: read the structural-note range identified by the sheet list, then
emit exact JSON after that range supplies the design load.

The sequences use only the invented case, dataset, and drawing tools introduced
in round 25. Their facts, filenames, record IDs, ranges, and JSON keys are all
unrelated to procurement. No GovMachine schema or tool name appears. The cohort
contains five tool-call and three final-answer targets. Hierarchical structural
balance therefore repeats final rows 147 and 150 once before the global pass;
the unchanged replay imbalance predicts 13 more final repetitions. With 60
accepted-lineage replay rows, the frozen artifact is 83 rows and 166 updates.

Because all eight examples have zero prior attempts, the unchanged selector must
choose exactly IDs 145–152. Adapter 10, two epochs, `2e-6`, completion-only loss,
16,384-token cap, locked challenges, retention probes, matched-task gates, and
catastrophic guard remain unchanged. No exact GovMachine or sealed-edit run is
permitted unless round 26 safely promotes.

## Round-26 result and round-27 tool-stage-balance freeze

Round 26 was rejected. Whole-system moved 0.436622→0.416297, weights-only moved
0.349224→0.347191, inner checks fell 42→40, and ordinary retention stayed 11/12.
The intended sufficiency repair worked: tasks 31 and 32 preserved their source
continuation and exact JSON behavior in both lanes, and task 36 stayed strong.
Weights-only task 23 nevertheless fell 1.0→0.3333 and task 25 fell 0.5→0.

The generic action balancer classified all tool calls together even though the
new cohort had two initial calls and three continuation calls. Before round 27,
a structural stage pass balances initial-tool and continuation-tool targets
inside the bounded cohort, then the existing local and global tool-vs-final
passes run. The classifier uses only message roles and whether earlier assistant
turns contain tool calls; it does not inspect text, tools, arguments, domains, or
task identities. Focused tests, compilation, and diff checks pass.

With adapter 10 still champion, IDs 137–152 each have one failed attempt. Even
immutable-ID sampling of that tie selects IDs 137, 139, 141, 143, 146, 148, 150,
and 152. Structurally this is four initial calls, one continuation call, two
finals, and one plain correction. Stage balance repeats continuation row 146
three times; local action balance then repeats finals 150 and 152 three times
each. The unchanged replay imbalance adds 13 global final repetitions. The
frozen round therefore predicts 90 rows and 180 updates with the existing 60-row
replay, two epochs, `2e-6`, completion-only loss, and 16,384-token cap.

The service must be restarted before round 27 so the stage pass is active.
Every promotion gate remains unchanged. No exact GovMachine or sealed-edit run
is permitted unless the candidate safely promotes.

## Round-27 result and bounded round-28 stabilization freeze

Round 27 was rejected. Whole-system fell 0.436622→0.391907, weights-only fell
0.349224→0.326866, inner checks fell 42→38, and ordinary retention stayed 11/12.
The stage repair did its job: task 23 remained exact in both lanes and task 32
kept JSON. However, nine local state/action repetitions plus 13 global final
repetitions made the short synthetic cohort too influential. Tasks 31 and 35
prematurely finalized incomplete evidence, task 25 selected an unoffered tool,
and task 36 lost a schema field.

The selector now chooses the complementary one-attempt rows 138, 140, 142, 144,
145, 147, 149, and 151. Their structural classes are one initial call, two
continuation calls, four finals, and one plain correction. Stage balance repeats
initial row 145 once; tool-vs-final balance is then exact and the global pass
adds the established 13 final repetitions. The predicted artifact is 82 rows
and 164 updates.

Round 28 is one precommitted stabilization attempt: learning rate changes from
`2e-6` to `1e-6`, while two epochs, adapter 10, 60-row replay, completion-only
loss, 16,384-token cap, locked challenges, retention probes, and every promotion
guard remain unchanged. No examples are added. If it fails, no further Gemma-4
adapter tuning is allowed on this development surface before reassessing the
backbone or optimization method. No exact GovMachine or sealed-edit run occurs
without a safe promotion.

## Round-28 result: stabilization fails and Gemma-4 adapter tuning stops

Round 28 matched its frozen cohort and artifact exactly: IDs 138, 140, 142, 144,
145, 147, 149, and 151; 82 rows; 164 updates; `1e-6`; and continuation from
adapter 10. It was rejected. Whole-system fell 0.436622→0.359756, weights-only
fell 0.349224→0.327236, inner checks stayed 42→42, and ordinary retention stayed
11/12.

The raw audit shows a real but non-composable learned behavior. Task 23 retained
the exact initial bundle-index action in both lanes, and task 36 stayed at
0.9167. But tasks 31 and 35 prematurely finalized, and task 32 rendered correct
facts as prose rather than required JSON; all three fell to zero in both lanes.
Tasks 40 and 41 remained unlearned. The working-task guard vetoed the candidate
and adapter 10 remains champion.

The precommitted stopping rule is active: no more Gemma-4 LoRA tuning may use
this development surface until the experiment changes backbone or optimization
method. Gates remain fixed, no failed-evaluation answer becomes training data,
no exact GovMachine harness was rerun, and the second sealed edital remains
unread.
