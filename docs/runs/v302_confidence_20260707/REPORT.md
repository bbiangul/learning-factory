# v302 — Calibrated confidence: grounding provenance + the measured fabrication gate

**Bruno's requirement:** "we don't want a totally dumb model that does not answer
anything we didn't teach — BUT it should AT LEAST say when something was not
grounded by the training or docs or memory."

## What ships

**1. Grounding chips on every answer** (deterministic provenance, no model judgment):
📄 your documents · ✏️ your corrections · 🧠 trained memory · ⚙️ computed live ·
🌐 **general knowledge — not from anything you taught** · ❓ unverified (cites but
support/numbers fail — F52's number guard outranks the lenient keyword judge) ·
🤷 no grounds.

**2. The two-pass answer path** (one job per prompt): pass 1 strictly
context-grounded with citations; on refusal, pass 2 asks general knowledge
cleanly (same pack champion bound — an unbound pass would be a v284-family
bug, caught by the suite during this work). Never mute, always labeled.

**3. The calibrated fabrication gate**: mean logprob of the QUESTION's own
tokens flags never-seen entities ("the quibsen rate") before any answer can
hallucinate them. Threshold −16.03, fit on half the battery; held-out
separation: **83% of invented-entity questions below the gate vs 17% of real
general questions**. Trade-off accepted and documented: fabrications
eliminated at the cost of an honest "I don't know" on ~1-in-6 general
questions.

## What does NOT ship (the honest negative)

**Answer-logprob confidence bins failed held-out validation** — the best binary
split fit at 1.00/0.54 and INVERTED on held-out (0.88 high vs 0.94 low);
tertile bins non-monotonic across rounds. The 4B is confident in its
fabrications, as the literature warns. The mechanism is built
(`generate_scored`, `_confidence_bin`, UI chip) but display is hard-gated on
`_CONF_THRESHOLDS`, which stays **None**: a number we measured and found
unreliable is a number users never see. A larger model can re-run the battery
and earn the chip.

## The four-round battery arc (48 questions, 4 categories, fit/held-out split)

| Round | Config | general_easy | untaught (refusal correct) | Finding |
|---|---|---|---|---|
| 1 | context-only prompt | **0.0** | 0.917* | THE MUZZLE: "capital of France?" refused — the exact dumb-mute failure the requirement forbids (*refusals were the muzzle, not judgment) |
| 2 | 3-way combined prompt | 0.5 | **0.0** | THE PENDULUM: fabricates "quibsen rate" at high confidence AND still over-refuses Japan — one prompt cannot hold three jobs at 4B |
| 3 | two-pass, ungated | **1.0** | 0.833 (held-out 1.0) | architecture works; 2 residual fabrications, both below the qlp gate |
| 4 | two-pass + gate live | 0.917 | **1.0 — zero fabrications** | final: the predicted ~1-in-6 general cost (0.833 held-out), fabrication eliminated |

taught stayed 0.83–0.92 throughout (misses: one F37 digit corruption "due on
the rd", one refusal edge case). general_hard ~0.5–0.67 — the model's real
knowledge limit; those answers carry the 🌐 label and are the user's to weigh.

## Files
- battery: scripts/confidence_battery_v302.py · results: battery.json (rows,
  thresholds, held-out tables)
- engine: grounding levels, two-pass, `_QLP_UNKNOWN_ENTITY = -16.0339`
  (measured), `_CONF_THRESHOLDS = None` (measured, withheld)
- tests: tests/test_confidence.py + suite 826 passed

---

## Addendum: the validation round (Bruno: "did u do enough tests to validate?")

Honest answer at the time: no. The battery was English-only and in-process.
The additional validation found three bugs and refuted one design:

1. **PT muzzle survived** — the pass-2 trigger keyed on ENGLISH refusal phrases;
   "O contexto não contém a resposta" never triggered it. Fixed structurally
   (unsupported + uncited ⇒ pass 2, any language) + i18n refusal markers for
   the output check.
2. **Pass-2 answers skipped the polish/JSON pipeline** (ordering bug) — fixed
   with a shared `_polish_answer`; the no-sources strip also gained the
   ":[]"-is-data guard after breaking pass-2 JSON.
3. **Pass-2 ran with the adapter unbound** (v284-family) — caught by the
   existing binding tests; pass 2 now binds the same pack champion.
4. **REFUTED BY MEASUREMENT: the language-robust entity-surprise statistic.**
   Across EN/PT/DE (30 questions, qlp_stats.json): mean conflates language with
   entity surprise; min-token and bottom-2 overlap completely ("Which planet do
   we live on?" min=−36, below most invented entities — tokenizer subtoken
   quirks). Consequence: **the gate applies to English only** (its calibrated
   domain); non-English runs ungated, defended by the pass-2 honest-unknown
   prompt (round 3: 10/12 unaided refusals; held-out 1.0) + the 🌐 label.

Final live multilingual verification (real server, real embedder): PT general →
"Paris" 🌐; DE general → answered in German 🌐; PT invented → refused; EN
invented → gate-refused; EN general → "Tokyo" 🌐. All five correct. Cosmetic
note: pass-1 refusal phrasings sometimes come back in English for non-English
questions (model quirk; grounding labels and hints are localized).

Validation lesson, generalized: battery → live probes → multilingual probes —
each layer caught bugs the previous one structurally could not see.
Suite: 829 passed.
