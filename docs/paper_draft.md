# Closing the Gap on Economically-Valuable Work with a Small Local Model — via a Learning System, not Scale

*Draft — Bruno B. and collaborators. Data and code: this repository.*

## Abstract

We ask whether a small, fixed, locally-runnable language model can be made competent at real,
economically-valuable knowledge work by the *system around it* rather than by scaling its
parameters. Using OpenAI's **GDPval** benchmark (220 expert-authored tasks across 44
occupations, graded against human-written weighted rubrics), we hold a single **4-billion-
parameter** model (Gemma 3 4B, on a laptop GPU) fixed and add a learning system: self-distilled
LoRA adapters, task-routed real-source retrieval, a deliverable-artifact toolchain, and a
two-part automatic grader (LLM-judge + citation fact-checker). On a representative research
task, the learning system lifts the rubric score from **0.41 to 0.90** — each lever's
contribution isolated in an ablation — with **no change to the model**. Across **35 of GDPval's
44 occupations** zero-shot, the same system yields a mean rubric score of **0.58** (autonomous
LLM-judge; median 0.66), rising to **0.67 over the 30 document-type occupations** the toolchain
serves, and corroborated by human grading (≈0.57 on a 22-occupation subset). A 4B→12B scale
control moves the score only 0.59→0.64, an order of magnitude less than the system's effect on a
single task. We find that (i) citation *fabrication* is a retrieval problem, not a knowledge
problem; (ii) deliverable *structure* is internalizable into a 4B model's weights via
self-distillation; (iii) the binding constraint is **tool and verification coverage**, not
parameters; and (iv) automated rubric grading agrees with the *authors'* grading to ±0.03 on
self-contained criteria but is blind to claim-verification criteria — locating where GDPval's known
auto/human grading gap lives (we do not have independent expert grading; this is a limitation, not
a frontier-grade validation). We measure a methodology lesson on the leaderboard's pairwise
win-rate metric: uncontrolled, judge **position bias inflates it ~5×**, so we run mandatory
dual-order de-biasing and a cross-family judge and report only a *local lower bound* gated on a
judge-reliability floor — explicitly **not** a leaderboard-comparable score (§5.7). Finally, we
distinguish **elicitation gaps** (the model knows it but didn't surface it → fixed by a skill) from
**knowledge gaps** (it doesn't → retrieval/adapter), and investigate weight-based knowledge injection
in depth: naive LoRA fine-tuning on a handful of facts overfits and fails (replicating prior work),
but this is a **data-scale** limitation, not an adapter one — with synthetic data augmentation the
adapter becomes the strongest lever (directional, small-n). The most robust contribution is
conceptual: most apparent small-model failures are elicitation/routing/behaviour (harness-fixable),
not knowledge deficits; and weight-internalisation of facts works only at data scale, complementary
to retrieval.

## 1. Introduction

Frontier results on economically-valuable work (e.g. GDPval) are dominated by very large,
hosted models. We take the opposite constraint: a **small model that must run locally** (Apple
M3 Max, 48 GB; Gemma 3 4B in bf16), and ask how far a *learning system* — memory, retrieval,
skills, tools, validated weight updates — can carry it on the *same* benchmark.

**Contributions.**
1. A reproducible, fully-local **learning core**: a frozen small LLM wrapped in self-distilled LoRA
   (with O-LoRA/merging/rehearsal), task-routed and relevance-gated retrieval + live market/FX data,
   an artifact toolchain (docx/xlsx/pdf/pptx/png/diagram), and a two-part validated grader.
   (≈28 Python modules, 109 tests, no API keys.)
2. A **diagnostic framework — elicitation vs. knowledge gaps** — that we argue is the most useful
   operating principle for small-model systems: most apparent failures are elicitation (a skill
   surfaces latent knowledge) or routing/behaviour (harness bugs), not missing knowledge; the
   expensive levers (retrieval, adapters) are only for true knowledge gaps.
3. A **controlled study of weight-based knowledge injection** at laptop scale, with honest
   statistics: naive LoRA fact-injection from ~18 examples *fails/hurts* (replicating Ovadia 2024); a
   **5-seed replication refutes** a spurious single-run positive (+0.06 → −0.072); and a **powered,
   multi-sample, CI-gated study** shows that with synthetic ("EntiGraph-lite") augmentation the
   adapter becomes the strongest knowledge lever — reproducing the EntiGraph/DeepSeek prescription on
   one 4B model. **Net: it is a data-scale problem, not an adapter limitation.**
4. An **evaluation-methodology** result: uncontrolled judge **position bias inflates a pairwise
   win-rate ~5×**; we make dual-order de-biasing + an inter-order **judge-reliability gate** mandatory,
   and add a **two-part fact-checker** — existence (`verify_citations`/`verify_products`, with measured
   precision/recall) and **claim-level entailment** (`verify_claims`).
5. A **controlled ablation** (0.41→0.90 on a representative task; illustrative, single-task) and a
   **breadth + scale study** (35 occupations; 1B/4B/12B; Gemma/Llama/Qwen) mapping the
   *tool-coverage frontier* — performance splits by deliverable type, not difficulty, and the system
   effect dwarfs the parameter effect. The LLM-judge agrees with the *authors'* grading to ±0.03 on
   self-contained criteria but is blind to verification criteria — the fact-checker (measured
   precision 1.0, recall ~0.60, §5.5) reduces but does not eliminate that gap.

## 2. Background and Related Work

**Parameter-efficient and continual learning.** LoRA (Hu et al., 2021) adapts a frozen model with
low-rank weight updates; subsequent work mitigates the central failure mode — catastrophic
forgetting across tasks — via orthogonality (O-LoRA), weight merging (TIES-Merging; DARE), and
rehearsal/replay. We implement and test O-LoRA (penalising overlap between a new adapter's subspace
and frozen prior ones), TIES/cat merging, and rehearsal, and find **rehearsal the most reliable for
multi-domain retention at 4B** — merging interferes on exact-fact recall at this scale. Our
contribution here is empirical and small-model-specific: we show *which* continual-learning
mechanism survives at laptop scale, and (§5.6, §5.8) that the harder question is not *forgetting* but
*whether facts can be written into the weights at all*.

**Knowledge injection: fine-tuning vs. retrieval vs. augmentation.** This is the literature our
investigation engages most directly. Ovadia et al. (2024, *Fine-Tuning or Retrieval?*,
[arXiv:2312.05934](https://arxiv.org/abs/2312.05934), EMNLP) find that **RAG consistently beats
unsupervised fine-tuning for injecting both existing and new facts**, and that models "struggle to
learn new factual information through fine-tuning." Yang et al. (2024/2025, *Synthetic Continued
Pretraining* / **EntiGraph**, [arXiv:2409.07431](https://arxiv.org/abs/2409.07431), ICLR 2025)
explain *why* — knowledge acquisition is **data-inefficient**: a model needs *hundreds-to-thousands
of diverse representations per fact*, so a small corpus where each fact appears once fails. Their
fix synthesises a large corpus by drawing connections between extracted entities, with accuracy
scaling **log-linearly to ~600M tokens**, and crucially the internalised knowledge is **complementary
to RAG**, not a substitute. Frontier practice concurs: DeepSeek's **Engram** (*Conditional Memory via
Scalable Lookup*, [arXiv:2601.07372](https://arxiv.org/abs/2601.07372)) adds a static N-gram lookup
table as a *knowledge-memory primitive separate from the reasoning weights*, and DeepSeek V4 injects
domain knowledge as document text at **mid-training**, not as post-hoc fine-tuning. **Our contribution
is to reproduce this whole arc on a single laptop-scale 4B model with controlled statistics:** naive
LoRA fact-injection from ~18 examples overfits and *hurts* (replicating Ovadia); a 5-seed study rules
out a spurious positive (§5.6); and a powered study with synthetic ("EntiGraph-lite") augmentation
shows the adapter becoming the strongest lever — turning the published prescription into a measured,
small-model result (§5.8).

**Retrieval-augmented generation.** We use hybrid retrieval (dense `sqlite-vec` + lexical FTS5,
RRF-fused) over ingested documents, plus *external, citable* grounding (Crossref for academic, web
search for products/business, live market/FX feeds), routed by task type with a relevance gate. Our
finding that retrieval is the robust knowledge lever is consistent with the literature above; our
specific additions are the **routing + relevance-gating** (mis-routed grounding actively harms, §5.x)
and the **two-part verifier** below.

**LLM-as-judge and evaluation pitfalls.** Using a strong model to grade a weaker one is now standard,
but it inherits known biases — notably **position bias** (preference for a fixed slot in pairwise
comparison) and leniency on claims it cannot verify. We make two contributions: (i) we show position
bias **inflates a pairwise win-rate ~5×** if uncontrolled, and gate every win-rate on a measured
**inter-order agreement** floor (a verdict that flips when positions swap is scored a tie); and (ii)
a **two-part fact-checker** — citation/SKU existence (`verify_citations`, `verify_products`, with
measured precision/recall) plus **claim-level entailment** (`verify_claims`: does the cited source's
abstract actually *support* the claim?) — closing the LLM-judge's blind spot for fabricated content.

**Benchmarks of economically-valuable work.** GDPval (OpenAI) evaluates real professional deliverables
across 44 occupations against expert-written weighted rubrics; its own automated grader agrees with
human experts ~66% of the time, and OpenAI states automated grading is experimental, not a substitute
for experts. The Artificial Analysis *GDPval-AA* leaderboard reports Elo from LLM-judged blinded
pairwise over the full agentic benchmark (frontier: Claude Fable 5, Opus 4.8, GPT-5.5). We use GDPval's
*rubrics* as our primary graded metric and localise the auto/human grading gap to verification
criteria (§5.5); we deliberately treat our local win-rate as a lower bound, *not* leaderboard-comparable.

## 3. The Learning Core

A frozen small LLM is the reasoning engine inside layers of differing learning speed: context,
memory, document RAG, **skills**, **tools**, a **validator/grader**, and **LoRA adapters**.
Facts live in inspectable stores (one SQLite DB: rows + vectors + lexical index); *behaviour*
(structure, format, procedure-following) is internalized into adapters, gated by a held-out
benchmark. Key mechanisms used in this paper:

- **Self-distillation.** Generate skill-guided exemplars on *sibling* tasks, train a LoRA on
  `(task → good deliverable)`; the model then emits the learned structure with the skill prompt
  *off* (weights-only) — confirmed on held-out tasks.
- **Routed grounding.** `route_query` classifies a task → {academic | web | none} and retrieves
  real, citable sources (Crossref / DuckDuckGo) plus live market quotes (yfinance) and FX (ECB).
- **Artifact toolchain.** Markdown deliverables are rendered to real `.docx/.xlsx/.pdf`,
  `.pptx` (slide decks), table-image `.png`, flowchart/process-diagram `.png` — the high-weight
  deliverable formats GDPval requires, routed by the format the task names.
- **Two-part grader.** A 12B LLM-judge scores self-contained criteria; a Crossref fact-checker
  verifies citations for verification criteria.

Cross-platform (CUDA/MPS/CPU), model-agnostic (validated on Gemma 3, Llama, Qwen2). Memory
sharing lets a 12B base train a LoRA within 48 GB.

## 4. Experimental Setup

- **Model under test:** Gemma 3 4B, fixed. **Scale controls:** 1B, 12B; Qwen2.5/Llama for
  architecture-agnosticism.
- **Benchmark:** GDPval text-only subset (no attachment-dependent tasks).
- **Grading:** the **authors** against the real weighted rubrics (we have no independent expert
  graders — a stated limitation); score = Σ satisfied positive weights / Σ positive weights. The
  automatic grader is calibrated against the authors' grading, so its agreement figures are
  self-consistency, not external validation.
- **Base model per result (stated to avoid ambiguity):** the ablation (§5.1) and breadth (§5.2) use
  **4B**; the win-rate (§5.7) uses the **12B**-backed system; the scale control (§5.4) spans 1B/4B/12B.
  "The system" = the fixed base + learning layers; we label the base wherever a number depends on it.
- **Conditions:** baseline → +self-distilled adapter → +grounding → +artifact tools → combined.
- **No leakage:** adapters trained only on sibling tasks; the test task/rubric never trained on.

## 5. Results

### 5.1 Ablation (one research task) — 0.41 → 0.90  · *model: 4B*

| Condition | Score | Δ |
|-----------|------:|----:|
| Baseline (raw, plain text) | 0.41 | — |
| + self-distilled structure adapter + docx | 0.66 | +0.25 |
| + grounded retrieval (real sources) + docx | 0.78 | +0.12 |
| Combined (+ length control) | 0.90 | +0.12 |

Same 4B model throughout. The self-distilled adapter recovered Study-Information fields
*weights-only*; grounding recovered the fabrication-dependent criteria with real, DOI-verifiable
papers; length control recovered the one-page criterion.

### 5.2 Breadth (35 occupations) — judge mean 0.58, median 0.66  · *model: 4B*

Zero-shot across 35 of GDPval's 44 occupations (one task each), the learning system produces
useful deliverables (clinical guidelines, compliance risk tools, drone policies, wills, training
decks, financial analyses, real-estate playbooks), each packaged as the requested artifact.
Autonomous LLM-judge scores: **mean 0.58, median 0.66**, distribution:

| score band | # occupations |
|------------|--------------:|
| ≥ 0.8 | 6 |
| 0.6–0.8 | 12 |
| 0.4–0.6 | 11 |
| < 0.4 | 6 (artifact-bound: thin text, deliverable is a spreadsheet/slide/diagram) |

Excluding the 6 artifact-bound tasks the current toolchain doesn't serve, the mean over the 30
document-type occupations is **0.67**. Document/knowledge tasks land 0.50–0.96; the consistent
misses are *verification* (real businesses/products/prices) and *non-document artifacts*, never
the writing or structure. Human grading on a 22-occupation subset agrees (≈0.57; the judge runs
~0.08 higher, its citation-leniency, §5.5).

### 5.3 The tool-coverage frontier  · *model: 4B*

| Deliverable type | Learned score |
|------------------|--------------:|
| Structured knowledge document | 0.50–0.90 |
| Needs other artifacts (PDF/diagram/spreadsheet/product BOM) | ~0.20 → ~0.32 with artifact tools |

Performance splits by *deliverable type*, not difficulty. Adding artifact tools recovers the
high-weight format criteria; the remaining gaps are real-time/proprietary data (financial
feeds) and product search.

### 5.4 Scale control — system >> parameters  · *models: 1B / 4B / 12B*

4B→12B lifts pooled score only 0.59→0.64. The learning system lifts a single task 0.41→0.90.
The marginal return on *system* dwarfs the marginal return on *parameters*.

### 5.5 Automatic grading — where it works, precisely  · *judge: 12B*

| Rubric criterion type | \|judge − human\| |
|-----------------------|------------------:|
| Self-contained (structure, format, coverage) | 0.02–0.03 |
| External-verification (is this citation real?) | 0.35–0.42 |

The LLM-judge matches **the authors' grading** to ±0.03 on self-contained criteria but is blind to
fabrication (no web access). We have **no independent expert grading** — "human" throughout this
paper means the authors, who also built the system; this is a validation limitation, not a
frontier-grade calibration, and the ±0.03 should be read as self-consistency, not external truth.
The strict-Jaccard citation fact-checker is now **measured on a labelled set** (10 real + 10
fabricated; docs/verifier_eval.md). At the precision-first threshold (Jaccard 0.5) it certifies **no
fabricated citation (precision 1.00) but confirms only ~60% of real ones (recall ~0.60, and noisy
± ~0.1 across runs due to live-Crossref variance)** — so the earlier "grounded → 1.0" was optimistic;
real citations verify ~0.6. The product fact-checker scores precision ~0.80 / recall 1.00 (it still
leaks ~1/3 of fabricated SKUs). Both **reduce but do not eliminate** fabrication, and both check
*existence*, not whether the source *supports* the claim (docs/review.md #13). Net: the auto-grader
is trustworthy on self-contained criteria and a useful-but-imperfect flag on verification — not a
replacement for human grading.

### 5.6 Generalization — does injected knowledge transfer (weights-only), or is it retrieval?  · *model: 4B, judge 12B*

The discriminating test (held-out tasks, adapter ON, retrieval OFF). Single-run numbers first
suggested a small positive transfer (+0.06); a **5-seed replication refuted it.**

| run | domain | inject | held-out Δ (weights-only) | note |
|-----|--------|--------|--------------------------:|------|
| Exp 1 | Nurse Pract. | 2 task exemplars | −0.11 | overfit, failed |
| Exp 2 (1 seed) | Nurse Pract. | + grounded domain Q&A + anchors | +0.06 (SOAP), −0.15 (slides) | single draw |
| Exp 3 (1 seed) | Lawyers | + grounded domain Q&A + anchors | +0.06 mean | single draw |
| **Exp 3′ (5 seeds)** | **Lawyers** | same | **−0.072 mean (all 5 seeds negative; 95% CI ≈ [−0.10,−0.04])** | **refutes +0.06** |

**Finding (corrected by replication — a negative result, honestly reported).** The single-run +0.06
did **not** survive a 5-seed replication (`scripts/gdpval_seed_study.sh`, docs/seed_study.md): every
seed gave a *negative* held-out weights-only Δ, mean **−0.072**, with the control noisy and centred
near 0 (+0.018 ± 0.069). The original +0.06 was one lucky draw — individual held-out tasks swing from
+0.09 to −0.21 across seeds. So **naive LoRA self-distillation does not produce durable, positive
weights-only generalization on these tasks; it mildly *overfits and degrades* them.** We verified the
judge is reliable here by manual audit (it correctly flagged that the adapter-off deliverables had
*dropped specific required clauses* — a spendthrift clause, trustee designations, specific deal terms
— producing more generic legalese). **The working lever for these task types is retrieval (condition
c), not weight internalization.** (Caveats: 2 underlying held-out tasks × 5 seeds; within-occupation,
not cross-domain. No benchmark-gaming: training never touches the held-out tasks/rubrics, though the
no-leakage firewall is asserted, not measured — docs/review.md #6.) This is the clearest example of
the program self-correcting: a hoped-for positive result, stress-tested and retired.

### 5.7 Win-rate vs human experts (leaderboard metric)  · *generator: 12B, judge: cross-family*

Blinded pairwise of campaign deliverables (12B-backed system) vs the gold human-expert deliverable.
This is a *local lower bound*, explicitly **not** a leaderboard-comparable score; we state what it
is and is not.

**Number (26 occupations, all corrections applied): WIN 50.0% (13/26), TIE 46% (12/26), LOSS 1.**
Computed with dual-order position de-biasing and a cross-family judge (Qwen-7B, not the Gemma
generator).

**Why this is NOT "parity with the frontier."** Three confounds make any comparison to the GDPval-AA
leaderboard (current: Claude Fable 5 1932, Opus 4.8 1890, GPT-5.5 1769 Elo) invalid:
1. **Different task set** — ours is the text-only subset that *excludes* the artifact-bound tasks
   where small models fail (§5.3); the leaderboard is the full 220-task agentic benchmark.
2. **Different judge** — ours is a 7B local model; the leaderboard uses a strong evaluator. Our own
   §5.5 shows LLM judges run lenient.
3. **Different statistic** — leaderboard Elo from many pairings ≠ our win-fraction vs one gold
   reference, and our dual-order *suppresses* wins (flips→tie). The numbers are not on one scale.

**The reliability gate (this decides whether 50% means anything).** A 46% tie rate could be genuine
parity *or* a judge too weak to discriminate. We therefore report the judge's **inter-order
agreement** (chance ≈ 33% for a 3-way verdict): agreement far above chance ⇒ ties are real and the
win-fraction is signal; near chance ⇒ the win-rate is largely judge noise and must not be quoted.
`winrate_judge_detailed` logs this; it is computed on the uniform-12B run. **Until that floor is
confirmed, treat 50% as provisional.**

**Conservative reading.** The 12B + learning system produces document deliverables that a local
judge prefers to, or rates even with, the human expert's about half / virtually all of the time
respectively — on the document-task subset. That is a meaningful *competence* result for a local
12B; it is not a claim of frontier parity. (Caveats: heterogeneous 4B/12B deliverable set pending
the uniform regen; n=26 wide CI; single judge; no independent human grading.)

**Position bias was the dominant artifact — control for order before anything else.** The naive
number was far higher and entirely spurious: on a 6-task subset, single-order pairwise (model always
in slot A) reported **83% win** under *both* a same-family judge (Gemma-12B) *and* a different-family
judge (Qwen-7B) — identical, which rules out same-family self-favouritism as the cause. **Dual-order
consistency judging** (swap positions; a verdict that flips is scored a tie) collapsed that subset to
17% win. Single-order win-rate inflated by ~5×; we run dual-order by default and treat single-order
numbers as inadmissible. (The 6-task subset was also unrepresentatively hard; the 26-occupation
sample above is the stable estimate.)

**Loss diagnosis (qualitative, not a metric).** Examining the deliverables the judge marked as
losses, each was **harness-fixable, not a small-model knowledge deficit** — which is the paper's
central practical claim:

- *Compliance* (missing regulatory citations) was an **elicitation** gap — the 12B already holds
  2 C.F.R. Part 200; a one-line "cite the governing authority" skill surfaced the exactly-correct
  provision (200.205) from weights.
- *Audio* (hedging + no concrete gear) was a **routing + behaviour** gap — a router bug silently
  declined to ground regulatory/product queries, and the model hedged ("I cannot create a PDF").
  Fixing the router + an anti-hedge skill produced a concrete, priced build — though it exposed a
  residual **fabricated-SKU** hole (a brand-conflated "AKG EW-DMR40"), now caught by a product
  fact-checker (`verify_products`).

We deliberately do **not** roll these qualitative fixes into the win-rate as "now no losses": those
re-deliveries were judged ad hoc (one by the authors, on a regenerated deliverable), not by the same
dual-order Qwen judge on the measured set. The uniform-12B regeneration (all fixes active), judged
identically, is the clean re-measurement and supersedes the heterogeneous number above once
complete.

**The two-gap framework (central finding).** A capability shortfall is one of two kinds, with
different levers — diagnose before treating:

| gap | model state | lever | cost |
|-----|-------------|-------|------|
| **Elicitation** | knows it, didn't surface it | skill / prompt | cheap, no training |
| **Knowledge** | does not know it | RAG (retrieve) / adapter (internalize) | training/retrieval; generalization-tested |

Applying the heavy lever to an elicitation gap is wasted — which retroactively explains why
whole-system RAG added +0.00 on a task whose knowledge was already in weights. Most apparent
"small-model weakness" on GDPval is elicitation/routing/behaviour (harness-fixable); the genuine
*knowledge* gaps — where the adapter must internalize and **generalize** new domain competence —
are narrower than they first appear, which is precisely what makes the small-model-plus-learning
thesis viable.

### 5.8 Knowledge injection into weights — it's a DATA-SCALE problem, not an adapter limitation  · *model: 4B, judge 12B*

A deeper investigation (docs/recipe_synthesis.md, powered.md, related_work_deepseek.md) asked: can a
LoRA adapter reliably inject *factual* domain knowledge so held-out deliverables improve weights-only?
- **Naive recipes fail or hurt.** Self-distilling the model's own outputs (≈neutral), or training on
  real facts as `(question → raw text)` Q&A (−0.12: teaches *fact-dumping*, corrupting deliverable
  format), do not help. A 5-seed study put the broken recipe at −0.072. This *replicates* the
  literature ([Ovadia et al. 2024](https://arxiv.org/abs/2312.05934): RAG > fine-tuning for facts).
- **But the cause is data efficiency, not adapters.** [Stanford EntiGraph (ICLR 2025)](https://arxiv.org/abs/2409.07431):
  learning a fact needs *hundreds-to-thousands of diverse representations of it*; a small un-augmented
  corpus fails. Our failing recipes used ~18 examples — orders of magnitude too few.
- **With synthetic augmentation the adapter becomes the best lever (directionally).** A powered study
  (fixed shared base, ×3-sample judging, t-CIs) compared an 18-example adapter, a ~120-example
  EntiGraph-lite augmented adapter (entity-pair connection texts), and RAG. The **augmented adapter
  led at +0.110** (vs +0.015 small, +0.006 RAG), jumping a held-out task **0.17→0.54** where the
  others did nothing. **Caveat (honest): n=4, so the 95% CI [−0.14,+0.36] spans zero** — one task
  dominates; promising and direction-consistent, not yet significant. (Limited to n=4 because a long
  session degraded MPS throughput; ≥10 tasks on fresh hardware is the confirmation run.)
- **Synthesis:** adapters work — for *behaviour/format* always (the §5.1 0.41→0.90 win), and for
  *facts* once the data is augmented to scale. Frontier practice agrees: DeepSeek V4 separates
  knowledge into memory/lookup (Engram) and injects domain data at *mid-training* as documents, not
  as post-hoc Q&A fine-tuning. The practical recipe is **augmentation + continued-pretraining + RAG
  together**, complementary, not RAG instead of fine-tuning.

## 6. Discussion

- **Knowledge belongs in a lookup, not the reasoning weights — but the weights *can* hold it at data
  scale.** Our central practical finding: cramming facts into a small adapter from a handful of
  examples corrupts the model (overfit, fact-dumping); retrieval is the robust lever. Yet this is a
  *data-scale* property, not an adapter limit — with synthetic augmentation the adapter flips to the
  strongest lever (§5.8). The two are **complementary** (EntiGraph; DeepSeek separates memory from
  reasoning architecturally). The design implication for small-model systems: invest first in the
  retrieval/memory primitive; reach for weight-injection only with a properly augmented corpus.
- **Diagnose the gap before treating it (elicitation vs knowledge).** Most apparent shortfalls are
  elicitation (a skill surfaces latent knowledge) or routing/behaviour (harness bugs), not missing
  knowledge. Spending the expensive levers (retrieval, adapters) on an elicitation gap is wasted —
  which retroactively explained a whole-system RAG lift of +0.00 on a task whose knowledge was
  already in the weights.
- **Negative results, reported honestly, were the most valuable.** A single-run +0.06 "generalization"
  did not survive a 5-seed replication; a "real-data fixes it" recipe result reversed across runs once
  we saw the base score was non-deterministic; an "83% win-rate" was 5× position-bias inflation; a
  "verifies at 1.0" fact-checker measured 0.60 recall. Each over-claim was caught by replication,
  controls, or measurement — and retiring them is what makes the surviving claims trustworthy.
- **Control judge position before judge family.** Single-order pairwise win-rate inflated ~5×
  (17%→83%) via slot-A bias — identically under same-family *and* cross-family judges, so order, not
  family, was the dominant artifact. Dual-order consistency scoring + an inter-order reliability gate
  are mandatory; cross-family/human judging is a secondary safeguard.
- **Fabrication needs verification + repair, not just retrieval.** Retrieval *reduces* invented
  citations/SKUs but does not eliminate them (a grounded run still fabricated a brand-conflated SKU);
  only existence checks *plus* claim-level entailment (`verify_*`) close the gap, and even those have
  measured, non-trivial error rates.
- **Structure is internalizable.** Self-distillation writes deliverable *structure/behaviour* into 4B
  weights and the gain persists with the prompt removed — the adapter's reliable role is behaviour/
  format, distinct from the (harder, data-hungry) job of holding facts.
- **Tools, not parameters, bind — on the document-task subset we measure.** The win-rate excludes
  artifact-bound tasks, so this is established for document tasks, not the full benchmark; we do not
  claim it where the tool bottleneck itself dominates.

## 7. Limitations

This is an honest-limitations section; a full adversarial self-review with tracked fixes is in
`docs/review.md`. The strongest contributions here are *methodological and conceptual*; the
*absolute score claims* carry the most caveats.

- **No independent expert grading — the single biggest threat.** "Human" throughout means the
  authors, who built the system and also grade it. The grader's ±0.03 agreement is self-consistency,
  not external truth. GDPval's value is independent expert grading; we do not have it.
- **Small samples + a noisy stack.** Several headline numbers rest on few tasks. We discovered that
  **4B generation is non-deterministic on MPS across runs** (even at temperature 0) and the LLM-judge
  is non-deterministic (±0.05), so with n=3–4 tasks the measurement noise (±~0.13 on a base mean)
  can swamp ±0.1 effects. We now control this (fixed shared base, ×3-sample judging, t/bootstrap CIs)
  but earlier single-run results should be read as directional.
- **The flagship 0.41→0.90 ablation is n=1**, single seed, author-graded — an existence proof, not an
  estimate.
- **The knowledge-injection win is directional, not yet significant.** The augmented adapter led at
  +0.110 but at n=4 the CI spanned zero (one task dominated); a ≥10-task confirmation is the gating
  experiment. Our augmentation (~120 examples) is also orders of magnitude below EntiGraph's scale, so
  a null at this scale would not disprove the hypothesis.
- **The win-rate is a local lower bound, not leaderboard-comparable** (text-only subset, local judge,
  different statistic), gated on a measured judge-reliability floor.
- **The fact-checkers are measured but imperfect:** citations precision 1.0 / recall ~0.60 (live-search
  noisy), products precision ~0.80 (leaks ~1/3 of fabrications); claim-entailment is built but its
  precision is not yet measured on a labelled set.
- **Possible benchmark-shaping.** Training on sibling GDPval tasks and designing skills around observed
  rubric failures is GDPval-specific tuning even if test tasks are untrained; a non-GDPval held-out
  task is needed to rule this out.
- **Tool gaps:** code/CAD/audio generation; xlsx is multi-sheet but not yet formula/calculator-grade;
  live financial feeds drive most residual sub-0.4 tasks.

## 8. Conclusion

A fixed small local model, wrapped in a learning system, is lifted from 0.41 to 0.90 on a
representative task and made broadly competent across document-type occupations — the **tool and
verification frontier, not parameters**, is the binding constraint there. But the paper's more
durable contributions are *how to know that*, and *where weight-learning fits*:

1. **A diagnostic framework** (elicitation vs. knowledge) that correctly predicts which lever a
   failure needs, and saves the expensive levers for genuine knowledge gaps.
2. **An evaluation methodology** that turns plausible-but-wrong numbers into trustworthy ones —
   position-bias de-biasing (a 5× correction), judge-reliability gating, and existence + entailment
   fact-checking — and a discipline of refuting one's own results (the 5-seed replication, the
   non-determinism control).
3. **A resolution of "does fine-tuning inject knowledge?" at small scale:** naive recipes fail
   (replicating prior work), but the cause is *data efficiency*, not adapters — with synthetic
   augmentation the adapter becomes the strongest lever, **complementary** to retrieval. Knowledge
   lives best in a *lookup/memory* (the frontier's conclusion too); weight-internalisation is a
   data-scale endeavour, and the adapter's reliable everyday role is behaviour/format.

The honest headline is not "a 4B model reached the frontier." It is: *a small local model can recover
much of the rubric performance of expert document work when paired with retrieval, tools, verification,
and lightweight adaptation — and the disciplined way we measured it is as much the result as the
numbers.*

## Appendix — Reproducibility

All local except an optional cloud judge (OpenRouter, for de-biased/large-scale scoring). System in
`src/learning_core/` (109 tests); experiment drivers `scripts/gdpval_*.py`; full evidence and a
documentation index in `docs/README.md`. Every LLM-judge call is logged with prompt + raw reply
(`docs/judge_transcripts/`) for audit.

**Subset map (the breadth numbers use different N — stated to avoid confusion):** 35 occ =
auto-judged sweep (mean 0.58); 30 occ = that sweep minus 6 artifact-bound tasks (mean 0.67);
22 occ = the author-graded calibration subset (≈0.57); 26 occ = occupations whose GDPval task has a
downloadable gold deliverable, used for the win-rate. Overlap is partial and the sets were not
pre-registered; treat each as a separate sample, not a nested hierarchy.
