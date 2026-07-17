# v296 — Unified chat (one box: ask OR teach) + manual stress evaluation

**Date:** 2026-07-06 · **Evaluator:** manual, item-by-item (F41 discipline)
**Feature:** the chat composer now handles BOTH asking and teaching. `mode:"auto"`
classifies each turn (`classify_turn`, src/learning_core/learning/intent.py); a TEACH
turn routes through `engine.learn()` (auto-lanes → notes/skill/weights, train+gate),
an ASK turn takes the answer path. `mode:"ask"|"teach"` force it — the one-click
override chips in the UI ("Actually, that was a question →" / "Learn this instead →").

## Design principle (found during the stress test, now load-bearing)

**Teaching is the costly direction** — it writes into the workspace. Answering a fact
is recoverable in one click; silently filing "thanks!" as company knowledge is noise
forever. So every ambiguity defaults to ASK, and only explicit assertion signals
(declarative sentence with a verb, pasted block, colon-structured data, or a
low-confidence model tiebreak) reach TEACH.

## Stress test — hand-judged, every item read

| Battery | Cases | First run | After fixes |
|---|---|---|---|
| Tuning battery (adversarial) | 48 | **37/48 (77%)** | 48/48 |
| **Hold-out** (untuned, fresh) | 19 | — | **18/19 (95%)** |

The hold-out number is the honest one: cases written AFTER the fixes, not tuned on.
The 1 hold-out miss ("Nunca aceitamos devoluções sem recibo." — a verb outside the
lexicon) is resolved by the model tiebreak the API always supplies; verified live
with the real 4B: `teach (low) — "ambiguous; model tiebreak → statement"`.

### Failure modes found on the first run (all fixed, all locked in tests/test_intent.py)

| # | Failure | Example | Severity | Fix |
|---|---|---|---|---|
| S1 | Small talk FILED AS FACT | "thanks!" → teach (medium) | **bad** — permanent noise | small-talk/gratitude detector → ask |
| S2 | '?' mid-turn missed | "What's the fee? It used to be $5." → teach at **high** conf | **worst** — trains on a clear question | short single-line turn opening with a question → ask |
| S3 | Bare noun-phrase → fact | "refund policy", "The VAT rate on digital goods" | medium | a fact must assert (verb check); verb-less fragment → lookup |
| S4 | Lookup verbs read as facts | "Check if we are open on holidays" | medium | check/look up/find out/verify → ask cues |
| S5 | Shout/math fragments filed | "URGENT!!!", "2+2" | low | covered by S3's no-assertion rule |
| S6 | PT facts flipped to lookup | "A taxa de entrega é 12€." | medium (PT users) | PT/ES verb lexicon + colon-data rule + model-tiebreak fall-through |

### What survived unchanged from the first run (correct out of the gate)

Question-shaped facts ("How we handle returns: 30 days…" → teach), pasted docs/FAQ
blocks (a '?' INSIDE a paste stays teach), corrections ("No, the discount is 15%,
not 12%." → teach), all imperative asks, PT questions with '?', the fact+question
mixed turn ('?' wins → answer).

## Live verification (real gemma-4-E4B on :8742, pack `stress-live-v296`)

1. **Teach**: "Our return window is 45 days for members and 30 for everyone else."
   → `kind:taught`, filed under skills, applied (skill_id=1). ✓
2. **Ask-back**: "What is the return window for members?" → *"The return window for
   members is 45 days [1]."* — the taught fact used, cited. ✓ (the loop closes)
3. **Small talk**: "thanks!" → `kind:answer`, reason "small talk — nothing to learn",
   0 rows written. ✓
4. **Ambiguous PT fact**: real 4B tiebreak → taught at LOW confidence (UI shows the
   "unsure — check me" chip). ✓

## Tests

- tests/test_intent.py — 42 tests: the hand-judged battery highlights, safety
  invariants (small talk never teaches; empty never teaches; tiebreak crash falls
  back to ask; 100k-char paste fast), and HTTP end-to-end (auto-teach writes a real
  `document_chunk`/skill row; auto-ask answers; forced modes override; small talk
  writes nothing).
- Full suite: **740 passed, 1 skipped** (pre-existing), 0 regressions.

## Watch item (F44, not a defect in this feature)

The LANE router (`route_content`, pre-existing) filed a plain fact under **skills**
(LLM said "PROCEDURE") where the heuristic said sources/rag. Intent classification
was correct and the ask-back answer was right, so no user-visible harm — but plain
facts landing in the skills lane is worth watching if skills accumulate noise.

---

## v296.1 addendum — suggest-only redesign (Bruno's call, same day)

Bruno reviewed the v296 classifier and called the word lists what they were:
**overfit** — hardcoded vocabularies patched per failure. His proposal: the chat
should never auto-learn; put a button on the message instead. Adopted in full:

- Chat **always answers**. The classifier only powers a "💡 Looks like a fact —
  learn it?" suggestion chip; **only the user's click (mode:"teach") writes**.
- **Deleted**: the 3-language assertion-verb lexicon, the small-talk vocabulary,
  the gratitude regex, the LLM tiebreak. What remains is structural
  (punctuation/shape) and works in ANY language with no vocabulary — the v296
  hold-out miss ("Nunca aceitamos…") now gets its suggestion for free.
- Risk model inverted: a classifier mistake now costs a chip, never a misroute.
  The whole S1/S2 severity class (training on "thanks!"/questions) is gone by
  construction, not by patching.
- Also fixed: LaTeX artifacts in answers ($\text{3.80}$ → 3.80; real $ amounts
  preserved) — found in the live browser test.

Browser-verified end-to-end (real gemma-4-E4B): fact → honest answer +
suggestion chip → "Learn it" click → "✓ Learned — filed under live sources" →
ask-back → "Espresso refills are half price before 10am [2]" cited. Small talk
and questions draw no chip. Suite: 738 passed, 1 skipped (pre-existing network
flake). Lesson for the paper's honesty file: the manual stress pass was still
what exposed the fragility — but the durable fix was a DESIGN change (move the
decision to the user), not more rules.
