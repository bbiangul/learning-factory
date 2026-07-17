# The weights-lane study — proving (and characterizing) weight-internalisation of domain skill

## The thesis (corrected framing)
The learning system **routes content to the place it's best suited**:
- **facts / look-up-able info → RAG**; **live info → agentic RAG**; **procedures → skill (markdown)**;
- **knowledge best-suited to persist → the WEIGHTS** — the tacit, non-retrievable *way a domain works*
  (structure/format conventions, reasoning patterns, register/terminology, "how an expert produces
  this deliverable").

**What we prove here:** for content routed to the weights lane, the model gets **measurably better in
a specific domain than the base, weights-only (prompt off)** — and we characterise the **ideal data +
technique** to make that reliable. This is NOT "fine-tuning vs RAG"; facts in RAG and skill in weights
are *complementary*. (Our earlier "fine-tuning fails for knowledge" result was *facts in the weights*
— the wrong lane; it confirms the routing thesis, it does not refute the weights lane.)

## Existing positive evidence
Structure/skill self-distillation already internalised a deliverable's shape **+7 points weights-only,
persisting with the skill prompt OFF** (§5.1 / experiments.md). The weights lane works for the right
content; this study makes that rigorous and finds its optimal recipe.

## Dimensions to characterise (the "ideal recipe")
| axis | levels to test | hypothesis |
|------|----------------|-----------|
| **content TYPE** | domain-skill exemplars (right) vs facts (wrong, control) | skill internalises & improves domain weights-only; facts need RAG |
| **FORMAT** | exemplar-deliverables · plain completion · Q&A | Q&A teaches fact-dumping (bad); exemplars best |
| **QUANTITY** | few (~6) · medium (~30) · large (~120+ augmented) | more helps up to a point; skill saturates faster than facts |
| **PREPARATION** | raw · paraphrase-augmented · entity-connection (EntiGraph) | augmentation raises the ceiling (EntiGraph: log-linear) |
| **QUALITY** | strong self-distilled exemplars vs noisy | quality dominates at low quantity |
| **TECHNIQUE** | attention-only vs +MLP; rank 8/16/32; epochs/LR; rehearsal | MLP for facts; attention enough for skill/format |

**Technique is chosen by content type (we use the post-training side; NOT pre-training, frozen base):**
| content → weights | training technique | status |
|---|---|---|
| good exemplar deliverables (way-of-working) | **SFT** (supervised, imitate the good way) | ✅ in use |
| domain corpus / reference text | **CPT** (completion-format continued pretraining) | ✅ in use |
| outcomes / corrections (good vs bad pairs) | **DPO** (preference; learn "do this, NOT that") | ☐ U10, prove before pipelining |

Each technique must EARN its place by improving the held-out GDPval score in isolation before it
enters the automatic recipe. Human-RL is out of scope; the LLM-judge+rubric is the gating signal
(RLAIF-flavored), used to *gate* deploys, not to run RL.
| **MODEL** | 4B vs 12B | stronger base internalises more cleanly, less overfit |

**Primary metric:** held-out domain Δ(weights-only − base), multi-sample judged, CI-gated.
**Success:** skill-in-weights Δ > 0 with CI excluding 0; an **iterative climb** as more domain-skill
content is added; skill-weights + RAG > either alone.

## Phases
- **Phase 1 (decisive proof — content routing):** skill-exemplars-in-weights vs facts-in-weights vs
  RAG vs skill-weights+RAG, weights-only. Show the *right content* internalises and improves the
  domain; the *wrong content* (facts) needs RAG. → `scripts/gdpval_weights_lane.py`.
- **Phase 2 (recipe sweep):** for skill content, sweep QUANTITY × PREPARATION × TECHNIQUE → the ideal
  recipe + the iterative-improvement curve.
- **Phase 3 (model scale):** repeat the best recipe at 12B; confirm cleaner internalisation.

Status: fact-augmentation runs (4B n=10 confirm + focused 12B) in flight; Phase 1 queued next.
