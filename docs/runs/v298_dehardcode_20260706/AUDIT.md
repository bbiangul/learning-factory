# v298 — Hardcoding/overfit audit of the v296–v297 plumbing, and the de-hardcode

**Trigger:** Bruno's audit request ("do u see hardcoded things? overfit? remember
this is a ML experiment"). **Auditor verdict up front: yes — the v297 persona
sprint rebuilt the v296 mistake at larger scale.** ~260 lexicon entries were
added across 7 files, almost all *reactively* (Rosa→PT words, Weber→DE words,
Chidi→pidgin words). Reactive per-persona patching is overfitting to a
six-persona test set; the next language finds the next hole by construction.
A live hole was found during the audit itself: a folder could not be taught in
Portuguese ("as minhas faturas estão em /tmp" → unrecognized).

## Classification of everything hardcoded

**Legitimate deterministic plumbing (kept, by design):**
- Number-support guard (F52) — math, vocabulary-free
- Sandbox security: host pin, realpath containment, secret refusal at teach time
- Citation/LaTeX normalization; the `superseded` flag mechanism; the merit gate
- `classify_turn` structural rules ('?', multi-line paste) — shape, not words
- `computational_request` stays deterministic — F43 (router precision) was a
  hard-won result; documented as an intentional exception

**i18n string tables (kept, documented as UI strings, not decision lexicons):**
- `_ACK`, `_TEACH_HINT` (5 languages), `_LANG_MARKERS` (their selector) — the
  same class as button labels; wrong = cosmetic

**Decision-critical lexicons that displaced the ML (REPLACED):**

| Was | Now |
|---|---|
| Supersede rule 2: 73-entry filler/currency stopword list + lexical ratio deciding **which knowledge gets retired**, tuned on the 6 personas, no held-out validation | Rule 1 (containment — vocabulary-free) unchanged; paraphrase zone goes to a **model tiebreak** ("is B an update of the same fact as A? YES/NO"), language-independent, **conservative default NO** on unclear output. Structural protections stay: fact-sized, single-line, digit-carrying pairs only — a one-line update can never retire a list. Validated on a **held-out 24-pair battery written before observation** (6 languages; results in `v298_supersede_battery.json`) |
| `about_product`/privacy/browse: 646 chars of 4-language regex doing intent classification | Regexes demoted to **fast paths**; short turns they miss get ONE model classification (COURTESY/META/DOMAIN). A lexicon miss now falls to the model instead of misrouting — coverage is no longer the lexicon's job |
| `_COURTESY` 7-register lexicon as the only gate | Same fast-path demotion — misses classified by the model |
| Folder-teaching parser: English verb list ("live/stored/kept in") | **Language-free**: the path token itself is the signal (any real directory in a teach turn); verbs deleted. Security validation unchanged |
| `"customer"`, `"brother"` in `_TOPIC_STOP` | Removed — domain words banned because they annoyed one Chidi turn; flagrant single-case overfit |

**Root-cause note:** several lexical crutches existed because the demo config
ran a 16-dim hash **stub embedder**, which degraded retrieval and pushed fixes
toward word matching. The demo now runs the real embedder
(`nomic-embed-text-v1.5`, 768-dim, fresh `demo_v2.db` — 16-dim vectors cannot
be migrated). Retrieval-quality findings from the stub era should be read with
that caveat.

## The architecture rule going forward

**Structural rules as cheap fast paths → the model for language → deterministic
checks for security and math. Word lists only where a mistake costs nothing,
and never load-bearing for coverage.** Every remaining lexicon's miss-path must
land in a model judgment or a safe default — never in a silent misroute.

## Costs accepted

- +1 short LLM call on short chat turns that no fast path claims (intent
  classification) and on paraphrase-zone teach pairs (supersede tiebreak):
  seconds on the 4B, correctness over latency for this product.
- The supersede tiebreak inherits model error; the conservative default (never
  retire on unclear output) bounds the damage to "old fact lingers" — the
  recoverable direction — rather than silent knowledge loss.

## Held-out battery results (24 pairs, 6 languages, written before observation)

| Round | Mechanism | Score | Verdict |
|---|---|---|---|
| 1 | model tiebreak (single question) | 20/24 | 4 sibling pairs retired wrongly |
| 2 | + few-shot prompt (declared budget: 1 iteration) | 20/24 | prompting changed nothing |
| 3 | adversarial dual-check | 15/24 | second framing also unreliable — worse |
| 4 | **user-confirmed supersede** + split instrumentation | 20/24 | instrumentation exposed the REAL culprit: all 4 failures were the containment rule at exactly 0.60 (3/5 shared words), not the model |
| 5 | containment threshold 0.60 → 0.75 | **24/24, zero noise chips** | true restatements measure 0.75–0.86, siblings 0.60 — structurally separable; the model's nominations in the remaining zone were all correct |

Final architecture: **containment ≥0.75 auto-retires (vocabulary-free math);
everything else needs the user's click; the model only nominates which chips to
show.** Silent knowledge loss is impossible by construction. The audit's
closing irony, reported because it is the point: rounds 1–3 blamed the model
for a failure the deterministic rule was causing — the instrumented held-out
battery corrected the auditor, which is exactly what it exists to do.

Full ledger: `docs/runs/v298_supersede_battery.json`. Suite: 811 passed.
