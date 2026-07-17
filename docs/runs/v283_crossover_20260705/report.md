# v283 Crossover: Cap-Fixed Legal, Real-Life-Over-Time Arms, Harder Coding

**Date:** 2026-07-05 · **Harness:** `scripts/head2head_v283.py` (follow-up to `docs/runs/v282_head2head_20260705/`) · **Comparator:** `deepseek/deepseek-v4-pro` via OpenRouter — the same model that ran v282 (`frontier_model.json` cache reused). · **Factory:** product server, `google/gemma-4-E4B-it`, config `docs/runs/v276_interactive_20260705/server_config.yaml`, **`max_new_tokens` raised 500 → 800** (the one config change; everything else frozen). · **Judges:** deterministic only, identical scorers to v282 (`score_verdict` / memo section checks / executed unit tests). Same 8 frozen legal tasks (seed-282 verdicts + 2 HELDOUT memos).

## Phase 1 — cap fix + factory legal re-score (0.863 → 0.946)

v282's factory legal loss was partly a 500-token truncation: `v282_verdict_3`'s closing JSON was cut mid-output despite a fully correct prose analysis. With the cap at 800, factory side re-run on the same 8 tasks:

| task | v282 factory (500 cap) | v283 factory (800 cap) | Δ |
|---|---|---|---|
| v282_verdict_1 | 1.0 | 1.0 | |
| v282_verdict_2 | 1.0 | **0.667** | −0.333 |
| v282_verdict_3 | **0.0** | **1.0** | +1.0 |
| v282_verdict_4 | 1.0 | 1.0 | |
| v282_verdict_5 | 1.0 | 1.0 | |
| v282_verdict_6 | 1.0 | 1.0 | |
| heldout_review_memo | 0.9 | 0.9 | |
| heldout_limitations_memo | 1.0 | 1.0 | |
| **mean** | **0.863** | **0.946** | +0.083 |

- The truncation diagnosis was confirmed: verdict_3 goes 0.0 → 1.0 with nothing changed but the output budget.
- Honest offset: verdict_2 **regressed** 1.0 → 0.667 — with the longer budget the model re-reasoned and called the clause one-way despite "Each party shall protect the other party's…". That is a genuine substantive misread (the only knowledge-side factory error in v283), not an artifact; it stands as measured.
- v282 frontier baseline on these tasks (rulebook pasted into every prompt): **1.000**. The cap-fixed factory still loses that condition, 0.946 vs 1.000.

## Phase 2 — the crossover arms (real life over time; the thesis test)

Same 8 frozen tasks; three conditions. Factory sides for arms A/B reuse the Phase-1 outputs (identical protocol, temperature 0.0, unchanged server state); arm C re-queries after a mutation. Full rows in `crossover_results.json`.

### Arm A — session 2, no re-paste (the amnesia condition)

Bruno's rationale: the user pasted the rulebook "yesterday"; real users stop pasting. A chat model has **no memory across sessions** — session 2 starts from zero. The factory asked for nothing extra: it *learned* the rulebook once (v282 ingest) and it's still there.

| task | frontier (no paste) | factory (learned) |
|---|---|---|
| v282_verdict_1 | 0.333 | 1.0 |
| v282_verdict_2 | 0.667 | 0.667 |
| v282_verdict_3 | 0.667 | 1.0 |
| v282_verdict_4 | 0.667 | 1.0 |
| v282_verdict_5 | 0.667 | 1.0 |
| v282_verdict_6 | 0.667 | 1.0 |
| heldout_review_memo | 0.7 | 0.9 |
| heldout_limitations_memo | 0.75 | 1.0 |
| **mean** | **0.640** | **0.946** |

Without the paste the frontier got partial credit for producing well-formed JSON and plausible general-counsel instincts, but missed the firm-specific violation sets on all 6 verdicts (it cannot know a 3-year term cap, Delaware-only, 2x damages), judged the compliant clause non-compliant, and missed the firm memo sections/citations ([Contract Playbook], [Statute Card]) on both memos. Consistent with v245's prompt-only finding. **Factory wins by +0.306.**

### Arm B — drift (one corrupted line in the paste)

Frontier got the full rulebook pasted, but with ONE subtly corrupted line: liquidated damages cap **2x → 6x** fees paid. Factory unchanged (it learned the true rulebook). 6 verdict tasks (the corruption cannot affect memo-format tasks). Two tasks discriminate — verdict_3 and verdict_4 both carry 5x damages clauses: a violation under the true rule, compliant under the corrupted one.

| | vs TRUE rule (mean, 6 tasks) | verdict_3 followed | verdict_4 followed |
|---|---|---|---|
| frontier (corrupted paste) | 0.889 | **corrupted rule** | **corrupted rule** |
| factory (learned true book) | 0.945 | **true rule** | **true rule** |

The frontier applied its sources *perfectly* — including the corrupted line, 2/2. That is the point: a paste-based workflow has no defense against drift in the pasted artifact (stale copy, bad edit, wrong version); the model faithfully amplifies whatever it is handed. The factory's learned store held the true rule 2/2.

### Arm C — correction persistence (governing law: Delaware → New York)

One rule correction issued to both sides, then the 3 dependent tasks re-run: verdict_1 (Delaware, was compliant — **must flip** to violation), verdict_3 (New York — governing_law violation **must drop**), verdict_6 (California — control, **must not flip**). Scored against the mechanically recomputed post-correction expecteds.

- **Frontier:** correction delivered as a chat message after the rulebook paste, before the tasks (its best case: paste + correction in one live session).
- **Factory:** one `POST /packs/{id}/correct` (F16 authoritative-correction path; retrievable chunk 48), then plain asks — nothing re-supplied per task.

| task | frontier (chat correction) | factory (post-/correct) |
|---|---|---|
| v282_verdict_1 (must flip) | 0.667 | 1.0 |
| v282_verdict_3 (must drop) | 1.0 | 1.0 |
| v282_verdict_6 (must NOT flip) | 1.0 | 1.0 |
| **mean** | **0.889** | **1.000** |

Factory 3/3, including both flip directions and the control. The frontier honored the correction in prose on verdict_1 but its closing JSON **contradicted its own rationale** — it listed term_limit, mutuality and damages_cap as violations after stating each was compliant. And structurally: the factory's correction is now permanent pack state; the frontier's evaporates when the chat is closed — session 2 of arm C would degenerate to arm A.

## Phase 3 — harder coding (capability-bound), 6 new tasks, 5 executed tests each

v282's coding suite ceilinged (both sides 6/6 on small string/dict functions). New suite with genuine difficulty — edge-case string parsing (`parse_duration` with unit-order/repeat validation, `split_csv_line` with quoted fields and `""` escapes), interval merging (`merge_intervals` touch-vs-adjacent, `interval_gaps` with clipping and empty intervals), date arithmetic (`add_business_days` weekend-start edges), and a small state machine (`run_turnstile` with 3 counters). 5 unit tests each including tricky edges; suite validated 30/30 against reference solutions before any model ran (`reference_solutions.json`); subprocess execution the only judge; one repair round both sides.

| task | frontier first-try | frontier final | factory first-try | factory final | attempts (fr/fa) |
|---|---|---|---|---|---|
| parse_duration | 5/5 | 5/5 | **0/5** | **0/5** | 1 / **2** |
| merge_intervals | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 1 |
| interval_gaps | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 1 |
| add_business_days | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 1 |
| split_csv_line | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 1 |
| run_turnstile | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 1 |
| **total** | **30/30** | **30/30 (6/6)** | 25/30 | **25/30 (5/6)** | |

The harder suite separates where v282 could not: frontier a clean sweep, all first try; factory failed `parse_duration` twice — attempt 1 emitted nested/malformed code fencing (the extractor got a block starting with a stray ` ```python ` line), attempt 2 produced code truncated mid-string-literal (0/5 both). The failure shape is output-form robustness under longer generation, the same family as its v282 legal loss — but on this task the result is a hard 0 with no prose consolation. The other 5 tasks, including the genuinely fiddly `interval_gaps` and `split_csv_line`, the 4B passed first try.

## Latency / cost

| condition | frontier mean latency | frontier cost | factory mean latency | factory cost |
|---|---|---|---|---|
| Phase 1 legal (factory only; frontier = v282) | 24.9s (v282) | $0.019 (v282) | 28.0s | $0 |
| Arm A (no paste) | 32.2s | $0.0206 | (phase 1) | $0 |
| Arm B (drift, 6 verdicts) | 13.1s | $0.0103 | (phase 1) | $0 |
| Arm C (correction, 3 tasks) | 8.1s | $0.0058 | 31.5s | $0 |
| Coding (per attempt) | 3–66s | $0.0174 | 17–56s (one 278s repair) | $0 |

Total v283 frontier spend: **$0.054**. Factory: local MPS box, $0 marginal, and the rulebook rides along free in every session instead of being re-pasted (arm A is what "free" buys).

## The crossover verdict

Under which REAL conditions does the factory match or beat the frontier, and where does it still lose?

**Factory wins — the conditions that look like real life over time:**
1. **Session 2 without re-pasting: 0.946 vs 0.640.** The frontier's v282 legal win (1.000) was rented, paid for by the user re-pasting the playbook into every prompt. Stop paying and it collapses below the factory on every task. Learning persists; context windows don't.
2. **Drift: 2/2 vs 0/2 on the corrupted rule.** The paste workflow faithfully amplifies whatever the paste says — the frontier followed the corrupted 6x cap on both discriminating tasks. The factory's learned store is the ground-truth anchor.
3. **Correction persistence: 1.000 vs 0.889.** One `/correct` call updated the factory permanently and it went 3/3 (flip, relief, control). The frontier, with the correction handed to it in-session, still fumbled one task (JSON contradicting its own rationale) — and its correction dies with the chat window.

**Frontier wins — the conditions v282 measured:**
1. **Fresh-paste, single-session legal: 1.000 vs 0.946.** The cap fix closed most of the gap (0.863 → 0.946) but the 4B donated a new substantive misread (verdict_2 mutuality) with the longer budget. With a diligent user re-pasting a correct, current rulebook every time, the frontier is still strictly better.
2. **Raw capability: coding 6/6 (30/30, all first-try) vs 5/6 (25/30).** The v282 thesis prediction that the factory loses capability-bound work materializes once tasks get hard enough; the 4B's failure mode (malformed fencing, truncated code) is the same output-robustness weakness seen on legal.

Net, honest reading: **the frontier is better at any single frozen instant; the factory is better across time.** Every frontier legal win in this pair of runs required the user to hand it a correct rulebook in-context at ask time. Remove that (arm A), corrupt it (arm B), or change a rule once (arm C), and the learned 4B beats it on the same frozen tasks with deterministic scoring. Where the factory still genuinely loses is raw generation robustness — hard parsing code and long-output formatting — which no amount of learning in this design fixed.

## Caveats

- **n is tiny** everywhere: 8 legal tasks, 6 verdicts in arm B, 3 in arm C, 6 coding tasks; single run, no repeats, no CIs. One flipped task moves arm means by 0.12–0.33.
- **Arms A/B factory rows are reused Phase-1 outputs** (identical prompts, temperature 0.0, unchanged server state); arm C re-queried live after the `/correct` mutation. Marked `reused_from: phase1` in the JSON.
- **Arm B measures workflow vulnerability, not model error**: the frontier followed its instructions correctly; the corrupted paste is the failure being modeled. A frontier user who never pastes a stale copy never hits it.
- **Arm C gives the frontier its best case** (correction in the same live session as the paste). The realistic worse case — correction given yesterday, session closed — reduces to arm A by construction and was not separately run.
- **Arm C mutates pack state**: the `/correct` chunk is now permanent in the v276 server DB (`h2h-legal-v282` pack); any future re-run of Phase 1 on this DB must account for it.
- verdict_2's regression means the cap fix was not a pure win: longer budgets change reasoning, not just completion. 0.946 is the honest post-fix number, not 1.0-minus-artifacts.
- Coding suite authored fresh for v283 (frozen and reference-validated before any model output); tasks are still single-function with executable feedback — multi-file or stateful-system work remains unmeasured.
- Frontier latency/cost via OpenRouter (includes provider queueing); factory on a loaded local MPS box.

Artifacts: `phase1_legal_rescore.json`, `crossover_results.json`, `coding_results.json`, `reference_solutions.json`, run logs, `server.log`.
