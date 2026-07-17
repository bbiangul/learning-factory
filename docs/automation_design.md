# From validated science → an automatic, user-friendly learning system

Once the science is approved (weights lane works + ideal recipe known), the whole loop runs itself.
The user only **adds domain content and watches the domain get better.** Everything else is automatic.

## The autonomous loop
```
  user: "get better at <domain>"  +  drops docs / pastes text / gives links / a few examples
        │
        ▼
  [1 ROUTER]  classify each piece of content → its best lane (this is the core automation,
              it IS our science: right content → right place)
        ├─ factual / look-up-able  ─────────────►  RAG store (sqlite-vec + FTS5)
        ├─ live / current ──────────────────────►  agentic RAG (web/tools at query time)
        ├─ procedure / how-to / policy ─────────►  skill (markdown, prompt-injected)
        └─ domain way-of-working (structure,
           reasoning, register, conventions) ──►  WEIGHTS queue
        │
        ▼
  [2 PREPARE]  weights-queue content → the VALIDATED ideal recipe automatically
              (self-distil exemplars · augment to the right quantity/format · right LoRA technique).
              The user never sees a hyperparameter.
        │
        ▼
  [3 TRAIN]   background LoRA (inference always preempts training — live chat never blocked)
        │
        ▼
  [4 VALIDATE GATE]  held-out domain benchmark, dual-order de-biased judge, multi-sample, CI:
              keep the adapter ONLY if the domain score improves weights-only (CI > 0) AND no
              regression on a control. Else discard. ← this is the rigor we built, automated.
        │
        ▼
  [5 DEPLOY]  hot-swap the adapter; RAG + skills + weights all live together (the routed system)
        │
        ▼
  [6 RE-MEASURE] domain score updates; the user sees the climb. Loop: diagnose the next gap →
              suggest/acquire more content → back to [1].
```

## Two learning sources feed the same loop
1. **Explicit — "learn this":** the user adds content (above).
2. **Experiential — learn from the work itself (incl. failures):** during real use, capture
   `(context, action, outcome)`. A tool call that fails or a result that's wrong → a signal to learn
   what **NOT** to do; a good outcome → what **to** do.
```
  agent works → tool call / deliverable → OUTCOME (ok / wrong / corrected by user)
        │
        ▼
  [LESSON EXTRACTOR]  (context, action, outcome) → typed lesson:
        ├─ situational correction ("when X, don't do Y; do Z") ──► skill (immediate, reliable)
        ├─ one-off fact learned ─────────────────────────────────► RAG
        └─ recurring good vs bad behaviour ──────────────────────► WEIGHTS, as:
              · positive exemplars → SFT (do the good way), and
              · PREFERENCE PAIRS (bad outcome ≺ good outcome) → DPO  ← learns "do this, NOT that"
        │
        ▼
  same [PREPARE → TRAIN → VALIDATE-GATE → DEPLOY] loop (only deploy if it measurably improves)
```
This is why both *positive* and *negative* experience are usable: SFT/exemplars internalise the good
way; DPO on (bad, good) pairs internalises *avoidance* — the "learn how to not do it" the user asked
for. New technique to add+prove: **DPO/preference training** (today's trainer is SFT-only).

## The user-friendly surface (per "domain pack")
- **One dashboard per domain**: a big **score-over-time graph** (the climb), the current vs base score,
  and what's pending in training.
- **One action**: "**Add knowledge**" — drop files, paste, or give links/"study these." That's it.
- **Transparency panel**: shows what the router put in each lane (facts in RAG, skills in md, what
  went to the weights) — so the user can trust and, if they want, override.
- **Notifications**: "New adapter improved *Lawyers* deliverables +6% (weights-only) — deployed" or
  "trained but did not beat the benchmark — discarded (no regression)."
- The user **never touches** LoRA config, data prep, or the judge. The system applies the validated
  recipe and gates on the validated benchmark.

## What already exists vs. what to build
| component | status |
|---|---|
| Engine, domain packs, background training, adapter hot-swap/rollback | **built** (PRD/§3) |
| SQLite RAG (vec + FTS5), routed grounding, tools, artifacts | **built** |
| Validator: rubric judge + de-biased pairwise + reliability gate + fact-checkers | **built** (this session) |
| FastAPI + HTMX minimal UI | **built (minimal)** |
| **[1] Content router** (content-type → lane classifier) | **BUILT** (`learning/router.py`, tested) |
| **[2] Data-prep + auto-recipe** (`learning/prepare.py`, `WeightsRecipe`) | **BUILT** (knobs pending the study's optimum) |
| **[4→6] Gated loop wired end-to-end + score-over-time** | partially built; wire + the climb UI |

## Phased path
- **Phase A — validate the science (now):** weights lane improves a domain weights-only + the ideal
  data/technique recipe (`docs/weights_lane_study.md`).
- **Phase B — wire the loop:** implement the router; turn the validated recipe into the Engine's
  auto-prepare step; close the gate→deploy→re-measure loop. (~the Engine already has the hooks.)
- **Phase C — the simple UI:** per-domain dashboard with the score-climb graph + "Add knowledge"
  button + lane-transparency. Dead simple; the intelligence is underneath.

**Principle (matches the user's preferences):** the system is *honest and gated* — it only deploys a
weight update when it *measurably* improves the domain, using the same rigor we developed. No
black-box "it learned!"; the climb is real and shown.
