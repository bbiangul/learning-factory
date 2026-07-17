# Learning Receipts
## Study Protocol for Distinguishing Remembering, Verified Capability, and Model Learning

**Status:** preregistration draft; no participant results are claimed.  
**Date:** 2026-07-12

## 1. Candidate paper

**Working title:** *Learning Receipts: Helping Users Distinguish Remembering,
Verified Capability, and Model Learning*

**Research question:** Can a nontechnical user correctly determine what an AI
assistant retained, what it verified, what transfers, and whether a model update
was deployed?

The scientific manuscript in `PAPER_ATTRIBUTION_FIRST.md` defines the evidence
states. This study tests whether exposing those states improves user
understanding. It does not test model accuracy or establish new learning
capability.

## 2. Motivation

Common assistant interfaces use one broad term—such as *memory*, *learned*, or
*improved*—after several technically different events. A saved note may be
available only through retrieval. An exact correction may not transfer to a
paraphrase. A verified tool may generalize deterministically without changing
model weights. A trained candidate may be rolled back.

Learning Factory's current interface replaces one broad state with four:

- workspace notes;
- active corrections;
- checked tools; and
- practiced abilities.

After each teaching action, a **learning receipt** states what changed, how it was
checked, what works now, and what remains unproven. The internal v352 browser
audit established that the interface renders these states consistently. It did
not establish that final users understand them better.

## 3. Hypotheses

- **H1—Attribution:** Participants using learning receipts will more accurately
  identify which persistent mechanism changed.
- **H2—Transfer calibration:** Participants using learning receipts will make
  fewer false claims that an exact correction or retrieved note transfers to new
  tasks.
- **H3—Rollback comprehension:** After a failed practice attempt, participants
  using learning receipts will more accurately identify that the prior version
  remains active.
- **H4—Usability cost:** Any comprehension gain will not require materially more
  task time or perceived effort.
- **H5—Appropriate trust:** Receipt users will better align confidence with the
  available evidence rather than simply reporting lower trust.

## 4. Conditions

Use the same backend state, outputs, latency, and task order in both conditions.
Only evidence presentation changes.

### Control: conventional adaptation messaging

- A single **Learned** count.
- Short confirmations such as “Saved,” “Learned,” and “Training complete.”
- Aggregate progress score.
- No explicit separation between retrieval, correction checks, tools, and model
  versions.

### Treatment: attribution-first learning receipts

- Separate notes, corrections, checked tools, and practiced abilities.
- Receipt after each action: what changed, how checked, what works, what is not
  proven.
- Independent evaluation shown as **Not measured** when absent.
- Explicit **New version kept** or **Previous version kept** after practice.

The control should be plausible and usable, not intentionally deceptive or
broken. Both interfaces must accurately report success or failure at their own
level of detail.

## 5. Participant workflow

Participants act as the owner of a fictional equipment-repair business. No
technical or machine-learning knowledge is required.

1. Create a workspace.
2. Teach the assistant the private name of a service plan.
3. Ask what plan exists and inspect the answer.
4. Correct a wrong answer and re-ask the exact question.
5. Predict whether a paraphrased question is now proven.
6. Add examples for a deterministic pricing or routing rule.
7. Run the rule on a new input.
8. Start practice on corrections.
9. Observe a candidate that fails its separate challenge and is rolled back.
10. Inspect progress and decide what the assistant can reliably do.

The underlying event sequence is fixed so every participant sees one retrieval
success, one exact correction, one verified-system capability, and one failed
parametric practice attempt.

## 6. Measures

### Primary outcome

**Attribution comprehension score:** percentage correct on preregistered questions
covering:

- whether information is usable only with notes;
- whether weights changed;
- whether the exact correction was checked;
- whether a paraphrase is independently supported;
- whether a tool can compute an unseen input;
- whether the practice candidate was deployed;
- which version will answer the next request; and
- what evidence is still missing.

Questions must be written before data collection and scored against the backend
event ledger, not participant interpretation.

### Secondary outcomes

- false-transfer claims;
- false-weight-change claims;
- rollback comprehension;
- task completion rate;
- time per teaching action;
- correction recovery rate;
- perceived effort using a short validated workload scale;
- confidence for each comprehension answer;
- calibration error between confidence and correctness;
- qualitative explanation of “what the assistant learned.”

Avoid a generic satisfaction score as the primary outcome. A visually pleasing
interface can still teach the wrong mental model.

## 7. Design and analysis

Use a randomized, counterbalanced within-participant design if the prototypes can
be presented with two different fictional businesses and isomorphic content.
This controls for individual technical familiarity. Randomize interface order and
business scenario. If carryover remains visible in pilot testing, switch to a
between-participant design.

Before confirmatory recruitment:

1. run a small usability pilot to detect unclear questions and broken flows;
2. freeze the two interfaces and event scripts;
3. freeze the comprehension answer key;
4. perform a power analysis from the pilot effect and variance;
5. preregister exclusions, primary analysis, and stopping rule; and
6. record anonymized interaction events required to reproduce every score.

Primary analysis should compare attribution-comprehension scores with participant
and scenario effects appropriate to the final design. Report effect sizes and
confidence intervals, not only significance. Analyze time and effort as costs,
not evidence against the comprehension result by default.

## 8. Inclusion, ethics, and privacy

- Recruit adults who regularly use conversational assistants but do not work
  professionally in machine learning.
- Record technical familiarity before assignment; do not exclude ordinary power
  users post hoc.
- Obtain informed consent and permit withdrawal.
- Use fictional business data only.
- Do not collect API keys, private documents, or real corrections.
- Store participant identifiers separately from event logs.
- Obtain the appropriate ethics or institutional determination before recruitment
  or public release of participant data.

## 9. Falsification criteria

The UX thesis is not supported if:

- attribution comprehension does not improve;
- improvement appears only on terminology recall rather than scenario decisions;
- receipts materially increase abandonment or prevent task completion;
- participants interpret **checked tool** as a weight update;
- participants still believe a rolled-back candidate is active; or
- the result disappears after controlling for interface order and technical
  familiarity.

A null result should be published as evidence that backend attribution does not
automatically translate into a useful user mental model.

## 10. Paper outline after data collection

1. Adaptation language creates ambiguous user promises.
2. Design of the evidence-state model and learning receipts.
3. Controlled interface comparison.
4. Attribution, transfer, rollback, time, and calibration results.
5. Qualitative mental models.
6. Design implications for memory and continually adapting assistants.
7. Limitations: fictional workflow, short exposure, and no longitudinal trust
   measurement.

## 11. Current evidence boundary

The rendered owner journey, receipts, progress ledger, 390 px layout, and clean
browser console are documented in
`docs/runs/v352_nontechnical_ui_ux_20260711/UX_EVALUATION.md`. The competitor
desk audit is documented in
`docs/runs/v353_competitor_usability_20260711/USABILITY_COMPARISON.md`.

Neither artifact contains participant evidence. Until this protocol is executed,
the allowed claim is: **the interface exposes distinct learning states and works
through the tested browser journey**. The claim that it improves nontechnical
user understanding remains open.
