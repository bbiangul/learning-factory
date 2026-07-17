# Backlog — tracked fixes from the reviews (self + external)

Consolidates the self-review (`docs/review.md`) and an external read-only review (2026-06-14).
Both converge: **the work supports "promising prototype + strong single-task gains + a useful
diagnostic framework," NOT "frontier-competitive" as a thesis conclusion.** This backlog tracks
everything needed to either earn the stronger claims or retire them.

Status: ☐ open · ◐ in progress · ☑ done. Source: S=self-review, X=external, B=both.

---

## P0 — blocks any credibility claim

| # | item | src | status | note / fix |
|---|------|-----|:------:|------------|
| 2 | **Pairwise judge rewards plausibility over task satisfaction — VALIDATED smoking gun.** Project-Mgmt `02aa1805`: rubric judge 0.0 (71/71 criteria failed) but pairwise "model wins". | B | ◐ | PARTIAL: rubric-grounded judge + dual-order now turns the spurious "model win" into a **tie** (no longer inflates win-rate). BUT empirical re-judge + transcript shows the 12B judge said "B" both orders = **pure position bias, NOT rubric reasoning** — dual-order did the work, rubric-grounding alone didn't make it reason. Correct verdict is a LOSS (rubric 0.0); weak judge can't award it. **Conclusion: de-biasing prevents false positives but can't manufacture judge competence → needs a stronger/official judge (#1).** TODO: cross-check all pairwise wins vs rubric scores, report contradiction rate. |
| 3 | **Judge reliability gate** — inter-order agreement beside every win-rate. | S | ◐ | Measured: 6-task set = 33% (CHANCE → noise); 26-task ≥54%. `winrate_judge_detailed` logs per-order; uniform run will give precise 26-set figure. Rule: near-chance ⇒ inadmissible. |
| 4 | **Frozen, pre-registered clean run**: ONE model, ONE harness (all fixes active), task list fixed before eval, artifacts persisted (no `/tmp`), ACTUAL FILES judged, no mixed pre/post-fix outputs. | B | ☐ | The current campaign predates the routing/relevance/rubric fixes, so it is NOT clean. Need a fresh run with all fixes + immutable artifacts (prompts, deliverables+files, references, rubrics, judge transcripts, model versions, seeds, scripts). |

> **#1 (official OpenAI grader) — DEFERRED to last by user decision (2026-06-14).** Stay local/no-API-keys
> for now. It remains the eventual fix for full comparability (hosted at evals.openai.com — needs an
> OpenAI key, spend, and sends deliverables to OpenAI). Revisit as the final step once the local
> backlog is exhausted. Listed at the bottom of this file.

## P1 — the science is fragile without these

| # | item | src | status | note / fix |
|---|------|-----|:------:|------------|
| 5 | **Generalization +0.06 is within its own noise floor** (control swings ±0.05–0.07; n=1–2 held-out, 1 seed). | B | ☑ | DONE: 5-seed replication (scripts/gdpval_seed_study.sh, docs/seed_study.md) **REFUTES the +0.06** — all 5 seeds negative, held-out mean −0.072 (95% CI ≈[−0.10,−0.04]); naive LoRA self-distillation overfits & mildly degrades. Retrieval (cond c) is the lever, not weights. Judge verified reliable by manual audit. Paper §5.6 + abstract + experiments box rewritten to the honest negative. |
| 6 | **Ablation matrix** — separate skill/RAG/LoRA gains. | B | ◐ | DONE (Lawyers, 3 held-out, 12B-via-OpenRouter judge, self-consistent ±0.05; docs/ablation.md): **RAG +0.09 (only clear winner), SKILL −0.11 (concise prompt over-compresses content-heavy tasks — actionable), LoRA −0.15 (overfit, matches Ovadia et al.).** Qwen-7B masked the skill-hurts + under-credited RAG (ablation_qwen.md) — why the reliable judge mattered. TODO: more tasks for skill CI; task-adaptive skill; tools-lever separately.|
| 7 | **0.41→0.90 ablation is n=1, author-graded.** | B | ◐ | Disclosed in Limitations. TODO: replicate over a held-out set of ablation tasks + seeds; reframe as existence proof, lead the paper with it but don't over-generalize. |
| 8 | **Scale control underpowered** — "4B→12B 0.59→0.64" is 2 tasks, one occupation. | B | ◐ | Disclosed. Downgrade claim to "on this small sample, scaling did not fix format/citation failures." For "system >> parameters" need many tasks × both scales. |
| 9 | **Independent grading** — at minimum a human sample across the 26-set, ideally occupation-relevant graders. | B | ☐ | "Human" currently = the authors (circular). Even a small blind external sample would anchor the LLM-judge. |

## P2 — validity of the components

| # | item | src | status | note / fix |
|---|------|-----|:------:|------------|
| 10 | **Routing bug #2 + no relevance filter on retrieved sources.** Well task → academic Crossref → hydrogen papers → model wove them in (rubric 0.0). Grounding can HURT when mis-routed. | B | ◐ | DONE: (a) academic routing no longer false-triggers on bare "sources"/"article"/"study" (the well task now routes to None, not hydrogen papers); (b) `gather_grounding` has a **relevance gate** (drops sources below 12% query-overlap; off-topic→none). TODO: route EPA/gov-data tasks to web/live-data (still a tool gap); embedding-based relevance vs lexical. Tests added. |
| 11 | **`.xlsx` artifact ≠ real workbook.** `markdown_table_to_xlsx` extracts the first markdown table into ONE sheet — no tabs, formulas, editable inputs. | X | ◐ | DONE (core): new `markdown_to_xlsx` writes EVERY table to its own **sheet**, types numeric cells as real **numbers** (editable/computable), bolds headers, and adds a `=SUM()` **TOTAL row** per numeric column; `markdown_table_to_xlsx` delegates so the campaign benefits. Test added; 108 green. TODO: cross-sheet formulas / named editable inputs / color-coding for the most demanding workbook rubrics; same scrutiny for diagrams (swimlanes/decision nodes). |
| 12 | **Verifier precision/recall unmeasured.** `verify_products`/`verify_citations` claimed to work on n=2. | S | ◐ | MEASURED (docs/verifier_eval.md, scripts/verifier_eval.py, 10+10 labelled each): citations at Jaccard **0.5** = precision 1.00 / recall ~0.60 (default changed 0.6→0.5; old 0.6 strictly worse); products precision 0.73→**0.80** after keying on the digit-bearing SKU code (recall 1.00, still leaks ~1/3 fakes). Paper §5.5 corrected (was "verifies at 1.0"). Numbers are noisy (live-search ±0.1). TODO: DOI-based citation match for stable recall; bigger labelled set; #13 entailment. |
| 13 | **Fact-checker verifies existence, not support.** A real paper cited for a claim it doesn't make passes. | B | ◐ | DONE (core): `verify_claims(deliverable, judge)` retrieves each cited source's abstract and asks the judge whether it SUPPORTS the claim (not just exists) -> fraction_supported. Offline entailment test added. DONE: wired into campaign (claims_checked/claims_supported logged when LC_OR_KEY set). TODO: precision on a labelled set. |
| 14 | **"Fabrication is retrieval, not knowledge" is too absolute.** Audio: retrieval present, SKU still fabricated. | B | ◐ | Softened in Discussion. Correct claim: retrieval *reduces* unsupported generation; only retrieval + claim-level verification + repair controls fabrication. |

## P3 — framing / integrity

| # | item | src | status | note / fix |
|---|------|-----|:------:|------------|
| 15 | **Drop frontier comparison from the abstract.** | B | ☑ | DONE: abstract no longer quotes GDPval-AA Elo / 50% headline; win-rate reduced to the position-bias *methodology lesson* + 'local lower bound, not leaderboard-comparable' pointer to §5.7. Knowledge-injection conclusion updated to the data-scale finding (§5.8). |
| 16 | **Per-model clarity in results.** | B | ☑ | DONE: §4 has a per-result base-model note; every §5.x header now carries an at-a-glance model tag (4B / 12B / cross-family judge). Abstract de-blurred (#15). |
| 17 | **Benchmark-adaptation "in spirit."** Training on sibling GDPval tasks + designing skills around observed rubric failures + inspecting gold rubrics = GDPval-specific harness tuning, even if test tasks are untrained. | X | ☐ | Distinguish "not trained on test task" from "not optimized against GDPval style." Hold out a *non-GDPval* professional task to show the harness isn't benchmark-shaped. |
| 18 | **Reconcile experiments.md internal inconsistency**: top box said "Generalization is REAL ... +0.06 reproducibly" while §5.6 says within-noise. | S | ☑ | DONE: box softened to "initial evidence of small positive transfer ... within noise floor." |

---

## The defensible thesis (both reviews agree)
> "A small local model recovers a large fraction of GDPval *rubric* performance on *document-style*
> tasks when paired with artifact generation, routed grounding, verification, and lightweight
> adaptation. The largest gains come from fixing **interface and grounding failures**; early
> weights-only experiments show **modest but real transfer** on knowledge-bound tasks. The
> frontier comparison is exploratory pending an official-grader, independently-graded, frozen run."

This is publishable. Everything above is the path from this to the stronger claims — or the evidence to keep retiring them.

---

## DEFERRED (last item, by user decision 2026-06-14)

| # | item | src | status | note / fix |
|---|------|-----|:------:|------------|
| 1 | **Adopt OpenAI's official GDPval auto-grader** for full comparability. | B | ⏸ deferred | Hosted at evals.openai.com/gdpval/grading — needs an OpenAI API key, costs money, sends deliverables to OpenAI (exception to local-only). Do this LAST, after the local backlog is exhausted. Generation side (220 public deliverables) is local & reusable; only grading needs the key. |
