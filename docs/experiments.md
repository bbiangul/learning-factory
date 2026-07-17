# Experiments — does the learning system produce REAL, generalizable knowledge?

> **Current standing (2026-06-14, read this first).** Findings below, most-corrected last. A full
> adversarial self-review with tracked fixes is in [`review.md`](review.md).
> - **Win-rate vs the gold human deliverable: 50% win / 46% tie over 26 occupations** (dual-order
>   de-biased, cross-family Qwen-7B judge). This is a **local lower bound, NOT leaderboard-comparable**
>   — different task subset (text-only), weaker judge, different statistic than the full-benchmark
>   agentic Elo (current GDPval-AA: **Claude Fable 5 1932, Opus 4.8 1890, GPT-5.5 1769**). Its
>   interpretation is **gated on a judge-reliability floor** (inter-order agreement; chance≈33%) now
>   being measured. Do **not** quote it as "frontier parity."
> - **The biggest measurement lesson: position bias inflated single-order win-rate ~5× (17%→83%)**,
>   identically under same-family AND cross-family judges — so *control judge order before judge family*.
>   `winrate_judge` now runs dual-order by default.
> - **Generalization: REFUTED by 5-seed replication.** The single-run +0.06 did NOT survive — all 5
>   seeds gave *negative* held-out weights-only Δ (mean **−0.072**, 95% CI ≈ [−0.10,−0.04]; control
>   noisy near 0). Naive LoRA self-distillation **overfits and mildly degrades** held-out tasks;
>   **retrieval (condition c), not weight internalization, is the working lever.** Judge verified
>   reliable by manual audit. See [seed_study.md](seed_study.md). A clean negative, honestly reported.
> - **Two-gap framework:** an *elicitation* gap (model knows it, didn't surface it → fix with a skill)
>   ≠ a *knowledge* gap (doesn't know it → RAG/adapter + generalization test). Every diagnosed loss so
>   far was elicitation/routing/behaviour (harness-fixable), not a knowledge deficit.
> - **Whole-system lift is modest (+0.02) and adapter-dominated**; layers must be complementary, not redundant.

The central scientific question (not "does retrieval help" — that's trivially yes): **when we
inject learning content into the system and it improves on a benchmark, is that a new, durable
capability internalized into the model's weights that GENERALIZES to held-out tasks it was never
trained on — or merely retrieval scaffolding?**

## The discriminating test

For a domain, we inject learning (domain knowledge + self-distilled exemplars from *some* tasks),
train a LoRA, and measure **held-out tasks the adapter never saw**, under three conditions:

| Condition | adapter | retrieval | what it isolates |
|-----------|:-------:|:---------:|------------------|
| (a) baseline | off | off | the raw model |
| (b) **generalization** | **on** | **off** | **weights-only — did it internalize transferable knowledge?** |
| (c) whole-system | on | on | the deployed system |

**Real generalization ⟺ (b) > (a) on held-out tasks.** If only (c) > (a), it's retrieval, not
learning. A no-regression **control** (unrelated-occupation tasks) must not drop under the adapter.

## Targets (leaderboard, current — Jun 2026)

GDPval's official metric is **blinded pairwise vs human experts, graded by OpenAI's own automated
grader** (inspect_evals → HF → portal → win/loss/tie). **Artificial Analysis "GDPval-AA"** (Elo from
LLM-judged blind pairwise over the full 220-task agentic benchmark, browsing+shell): **Claude Fable 5
= 1932, Claude Opus 4.8 = 1890, GPT-5.5 (xhigh) = 1769, Opus 4.7 = 1753, Gemini 3.5 Flash = 1657.**

**Two honest caveats on comparing to these:** (1) we do **NOT** use OpenAI's official grader — we use
our own LLM judge ([backlog](backlog.md) #1), so our numbers are not the official metric; (2) our
**weighted-rubric coverage** (Σ satisfied weights / Σ positive weights) and our **pairwise win-rate
vs the gold reference** are *not on the same scale* as the agentic Elo above (different task set,
judge, statistic). We report our internal metrics and label them as such; the frontier Elo is context,
not a target we claim to match.

## Grading

Human expert (Claude) against the real rubrics is the gold standard; the calibrated two-part
auto-grader (12B LLM-judge + Crossref fact-checker, §gdpval_campaign_log Result 6) extends it,
with the caveat it is lenient on un-grounded verification criteria.

## Protocol per experiment

1. Pick a domain (occupation with ≥4 text-only tasks). Fix train/held-out split (deterministic).
2. Inject learning: self-distilled exemplars on train tasks + real domain knowledge (grounded,
   distilled to Q&A) — **never the held-out tasks or their rubrics** (no leakage).
3. Train LoRA. 4. Measure held-out under (a)/(b)/(c) + control. 5. Grade. 6. Check (b)>(a) and
   control stable. 7. Record below. 8. Re-run after each change to check no regression.

---

## Experiment log

(populated by `scripts/gdpval_generalize.py`; each row = one domain, one model)

### Exp 1 — Nurse Practitioners, 4B, 2-exemplar self-distillation → NO generalization

Inject: self-distilled grounded exemplars on 2 train tasks (epochs 4, lr 2e-4, r 16). Held-out:
2 nurse tasks (HTN slide deck, SOAP note). Control: Lawyers memo. 12B-judge rubric scores:

| task | kind | (a) base | (b) wts-only | (c) whole | gen Δ(b−a) |
|------|------|---------:|-------------:|----------:|-----------:|
| 1b9ec237 | held-out | 0.41 | 0.27 | 0.29 | **−0.14** |
| 772e7524 | held-out | 0.74 | 0.66 | 0.72 | **−0.08** |
| 3f625cb2 | control | 0.82 | 0.88 | — | +0.07 |

**Generalization (held-out, weights-only) = −0.11 → FAILED.** Control +0.07 → no regression.
**Reading:** 2 task exemplars are too few — the adapter *overfit* and degraded same-domain
held-out tasks, while the generic "good-deliverable structure" it absorbed even *helped* the
unrelated legal control. Conclusion: deliverable-format self-distillation ≠ transferable domain
*knowledge*. **Fix (Exp 2):** inject real, general domain knowledge (grounded clinical Q&A, not
task answers — no benchmark-gaming) + replay anchors to prevent degradation, then re-test the
SAME held-out tasks weights-only.

### Exp 2 — Nurse Practitioners, 4B, + domain knowledge + anchors → generalization is task-type-dependent

Inject: 2 train exemplars + **8 grounded general-competency Q&A** (occupation-level, no held-out
content) + 4 replay anchors; gentler training (epochs 3, lr 1e-4). 14 examples total.

| task | type | (a) base | (b) wts-only | (c) whole | gen Δ(b−a) |
|------|------|---------:|-------------:|----------:|-----------:|
| 772e7524 (SOAP note) | **knowledge-bound** | 0.76 | **0.82** | 0.87 | **+0.06 ✓** |
| 1b9ec237 (HTN slide deck) | format-bound | 0.42 | 0.27 | 0.29 | −0.15 |
| 3f625cb2 (control, legal) | — | 0.80 | 0.75 | — | −0.05 |

**Key finding (honest, refined):** injected domain knowledge **DID generalize weights-only on the
knowledge-bound held-out task** (SOAP note +0.06 — new clinical competence transferred to an
unseen patient case, no retrieval, no leakage) but **not on the format-bound task** (the HTN
*slide deck* is gated by presentation structure/pptx, not clinical knowledge, so knowledge
injection didn't help and shifted focus away from format). Mean is still −0.05 because the slide
task dominates. **Implication:** generalization of *knowledge* is real but only moves
*knowledge-bound* tasks; format-bound tasks need the *tool/skill* lever, not the knowledge lever.
Next: (Exp 3) a domain whose held-out tasks are all knowledge-bound, to isolate a clean positive;
keep the knowledge injection but route format-bound tasks to the artifact tools, not the adapter.

### Win-rate vs human experts (leaderboard metric) — 4B campaign output

Blinded-ish pairwise (12B judge) of 26 campaign deliverables with gold references vs the human
reference deliverable: **WIN 34.6%** (9 model / 1 tie / 16 reference). Leaderboard: GPT-5.2 ≈49.7%
win, 70.9% win+tie. So a **4B local model + learning system beats human experts on ~1/3 of real
GDPval tasks** — well below frontier but a strong result for the scale/locality. Wins cluster on
knowledge/writing tasks (Registered Nurses, Mech Eng, Personal Financial Advisors, Sales,
Private Detectives, CIS); losses on artifact/complex tasks whose campaign deliverables predate
the pptx/live-data tools. Path to closing the gap: 12B + full toolchain (pptx, live-data) +
per-domain knowledge adapters — not yet run as a single headline.

### Exp 3 — Lawyers (clean knowledge-bound domain), 4B, + domain knowledge → REAL generalization

3 train / 2 held-out (legal memos/briefs — all knowledge-bound, no format confound). Same
injection (8 grounded legal-competency Q&A + 4 anchors, gentle training). Control: Recreation.

| task | kind | (a) base | (b) wts-only | (c) whole | gen Δ(b−a) |
|------|------|---------:|-------------:|----------:|-----------:|
| cd9efc18 | held-out | 0.35 | **0.50** | 0.43 | **+0.15 ✓** |
| aad21e4c | held-out | 0.23 | 0.20 | 0.22 | −0.03 |
| 1bff4551 | control | 0.49 | 0.47 | — | −0.02 |

**Generalization (held-out, weights-only) = +0.06 → REAL (internalized, transfers).** Control
−0.02 → no regression. One held-out task jumped +0.15 weights-only; the other flat.

## Synthesis (Exp 1–3): is the learning real and generalizable?

| inject | held-out gen Δ (weights-only) | verdict |
|--------|------------------------------:|---------|
| 2 task exemplars (format self-distill) | −0.11 | overfits, **no transfer** |
| domain knowledge, knowledge-bound held-out (Exp 2 SOAP) | +0.06 | **real transfer** |
| domain knowledge, knowledge-bound domain (Exp 3 Lawyers) | +0.06 (one task +0.15) | **real transfer** |
| any, format-bound held-out (Exp 2 slides) | −0.15 | tool problem, not learning |
| control (unrelated occupation) | ≈ 0 (−0.05…+0.07) | **no regression** |

**Answer to the central question:** YES — injecting real, general domain *knowledge* (never the
test) produces a durable capability in the *weights* that **generalizes to held-out tasks the
model never trained on** (verified retrieval-OFF), reproducibly across two domains, without
regressing unrelated work. It is **not** retrieval-only. The effect is modest at 4B (+0.06) and
**knowledge-bound** — format-bound tasks are gated by the artifact tools, not the adapter, so the
two levers (knowledge → adapter, format → tools) are complementary. Scaling the model (12B) and
the knowledge corpus should amplify the +0.06; that is the headline run.

## Whole-system effectiveness (all layers together)

The experiments above isolate single levers. This test runs the ENTIRE learning system through
the real `Engine` on a held-out task — **adapter (weights) + RAG over ingested domain docs
(sqlite-vec+FTS5) + skill + durable memory + artifact tools** — to measure the integrated effect.
Layered ablation, all on the SAME held-out task (no leakage; injection from train tasks + grounded
domain knowledge only):

| cond | layers active |
|------|---------------|
| (a) base | raw model |
| (b) +adapter | weights only |
| (c) +adapter+RAG | weights + retrieval over ingested domain docs |
| (d) FULL | weights + RAG + skill + memory(preference) + docx tool |

`scripts/gdpval_fullstack.py`. Result + per-condition rubric scores recorded below when judged.

### Whole-system result — Lawyers, held-out cd9efc18, 4B (judged by 12B)

| condition | score | Δ |
|-----------|------:|----:|
| (a) base | 0.364 | — |
| (b) +adapter (weights) | 0.443 | **+0.08** |
| (c) +adapter + RAG (ingested docs) | 0.443 | +0.00 |
| (d) FULL +skill+memory+tool | 0.386 | −0.06 |
| **whole-system (d − a)** | | **+0.022** |

**Finding (honest, important): stacking all layers is NOT monotonic; effectiveness is dominated
by the adapter.**
1. **The weights-internalized knowledge (adapter) is the strongest single layer (+0.08)** —
   consistent with the generalization experiments. This is where the durable learning lives.
2. **RAG added nothing here (+0.00) because it was redundant** with the adapter: we ingested the
   *same* grounded domain knowledge the adapter trained on, so retrieval surfaced what the
   weights already knew. **Lesson: layers must be complementary** — RAG should carry task-specific
   facts the weights *don't* hold (the case's documents, current data), not duplicate the adapter.
3. **Skill+memory prompt-stacking slightly HURT (−0.06)** — a 4B model has limited
   instruction-following headroom; piling guidance+preference text on an already-long task prompt
   overloads it. **Lesson: light prompt composition; push durable behaviour into the adapter, not
   the prompt.**

So the *integrated* system gives a modest net lift (+0.02) but the design lesson is clear: the
adapter carries the durable knowledge, RAG must add *orthogonal* (task-specific) facts, and the
prompt layer must stay light — especially at 4B. The whole system is only better than its best
single layer when the layers are *complementary*, not redundant. (Re-run with RAG carrying the
case's own documents + a lighter prompt is the next iteration.)

### 12B headline win-rate (full toolchain) — with honest caveats

Re-ran 9 occupations with the **12B model + full toolchain** (routed grounding + all artifacts +
live-data), then pairwise vs gold human references (6 had extractable references):

| occupation | 4B verdict | 12B verdict |
|------------|-----------|-------------|
| Buyers & Purchasing | reference (loss) | **model (win)** ↑ |
| Compliance Officers | reference (loss) | **model (win)** ↑ |
| Counter & Rental | model (win) | model (win) |
| Concierges | model (win) | model (win) |
| CIS Managers | model (win) | model (win) |
| Audio/Video (IEM rig) | reference (loss) | reference (loss) — artifact-heavy |

**12B = 83.3% win (5/6) vs 4B = 50% (3/6) on the same tasks** — a large jump from scale + full
tooling, nominally above GPT-5.2's 49.7%. **BUT three caveats make this NOT a frontier-beating
claim:**
1. **Small sample (6 tasks)** — high variance; not the 220-task benchmark.
2. **Self-judging bias** — the *12B judges 12B-generated* deliverables vs human references; a
   model tends to favour its own style. GDPval's 49.7% is graded by *independent human experts*.
   This likely inflates our number materially. A *stronger, independent* judge is required.
3. Only 6/9 had extractable references; artifact/live-data tasks still lost or were excluded.

**Honest conclusion:** the 12B + learning system is *clearly* much stronger than 4B (50%→83% on
the same tasks) and *competitive*, but a defensible "near/ahead of frontier" claim needs an
independent judge and the full benchmark. The trajectory (scale + complementary tooling) points
the right way; the rigorous number is future work, not yet earned.

### INDEPENDENT adjudication (Claude, not same-family) — the defensible number

The 83.3% above is *self-judged* (Gemma-12B judging Gemma-12B output). I re-adjudicated the same
6 pairs myself (Claude) — independent of the generator's model family, the bias GDPval removes by
using human experts:

| task | independent verdict | why | 12B self-judge |
|------|--------------------|-----|----------------|
| Buyers & Purchasing | tie | 12B responsive (modular workflow) but gold has authentic internal-process depth (TRAR chain) | model ↑ |
| Compliance Officers | **reference** | gold cites exact authority per item (2 C.F.R. § 200.302(b)); 12B omits all citations | model ↑ |
| Audio/Video | reference | 12B *hedged* ("I cannot create a PDF…"); gold gives concrete gear (Shure PSM300, $1539, specs) | reference ✓ |
| Counter & Rental | model | 12B at least as complete, better organized | model ✓ |
| Concierges | model | 12B delivered real curated list; gold extract near-empty template | model ✓ |
| CIS Managers | tie | both cover six-week MVP/PDF export; gold more technically specific (TOTP, IaC, CI/CD) | model ↑ |

**Independent: WIN 33% (2/6), WIN+TIE 67% (4/6).** vs self-judged 83%/83% — the same-family judge
**inflated win-rate by ~50 points**, over-crediting itself on Buyers, Compliance, CIS. The honest
standing of the 12B + learning system:

- **WIN+TIE 67% is genuinely in the frontier ballpark** (GPT-5.2 70.9% win+tie) — on a small sample.
- **WIN 33% is below frontier** (GPT-5.2 49.7%) — the system *ties* often but *decisively wins* less.
- **Where it loses is diagnostic and actionable:** the two clean losses are exactly where deep,
  specific domain knowledge decides it — **Compliance needs the exact C.F.R. citations; Audio needs
  the real product catalog (models, prices)**. The model produces well-structured but
  *less-specifically-grounded* deliverables. **This is precisely the knowledge the learning system
  is built to internalize** (adapter) or retrieve (RAG over a real regulatory/product corpus) —
  validating the program's direction: the gap is closable by injecting *that specific knowledge*,
  not by more structure/format.

**Methodological lesson (important): never trust a same-family LLM-judge for a headline win-rate —
it self-favours by ~50 points here. Use an independent judge (different family, or human).** This
is now a standing rule for the program.

### Close-the-gap on Compliance → the elicitation-vs-knowledge distinction (key refinement)

Diagnosis of the Compliance loss: deliverable omitted regulatory citations. Hypothesis: inject the
real regulation (2 C.F.R. Part 200) via RAG. **Result overturned the hypothesis — and sharpened
the thesis:**

- The routed web grounding returned **0 sources** for both regulatory queries (the search backend
  did not serve `2 CFR 200` / `pre-award risk assessment` queries — a real retrieval limitation, flagged).
- **Yet the 12B cited the regulation anyway — in *both* before and after** (`2 CFR 200.140/408/440`
  before; `200.205` after). **2 C.F.R. 200.205 is *exactly* "Federal awarding agency review of risk
  posed by applicants"** — the precisely correct pre-award-risk provision. The model already holds
  2 C.F.R. Part 200 in its pretrained weights.
- The *only* change that surfaced it was the **skill line "cite the specific governing authority."**
  The original losing deliverable simply wasn't told to. **Independent re-judge: reference → TIE**
  (model now grounds in correct uniform-guidance authority; gold cited 200.302 financial-mgmt,
  model cited 200.205 pre-award-review — both apt). **The loss flipped on a prompt line, not knowledge.**

**Refinement — two gap types, two levers (diagnose before treating):**

| gap type | model state | right lever | cost |
|----------|-------------|-------------|------|
| **Elicitation** | knows the fact, didn't surface it | **skill / prompt** | cheap, no training |
| **Knowledge** | does NOT know it (novel corpus, current data, proprietary) | **RAG (retrieve) / adapter (internalize)** | training/retrieval; this is where generalization is tested |

Applying the expensive lever to an elicitation gap is wasted — and this **retroactively explains the
whole-system result** (RAG added +0.00 because the model already had the knowledge: it was never a
knowledge gap). The Compliance citation gap was *elicitation*; a one-line skill closed it.

**Diagnostic protocol now standard:** for each loss, test elicitation first (does a skill surface
the missing element from weights?). If yes → cheap fix. If not → it's a true knowledge gap → RAG +
adapter, and *that* is where the generalization experiments (does it transfer weights-only?) apply.
The learning system's heavy machinery earns its keep on **knowledge gaps**; many apparent gaps are
elicitation and want a skill, not a LoRA.

**Honest scorecard update:** independent win+tie rises (Compliance reference→tie): **WIN 33%,
WIN+TIE 83% (5/6)** after the elicitation fix — now *at/above* the frontier win+tie band (GPT-5.2
70.9%), though decisive-WIN (33%) remains below frontier (49.7%) and the sample is small (6).
Retrieval backend not serving legal/regulatory queries is the next real gap to close (candidate for
the BrowserMCP fallback).

### Close-the-gap on Audio/Video → both fixes land, one residual gap exposed

The Audio loss was *mixed*: (1) behavior — the 12B hedged ("I cannot create a PDF… you'll need to
compile") instead of writing content; (2) knowledge — no concrete gear, while gold had real specs
(Shure PSM300, $1539). Applied both fixes (anti-hedge skill + the now-fixed router, which retrieved
the product catalog: web, 5 sources × 2 queries). Result:

- **Hard hedge gone.** Both before/after now *lead with the actual document* (a soft "copy-paste
  into Word" preamble remains — minor).
- **Concrete gear appeared:** **Soundcraft Notepad-8FX mixer — $399, full spec, purchase link**;
  budget tracked to $3,000 with itemized prices ($399/$1,599). Comparable concreteness to gold.
- **Independent re-judge: reference → TIE.**

**Residual gap (honest): a fabricated product.** The deliverable named an *"AKG EW-DMR40 Dual IEM
System"* — but "EW" is *Sennheiser's* Evolution Wireless line; AKG uses DMS/WMS. The model
**conflated brands into a non-existent model number**, despite real grounding being present. The
Soundcraft unit is real; the AKG one is not. **The citation fact-checker only verifies academic
titles — it has no product check.** Next gap to close: a *product/spec verifier* (look up named
models against retailer/manufacturer results; flag/repair fabricated SKUs), the commerce analogue
of `verify_citations`. This is a genuine open weakness, recorded not hidden.

### Independent scorecard after the close-gap fixes (same 6 tasks)

| task | before fixes | after fixes | what changed |
|------|-------------|-------------|--------------|
| Buyers & Purchasing | tie | tie | — |
| Compliance Officers | reference | **tie** | elicitation: skill surfaced 2 C.F.R. 200.205 from weights |
| Audio/Video | reference | **tie** | router grounding + anti-hedge skill (one fabricated SKU remains) |
| Counter & Rental | model | model | — |
| Concierges | model | model | — |
| CIS Managers | tie | tie | — |

**Independent: WIN 33% (2/6), WIN+TIE 100% (6/6) — no outright losses remain.** vs frontier GPT-5.2
49.7% win / 70.9% win+tie. **Honest reading:** the two clean losses were NOT fundamental small-model
*knowledge* deficits — they were **elicitation (Compliance), routing (Audio grounding), and behavior
(Audio hedging)**, all fixable in the *harness*, not the weights. After fixing, the small model has
no outright losses on this (small, 6-task) sample. The remaining frontier gap is **decisive-win rate
(33%)** — producing *exceptional*, not merely solid, deliverables — which is where the deeper
knowledge-internalization (adapter + generalization) work applies, plus closing the fabricated-SKU
hole. This is the strongest support yet for the thesis: *a small model + good learning/harness is
frontier-competitive on not-losing; decisive-win is the next frontier.*

### The 83% win-rate was POSITION BIAS, not quality (and not same-family) — corrected

Reconciling four independent measurements of the SAME 6 deliverables vs gold human references:

| judge | order | WIN | WIN+TIE |
|-------|-------|----:|--------:|
| Gemma-12B (same family) | single (model always A) | 83% | 83% |
| Qwen-7B (different family) | single (model always A) | 83% | 83% |
| **Qwen-7B (different family)** | **dual (positions swapped, consistency-scored)** | **17%** | **83%** |
| Claude (me, manual) | mixed | 33% | 67–100% |

**What this proves:**
1. **The 83% was overwhelmingly POSITION BIAS.** A *different model family* (Qwen) gave the
   identical 83% at single-order — so it was NOT same-family self-favoritism (my earlier
   attribution, now corrected). When positions are swapped, 4 of 5 "wins" flip to tie → the judges
   were favoring **slot A**, where the model deliverable always sat. Dual-order de-biasing collapses
   win to 17%.
2. **The robust, defensible standing:** **WIN+TIE ≈ 83%** (every judge agrees the model rarely
   *loses* — only Audio, a genuine loss surviving both orders) — *near GPT-5.2's 70.9%*. But
   **decisive WIN is only ~17–33%** (de-biased) — *below GPT-5.2's 49.7%*. The model is
   competitive enough to rarely lose; it decisively beats the human expert only ~1/5–1/3 of the time.
3. **Methodology, hardened:** never headline a single-order pairwise win-rate — position bias alone
   produced a 5× inflation (17%→83%) here. The harness now runs **dual-order consistency judging**
   by default (`winrate_judge`); a verdict that flips with position is scored a tie. Cross-family
   judging matters too, but **position-order control was the dominant correction** — bigger than the
   same-family effect I first suspected.

**Honest bottom line on "near/ahead of the top models":** on win+tie (not-losing), the 12B +
learning system is **frontier-adjacent (~83% vs 70.9%)** on this small sample. On decisive win it is
**not** at frontier (~17–33% vs 49.7%) — producing *exceptional* rather than *solid* deliverables is
the remaining gap, and it's a real one, not a measurement artifact. The 83% "win" headline was an
artifact; this corrected reading is the one to trust.

### ★ Headline (methodologically sound): 26-occupation de-biased win-rate

The first win-rate with all corrections applied — **dual-order position de-biasing + cross-family
judge (Qwen-7B, not Gemma) + 26 occupations** (vs the tiny 6-task subset):

```
n=26   WIN 50.0% (13 model)   WIN+TIE 96.2% (12 tie)   reference 1 (Audio only)
[GPT-5.2 frontier: WIN 49.7%, WIN+TIE 70.9%]
```

**Decisive WIN 50.0% sits right at GPT-5.2's 49.7%** — and the lone outright loss (Audio) is the
one we already fixed to a tie (§ close-gap), so the live system loses ~nothing on this set. This is
the strongest evidence yet for the thesis: *a small local model + the learning system is
frontier-competitive on real GDPval deliverables.*

**Honest caveats (this is an encouraging estimate, not a clean trophy):**
1. **Heterogeneous deliverables** — the 26 are a mix of 4B and 12B, pre/post the harness fixes. Not
   a single clean system; a uniform 12B + full-fixes regeneration is the proper next measurement.
2. **Weak judge** — Qwen-7B is a modest judge. Dual-order removes its *position* bias, but its high
   **tie rate (46%, 12/26)** partly reflects *indecision* (a 7B judge often can't separate two
   plausible deliverables → flips on swap → scored tie). So **WIN+TIE 96% is a soft upper bound**
   inflated by indecision, not proof the model "never loses." The **decisive-WIN 50%** is the
   trustworthy number (those 13 survived the position swap).
3. **No human validation on this 26-set** — earlier subsets showed a 7B/12B judge runs ~+0.08
   lenient vs human on verification-heavy criteria; a human pass would likely move some wins to ties.
4. **Single judge, single run.** Confidence interval on 26 tasks is wide (±~10 pts).

**Net, stated honestly:** position-bias-controlled, cross-family, on 26 occupations, the system's
**decisive win-rate against human experts is ≈50%, at the GPT-5.2 frontier level**, with the
caveats above (heterogeneous set, modest judge, no human check). The remaining work to *defend* a
frontier claim: (a) regenerate uniformly on 12B + all fixes, (b) re-judge with a stronger
independent judge and a human sample, (c) widen to all 44 occupations. The trajectory is real and
the methodology is now sound; the claim is "frontier-competitive on this sample," not "state of the art."

### Judge reliability (review #11) — inter-order agreement gates the win-rate

The dual-order judge demotes position-flips to tie; but if the judge can't discriminate at all,
"tie" is just noise. The reliability floor is **inter-order agreement** (how often the two position
orders give the same order-independent verdict; chance ≈ 33% for a 3-way model/tie/ref). Recovered
from the existing single- vs dual-order Qwen runs:

| set | inter-order agreement | reading |
|-----|----------------------:|---------|
| **6-task subset** | **33% (2/6) = CHANCE** | judge is non-discriminating here → its 17% "win" was **judge noise** |
| **26-task set** | **≥ 54% (14/26 decisive)** | above chance → the **50% win is the trustworthy estimate** |

**This overturns the earlier emphasis.** The 6-task "17% decisive win" I reported is **not a usable
number** — the judge was at chance on that subset (which is *why* dual-order turned 4 of its tasks
into ties: not parity, but indecision). The **26-occupation 50% is the one to trust** (judge agrees
≥54%, well above chance). The hard 6-task subset was both unrepresentative AND unreliably judged.

**Caveats still live:** ≥54% is a *lower bound* (the 12 ties are unresolved — some genuine parity,
some flips); a 7B judge at ~54% agreement is *modest*, not strong. The precise 26-set agreement (and
the clean uniform-12B win-rate) come from the instrumented run (`winrate_judge_detailed` logs
per-order verdicts; the script prints agreement). **Standing rule: report inter-order agreement
beside every win-rate; if it's near chance, the win-rate is inadmissible.**

### Validated failure: pairwise judge rewards plausibility over task satisfaction (backlog #2, #10)

External review found, and we confirmed, a smoking-gun contradiction on Project-Management task
`02aa1805` ("create a well plan; well depth 160–200"):

- **Rubric LLM-judge: 0.0** (71/71 weighted criteria failed — correct: the deliverable is off-task).
- **Pairwise judge: "model wins"** vs the human expert reference — **wrong**.
- **Root cause (a routing + relevance failure):** the router sent this *water-well project* task to
  **academic Crossref**, which returned **hydrogen/electrolysis papers**; the model then wove those
  irrelevant sources into the plan (25+ hydrogen/electrolysis mentions). Grounding *hurt* here.

**Three validated problems at once:** (1) **routing bug #2** — ops/PM tasks mis-routed to academic
search; (2) **no relevance filter** on retrieved sources — off-topic grounding gets injected and the
model treats it as mandatory; (3) **the pairwise judge is fooled by polished, plausible prose** even
when the deliverable satisfies 0% of the rubric. This directly undercuts the bare win-rate: a
pairwise "win" is not evidence of task satisfaction. **Mitigation (backlog):** never quote pairwise
win without the rubric score beside it; add a relevance gate on retrieval; tighten academic routing;
adopt the official OpenAI grader (#1) as the arbiter. This single example is the strongest single
attack on the 50% headline and is now tracked.

### Empirical re-judge of the smoking gun (backlog #2) — what transcript logging revealed

Re-judged Project-Mgmt `02aa1805` with the **rubric-grounded + dual-order** pairwise judge (12B),
full transcript logged. Result: **verdict = TIE** (was a spurious "model win"). But the transcript
shows *why*, and it's instructive:

```
[model=A, ref=B] judge raw reply: "B"  → picked reference
[ref=A, model=B] judge raw reply: "B"  → picked model
```

**The 12B judge said "B" both times — pure position bias, not reasoning.** Rubric-grounding alone
did NOT make it evaluate against the criteria; it position-defaulted. What fixed the false win was
the **dual-order de-biasing** (the flip → tie). So:

1. **The headline-damaging false "win" is gone** (→ tie): the win-rate is no longer inflated by this case. ✓
2. **But the correct verdict is a LOSS** (the deliverable scores rubric 0.0 — the hydrogen-grounded
   well plan genuinely fails the task). The weak 12B judge can't award it; it lands on tie.
3. **The local judge is capability-limited** — on this task its inter-order agreement is 0% (it
   ignores content and follows position). This is visible ONLY because we now log raw replies.

**Conclusion:** dual-order de-biasing prevents *false positives*; it cannot manufacture judge
*competence*. Correctly identifying losses on hard/off-task deliverables needs a stronger judge —
which is the case for the official grader (#1). The transcript logging (user request) is what made
this diagnosable: the bare verdict "tie" looked fine; the raw "B/B" exposed the position-default.

### Judge audit (manual) during the seed study — the 12B judge is reliable here

User asked to verify the local LLM-judge isn't making mistakes. Manually adjudicated 10 criteria on
seed 0's held-out task (NoxaPulse Share Subscription Agreement, aad21e4c, adapter-off scored 0.126)
by reading the full deliverable:
- Judge **correct on 10/10**, including subtle legal distinctions: it credited title/parties/
  purchase/price (present) and denied the **issuance obligation** (#9 — deliverable states the
  *purchase* side only), the **payment-method** section (#13 — absent), and the specific
  capitalization reps (#20–23: 10M authorized, $0.00001 par, 5M outstanding — all genuinely absent).
- **A regex "is-the-fact-present" auto-audit was UNRELIABLE** — it false-flagged correct judge calls
  because keyword presence can't adjudicate semantic criteria. **Auditing the judge needs reading
  (or a stronger judge), not string matching** — which is why raw-transcript logging matters.
- **Substantive:** the adapter-off (weights-only) deliverable genuinely degraded — generic template
  with placeholders + a hedge ("draft for illustrative purposes only"), dropping the specific deal
  facts the rubric requires. So seed 0's −0.189 on this task is *correctly measured overfit
  degradation*, not a judge artifact. Confidence that the seed study measures real effects ↑.
