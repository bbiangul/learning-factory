# Adversarial self-review — logical gaps, ungrounded claims, beatable write-ups

Date: 2026-06-14. Purpose: attack our own thesis, implementation, and paper the way a skeptical
reviewer or competitor would. Ordered by severity. Each item has a **Status** and a **Fix**.

Frontier reference (current, Artificial Analysis GDPval-AA, Jun 2026, Elo from LLM-judged blind
pairwise over the full 220-task agentic benchmark with browsing+shell): **Claude Fable 5 = 1932,
Claude Opus 4.8 = 1890, GPT-5.5 (xhigh) = 1769, Opus 4.7 = 1753, Gemini 3.5 Flash = 1657.** These
are Elo on the full agentic set — **NOT** directly comparable to our local pairwise-vs-gold-reference
win-rate. That non-comparability is itself one of the findings below.

---

## Tier 1 — claims that get killed in review

### 1. "50% win, level with the frontier" was apples-to-oranges (three confounds). **[FIXED in paper]**
- **Task set:** the frontier number is over all 220 tasks/44 occupations; ours is the *text-only*
  subset that excludes the artifact-bound tasks where small models fail (we ourselves drop 6 occ as
  "<0.4 artifact-bound"). We compared on the easy half.
- **Judge:** frontier Elo uses a strong evaluator over anonymized pairs; ours is Qwen-7B. Our own
  §5.5 shows the LLM judge runs +0.08 lenient.
- **Counting rule:** our dual-order demotes any position-flip to *tie*, suppressing our win count
  relative to a single-pass judge. Not even the same statistic.
- **Fix applied:** abstract/§5.7 no longer assert equivalence with any frontier model. We present
  the current GDPval-AA Elo standings as *context*, state our number as a *local, non-comparable
  lower bound* (vs gold reference, 7B judge, text subset), and quote judge-reliability alongside it.

### 2. The flagship 0.41→0.90 ablation is n=1, single run, author-graded. **[OPEN — disclosed]**
One task, one seed, no CI; grader is an author (confirmation bias). The abstract leads with it.
**Fix:** reframe as an existence proof / illustrative case, not a headline; add seeds + a held-out
set of ablation tasks before any load-bearing claim. Disclosed in Limitations now.

### 3. Grader circularity: "agrees with human experts" = agrees with the authors. **[FIXED wording]**
§5.5's "human" is the authors, who also grade the ablation/breadth and built the system. That is
not independent expert validation (which is GDPval's whole point). **Fix applied:** the paper now
says "author-graded" explicitly and flags the absence of independent human grading as a limitation.

---

## Tier 2 — the scientific core is weaker than it reads

### 4. The generalization effect (+0.06) sits inside its own noise floor. **[OPEN — highest priority]**
Control deltas: Exp 1 **+0.07**, Exp 2 **−0.05**, Exp 3 **−0.02**. The control ("nothing should
move here") swings ±0.05–0.07 with no causal reason — i.e. the noise floor is ≈ the +0.06 effect.
With n=1–2 held-out tasks, single seed, LLM-graded ~15-criterion rubric (+0.06 ≈ one criterion),
there is no significance. **As written, "generalization is REAL" is not supported; "suggestive,
within noise, needs replication" is.** **Fix:** rerun Exp 2/3 with ≥5 seeds, report mean ± CI for
held-out AND control, and only claim an effect if held-out Δ clears the control's CI. Until then,
downgrade the language. (Paper §5.6 softened; experiments.md flags it.)

### 5. It's within-occupation transfer, not the cross-domain thesis. **[OPEN — disclosed]**
"Generalization" = a held-out task from the *same* occupation as training. The strong thesis
(domain books → solve *new* problems in that domain) is cross-task within a domain at best, and the
even stronger cross-domain claim is untested. Could be shallow occupation-phrasing pickup. **Fix:**
add a genuinely held-out *sub-skill* (train on topic A of an occupation, test on topic B never
mentioned in training) and a cross-occupation transfer probe.

### 6. The no-leakage firewall is asserted, not enforced. **[OPEN]**
Injected domain-knowledge queries are built from *train-task keywords*; held-out tasks share the
occupation's vocabulary. Plausible overlap path. **Fix:** compute n-gram / embedding overlap between
the injected knowledge text and the held-out rubric+prompt; report it ≈0, or filter to enforce it.

---

## Tier 3 — internal inconsistencies that erode trust

### 7. What model IS "the system"? **[FIXED wording]**
Abstract said "a single 4B model fixed"; the win-rate headline is 12B (and a "4B/12B mix"); the
scale control is 4B→12B. **Fix applied:** the paper now states per-result which base model produced
each number, and frames 4B as the primary subject with 12B explicitly labelled where used.

### 8. The headline metric and the thesis are measured on disjoint sets. **[OPEN — disclosed]**
Thesis: "tools/verification, not parameters, bind." The win-rate *excludes* the artifact-bound
tasks where tools bind. So the 50% is computed on exactly the subset where the claimed bottleneck is
absent, then used to support a claim about that bottleneck. **Fix:** either (a) include artifact
tasks in the win-rate (with the tools active) so the thesis is tested where it bites, or (b) state
plainly that the win-rate measures document-task competence only.

### 9. "Loses outright only once (since fixed)" stitches three incompatible measurements. **[FIXED wording]**
The 26-set is the *old heterogeneous* deliverables judged by *Qwen dual-order* (Audio loss present);
the "since fixed→tie" came from a *different regenerated* deliverable judged by *me*; the uniform
regen that would settle it is still running. **Fix applied:** the "since fixed" parenthetical is
removed pending the uniform-12B run being judged by the same dual-order judge.

### 10. Number drift. **[FIXED]**
"102 tests" (abstract) vs "95" (appendix) vs 105 (actual). Four breadth subsets (35/30/26/22 occ)
with no overlap map. **Fix applied:** test count reconciled to the live number; a one-line subset
map added.

---

## Tier 4 — the validators themselves are unvalidated

### 11. Judge reliability was never measured — and the 46% tie rate is a warning. **[FIX IN PROGRESS]**
If a 7B judge can't discriminate two plausible deliverables, dual-order "flips" are noise and "tie"
absorbs it; "50% win" could be 50% of coin-flips. **Fix in progress:** instrumented
`winrate_judge_detailed` + the win-rate script now log **per-order verdicts** and report
**inter-order agreement** (chance ≈ 33% for a 3-way verdict). Decision rule: agreement far above 33%
⇒ the judge discriminates and ties are real parity; near chance ⇒ the win-rate is hollow. To be run
on the uniform-12B set.

### 12. `verify_products` / `verify_citations` have no measured precision/recall. **[OPEN]**
Claimed "cleanly discriminates" on **n=2**. Real failure modes: DDG throttle → empty → flags
everything fabricated (false positives); obscure-but-real product → false fabrication; coincidental
token match → false pass. Jaccard≥0.6 has no ROC. **Fix:** build a small labelled set (≈20 real +
20 fabricated citations/SKUs), report precision/recall/threshold sweep; treat the verifiers as
calibrated only after that.

### 13. The fact-checker verifies existence, not support. **[OPEN — disclosed]**
A real paper cited for a claim it doesn't make passes `verify_citations`. "Citations real" ≠
"citations support the text." **Fix:** add a claim-entailment check (retrieve the abstract, ask the
judge whether it supports the sentence) before claiming verification closes the grader gap.

---

## The honest flip side (a possible false NEGATIVE)
Dual-order demotion is conservative: it also turns noisy *real wins* into ties. If the judge is
reliable, the true win-rate may be *above* 50%. The metric currently cannot separate "genuine tie"
from "judge couldn't decide" — which is exactly why item 11 (reliability) gates interpretation.

## What is genuinely solid (kept, not inflated)
- Position-bias discovery + dual-order fix; correcting our own earlier same-family explanation.
- The two-gap framework (elicitation vs knowledge) — supported by the Compliance/Audio cases.
- Rehearsal > merging at 4B; the real-weights no-mocks pipeline; cross-platform/model-agnostic.

## Priority order for closing
1. **#11 judge reliability** (gates whether the win-rate means anything) — in progress.
2. **#4 generalization seeds+CIs** (gates the scientific core claim).
3. **#1/#3/#9 framing fixes** in the paper — applied.
4. **#12 verifier precision/recall**, **#13 entailment**, **#6 leakage measurement**, **#5 cross-domain probe** — backlog.
