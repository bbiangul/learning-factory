# v281: External publishability review of PAPER_SUBMISSION.md (2026-07-05)

Reviewed: `docs/paper/PAPER_SUBMISSION.md` (452 lines), line by line,
cross-checked against `docs/paper/PAPER.md` (paper of record) and against
run artifacts under `docs/runs/`; four load-bearing citations verified
against arXiv; fresh preemption sweep (post-Feb-2026 literature) performed.
Reviewer stance: adversarial external referee.

---

## 1. Line-level issues

### 1.1 BLOCKING — the recut violates its own derivation statement (lines 3-10 vs Section 5.4)

Line 8-9: "this recut adds no new claims, and where a claim from the full
paper repeats here, its boundary language is preserved verbatim."

Section 5.4 (lines 371-391, the trust-in-store study, v275) appears
NOWHERE in `PAPER.md`. Verified: `grep v275 docs/paper/PAPER.md` returns
nothing; the artifact exists at
`docs/runs/v275_context_vs_weights_20260705/` and the recut's numbers
(0.067 / 0.933 / 1.000 / 0.467; 24 distractors; refuted registered
prediction) all match the artifact — the science is fine, the provenance
statement is false. Worse, line 374-375 says "same bridge-result status as
the paper of record's Sections 6.5-6.8," implying it is in the record.
PAPER.md's header says "updated through v280," so v275's absence there is
itself an omission. **Fix (pick one):** add a v275 subsection to PAPER.md
Section 6.x + artifact map, OR reword the recut header to "adds one
post-record bridge result (Section 5.4, v275), reported under the same
bridge-status caveats." The claim-boundary audit should gate the recut too
— right now a derived document making an unaudited claim is exactly the
drift class Section 4.1 says was already caught once.

### 1.2 Leak-check contradiction (lines 37-38 and 176-177 vs line 377)

Abstract and Section 3 state instrument validity as "frontier prompt-only
scores 0.0 on every rung" (presented as a property of the instrument).
Section 5.4 then reports Sonnet 5 prompt-only = 0.067 mean with L4 =
0.333. These are different runs (v255 vs v275), but the recut never
reconciles them, and the L4 number matters: property probes
(commutativity, identity) are effectively binary/ternary, so a nonzero
guess rate is expected and "0.0 on every rung" cannot be an invariant.
**Fix:** qualify the abstract/S3 claim as "scored 0.0 on every rung in the
instrument's first deployment (v255)" and add one sentence noting L4 has a
nonzero guess floor (v275 measured prompt-only L4 0.333), so validity
should be stated as "at or below guess rate," not zero.

### 1.3 Misattributed comparison (lines 336-338; same defect in PAPER.md abstract lines 89-92)

"On virgin, adversarially-authored, hash-locked tasks, the production path
scores 1.000 on legal (n=10) against Sonnet 5 prompt-only 0.500 — but
loses decisively on novel coding (0.405 vs 0.939) and numeric
multi-constraint architecture verdicts (0.295 vs 0.975)."

Per PAPER.md Section 7.3, the architecture numbers come from the **v254
in-session frozen tasks, not the virgin hash-locked set**, and **0.975 is
Sonnet WITH the rulebook** (prompt-only was 0.533). Two errors in one
clause: wrong task provenance, and an asymmetric lane silently mixed into
a prompt-only comparison list. Note this compression originates in the
paper of record's own abstract — fix it in both documents. **Fix:** "...and,
on the separate v254 architecture session's frozen tasks, loses on numeric
multi-constraint verdicts (ours 0.295 vs Sonnet prompt-only 0.533,
Sonnet+rulebook 0.975)."

### 1.4 Overcompressed internalization arc (line 58)

Abstract: "verified a genuine internalization arc (0.0 to 1.000 bare-lane
after one measured data-preparation fix, factorially decomposed)." Section
5.1's own decomposition: the fix took 0.067 -> 0.733; coverage to 400
examples took it to 1.000. "0.0 to 1.000 after one fix" attributes the
whole arc to F11. (PAPER.md's abstract has the same defect at line 66-69.)
**Fix:** "0.0 to 0.733 after one measured fix, 1.000 with added data
coverage — factorially decomposed."

### 1.5 "Identical corruption class" is asserted, not measured (lines 62-63, 385-386)

The 12/12 rejection is v261-C's 30-item stream (subtle falsehoods in
invented-math write-ups) — a different experiment from v275's single
drifted formula line. "The identical corruption class was rejected 12/12"
borrows v261-C's result as if it were run against the v275 corruption.
**Fix:** "the same class of subtle numeric drift was rejected 12/12 in the
corruption-at-scale study (v261-C)."

### 1.6 Dropped caveats and asymmetry-softening (minor)

- Line 318: "survived a two-domain forgetting check" — the record says
  math sits at 0.733 (vs 1.000 single-domain) after shuffling, "mild
  capacity sharing." Restore the caveat.
- Line 351: "26B-total MoE; disclosed" — the record says
  "26B-total/**4B-active** MoE." Dropping "4B-active" makes the agents'
  brain advantage look bigger than it is; restore (it actually helps you).
- Line 92: "verbatim in spirit" is an oxymoron; say "condensed from."
- Section 4 bullets drop all V-artifact IDs (V45, V222, V54, V61, V228...)
  that PAPER.md carries. For a submission whose thesis is hash-recorded
  auditability, keep the IDs — they are the evidence pointers.
- Line 141: "whose weak/unstable weight-gain findings" — SEAL's abstract
  self-describes positively; the weak-gains/forgetting reading comes from
  its results/limitations. Soften to "whose modest, sometimes unstable
  weight gains and acknowledged forgetting limitation."

### 1.7 Unverified figure to re-check before submission

PAPER.md line 277 cites MPBench at "3240 targeted poisoning cases." The
arXiv abstract and search results confirm the two evaluated systems and
ASR framing but not the 3240 figure; verify against the paper body before
submission (the recut wisely omits the number — keep it omitted or verify).

---

## 2. Novelty spot-check (web-verified 2026-07-05)

**Citation accuracy — all four load-bearing citations check out:**

- **SE-Bench (arXiv:2602.04811)** — VERIFIED. "SE-Bench: Benchmarking
  Self-Evolution with Knowledge Internalization": obfuscated NumPy with
  randomized identifiers, closed-book evaluation, names the "Open-Book
  Paradox" (open-book training inhibits retention). Characterization in
  the recut is accurate; abstract shows no 5-level ladder, no untaught
  property probes, no wipe-retest — the differentiation holds.
  https://arxiv.org/abs/2602.04811
- **MPBench (arXiv:2606.04329)** — VERIFIED core. "From Untrusted Input to
  Trusted Memory": memory poisoning on OpenClaw and HERMES (avg ASR
  50.46%, RSR 41.05%), four write channels, nine vulnerabilities. "Same
  two commercial agents" is correct. Nuance: MPBench ran them on
  GPT-OSS-120B; yours on a Gemma-4 26B MoE — different brains, worth one
  clause. https://arxiv.org/html/2606.04329
- **SEAL (arXiv:2506.10943)** — VERIFIED. "Self-Adapting Language Models":
  self-edits -> SFT weight updates. See 1.6 for framing softening.
  https://arxiv.org/abs/2506.10943
- **New News (arXiv:2505.01812)** — VERIFIED. Measures the FT-vs-ICL gap
  on novel information (math, coding, discoveries, events); "contextual
  shadowing" confirmed. https://arxiv.org/abs/2505.01812

**Preemption sweep (new work since Feb 2026) — core claims survive, one
citation gap found:**

- *Generalization-ladder on invented ops + amnesia decomposition*: NOT
  preempted. Nothing found combining invented operations, an ordered
  ladder, untaught-property probes, and a wipe/empty-cwd rediscovery
  control. Closest new neighbors remain the ones already cited (SE-Bench;
  LTM-security survey's "Verified Forgetting," arXiv:2604.16548; Agentic
  Unlearning, arXiv:2602.17692). New: MEMPROBE (memory stores as auditable
  post-interaction artifacts) — adjacent to the wipe-audit agenda, worth a
  cite in the memory-audit neighbor list, does not do learn->wipe->retest.
- *Verified-internalization format-x-volume factorial*: NOT preempted.
  Chat-template correctness is now widespread practitioner lore (e.g.
  ChatInject, ICLR 2026, arXiv:2509.22830, abuses templates adversarially;
  fine-tuning guides warn about template mismatch), but no measured
  factorial interaction on internalization was found. The recut's careful
  "we claim the interaction, NOT the bare template effect" boundary is
  exactly right and should not be weakened.
- *Claim-boundary / self-gating protocol*: **citation gap — two new
  near-neighbors must be cited and differentiated.**
  1. **EviBound** (arXiv:2511.05524), "Evidence-Bound Autonomous Research":
     dual governance gates requiring machine-checkable evidence (approval
     gate + artifact-verification gate; claims propagate only with
     queryable run IDs and artifacts). https://arxiv.org/pdf/2511.05524
  2. **ScientistOne** (arXiv:2605.26340): a "Chain-of-Evidence Integrity
     Audit" that post-hoc checks whether paper claims are supported by
     code/evaluator-output/bibliography artifacts.
     https://arxiv.org/pdf/2605.26340
  Both gate *research claims against artifacts* — the recut's line 147
  ("SEVerA verifies agent code where our protocol verifies evaluation
  claims and the document that states them") is no longer the nearest
  contrast. Differentiation that survives: yours gates a *human-authored
  paper of record* with a forbidden-phrase grounding rule for model-credit
  sentences, an external-admission contract that provably rejects the
  project's own fixtures, and reported self-failures; theirs govern
  autonomous-research pipelines. Not preemption, but a reviewer who finds
  EviBound first will call Section 4 incremental unless you cite it.

---

## 3. Verdict

**Publish-worthy? YES — as an arXiv preprint immediately, targeted at a
workshop (evaluation / self-improving agents / benchmarking track) in the
same cycle.** Main-conference acceptance (NeurIPS/ICLR/ICML main track) is
premature until at least one external gate closes: the paper's own 0/3
boundary is the honest reason, and reviewers will use it.

**Why (5 strengths):**

1. The instrument genuinely discriminates — the same apparatus refused
   credit (nine gate-refused adapters at bare 0.0), certified the arc
   (0 -> 1.000 with the mechanism factorially decomposed), and caught a
   commercial agent's fake retention (0.733 -> ~0.0 empty-cwd). Symmetric
   positive/negative use of one instrument is rare and convincing.
2. The empty-working-directory rediscovery control is, per this sweep,
   still without precedent — a small, immediately reusable methodological
   contribution any memory-agent evaluator can adopt tomorrow.
3. The honest-claims protocol is credibility-generating in a way most
   "we evaluated carefully" sections are not: a FAILED pre-registered
   replication adjudicated against the authors' own claim, plus two
   reported failures of the honesty machinery itself.
4. Every number traces to a hash-recorded artifact with named run IDs;
   the boundary (0/3 external gates) is machine-checked rather than
   prose-promised. Reviewers can attack the design, not the bookkeeping.
5. The related-work discipline (claim-the-combination, "no precedent
   found" instead of primacy, must-cite/do-not-claim lists) survived an
   adversarial citation check: 4/4 load-bearing citations verified
   accurate, including two from 2026 that a sloppier paper would have
   mischaracterized.

**3 biggest acceptance risks:**

1. **Self-authored everything + 0/3 external gates.** One person wrote
   the domains, tasks, and validators, and the headline metric is
   validator-in-the-loop contract satisfaction. The paper discloses this
   admirably, but disclosure does not neutralize it: a referee can still
   say "rigorously audited self-graded homework." External gate closure is
   the only full answer.
2. **Statistical fragility.** 2-4 items per ladder rung, n=15 agent
   benchmark, n=10 virgin legal, single runs for 5.4 and all bridge
   results. The saturated binaries help, but any reviewer computing a
   binomial CI on a rung score will wince.
3. **A fast-moving concurrent field makes combination-novelty a thin
   moat.** SE-Bench (Feb), MPBench (Jun), EviBound, ScientistOne CoE — the
   individual components are being published monthly. If review takes six
   months, the combination claim needs the differentiation table to be
   airtight, and the EviBound/ScientistOne gap (Section 2 above) is
   exactly the kind of miss that flips a borderline review.

---

## 4. Recommendation: **FIX, then GO (arXiv + workshop)**

Minimal fix list, in priority order — all wording-level, no new
experiments required:

1. Resolve the 5.4/v275 provenance contradiction (issue 1.1): add v275 to
   PAPER.md or amend the recut's "adds no new claims" header. Gate the
   recut with the claim-boundary audit.
2. Qualify the "frontier prompt-only 0.0 on every rung" validity claim
   with the v275 leak-check numbers and the L4 guess floor (issue 1.2).
3. Correct the architecture-verdict attribution and lane labeling in both
   abstracts (issue 1.3).
4. Restate the arc as 0.0 -> 0.733 (fix) -> 1.000 (coverage) in both
   abstracts (issue 1.4); reword "identical corruption class" (1.5).
5. Add EviBound (arXiv:2511.05524) and ScientistOne's CoE audit
   (arXiv:2605.26340) to Section 2 / Related Work with one-clause
   differentiation; add MEMPROBE to the memory-audit neighbors; verify or
   drop MPBench's "3240 cases."
6. Minor: restore "4B-active," the 0.733 forgetting caveat, and V-artifact
   IDs in Section 4; soften the SEAL characterization; fix "verbatim in
   spirit."

With 1-5 done, this is a GO for arXiv posting and a strong workshop
submission; hold the main-track attempt until at least the blind-review
external gate has real returns — at which point the same paper, with that
gate closed, is a credible conference submission.

---

Sources consulted:
- https://arxiv.org/abs/2602.04811 (SE-Bench)
- https://arxiv.org/html/2606.04329 (MPBench)
- https://arxiv.org/abs/2506.10943 (SEAL)
- https://arxiv.org/abs/2505.01812 (New News)
- https://arxiv.org/pdf/2511.05524 (EviBound)
- https://arxiv.org/pdf/2605.26340 (ScientistOne / Chain-of-Evidence audit)
- https://arxiv.org/html/2604.16548v2 (LTM security survey)
- https://arxiv.org/pdf/2509.22830 (ChatInject, ICLR 2026)
- Local artifacts: docs/paper/PAPER.md, docs/paper/PAPER_SUBMISSION.md,
  docs/runs/v275_context_vs_weights_20260705/report.md
