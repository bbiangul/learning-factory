# Learning Factory Milestones

Date: 2026-06-28

## Milestone 1: Lead Local Candidate Selected

Status: reached

Lead model: `google/gemma-4-E4B-it`

Why it is special:

- It gives the factory a concrete local inference candidate.
- It runs the GDPval file-aware workflow locally enough to support repeated experimentation.

Why it is not special:

- This does not mean the base model itself improved.
- This is an inference/runtime choice, not a learning result by itself.

## Milestone 2: V21 Whole-System Factory Proof

Status: reached

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v21_consolidated_strict_repaired`

Structural:

- Base mean: 0.267
- Full factory mean: 0.801
- Delta: +0.535
- Lead artifact failures: 0/30

Judge:

- Base mean: 0.276
- Full factory mean: 0.500
- Delta: +0.225
- Wins/losses/ties: 20/3/7
- Promotion gate: passed

Why it is special:

- It proves the full local factory is materially stronger than the prompt-only base model on GDPval-style file-aware artifact tasks.
- It survived a stricter artifact validator after manual audit found false positives.

Why it is not special:

- It is not a weights-only self-learning result.
- It is not universal dominance; 3 semantic losses remained.
- It is a repaired consolidation, not a clean no-repair fresh holdout.

## Milestone 3: Evaluator Hardening

Status: reached

Fixed evaluator blind spots:

- Rubric-hidden artifact requirements.
- Source-file false positives.
- Negated/alternative format false positives.
- One-cell XLSX false positives.
- Duplicate same-format files counted as separate deliverables.
- Missing role distinction in multi-file deliverables.
- Slide/page count mismatch detection.

Focused test result:

`51 passed`

Why it is special:

- The proof got harder instead of easier.
- The system now catches errors a critic would immediately attack.

Why it is not special:

- A stricter evaluator is not a capability gain by itself.
- It only becomes special when the factory passes it.

## Milestone 4: V22b Fresh-After-Hardening Discovery Run

Status: reached, but did not cleanly pass

Manifest:

`docs/runs/gdpval_fileaware_manifest_20260628_v22b_fresh_after_hardening_exclude_v21_manual.json`

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v22b_fresh_after_hardening_exclude_v21_manual`

Design:

- Excluded all V21 tasks.
- Excluded known manual-audit/repair prefixes from earlier runs.
- 30 cases selected from 57 eligible supported file-aware candidates.

Structural:

- Base mean: 0.238
- Full factory mean: 0.790
- Delta: +0.552
- Lead artifact failures: 2/30

Failures:

- `3c19c6d1`: PPTX slide-count mismatch, expected 9 slides, generated 10.
- `85d95ce5`: PDF page-count mismatch, expected 8-15 pages, generated 2.

Why it is special:

- It is cleaner than V21 in sample hygiene.
- It exposed a new reliability class: artifact cardinality planning.

Why it is not special:

- It failed the zero-artifact-failure gate.
- It still is not a dataset-wide never-seen holdout because prior exploration exhausted the supported GDPval file-aware pool.

## Milestone 5: Cardinality Repair Layer

Status: reached

Added:

- Deck wrapper stripping so "Deliverable 1" headings do not become extra slides.
- Exact slide trimming for overlong decks.
- PDF page-break support.
- Minimum-page expansion for page-range report requirements.
- Tests for exact slide repair and PDF page range expansion.

Why it is special:

- It converts a model-follow-the-instruction problem into a deterministic artifact preflight/repair capability.
- It directly fixes two fresh-run failures found by V22b.

Why it is not special:

- Exact count repair can trade off against semantic richness if trimming removes useful content.
- This is still a repair loop, not a no-repair promotion run.

## Milestone 6: V22d Fresh-Hardened Cardinality-Repaired Run

Status: reached

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v22d_fresh_hardened_cardinality_repaired`

Structural:

- Base mean: 0.238
- Full factory mean: 0.768
- Delta: +0.529
- Lead artifact failures: 0/30

Judge:

- Base mean: 0.292
- Full factory mean: 0.519
- Delta: +0.228
- Median delta: +0.155
- Wins/losses/ties: 18/6/6
- Loss fraction: 0.20
- Promotion gate: passed

Why it is special:

- It confirms the factory still beats base on a non-V21, non-manual-repair sample after evaluator hardening.
- It passes with zero lead artifact failures.
- The judge delta is slightly higher than V21 (+0.228 vs +0.225).

Why it is not special:

- It required two targeted cardinality repairs after V22b.
- It has more semantic losses than V21: 6 losses instead of 3.
- It is close to the configured loss-fraction boundary.

## Milestone 7: V23 Memory Pilot

Status: reached, but partial

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v23_memory_pilot12`

Result:

- Memory avoided artifact failures that the full lane still hit.
- Memory did not beat full on structural mean.
- Judge promotion passed for memory, but the claim is still small-sample and system-level.

Why it is special:

- It separated general memory from the normal full factory lane.
- It showed that memory can improve reliability without changing model weights.

Why it is not special:

- It was not a weights-learning result.
- It did not prove blanket memory is universally better; memory also introduced regressions.

## Milestone 8: V24 Evaluator Corrections

Status: reached

Fixed:

- Word-number and "with N slides" count parsing.
- False-positive same-format file counts from repeated rubric mentions.
- Weak role-label matching that accepted one-token matches.
- Thin required-file false negatives.

Focused test result:

`57 passed`

Why it is special:

- The audit found both false positives and false negatives and corrected them.
- The V24 results are stricter and more credible after these fixes.

Why it is not special:

- This is measurement quality, not model intelligence.

## Milestone 9: V24 Role-Wise Artifact Repair

Status: reached

Target run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24f_role_artifact_repair_69a8`

Result:

- The failing two-DOCX case was repaired by decomposing it into per-role file generations.
- Full, memory, and selective-memory lanes all reached zero artifact failures on that case.

Why it is special:

- This is a new factory behavior: validator-triggered task decomposition and repair.
- The repair fixed a real multi-file artifact failure without manual artifact editing.

Why it is not special:

- It was targeted to a known failure.
- It adds inference cost.
- It is still not weights learning.

## Milestone 10: V24g Remaining-Slice Memory Promotion

Status: reached, with caveats

Run:

`docs/runs/gdpval_fileaware_gemma4_20260628_v24g_remaining14_role_repaired`

Structural:

- Base mean: 0.277
- Full mean: 0.816, delta +0.538, artifact failures 0
- Memory mean: 0.766, delta +0.489, artifact failures 0
- Selective memory mean: 0.816, delta +0.538, artifact failures 0

Judge:

- Base mean: 0.208
- Full mean: 0.391, delta +0.183, wins/losses/ties 7/4/3, promotion gate failed
- Memory mean: 0.477, delta +0.269, wins/losses/ties 9/2/3, promotion gate passed
- Selective memory mean: 0.350, delta +0.143, wins/losses/ties 6/2/6, promotion gate passed

Why it is special:

- On the remaining supported slice, the memory lane passed both content and artifact gates.
- It is the clearest evidence so far that the learning factory can improve over the full non-memory factory through reusable failure memory plus validator-triggered repair.

Why it is not special:

- The remaining slice is only 14 cases.
- It is still GDPval-after-exploration, not a fresh external benchmark.
- It is system learning, not base-model weight learning.

## Milestone 11: Real LoRA Weights Lane Smoke

Status: reached, not promoted

Runs:

`docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1`

`docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1_full_adapter_on`

Design:

- Model: `google/gemma-4-E4B-it`
- GDPval text-only Lawyers slice
- 2 sibling training tasks
- 1 held-out task
- Retrieval disabled
- Real PEFT LoRA adapter trained locally on MPS
- 132 LoRA target modules found

First smoke judge:

- Base: 0.186
- Skill-only: 0.236, delta +0.050
- Adapter-only: 0.029, delta -0.157
- Full without adapter: 0.386, delta +0.200

Paired full-with-adapter judge:

- Base: 0.250
- Adapter-only: 0.650, delta +0.400
- Full with adapter: 0.336, delta +0.086

Why it is special:

- The weights lane is now exercised with a real trained PEFT adapter, not a stub.
- It isolates `adapter_only` from base, skill, retrieval, and tools.
- It also tests whether LoRA adds on top of the full lane.

Why it is not special:

- It is only one held-out task.
- The adapter recipe is tiny and self-distilled.
- The result is unstable: one adapter-only run hurt, another helped.
- Full with adapter did not beat the prior full-without-adapter score.
- The weights lane is not promoted yet.

## Milestone 12: Tool-Aware Real LoRA Contribution Decomposition

Status: reached as an experimental milestone, not promoted

Run:

`docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights`

Manual audit:

`docs/runs/gdpval_weights_v3_tool_lora_audit_20260629.md`

Design:

- Model: `google/gemma-4-E4B-it`
- Occupations: Lawyers, Concierges, Software Developers
- 2 sibling training tasks per occupation
- 1 held-out task per occupation
- Retrieval disabled
- Real PEFT LoRA adapters trained locally on MPS
- New lanes: `tools_only`, `adapter_tools`, `full_with_adapter`
- Harness fix: clean-base reset before each occupation adapter training

Judge:

- Base mean: 0.308
- Tools-only mean: 0.339, delta +0.031
- Skill-only mean: 0.507, delta +0.199
- Adapter-only mean: 0.230, delta -0.078
- Adapter-tools mean: 0.549, delta +0.241
- Full mean: 0.540, delta +0.232
- Full-with-adapter mean: 0.603, delta +0.295

Why it is special:

- It answers the user's critique that weights-only can be unfair on artifact tasks.
- It adds `adapter_tools`, isolating learned weights plus the tool surface without skill/retrieval.
- It proves the harness can detect interaction effects: weights alone can hurt, while weights plus tools can help.
- It also fixed a real multi-occupation adapter-contamination bug by resetting to clean base before each occupation.

Why it is not special:

- The slice is only three held-out cases.
- Effects are inconsistent: Lawyers regressed in `full_with_adapter`, Concierges improved strongly, Software Developers failed the new static OverpassQL validator.
- Retrieval was disabled, so retrieval lanes are prompt perturbation controls, not RAG evidence.
- The LoRA recipe is not promotion-safe globally.

Promotion decision:

- Global LoRA promotion failed.
- Experimental decomposition milestone passed.
- Static OverpassQL validation failed 0/9 Software Developers lanes, so that case is excluded from promotion evidence.

Next gate:

- Promote LoRA only when `adapter_tools > tools_only + 0.05` and `full_with_adapter > full + 0.05`.
- Require zero artifact failures.
- Require task-specific validators for code/query/source-sensitive tasks.
- Reject adapters with large per-case regressions even if the mean improves.

## Milestone 13: V4 Strict LoRA Gate

Status: reached as a stricter evaluation milestone, not promoted

Run:

`docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights`

Audit:

`docs/runs/gdpval_weights_v4_rank8_epoch2_gate_audit_20260629.md`

Design:

- Same three held-out occupations as v3.
- 3 sibling training tasks per occupation.
- Rank 8, 2 epochs.
- Empty retrieval lanes removed.
- Strict weights gate added.

Judge:

- Base mean: 0.415
- Tools-only mean: 0.368, delta -0.047
- Skill-only mean: 0.470, delta +0.055
- Adapter-only mean: 0.410, delta -0.005
- Adapter-tools mean: 0.707, delta +0.292
- Full mean: 0.526, delta +0.111
- Full-with-adapter mean: 0.490, delta +0.075

Strict gate:

- Adapter+tools vs tools mean delta: +0.339, wins/losses/ties 2/1/0
- Full+adapter vs full mean delta: -0.037, wins/losses/ties 0/1/2
- Artifact failure count: 2
- Task-validator failure count: 1
- Large regression count: 2
- Promotion gate: failed

Why it is special:

- It confirms the core v3 insight under a stronger adapter recipe: LoRA can be valuable when paired with tools.
- It removes misleading empty-retrieval controls.
- It adds a strict same-surface weights gate instead of relying on lane-vs-base averages.

Why it is not special:

- Full-with-adapter did not beat full.
- Software Developers failed static OverpassQL validation again.
- Concierges needs retrieval/source grounding to satisfy image/source URL requirements.
- It is still a three-case slice.

Decision:

- Experimental gate milestone passed.
- Global LoRA promotion failed.
- Next experiments should split document/artifact domains from code/query domains and test retrieval-enabled full lanes separately from no-retrieval weight isolation.

## Milestone 14: V5 Architect User-Domain Learning Proof

Status: reached as a user-domain score-learning milestone, not production-ready

Domain pack:

`docs/domain_packs/architect_studio_v1`

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v1_smoke1`

Audit:

`docs/runs/v5_architect_domain_learning_audit_20260629.md`

Design:

- Nontechnical architect user story.
- Studio handbook, constraint cards, and six approved examples as training/user material.
- Four frozen held-out architect tasks.
- Real artifact outputs: PDF, DOCX, XLSX.
- Lanes: base, source-grounded, skill-only, tools-only, adapter-only, adapter-tools, full, full-with-adapter.

Result:

- Base mean static domain score: 0.367
- Source-grounded mean: 0.624, delta +0.257
- Skill-only mean: 0.550, delta +0.183
- Full mean: 0.739, delta +0.372, wins 4/4
- Full-with-adapter mean: 0.764, delta +0.397, wins 4/4
- Artifact failure tasks: 0
- System score gate: passed
- System learning gate: failed due one meta-language task
- Weights gate: failed
- Production quality gate: failed

Why it is special:

- It moves beyond GDPval into the actual product promise: a user teaches a small model a domain.
- It proves the factory can build and run a frozen user-domain benchmark.
- It shows strong held-out improvement from user-provided domain material.
- It confirms the user does not need to care which layer learned; the factory can learn through sources, skills, tools, and adapters.

Why it is not special:

- The architect pack is artificial.
- Static validation is not architectural judgment.
- The adapter did not contribute enough to promote.
- Outputs still need repair to hit strict production quality.

Next gate:

- Add repair for meta-language, headings, tables, and missed numeric constraints.
- Add architectural quality judging.
- Repeat the pattern on two more domains.

## Milestone 15: V5.1 Architect Repair, Selection, and Evaluator Hardening

Status: reached as a system-learning milestone, not production-ready

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

Audit:

`docs/runs/v5_1_architect_repair_selection_audit_20260629.md`

Design:

- Same four frozen architect held-out tasks as V5.
- Added `full_repaired` and `full_with_adapter_repaired` lanes.
- Added validated selection lanes so repair is kept only when it improves the candidate.
- Manually reviewed selected outputs for false positives.
- Hardened the rowhouse validator to catch source-fact conflicts like wrong parcel dimensions.
- Revalidated existing run records against the stricter validator.

Result after validator hardening and selector refresh:

- Base mean static domain score: 0.406
- Source-grounded mean: 0.649, delta +0.243, wins 4/4
- Skill-only mean: 0.521, delta +0.115, wins 4/4
- Full mean: 0.729, delta +0.323, wins 4/4
- Full-selected mean: 0.786, delta +0.380, wins 4/4
- Full-with-adapter-selected mean: 0.773, delta +0.367, wins 4/4
- Artifact failure tasks: 0
- Meta failure tasks: 0
- System score gate: passed
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed

Why it is special:

- It proves the factory can get stronger after an audit makes the evaluator harder.
- It adds validator-backed candidate selection: repair is not blindly trusted.
- It fixes the V5 meta-language blocker and keeps artifact failures at zero.
- It demonstrates the user-facing learning loop: sources plus skill plus tools plus repair plus selection beat the frozen base on all held-out cases.

Why it is not special:

- The architect pack is still artificial.
- Strict production quality still failed all four tasks.
- The validator still cannot judge full architectural quality, code compliance, or area-math coherence.
- LoRA/weights did not contribute enough to promote.

Next gate:

- Add independent architectural quality judging.
- Add stronger numeric/source contradiction validators across every project fact.
- Repeat the domain proof on at least two additional domains before claiming broad generality.

## Milestone 16: V6 Two-Domain Learning Factory Proof

Status: reached as a cross-domain system-learning milestone, not production-ready

Audit:

`docs/runs/v6_cross_domain_learning_audit_20260629.md`

Domains:

- `architect_studio_v1`
- `field_ops_v1`

Design:

- Two separate synthetic user-domain packs.
- Eight frozen held-out tasks total.
- Same layer decomposition in both domains: base, source, skill, tools, adapter, repair, selection.
- Field operations adds staffing math, queue triage, throughput, and escalation logic.
- Evaluator fixes added during V6: boundary-aware numeric matching, comma-insensitive numeric matching, bold-heading recognition, contradiction checks, and stale-selection recomputation after revalidation.

Cross-domain result:

- Combined base mean: 0.343
- Combined full-selected mean: 0.756
- Combined full-selected delta: +0.413
- Combined full+adapter-selected mean: 0.788
- Held-out wins: 8/8
- Artifact failure tasks: 0 in both domains
- Meta failure tasks: 0 in both domains
- System learning gate: passed in both domains
- Weights gate: failed in both domains
- Production quality gate: failed in both domains

Why it is special:

- It moves the proof from one user-domain demo to two different domains.
- It shows the factory survives evaluator hardening and still beats the frozen base.
- It demonstrates a user-facing learning system: the factory chooses among source grounding, skill, tools, repair, selection, and weights.
- It gives the paper/product a stronger novel direction than "we fine-tuned a small model."

Why it is not special:

- Both domains are synthetic.
- Each domain still has only four held-out cases.
- Production strictness failed in both domains.
- LoRA was useful on the field-ops full surface, but the isolated weights gate still failed.

Next gate:

- Add a third domain with executable validation, preferably analytics/SQL or data operations.
- Add an independent judge for semantic/professional quality.
- Move at least one domain from synthetic material to anonymized real user material.

## Milestone 17: V7 Analytics SQL Executable Validation

Status: reached as a production-quality executable-domain milestone

Audit:

`docs/runs/v7_analytics_sql_executable_audit_20260629.md`

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool`

Design:

- Third synthetic user-domain pack: `analytics_sql_v1`.
- Four frozen held-out analytics SQL tasks.
- SQL extracted from model output and executed against in-memory SQLite fixtures.
- Gate now counts executable failures separately.
- Added SQL tool lanes:
  - `full_sql_tool`,
  - `full_with_adapter_sql_tool`.
- Candidate selection includes model output, model repair, and SQL tool repair.

Final result:

- Base mean: 0.336
- Source-grounded mean: 0.638, delta +0.302, wins 4/4
- Skill-only mean: 0.575, delta +0.239, wins 4/4
- Adapter-tools mean: 0.456, delta +0.120, wins 4/4
- Full mean: 0.791, delta +0.455, wins 4/4
- Full-repaired mean: 0.825, delta +0.489, wins 4/4
- Full-SQL-tool mean: 1.000, delta +0.664, wins 4/4
- Full-selected mean: 1.000, delta +0.664, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Why it is special:

- It is the first domain that passes production quality.
- It adds executable validation, not just static checklist scoring.
- It exposed and fixed a false-positive proof path: score improved while SQL still failed.
- It proves validator/tool repair can be necessary and selected only when it improves the output.
- It expands the proof to three domains and 12 held-out cases.

Why it is not special:

- The analytics pack is still synthetic.
- The SQL tool uses domain-specific repair templates, so it is a factory/tool result, not a model-weights result.
- Full-with-adapter did not beat full after SQL tool normalization.
- It does not prove general SQL correctness on arbitrary schemas.

Three-domain state:

- Combined base mean: 0.341
- Combined full-selected mean: 0.837
- Combined delta: +0.497
- Held-out wins: 12/12
- Artifact failures: 0 across the selected full lanes
- Executable failures: 0 across the selected full lanes
- Production quality: passed in analytics, failed in architecture and field operations

Next gate:

- Add independent semantic/professional judges for the two document domains.
- Add one anonymized real user-domain pack.
- Add one executable domain where the tool cannot rely on a small set of task templates.

## Milestone 18: V8 Member Benefits Executable Decision Proof

Status: reached as a second production-quality executable-domain milestone

Audit:

`docs/runs/v8_member_benefits_executable_decision_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v1_gemma4_v2_decision_surface_repair`

Design:

- Fourth synthetic user-domain pack: `member_benefits_v1`.
- Four frozen held-out benefits-claim adjudication tasks.
- Outputs require DOCX/PDF/XLSX artifacts, decision tables, and fenced JSON decision state.
- Added generic JSON decision validation and executable-failure accounting for `decision_*` checks.
- Added declarative decision-rule tool lanes:
  - `full_decision_tool`,
  - `full_with_adapter_decision_tool`.
- V8 first passed system/executable gates but failed strict production on missing surface sections.
- V8b added generic decision-surface repair and refreshed only deterministic derived lanes.

Final result:

- Base mean: 0.315
- Source-grounded mean: 0.587, delta +0.272, wins 4/4
- Skill-only mean: 0.545, delta +0.230, wins 4/4
- Full mean: 0.758, delta +0.443, wins 4/4
- Full-repaired mean: 0.785, delta +0.470, wins 4/4
- Full-decision-tool mean: 1.000, delta +0.685, wins 4/4
- Full-selected mean: 1.000, delta +0.685, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Why it is special:

- It adds a second production-quality executable domain.
- It moves beyond task-id SQL templates by using generic declarative rule/case execution.
- It shows a nontechnical user-facing workflow: policy cards and claim facts become checked decisions and artifacts.
- It exposed and fixed a production-surface gap without rerunning model generations.
- It expands the proof to four domains and 16 held-out cases, with 16/16 selected wins over base.

Why it is not special:

- The domain is still synthetic.
- Structured decision rules are provided to the tool; arbitrary rule extraction from real PDFs is not proved.
- LoRA remains unpromoted: adapter+tools improved only +0.037 over tools, and full+adapter tied full after tool normalization.
- Architecture and field operations still need independent semantic/professional quality judging.

Four-domain state:

- Combined base mean: 0.334
- Combined full-selected mean: 0.878
- Combined delta: +0.544
- Held-out wins: 16/16
- Production quality: passed in analytics SQL and member benefits; failed in architecture and field operations

Next gate:

- Convert a synthetic domain into anonymized real user material.
- Add independent judges for the two document-heavy domains.
- Add policy-rule extraction before the decision tool, so the user can upload prose policy cards without hand-authored declarative rules.

## Milestone 19: V9 Member Benefits Policy Extraction

Status: reached as a policy-extraction layer milestone, with synthetic-format caveats

Audit:

`docs/runs/v9_member_benefits_policy_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v1_gemma4_v3_extracted_rules`

Design:

- Reused the V8 model generations for fair comparison.
- Removed hand-authored structured decision-tool lanes from the V9 records before gating.
- Added extracted decision lanes:
  - `full_extracted_decision_tool`,
  - `full_with_adapter_extracted_decision_tool`.
- Extracted thresholds, caps, owners, and covered categories from `policy_cards.md`.
- Parsed claim facts from the held-out prompts.
- Generated declarative rules from those extracted policy/case facts.
- Revalidated artifacts, executable JSON decision state, strict domain checks, and selected lanes.

Final result:

- Base mean: 0.315
- Source-grounded mean: 0.587, delta +0.272, wins 4/4
- Skill-only mean: 0.545, delta +0.230, wins 4/4
- Full mean: 0.758, delta +0.443, wins 4/4
- Full-repaired mean: 0.785, delta +0.470, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.685, wins 4/4
- Full-selected mean: 1.000, delta +0.685, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Why it is special:

- It removes the largest V8 caveat for the benefits domain: selected lanes no longer depend on hand-authored held-out `decision_tool` rules.
- It adds a new user-facing learning layer: prose policy card to executable rules.
- It keeps the same held-out tasks, artifacts, validators, and gate, so the comparison is direct.
- It strengthens the nontechnical user story: the user supplies policy cards and case facts; the factory extracts rules, validates decisions, and creates artifacts.

Why it is not special:

- The extractor is still deterministic and tuned to the current synthetic policy-card format.
- It does not prove arbitrary PDF/rule extraction.
- It does not prove real-user generality.
- LoRA remains unpromoted.

Updated four-domain state:

- Combined base mean: 0.334
- Combined full-selected mean: 0.878
- Combined delta: +0.544
- Held-out wins: 16/16
- Production quality: passed in analytics SQL and member benefits extracted-rules; failed in architecture and field operations

Next gate:

- Stress the policy extractor with perturbed prose and unseen policy-card layouts.
- Add one anonymized real user domain.
- Add independent judges for architecture and field operations.

## Milestone 20: V10 Perturbed Policy Extraction

Status: reached as a synthetic robustness milestone for policy extraction

Audit:

`docs/runs/v10_member_benefits_perturbed_policy_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v2_perturbed_policy_gemma4_v1`

Design:

- Created `member_benefits_v2_perturbed_policy`.
- Preserved the same four held-out benefits claim tasks and expected decisions.
- Rewrote policy-card prose with reordered bullets, synonym changes, alternate owner labels, alternate threshold/cap wording, and irrelevant clauses.
- Ran a fresh Gemma 4 pass against the perturbed source.
- Used extracted-rule lanes only for selected production behavior.

Final result:

- Base mean: 0.346
- Source-grounded mean: 0.624, delta +0.278, wins 4/4
- Skill-only mean: 0.591, delta +0.245, wins 4/4
- Full mean: 0.750, delta +0.404, wins 4/4
- Full-repaired mean: 0.813, delta +0.467, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.654, wins 4/4
- Full-selected mean: 1.000, delta +0.654, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Why it is special:

- It shows policy extraction survives a meaningful wording perturbation, not only the original neat policy cards.
- It exposed a real repair gap first: inherited placeholder/meta text and missing surface citations/headings.
- The generic repair layer was improved and the refreshed extracted lanes then passed.
- It strengthens the nontechnical user story: the user can change policy wording and still get checked decisions.

Why it is not special:

- The pack is still synthetic.
- Headings are still recognizable.
- It does not prove arbitrary PDF parsing or ambiguous policy interpretation.
- LoRA remains unpromoted.

Next gate:

- Add an unseen policy-card layout or real anonymized policy material.
- Add independent semantic judges for architecture and field operations.
- Expand beyond benefits policies to another rule-heavy domain.

## Milestone 21: V11 Unseen Layout Policy Extraction

Status: reached as a synthetic unseen-layout policy extraction milestone

Audit:

`docs/runs/v11_member_benefits_unseen_layout_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v3_unseen_layout_gemma4_v1`

Design:

- Created `member_benefits_v3_unseen_layout`.
- Preserved the same four held-out benefits claim tasks and expected decisions.
- Rewrote the policy source into an operations manual with unseen headings:
  - `Trip Interruptions`,
  - `Phone And Laptop Repairs`,
  - `Emergency Care Coverage`,
  - `Education Reimbursement`.
- Added semantic markdown-block section discovery instead of exact benefit-heading lookup.
- Ran a fresh Gemma 4 pass against the unseen-layout source.

Final result:

- Base mean: 0.312
- Source-grounded mean: 0.648, delta +0.336, wins 4/4
- Skill-only mean: 0.510, delta +0.198, wins 4/4
- Full mean: 0.786, delta +0.474, wins 4/4
- Full-repaired mean: 0.777, delta +0.465, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.688, wins 4/4
- Full-selected mean: 1.000, delta +0.688, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Why it is special:

- It removes the exact-heading dependency from the benefits extraction proof.
- It keeps the same held-out decisions, so the result isolates layout robustness.
- It shows a stronger nontechnical-user flow: the uploaded policy manual can use different section names and the factory still extracts executable rules.

Why it is not special:

- The pack is still synthetic.
- The manual is short and clean.
- It does not prove arbitrary PDF parsing, conflicting clauses, or real-user ambiguity.
- LoRA remains unpromoted.

Next gate:

- Add a noisy long-policy pack or anonymized real policy material.
- Add independent semantic judges for architecture and field operations.

## Milestone 22: V12 Noisy Manual Policy Extraction

Status: reached as a synthetic long-document robustness milestone

Audit:

`docs/runs/v12_member_benefits_noisy_manual_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v4_noisy_manual_gemma4_v1`

Design:

- Created `member_benefits_v4_noisy_manual`.
- Preserved the same four held-out benefits claim tasks and expected decisions.
- Replaced the clean policy source with a longer people-operations manual with
  irrelevant sections, alternate cap/rate/threshold wording, and unrelated
  procedures.
- Required extracted-rule lanes to use the noisy manual plus prompt case facts,
  not the hand-authored held-out `decision_tool`.
- Ran a fresh Gemma 4 pass, then refreshed deterministic extracted lanes after
  a generic surface repair.

Final result:

- Base mean: 0.320
- Source-grounded mean: 0.615, delta +0.295, wins 4/4
- Skill-only mean: 0.545, delta +0.225, wins 4/4
- Full mean: 0.760, delta +0.440, wins 4/4
- Full-repaired mean: 0.731, delta +0.411, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.680, wins 4/4
- Full-selected mean: 1.000, delta +0.680, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Manual audit:

- Selected decision rows matched hidden expected rows in all four cases.
- Requested artifacts existed in all four cases.
- No selected-lane false positive was found.

Why it is special:

- It adds noisy long-source robustness to the benefits policy extraction proof.
- It moves the user flow from neat policy cards toward messy manuals.
- It exposes another factory layer: source parsing, extracted rules, executable
  validation, artifact creation, generic surface repair, and selection.

Why it is not special:

- The manual is still synthetic markdown.
- It does not prove arbitrary PDFs, conflicting clauses, or real-user ambiguity.
- It does not promote LoRA; weights remain experimental.

Next gate:

- Add anonymized real user material or arbitrary PDF policy ingestion.
- Add a second extracted-rule domain outside benefits.
- Add independent judges for architecture and field operations.

## Milestone 23: V13 Field Ops Extracted Constraints

Status: reached as a second extracted-rule domain milestone

Audit:

`docs/runs/v13_field_ops_extracted_constraints_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v2_extracted_constraints_gemma4_v1`

Design:

- Created `field_ops_v2_extracted_constraints` from `field_ops_v1`.
- Preserved the four field-ops held-out tasks.
- Added machine-checkable `ops_state` validation rows.
- Added a field-ops extractor that reads constraint-card sections and produces
  `workstream`, `metric`, `decision`, `owner`, `risk`, and `reason` rows.
- Kept LoRA isolated through weights-only and weights-plus-tools lanes.

Final result:

- Base mean: 0.275
- Source-grounded mean: 0.600, delta +0.325, wins 4/4
- Skill-only mean: 0.351, delta +0.076, wins 3/4
- Tools-only mean: 0.309, delta +0.034, wins 3/4
- Adapter-only mean: 0.245, delta -0.030, wins 0/4
- Adapter-tools mean: 0.277, delta +0.002, wins 0/4
- Full mean: 0.649, delta +0.374, wins 4/4
- Full-repaired mean: 0.682, delta +0.407, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.725, wins 4/4
- Full-selected mean: 1.000, delta +0.725, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Manual audit:

- Selected `ops_state` rows matched hidden expected rows in all four cases.
- Requested artifacts existed in all four cases.
- No selected-lane false positive was found.

Why it is special:

- It proves extracted executable state outside the benefits domain.
- It upgrades the older field-ops domain from production-failed static evidence
  to production-passing executable evidence.
- It demonstrates a reusable product pattern: user uploads operating constraints,
  the factory extracts checked operational state, creates artifacts, repairs
  surface defects, and selects the verified lane.

Why it is not special:

- The pack is still synthetic.
- The source is markdown, not arbitrary PDF or scanned user files.
- It does not prove open-ended expert quality beyond the executable rows and
  static validator.
- LoRA remains unpromoted.

Next gate:

- Add real anonymized user material or arbitrary PDF extraction.
- Add independent semantic/professional judges for architecture and field ops.
- Add a third extracted-rule domain.

## Milestone 24: V14 PDF Source Extraction

Status: reached as a PDF-ingestion milestone for the extracted-rule path

Audit:

`docs/runs/v14_field_ops_pdf_source_extraction_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v3_pdf_sources_gemma4_v1`

Design:

- Created `field_ops_v3_pdf_sources` from V13.
- Stored the field-ops handbook and constraint cards as PDFs instead of markdown.
- Added PDF source extraction to `load_pack` through `pdfplumber`.
- Rendered PDFs with Poppler and visually checked readability.
- Ran a fresh Gemma 4 pass across the same lane decomposition.

Final result:

- Base mean: 0.275
- Source-grounded mean: 0.564, delta +0.289, wins 4/4
- Full mean: 0.649, delta +0.374, wins 4/4
- Full-repaired mean: 0.711, delta +0.436, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.725, wins 4/4
- Full-selected mean: 1.000, delta +0.725, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Manual audit:

- Selected `ops_state` rows matched hidden expected rows in all four cases.
- Requested artifacts existed in all four cases.
- No selected-lane false positive was found.

Why it is special:

- It moves the source layer from markdown-only to PDF-capable for this proof
  path.
- It keeps the second extracted-rule domain passing after source documents become
  PDFs.
- It is closer to how nontechnical users actually upload source material.

Why it is not special:

- The PDFs are generated synthetic PDFs, not arbitrary real user PDFs.
- It does not prove scanned/OCR documents or complex PDF layouts.
- It does not prove real-user ambiguity or independent expert quality.
- LoRA remains unpromoted.

Next gate:

- Add real or anonymized user material.
- Add OCR/scanned PDF ingestion or adversarial PDF layout.
- Add independent semantic/professional judges.

## Milestone 25: V15 Scanned PDF OCR Extraction

Status: reached as an OCR-ingestion milestone for the extracted-rule path

Audit:

`docs/runs/v15_field_ops_scanned_pdf_ocr_extraction_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_gemma4_v1`

Design:

- Created `field_ops_v4_scanned_pdf_sources` from the V13/V14 field-ops pack.
- Stored the field-ops handbook and constraint cards as image-only scanned-style
  PDFs.
- Added OCR fallback to `load_pack` with Poppler rendering plus `tesseract`.
- Added semantic field-ops section fallback and OCR-tolerant numeric patterns.
- Ran a fresh Gemma 4 pass across the same lane decomposition.

Final result:

- Base mean: 0.275
- Source-grounded mean: 0.597, delta +0.322, wins 4/4
- Full mean: 0.616, delta +0.341, wins 4/4
- Full-repaired mean: 0.636, delta +0.361, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.725, wins 4/4
- Full-selected mean: 1.000, delta +0.725, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Manual audit:

- Both source PDFs used `ocr_tesseract`.
- Selected `ops_state` rows matched hidden expected rows in all four cases.
- Requested artifacts existed in all four cases.
- No selected-lane false positive was found.

Why it is special:

- It moves the source layer from embedded-PDF text to scanned/OCR ingestion for
  this proof path.
- It keeps the second extracted-rule domain passing under a harder source
  condition.
- It better matches a nontechnical user uploading scanned manuals or policy
  packets.

Why it is not special:

- The scanned PDFs are generated synthetic scans.
- It does not prove low-resolution photos, skewed pages, handwriting, noisy
  backgrounds, or multilingual OCR.
- It does not prove real-user ambiguity or independent expert quality.
- LoRA remains unpromoted.

Next gate:

- Add real or anonymized user material.
- Add adversarial OCR noise, skew, or low-resolution scans.
- Add independent semantic/professional judges.

## Milestone 26: V16 Independent Pairwise Semantic Judge

Status: reached as independent semantic corroboration

Audit:

`docs/runs/v16_domain_pairwise_semantic_judge_audit_20260629.md`

Judge:

`unsloth/gemma-3-12b-it`

Script:

`scripts/domain_learning_pairwise.py`

Runs judged:

- `docs/runs/domain_field_ops_v4_scanned_pdf_sources_gemma4_v1`
- `docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

Result:

- Cases judged: 8
- Selected factory wins: 8
- Base wins: 0
- Ties: 0
- Dual-order position agreement: 8/8

Why it is special:

- It adds an independent semantic/professional judging view beyond static
  validators.
- It corroborates the system-learning direction on two document-heavy domains.
- It keeps the architecture caveat honest: the judge prefers selected factory
  over base, but the strict production validator still fails architecture.

Why it is not special:

- It is still a local model judge, not a human expert or official GDPval judge.
- It does not make the architecture domain production-ready.
- It does not prove real-user material.
- LoRA remains unpromoted.

Next gate:

- Add real or anonymized user material.
- Add human or blind expert review for one domain.
- Add adversarial OCR/noisy scans.

## Milestone 27: V17 Weights/LoRA Attribution and Validator Hardening

Status: reached as a weights-isolation and eval-hardening milestone

Audit:

`docs/runs/v17_weights_lora_attribution_and_validator_hardening_audit_20260629.md`

Fresh run:

`docs/runs/domain_analytics_sql_v1_gemma4_v4_mlp_weights`

What changed:

- Ran a fresh analytics SQL domain experiment with a stronger LoRA recipe:
  rank 8, 2 epochs, attention plus MLP targets, 258 text-decoder modules.
- Revalidated the current proof-frontier domain runs after manual inspection.
- Hardened the static validator to catch bracketed table placeholders such as
  `[Value]`, `[SKU_1]`, and `[Category]`.
- Added a focused regression test for placeholder rejection.

Result:

- Fresh MLP-LoRA adapter trained and ran on local Gemma 4 E4B.
- Adapter-only mean: 0.326, delta +0.017 vs base, wins 1/4.
- Adapter+tools vs tools mean delta: -0.025.
- Full+adapter vs full mean delta: -0.036.
- Weights gate: failed.
- Production quality gate: failed.
- Meta/placeholder failures after hardening: 2.
- Focused tests: 36 passed.
- Broader focused proof suite: 98 passed.

Cross-domain revalidation:

- Field ops extracted constraints still pass production quality across markdown,
  PDF, and scanned/OCR source variants.
- Noisy member benefits still passes production quality.
- Analytics SQL is demoted after placeholder hardening where adapter-selected
  inventory outputs contained bracketed placeholder rows.
- Architecture remains semantically improved but production-failing.
- Weights remain unpromoted in the current proof frontier.

Why it is special:

- It exercises real LoRA/weights instead of leaving them as a theoretical layer.
- It proves the factory can reject a learned adapter when tools/repair/selection
  are better.
- It closes a real false-positive hole found by manual review.
- It clarifies that the learning factory is multi-layered: the user gets the
  best verified result, not the most glamorous technique.

Why it is not special:

- It does not prove useful weights internalization.
- It does not prove larger MLP LoRA helps; this run suggests it can hurt.
- It does not add real-user material or human expert review.
- It reduces one previous analytics production claim after stricter validation.

Next gate:

- Test LoRA on behavior/style tasks where deterministic tools do not saturate
  correctness.
- Add more varied training examples before expecting internalization.
- Keep every weights win behind no-adapter controls, adapter-selected controls,
  and manual review.
- Add real/anonymized user material or blind expert review.

## Milestone 28: V18 Founder Comms Behavior/Style Weights Probe

Status: reached as a behavior/style weights probe, with negative LoRA promotion

Audit:

`docs/runs/v18_founder_comms_behavior_style_weights_probe_20260629.md`

Pack:

`docs/domain_packs/founder_comms_v1`

Runs:

- `docs/runs/domain_founder_comms_v1_gemma4_v1_weights_probe`
- `docs/runs/domain_founder_comms_v1_gemma4_v2_mlp_weights_probe`

What changed:

- Added a synthetic founder-communications domain where deterministic tools do
  not solve the core quality problem.
- Tested two real LoRA recipes on the same frozen held-out tasks:
  - attention-only rank 8, 2 epochs, 132 targets,
  - attention plus MLP rank 8, 2 epochs, 258 targets.
- Added a unit test for the founder-comms validator.

Result:

- Attention-only recipe:
  - full-selected delta vs base: +0.440, wins 4/4.
  - adapter-only delta vs base: -0.034.
  - adapter+tools vs tools: -0.000.
  - full+adapter vs full: +0.000.
  - weights gate: failed.
- Attention plus MLP recipe:
  - full-selected delta vs base: +0.385, wins 4/4.
  - adapter-only delta vs base: -0.123.
  - adapter+tools vs tools: +0.001.
  - full+adapter vs full: -0.047.
  - weights gate: failed.
- Production quality failed in both recipes because strict house-style facts and
  phrases were still missing.
- Pairwise semantic judge:
  - selected factory beat base 4/4 with 4/4 agreement.
  - adapter-selected beat no-adapter selected 3/4, with 1 tie and 3/4
    agreement.
- Focused proof suite: 99 passed.

Why it is special:

- It gives LoRA a fairer domain than SQL or exact extracted-rule computation:
  behavior/style adherence.
- It still keeps the user-facing selection logic honest.
- It strengthens the distinction between "the factory learned" and "the
  weights learned."
- It gives the first semantic hint that LoRA may help open-ended style quality,
  while still failing strict production promotion.

Why it is not special:

- It is synthetic, not real founder material.
- It does not prove a production-ready comms assistant.
- It does not produce positive weights promotion.
- The adapter pairwise signal is local-model evidence, not human preference.
- Strict phrase validation may be too brittle for final human-quality claims.

Next gate:

- Add human/blind preference judging for communication-quality domains.
- Increase training-example diversity before another weights-positive attempt.
- Keep production claims centered on executable benefits and field-ops domains
  until open-ended domains have stronger review.

## Milestone 29: V19 Field Ops Adversarial OCR

Status: reached as an adversarial scanned-source production milestone

Audit:

`docs/runs/v19_field_ops_adversarial_ocr_audit_20260629.md`

Pack:

`docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources`

Run:

`docs/runs/domain_field_ops_v5_adversarial_scanned_pdf_sources_gemma4_v1`

What changed:

- Added a reproducible adversarial scan pack builder:
  `scripts/make_adversarial_scan_pack.py`.
- Generated image-only PDF sources with lower effective resolution, mild skew,
  blur, speckle noise, faint scan lines, and edge shadow.
- Hardened field-ops OCR extraction for a real OCR label error:
  `capacity` -> `canacity`.
- Added an adversarial scanned-PDF extractor regression test.

Result:

- Base mean: 0.271
- Source-grounded mean: 0.530, delta +0.259, wins 4/4
- Full-selected mean: 1.000, delta +0.729, wins 4/4
- Selected lane: `full_extracted_decision_tool` for all 4 cases
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed
- Pairwise selected vs base: 3 selected wins, 0 base wins, 1 tie
- Focused OCR/domain tests: 36 passed
- Broader focused proof suite: 100 passed

Why it is special:

- It moves the source proof from clean scans to noisy, adversarial scanned PDFs.
- It exposed and repaired real OCR brittleness without changing held-out tasks.
- It keeps the exact operational-state validator as the lead evidence.
- It shows the user-facing selected result can remain exact under degraded
  uploaded-source conditions.

Why it is not special:

- The source material is still synthetic.
- It does not prove handwriting, phone photos, severe skew, multilingual OCR, or
  real user ambiguity.
- It does not promote LoRA/weights.

Next gate:

- Add real or anonymized user material.
- Add human/blind review for open-ended founder-comms quality.
- Add harder OCR only when it remains visually recoverable and source-fair.

## Milestone 30: V20 Founder Comms Augmented Style Weights Gate

Status: reached as a clean negative weights result and positive system-learning result

Audit:

`docs/runs/v20_founder_comms_augmented_style_weights_audit_20260629.md`

Pack:

`docs/domain_packs/founder_comms_v2_augmented_style`

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v1_attention_weights`

What changed:

- Built a cleaner augmented Lantern Brief style pack with 12 synthetic training
  examples.
- Did not copy V1 training rows, because the older small set shared several
  held-out owner names.
- Added an executable leakage regression test for held-out names, dates, and
  distinctive facts.
- Trained a real attention-LoRA adapter on local Gemma 4 E4B-it with rank 8 and
  3 epochs.
- Re-ran the same frozen founder-comms held-out tasks across base, source,
  skill, tools, adapter-only, adapter+tools, full, repaired, selected, and
  full+adapter lanes.

Result:

- Base mean: 0.475
- Source-grounded mean: 0.764, delta +0.289, wins 4/4
- Skill-only mean: 0.715, delta +0.240, wins 4/4
- Adapter-only mean: 0.486, delta +0.011, wins 1/4
- Adapter+tools mean: 0.507, delta +0.032, wins 2/4
- Full-selected mean: 0.905, delta +0.430, wins 4/4
- Full-with-adapter-selected mean: 0.881, delta +0.406, wins 4/4
- Adapter+tools vs tools mean delta: -0.028
- Full+adapter vs full mean delta: -0.024
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Pairwise selected vs base: 4 selected wins, 0 base wins, 0 ties
- Pairwise adapter-selected vs no-adapter selected: 1 adapter win, 0
  no-adapter wins, 3 ties, low agreement
- Focused proof suite: 101 passed

Why it is special:

- It tests the most plausible current weights-positive hypothesis: open-ended
  behavior/style learning where tools do not saturate correctness.
- It improves the hygiene of the style experiment by removing known training
  overlaps and adding an automated leakage regression test.
- It shows the factory can reject a fine-tune even after investing in a cleaner,
  larger training pack.
- It preserves the system-level claim: the selected factory still beats base by
  static gate and independent pairwise judge.

Why it is not special:

- It does not promote LoRA/weights.
- It reuses the same frozen founder-comms held-outs, so it does not add new
  domain-count evidence.
- Production quality still fails on exact style/fact constraints, including real
  misses in the mobile reliability customer update.
- The adapter pairwise result is too weak for promotion and still needs
  human/blind review.

Next gate:

- Use human/blind preference review for founder-comms style before drawing a
  style-quality conclusion.
- Move to anonymized real user material.
- For weights promotion, require adapter+tools > tools and full+adapter > full
  under strict gates, not just adapter-vs-base improvement.

## Milestone 31: V21 Founder Comms Fact-Lock Repair and Conflict Hardening

Status: reached as a repair/evaluator-hardening milestone, not production promotion

Audit:

`docs/runs/v21_founder_comms_factlock_repair_and_conflict_hardening_audit_20260629.md`

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v2_factlock_repair`

What changed:

- Added `fact_lock_repair_guidance` so repair prompts elevate missing exact
  facts into a high-priority literal-preservation block.
- Added conflict checks to the generated founder-comms V2 held-out tasks for
  observed wrong alternatives such as `43%`, `96.8%`, `June 18`, `11hour`, and
  `2.2x`.
- Revalidated the V21 outputs after conflict hardening instead of keeping the
  easier pre-hardening scores.
- Added tests for fact-lock repair prompting and conflicting-fact rejection.

Result after conflict hardening:

- Base mean: 0.457
- Source-grounded mean: 0.739, delta +0.282, wins 4/4
- Skill-only mean: 0.685, delta +0.228, wins 4/4
- Adapter-only mean: 0.530, delta +0.073, wins 3/4
- Adapter+tools mean: 0.521, delta +0.064, wins 2/4
- Full-selected mean: 0.846, delta +0.389, wins 4/4
- Full-with-adapter-selected mean: 0.813, delta +0.356, wins 4/4
- Adapter+tools vs tools mean delta: +0.022
- Full+adapter vs full mean delta: -0.033
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Pairwise selected vs base: 4 selected wins, 0 base wins, 0 ties
- Pairwise adapter-selected vs no-adapter selected: 4 ties
- Focused proof suite: 103 passed

Why it is special:

- It converts a manual audit concern into executable evaluator logic.
- It proves the repair loop can become stricter after a tempting partial win.
- It clarifies that prompt-only fact-lock repair is not enough for open-ended
  production quality.
- It keeps the system-learning claim alive under a harder validator.

Why it is not special:

- It does not make founder-comms production-clean.
- It does not promote LoRA/weights.
- It reuses the same frozen founder-comms held-outs.
- It shows some repaired outputs still leak repair-prompt wording or preserve
  contradictory facts.

Next gate:

- Build verifier-driven constrained factual editing rather than adding more
  prompt pressure.
- Add human/blind review for style quality.
- Move at least one domain to real or anonymized user material.

## Milestone 32: V22 Founder Comms Constrained Repair Production Selection

Status: reached as a synthetic production-selection milestone, not weights promotion

Audit:

`docs/runs/v22_founder_comms_constrained_repair_production_selection_audit_20260630.md`

Run:

`docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair`

What changed:

- Added deterministic constrained repair lanes:
  - `full_constrained_repaired`,
  - `full_with_adapter_constrained_repaired`.
- Added user-visible `production_selected` routing across verified no-adapter
  and adapter paths.
- Hardened conflict detection for the newly audited `49%` churn drift and broad
  `TBD` placeholder leakage.
- Revalidation now rebuilds constrained artifacts before rescoring.

Result:

- Base mean: 0.485
- Source-grounded mean: 0.710, delta +0.225, wins 4/4
- Skill-only mean: 0.667, delta +0.182, wins 4/4
- Adapter-only mean: 0.487, delta +0.002, wins 1/4
- Adapter+tools mean: 0.548, delta +0.063, wins 3/4
- Full-selected mean: 0.971, delta +0.486, wins 4/4
- Full-with-adapter-selected mean: 0.993, delta +0.508, wins 4/4
- Production-selected mean: 1.000, delta +0.515, wins 4/4
- Production strict failure tasks: 0
- Artifact failure tasks: 0
- Meta failure tasks: 0
- Production quality gate: passed
- Weights gate: failed
- Pairwise production-selected vs base: 4 production wins, 0 base wins, 0 ties
- Pairwise adapter-selected vs no-adapter selected: 2 adapter wins, 0
  no-adapter wins, 2 ties
- Focused proof suite: 104 passed

Why it is special:

- It turns the founder-comms open-ended style pack from semantically improved
  but fact-drifting into strict validator-clean user-selected output.
- It adds a new factory layer: verifier-driven constrained edit after model
  generation.
- It separates production routing from weights promotion. The user can receive
  the best verified answer while LoRA still remains unpromoted.

Why it is not special:

- It is still synthetic, not real user material.
- It is validator-clean, not blind-human-style-certified.
- Some constrained outputs are mechanical even when fact-clean.
- LoRA/weights still fail the strict same-surface promotion gate.

Next gate:

- Blind human/expert review for founder-comms style quality.
- Real or anonymized user material.
- Larger cross-domain production-selected proof with 20+ frozen held-out cases.

## Milestone 33: V23 Cross-Domain Proof Matrix

Status: reached as an attribution and consolidation milestone, not final mission completion

Audit:

`docs/runs/v23_domain_learning_proof_matrix_audit_20260630.md`

Matrix:

`docs/runs/v23_domain_learning_proof_matrix_20260630.json`

Readable report:

`docs/runs/v23_domain_learning_proof_matrix_20260630.md`

Included latest authoritative domain runs:

- `architect_studio_v1`
- `analytics_sql_v1`
- `member_benefits_v4_noisy_manual`
- `field_ops_v5_adversarial_scanned_pdf_sources`
- `founder_comms_v2_augmented_style`

Aggregate result:

- Runs: 5
- Held-out cases: 20
- Base mean: 0.358
- User-selected mean: 0.952
- Delta vs base: +0.595
- Wins vs base: 20/20
- Production-clean runs: 3/5
- Production-clean cases: 12/20
- Production-clean delta vs base: +0.642
- Weights-promoted runs: 0/5

Why it is special:

- It turns the scattered domain evidence into one executable proof artifact.
- It shows the weak local base is materially worse than the factory-selected
  user route across all 20 frozen synthetic held-out cases.
- It isolates where value came from: source grounding, skills, tools, extracted
  decision tools, repair, constrained verifier edits, and selection.
- It keeps weights honest: LoRA was exercised, but no run gets weights
  promotion.

Why it is not special:

- It is a consolidation run, not new user material.
- Only 12/20 cases are currently production-clean.
- Architect and analytics SQL still need production-quality work.
- Founder-comms is validator-clean, not human-style-certified.
- It does not prove weights-only or weights-positive learning.

Next gate:

- Add real or anonymized user material.
- Add blind human/expert review for open-ended quality.
- Make architect and analytics SQL production-clean.
- Promote weights only after same-surface controls pass.

## Milestone 34: V24 Analytics SQL Production Selection

Status: reached as a fourth production-clean synthetic domain, not weights promotion

Audit:

`docs/runs/v24_analytics_sql_strict_production_selection_audit_20260630.md`

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v5_strict_production_selection`

Updated matrix:

`docs/runs/v24_domain_learning_proof_matrix_20260630.json`

What changed:

- Made candidate selection strict-aware, so valid candidates beat invalid
  candidates before raw score.
- Rebuilt SQL-tool lanes during revalidation.
- Removed placeholder SQL table scaffold while preserving executable SQL checks.
- Added nested selection provenance so contribution attribution reports
  `full_sql_tool`.

Result:

- Analytics base mean: 0.309
- Analytics production-selected mean: 1.000
- Analytics production delta vs base: +0.691
- Analytics wins vs base: 4/4
- Production strict failure tasks: 0
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Meta failure tasks: 0
- Production quality gate: passed
- Weights gate: failed
- Focused proof suite: 109 passed

Updated cross-domain result:

- Runs: 5
- Held-out cases: 20
- Base mean: 0.358
- User-selected mean: 0.957
- Delta vs base: +0.599
- Wins vs base: 20/20
- Production-clean runs: 4/5
- Production-clean cases: 16/20
- Weights-promoted runs: 0/5

Why it is special:

- It converts analytics SQL from strong-but-not-clean into strict production
  selection.
- It makes the user-facing product route more honest: the clean answer comes
  from executable SQL tooling and selection, not from LoRA.
- It improves attribution by preserving leaf source provenance.

Why it is not special:

- It is still synthetic.
- It relies on the existing benchmark-specific SQL repair path.
- It does not prove broad SQL-agent generalization.
- It does not promote weights.
- Architect remains non-production-clean.

Next gate:

- Make architect production-clean, or move to real/anonymized user material.
- Add blind expert review for open-ended architect/founder quality.
- Continue treating weights as experimental until same-surface gates pass.

## Milestone 35: V25 Full Synthetic Production-Clean Matrix

Status: reached as complete synthetic production-clean system proof, not final mission completion

Audit:

`docs/runs/v25_architect_constrained_production_selection_audit_20260630.md`

Architect run:

`docs/runs/domain_architect_studio_v1_gemma4_v3_constrained_production_selection`

Updated matrix:

`docs/runs/v25_domain_learning_proof_matrix_20260630.json`

What changed:

- Added architect constrained completion repair.
- Moved missing architect facts into normal client sections instead of a
  verifier checklist.
- Hardened the architect evaluator after manual review caught contradictory
  program numbers.
- Revalidated the architect run and regenerated the cross-domain matrix.

Architect result:

- Base mean: 0.410
- Production-selected mean: 1.000
- Production delta vs base: +0.590
- Production strict failure tasks: 0
- Artifact failure tasks: 0
- Meta failure tasks: 0
- Production quality gate: passed
- Weights gate: failed
- Focused proof suite: 111 passed

Updated cross-domain result:

- Runs: 5
- Held-out cases: 20
- Base mean: 0.359
- User-selected mean: 1.000
- Delta vs base: +0.641
- Wins vs base: 20/20
- Production-clean runs: 5/5
- Production-clean cases: 20/20
- Weights-promoted runs: 0/5

Why it is special:

- This is the first complete synthetic production-clean matrix across the
  current five user-domain packs.
- It survived an additional manual false-positive hardening pass before the
  claim was updated.
- It shows the product-shaped behavior: the factory chooses source/tool/repair
  routes that work and rejects weights when they do not.

Why it is not special:

- It is still synthetic.
- It is still local-validator proof, not expert-human proof.
- It does not prove weights learning.
- It does not prove real user material.

Next gate:

- Move to anonymized real user material.
- Add blind human/expert review.
- Keep pursuing weights only as a gated experimental layer.

## Milestone 36: V26 Goal Proof Audit and Split-Clean Analytics

Status: reached as executable synthetic proof-audit verification, not final mission completion

Audit:

`docs/runs/v26_learning_factory_goal_proof_audit_20260630.md`

Updated matrix:

`docs/runs/v26_domain_learning_proof_matrix_20260630.json`

Split-clean analytics run:

`docs/runs/domain_analytics_sql_v1_gemma4_v6_split_clean`

What changed:

- Added `scripts/domain_learning_proof_audit.py`.
- Added tests for held-out title leakage detection.
- Sanitized analytics sibling training examples that repeated two exact
  held-out titles.
- Reran analytics with the split-clean pack and a fresh sanitized adapter
  surface.
- Updated production gating so non-selected candidate failures do not fail the
  user-visible production route.
- Regenerated the cross-domain matrix with recursive leaf attribution.

Proof-audit result:

- Checks passed: 9/9
- Coverage: 5 domains, 20 held-out cases
- Base mean: 0.367
- User-selected mean: 1.000
- Delta vs base: +0.633
- Selected wins vs base: 20/20
- Production-clean runs: 5/5
- Production-clean cases: 20/20
- Weights-promoted runs: 0/5
- Held-out split hygiene: passed exact prompt/title/task-id leakage check
- Focused proof suite: 115 passed

Layer attribution:

- Architect: `full_constrained_repaired`
- Analytics SQL: `full_sql_tool` in 3 cases and
  `full_with_adapter_sql_tool` in 1 case
- Member benefits: `full_extracted_decision_tool`
- Field ops adversarial OCR: `full_extracted_decision_tool`
- Founder comms: `full_constrained_repaired` and
  `full_with_adapter_constrained_repaired`

Why it is special:

- It turns the proof itself into an executable gate instead of a narrative.
- It found a real split-hygiene weakness and forced a rerun.
- It closes the current synthetic proof requirements while preserving the
  correct caveat: weights are measured and rejected, not promoted.

Why it is not special:

- It is still synthetic.
- It is not blind human/expert-reviewed.
- It is not real or anonymized user material.
- It is not weights-positive.

Next gate:

- Move to real/anonymized user material.
- Add blind expert review for architect/founder open-ended quality.
- Decide whether product positioning explicitly treats weights as optional, or
  keep pursuing a weights-positive promotion.

## Milestone 37: V27 Blind Review Packet for Open-Ended Quality

Status: reached as review-ready infrastructure, not as completed human review

Audit:

`docs/runs/v27_blind_review_packet_architect_founder_audit_20260630.md`

Packet:

`docs/runs/v27_blind_review_packet_architect_founder_20260630`

What changed:

- Added `scripts/domain_learning_blind_review_pack.py`.
- Added `scripts/domain_learning_blind_review_score.py`.
- Added a sealed A/B packet comparing prompt-only base against the
  user-visible factory-selected output.
- Added a structured reviewer-results template and answer-key scorer.
- Fixed a reviewer-facing artifact issue where generated PDF text extraction
  leaked PDF object syntax into the review packet.

Coverage:

- 2 subjective open-ended domains.
- 8 held-out cases.
- 4 architect items.
- 4 founder-comms items.

Why it is special:

- It turns subjective quality into a blind-review gate instead of relying only
  on local validators and our manual impressions.
- It is exactly where the current proof is weakest: usefulness, style fit,
  factual grounding, and willingness to send/iterate.
- It can reveal cases where the validated factory answer is more correct but
  less polished than the base prose.

Why it is not special:

- No human or expert decisions have been collected yet.
- It still uses synthetic domains.
- It does not change the weights result; LoRA remains measured and rejected by
  the global gate.

Next gate:

- Collect at least two independent blinded reviews.
- Score them with `scripts/domain_learning_blind_review_score.py`.
- Require factory decisive win rate at least 70%, no missing items, and no
  domain where base decisively beats factory before promoting a human-quality
  claim.

## Milestone 38: V28 Narrow Positive Weights-With-Tools Probe

Status: reached as narrow synthetic weights-with-tools evidence, not global LoRA promotion

Audit:

`docs/runs/v28_tool_call_lora_probe_audit_20260630.md`

Main runs:

- `docs/runs/v28_tool_call_lora_probe_gemma4_v2_rank8e8`
- `docs/runs/v28_tool_call_lora_probe_gemma4_v3_seed99_rank8e8`

What changed:

- Added `scripts/tool_call_lora_probe.py`.
- Added `tests/test_tool_call_lora_probe.py`.
- Built a tool-contract task where the deterministic tool only executes JSON
  emitted by the model and never reads the natural-language prompt.
- Hardened the probe after two saturated smoke runs by removing field-order
  leakage and using opaque field IDs.

Two-seed aggregate:

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.364 | 0/8 |
| `source_tool` | 0.562 | 1/8 |
| `adapter_tool` | 0.604 | 2/8 |
| `adapter_source_tool` | 1.000 | 8/8 |

Why it is special:

- It is the first positive LoRA contribution that survives a tool-required
  ablation in this project.
- It shows the useful product layer is not weights versus tools; it is weights
  with sources and tools.
- It matches the nontechnical-user thesis: a user can teach a local model a
  domain tool contract, then the runtime still uses source grounding and
  deterministic execution.

Why it is not special:

- It is small: 4 held-out cases across 2 seeds.
- It is synthetic.
- It does not prove weights-only learning because `adapter_tool` passed only
  2/8 cases.
- It does not override the V26 global weights gate, where LoRA remains rejected
  across the five production-clean domains.

Next gate:

- Expand to 20+ held-out cases and at least 3 seeds.
- Add a second independent tool contract.
- Add constrained decoding / schema repair as another ablation.
- Promote only the layered claim if `adapter_source_tool` remains clean and
  the failure labels show the remaining errors are not hidden leakage.

## Milestone 39: V29 Expanded Weights-With-Tools Benchmark

Status: reached as expanded layered evidence, not production-clean promotion

Audit:

`docs/runs/v29_tool_call_lora_probe_audit_20260630.md`

Aggregate:

- `docs/runs/v29_tool_call_lora_probe_aggregate_20260630.json`
- `docs/runs/v29_tool_call_lora_probe_aggregate_20260630.md`

Runs:

- `docs/runs/v29_tool_call_lora_probe_gemma4_v1_seed2606_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v2_seed99_rank8e8`
- `docs/runs/v29_tool_call_lora_probe_gemma4_v3_seed123_rank8e8`

What changed:

- Expanded the tool-call probe to two independent synthetic contracts:
  `mira_capacity` and `novastock_reorder`.
- Expanded held-out coverage to 24 cases per seed.
- Ran 3 adapter seeds, for 72 seed-cases.
- Added schema-repair ablations that repair malformed field IDs only.
- Added `scripts/tool_call_lora_probe_aggregate.py` and aggregate tests.

Three-seed aggregate:

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.338 | 0/72 |
| `source_tool` | 0.795 | 41/72 |
| `source_tool_repaired` | 0.956 | 58/72 |
| `adapter_tool` | 0.489 | 5/72 |
| `adapter_source_tool` | 0.976 | 63/72 |

Why it is special:

- It scales V28 from 8 seed-cases to 72 seed-cases.
- It shows the base model remains deliberately weak under opaque tool contracts.
- It isolates the layers:
  source/RAG helps, schema repair helps, adapter-only is not enough, and
  adapter+source+tool is strongest overall.
- It finds stable failure cases instead of hiding them.

Why it is not special:

- It is still synthetic.
- It is not production-clean: adapter+source passes 63/72, not 72/72.
- It does not prove weights-only learning.
- It does not globally promote LoRA across the five-domain proof matrix.
- Seed 99 shows source alone can sometimes saturate, so LoRA's contribution is
  conditional rather than universal.

Next gate:

- Add a numeric extraction/copy-guard layer.
- Rerun V29 with numeric-guard lanes.
- Preserve the no-prompt-access tool boundary.
- Promote only if the selected user-visible tool lane reaches 72/72 clean and
  attribution still separates sources, weights, schema repair, and tools.

## Milestone 40: V30 Numeric Guard Production-Clean Tool Route

Status: reached as synthetic production-clean selected tool-contract route

Audit:

`docs/runs/v30_tool_call_lora_numeric_guard_audit_20260630.md`

Aggregate:

- `docs/runs/v30_tool_call_lora_probe_numeric_guard_aggregate_20260630.json`
- `docs/runs/v30_tool_call_lora_probe_numeric_guard_aggregate_20260630.md`

What changed:

- Added numeric extraction/copy guard functions to
  `scripts/tool_call_lora_probe.py`.
- Added `scripts/tool_call_lora_probe_apply_numeric_guard.py`.
- Added regression tests for the exact V29 numeric-copy failure class.
- Reapplied the guard to all three V29 seed runs without re-running the model.

Three-seed aggregate:

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.338 | 0/72 |
| `source_tool` | 0.795 | 41/72 |
| `source_tool_repaired` | 0.956 | 58/72 |
| `adapter_tool` | 0.489 | 5/72 |
| `adapter_source_tool` | 0.976 | 63/72 |
| `source_tool_numeric_guard` | 1.000 | 72/72 |
| `adapter_source_tool_numeric_guard` | 1.000 | 72/72 |

Why it is special:

- It closes the V29 numeric-copy failure class.
- It reaches 72/72 clean over 2 tool contracts, 24 held-out cases, and 3 seeds.
- It shows the factory can select a deterministic guard when that is the right
  layer, instead of over-promoting weights.

Why it is not special:

- It is still synthetic.
- It does not prove weights-only learning.
- It shows LoRA is useful before numeric guard, but not required after source
  plus numeric guard is available.
- At V30 time, it was not yet in the cross-domain proof matrix; V31 satisfies
  that next gate.

Next gate:

- Add this tool-contract domain to the executable proof matrix (satisfied by
  V31), or
- convert it to real/anonymized user material, or
- complete blind human review for the subjective domains.

## Milestone 41: V31 Tool-Contract Domain In Formal Proof Matrix

Status: reached as stricter synthetic system proof, not mission completion

Matrix:

- `docs/runs/v31_domain_learning_proof_matrix_20260630.json`
- `docs/runs/v31_domain_learning_proof_matrix_20260630.md`

Audit:

- `docs/runs/v31_learning_factory_goal_proof_audit_20260630.json`
- `docs/runs/v31_learning_factory_goal_proof_audit_20260630.md`

What changed:

- Added the V30 numeric-guarded tool-contract runs to the executable proof
  matrix as first-class domains.
- Reran the goal audit across 8 runs, 92 held-out/seed cases, and 6 unique
  domain families.
- Hardened the audit against three false-positive paths:
  missing held-out records, duplicate held-out records, and repeated seeds
  counted as separate domain coverage.

Aggregate:

| metric | value |
|---|---:|
| runs | 8 |
| cases | 92 |
| base mean | 0.344 |
| user-selected mean | 1.000 |
| delta vs base | +0.656 |
| wins vs base | 92/92 |
| production-clean cases | 92/92 |
| weights-promoted runs | 0/8 |
| audit checks | 9/9 |

Why it is special:

- The formal matrix now includes both the five synthetic user-domain packs and
  the expanded tool-contract LoRA probe.
- The selected user route is clean on every current synthetic case while the
  base remains deliberately weak.
- The attribution remains honest: the selected tool-contract route is
  `source_tool_numeric_guard`, not global LoRA promotion.
- The stricter audit verifies that the current result is not due to missing
  held-out tasks, duplicate records, or seed-count inflation.

Why it is not special:

- It is still synthetic.
- It is not blind human/expert-reviewed.
- It is not real/anonymized user material.
- It does not prove a globally promoted weights lane; LoRA is measured and
  rejected by the strict matrix gate.
- The numeric guard is a deterministic product layer, not evidence that the
  model weights alone internalized the domain.

Next gate:

- Score the V27 blind review packet with a human/expert reviewer, or
- create one real/anonymized user domain pack and run it through the same
  proof matrix and audit, or
- run a harder learned-extractor/guard experiment where the factory induces
  the numeric/schema guard from user examples instead of hand-written regexes
  (satisfied by V32 for numeric/schema fields).

## Milestone 42: V32 Induced Guard From Training Examples

Status: reached as stronger synthetic system proof, not external-validity proof

Matrix:

- `docs/runs/v32_domain_learning_proof_matrix_20260630.json`
- `docs/runs/v32_domain_learning_proof_matrix_20260630.md`

Audit:

- `docs/runs/v32_learning_factory_goal_proof_audit_20260630.json`
- `docs/runs/v32_learning_factory_goal_proof_audit_20260630.md`

Aggregate:

- `docs/runs/v32_tool_call_lora_induced_guard_aggregate_20260630.json`
- `docs/runs/v32_tool_call_lora_induced_guard_aggregate_20260630.md`

What changed:

- Added `scripts/tool_call_induced_guard_probe.py`.
- The guard now learns lexical field cues from the training examples only:
  training prompt plus opaque tool-input JSON.
- Applied the induced guard to the original V29 model outputs across 3 seeds.
- Added tests proving the induced guard extracts all held-out inputs for both
  contracts and is selectable in the formal proof matrix.

Three-seed aggregate:

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.338 | 0/72 |
| `source_tool` | 0.795 | 41/72 |
| `source_tool_repaired` | 0.956 | 58/72 |
| `adapter_tool` | 0.489 | 5/72 |
| `adapter_source_tool` | 0.976 | 63/72 |
| `source_tool_induced_guard` | 1.000 | 72/72 |
| `adapter_source_tool_induced_guard` | 1.000 | 72/72 |

Formal matrix/audit:

| metric | value |
|---|---:|
| runs | 8 |
| cases | 92 |
| base mean | 0.344 |
| user-selected mean | 1.000 |
| delta vs base | +0.656 |
| wins vs base | 92/92 |
| production-clean cases | 92/92 |
| weights-promoted runs | 0/8 |
| audit checks | 9/9 |

Why it is special:

- It directly answers the critique that V30's numeric guard was hand-written.
- It proves a more learning-factory-shaped capability: the system can induce a
  useful structured runtime layer from examples, then select it for production.
- It keeps the tool boundary: the tool executes JSON and does not read the
  prompt.
- It preserves attribution: source plus induced guard plus tool is the selected
  route; LoRA remains measured but not globally promoted.

Why it is not special:

- It is still synthetic.
- The induced guard is lexical and numeric; it is not yet a broad semantic
  parser for messy real user documents.
- It does not prove human/expert preference for open-ended artifacts.
- It does not prove weights-positive learning.

Next gate:

- Run the same induced-guard idea on a real/anonymized user pack, or
- generalize induction beyond numeric fields into table/constraint extraction,
  or
- complete the V27 blind human/expert review packet.

## Milestone 43: V33 Extraction Provenance Audit

Status: reached as anti-false-positive evidence, not a new capability frontier

Audit:

- `docs/runs/v33_extraction_provenance_audit_20260630.json`
- `docs/runs/v33_extraction_provenance_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_extraction_provenance_audit.py`.
- Added tests that verify the extraction audit strips answer fields before
  extraction and remains poison-resistant.
- Audited the two current extracted-decision proof domains:
  `member_benefits_v4_noisy_manual` and
  `field_ops_v5_adversarial_scanned_pdf_sources`.

Audit method:

- Remove held-out `decision_tool`, `decision_validation`, expected facts,
  rubrics, table columns, inclusion lists, forbidden terms, and artifact
  requirements before extraction.
- Add poisoned fake answer fields to prove extraction does not read them.
- Extract rows from the stripped task plus source documents.
- Validate rows only afterward against the hidden decision validator.

Result:

| pack | tasks | source path | result |
|---|---:|---|---|
| `member_benefits_v4_noisy_manual` | 4/4 | markdown source | passed |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4/4 | OCR from scanned PDFs | passed |

Why it is special:

- It closes a serious critique of the extracted decision lanes: the extractor
  receives task objects, so we needed proof that hidden held-out answer fields
  are not driving the result.
- It verifies the adversarial scanned/OCR field-ops extraction path after
  stripping expected facts and validation rows.
- It strengthens the evidence that production-clean extracted rows come from
  prompt facts plus source policy/constraint prose, not held-out row copying.

Why it is not special:

- It is still synthetic.
- It does not create a new user-visible capability.
- It does not prove the extractor is domain-generic; the current extractor
  still contains domain-specific parsing code.
- It does not address blind human/expert review or real user material.

Next gate:

- Generalize extraction induction beyond the current domain-specific parsers,
  or
- run a real/anonymized user domain pack through the same stripped/poisoned
  audit, or
- complete the V27 blind human/expert review packet.

## Milestone 44: V34 Per-Case Layer-Isolation Audit

Status: reached as attribution proof over the current synthetic matrix

Audit:

- `docs/runs/v34_layer_isolation_audit_20260630.json`
- `docs/runs/v34_layer_isolation_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_layer_isolation_audit.py`.
- Added tests for normal selected repair lanes and tool-contract induced guard
  lanes.
- Audited the V32 matrix at raw-record level rather than relying only on
  aggregate run means.

Result:

| check | result |
|---|---:|
| selected beats base | 92/92 |
| selected clean cases | 92/92 |
| source/RAG positive cases | 84/92 |
| structured tool/execution positive cases | 80/92 |
| repair/selection positive cases | 34/92 |
| weights-promoted runs | 0/8 |

Layer readings:

| layer comparison | mean delta | positive | negative | reading |
|---|---:|---:|---:|---|
| `source_rag_vs_base` | +0.415 | 84 | 4 | major contributor |
| `tools_vs_base` | +0.526 | 80 | 2 | major contributor, especially structured execution |
| `selected_vs_full` | +0.094 | 34 | 0 | repair/selection closes remaining gaps |
| `adapter_only_vs_base` | +0.116 | 45 | 13 | real but unstable weights signal |
| `adapter_tools_vs_tools` | -0.003 | 3 | 4 | not promotion-safe |
| `adapter_selected_vs_selected` | -0.001 | 0 | 1 | adapter does not improve selected production route |

Why it is special:

- It answers the user's attribution question directly: source/RAG, structured
  tools/execution, repair, selection, and LoRA/weights were all exercised and
  measured per case.
- It prevents aggregate masking: selected output beats base and passes strict
  validation in every current synthetic case.
- It makes the weights result product-legible: weights are not ignored; they
  are measured and rejected for promotion.

Why it is not special:

- It is still synthetic and uses the current lane set.
- It does not add real/anonymized user material.
- It does not add human/expert review.
- It does not prove global weights-positive learning.

Next gate:

- Bring in real/anonymized user material, or
- complete the blind human/expert review, or
- produce a weights-positive same-surface result without regressing the
  selected production route.

## Milestone 45: V35 Claim Boundary and Weights-Optional Product Position

Status: reached as claim-governance proof, not external-validity proof

Audit:

- `docs/runs/v35_claim_boundary_audit_20260630.json`
- `docs/runs/v35_claim_boundary_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_claim_boundary_audit.py`.
- Added tests that verify the weights-optional requirement closes only when
  weights are not promoted and the selected system route still wins.
- Formalized allowed and forbidden product claims from the V32 proof audit and
  V34 layer-isolation audit.

Allowed claims:

- Synthetic system-level learning proof: the weak local base model is
  materially improved by the factory-selected route across the current
  held-out GDP-style synthetic matrix.
- Layer attribution proof: source/RAG, structured tools/execution, repair,
  selection, and LoRA/weights were separately exercised and measured.
- Weights are optional and experimental for the current product proof; the
  selected production route does not require LoRA promotion.

Forbidden claims:

- The current proof uses real/anonymized user material.
- The current proof is blind human/expert-reviewed.
- LoRA/weights are globally promoted.
- The base model weights alone reliably learned the domains.

Why it is special:

- It closes the previous open requirement:
  `weights_positive_result_or_explicit_product_claim_that_weights_are_not_required`.
- It turns the negative weights result into a clear product position instead of
  an ambiguous failure.
- It prevents the proof from overclaiming: real-user and human/expert claims
  remain explicitly forbidden.

Why it is not special:

- It does not add new model capability.
- It does not add real/anonymized user material.
- It does not complete blind human/expert review.

Next gate:

- Real/anonymized user material, or
- completed blind human/expert review.

## Milestone 46: V36 Integrated Goal Status Audit

Status: reached as current-state audit; goal remains incomplete

Audit:

- `docs/runs/v36_goal_status_audit_20260630.json`
- `docs/runs/v36_goal_status_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_goal_status_audit.py`.
- Added tests that prove the status audit keeps external-validity requirements
  open and would only complete if those items are satisfied.
- Integrated V32 proof matrix/audit, V33 extraction provenance, V34
  layer-isolation, and V35 claim-boundary evidence into one current truth table.

Result:

| requirement group | status |
|---|---|
| deliberately weak base model | satisfied |
| factory materially stronger than base | satisfied |
| held-out GDP-style domain matrix | satisfied |
| production-clean current matrix | satisfied |
| source/RAG isolated | satisfied |
| tools/structured execution isolated | satisfied |
| repair and selection isolated | satisfied |
| LoRA/weights exercised and gated | satisfied |
| extraction rows not copied from hidden answers | satisfied |
| claim boundary prevents overclaiming | satisfied |
| real/anonymized user-domain material | open |
| blind human/expert review | open |

Why it is special:

- It reconciles the older V32 proof audit with the later V35 claim-boundary
  audit, so the proof state no longer looks like weights are an unresolved
  required ingredient.
- It gives a precise current status: 10/12 requirements satisfied.
- It keeps the goal active instead of declaring a synthetic proof complete.

Why it is not special:

- It does not add real user evidence.
- It does not add human/expert review.
- It is an integration/status artifact, not a new capability run.

Next gate:

- Complete and score the V27 blind human/expert review packet, or
- add one real/anonymized user-domain pack and run it through the same matrix,
  provenance, layer-isolation, and claim-boundary audits.

## Milestone 47: V37 Blind Review Readiness Bundle

Status: reached as human-review readiness; human review remains incomplete

Audit:

- `docs/runs/v37_blind_review_readiness_audit_20260630.json`
- `docs/runs/v37_blind_review_readiness_audit_20260630.md`

Public reviewer bundle:

- `docs/runs/v37_blind_review_public_bundle_architect_founder_20260630`

What changed:

- Added `scripts/domain_learning_blind_review_readiness_audit.py`.
- Added tests for key-free public bundles and public-lane leakage detection.
- Created a reviewer-facing bundle with:
  - `review_packet.md`
  - `review_items.jsonl`
  - `review_results_template.jsonl`
  - `REVIEWER_INSTRUCTIONS.md`
  - `PUBLIC_MANIFEST.json`
- Explicitly excluded `answer_key.json` from the public bundle.

Readiness checks:

| check | result |
|---|---|
| required files present | passed |
| coverage | 8 items, 2 domains |
| item/template/key alignment | passed |
| blank scoreable template | passed |
| public packet hides answer-key fields | passed |
| response order has both positions | A=5, B=3 |
| public bundle excludes answer key | passed |

Why it is special:

- It removes the last internal tooling friction for the blind human/expert
  review path.
- The answer key remains private while reviewers receive only blinded items and
  a scoreable template.
- It makes the remaining blocker explicitly external: collect completed review
  rows from reviewers and score them.

Why it is not special:

- It is not completed human/expert review.
- It does not add real/anonymized user material.
- It does not add new model capability.

Next gate:

- Collect at least two completed blinded reviews for the 8-item packet and
  score them with `scripts/domain_learning_blind_review_score.py`, or
- add a real/anonymized user-domain pack.

## Milestone 48: V38 Blind Review Consensus Gate

Status: reached as scoring/governance gate; human review remains incomplete

Audit:

- `docs/runs/v38_blind_review_consensus_audit_20260630.json`
- `docs/runs/v38_blind_review_consensus_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_blind_review_consensus_audit.py`.
- Added tests for:
  - two complete reviewers passing the consensus gate,
  - blank templates remaining `waiting_for_reviews`,
  - dirty completed reviews failing for duplicate rows, unknown items, missing
    choices, and invalid confidence.
- Ran the consensus audit against the current public review template. It
  correctly reports `waiting_for_reviews`, `passed: false`, and
  `goal_requirement_satisfied: false`.

Consensus gate:

| requirement | threshold |
|---|---|
| reviewers | at least 2 independent reviewer IDs |
| coverage | every reviewer covers all 8 blinded items |
| row hygiene | no duplicate reviewer/item rows and no unknown item IDs |
| choices | one of `A`, `B`, `tie`, or `neither` |
| confidence | numeric 1-5 |
| outcome | factory decisive win rate at least 0.60 |
| domain guard | no domain where reviewers prefer base over factory |

Why it is special:

- It turns blind human/expert review from a loose spreadsheet into an executable
  goal requirement.
- It prevents false positives such as one partial reviewer, duplicated rows,
  extra item IDs, blank choices, or a global win that hides a domain-specific
  human preference for base.
- It makes the next proof step operational: drop in completed reviewer files and
  rerun the audit.

Why it is not special:

- It is not completed human/expert review.
- It does not add real/anonymized user material.
- It does not add new model capability.

Next gate:

- Collect completed review rows from at least two independent reviewers and run
  the V38 consensus audit, or
- add one real/anonymized user material pack and run it through the proof matrix.

## Milestone 49: V39 Real User Pack Intake Gate

Status: reached as intake/governance gate; real-user evidence remains incomplete

Audit:

- `docs/runs/v39_real_user_pack_intake_audit_20260630.json`
- `docs/runs/v39_real_user_pack_intake_audit_20260630.md`
- `docs/runs/v39_real_user_pack_template_intake_audit_20260630.json`
- `docs/runs/v39_real_user_pack_template_intake_audit_20260630.md`

Template:

- `docs/domain_packs/_templates/real_user_pack`

What changed:

- Added `scripts/domain_learning_real_user_pack_audit.py`.
- Added a real-user pack template with:
  - `user_domain_manifest.json`,
  - `source/`,
  - `training_examples.jsonl`,
  - `heldout_tasks.json`,
  - usage instructions.
- Added tests that prove the audit:
  - passes a properly attested anonymized pack,
  - rejects a synthetic pack without a manifest,
  - catches obvious PII, exact train/held-out prompt overlap, and placeholders.
- Ran the audit against the current synthetic architect pack and the template.
  Both correctly report `real_user_pack_not_ready`.

Intake gate:

| requirement | threshold |
|---|---|
| manifest | `user_domain_manifest.json` present |
| material status | `real_anonymized`, `real_user_authorized`, or `real_licensed_user_material` |
| anonymization | explicit attestation and method |
| consent | permission to use for evaluation |
| split | frozen held-out split declared and excluded from training |
| sources | at least 2 supported `.md` or `.pdf` source files |
| training | at least 8 training examples |
| held-out | at least 16 held-out tasks |
| schemas | required fields present |
| leakage | no split ID overlap and no exact train/held-out prompt/title overlap |
| privacy | no obvious raw PII regex hits |
| placeholders | no template placeholder language |

Why it is special:

- It makes the remaining real-user blocker operational for a nontechnical
  domain owner: fill a pack, run one audit, then enter the proof matrix.
- It prevents the current synthetic packs or a half-filled template from being
  counted as real/anonymized user evidence.
- It gives us a crisp next entry point for domains like architecture, legal,
  operations, sales, or founder communications.

Why it is not special:

- It is not real-user evidence yet.
- It does not run the model on a new real domain.
- It does not satisfy the external-validity requirement until a real/anonymized
  pack passes intake and then passes the proof gates.

Next gate:

- Fill one real/anonymized user pack, pass the V39 intake audit, then run the
  domain proof matrix and audits; or
- collect completed blind reviews and pass the V38 consensus audit.

## Milestone 50: V40 External Validity Status Audit

Status: reached as integrated current-state audit; goal remains incomplete

Audit:

- `docs/runs/v40_external_validity_status_audit_20260630.json`
- `docs/runs/v40_external_validity_status_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_external_validity_status_audit.py`.
- Added tests that prove the audit:
  - keeps the current V38/V39 state open,
  - does not treat real-user intake alone as a real-user proof,
  - can complete only when consensus and real-user proof evidence pass,
  - does not hide an open synthetic core-proof requirement.
- Integrated V36 core status, V38 blind-review consensus status, and V39
  real-user pack intake status.

Current result:

| requirement | status |
|---|---|
| synthetic core system proof | satisfied |
| blind human/expert review | open |
| real/anonymized user-domain material | open |

Completion rule:

- V36 synthetic core proof must remain satisfied.
- V38 blind-review consensus must pass.
- V39 real/anonymized user pack intake must pass.
- The real/anonymized user pack must then pass a proof audit.

Why it is special:

- It prevents readiness gates from being mistaken for final proof.
- It gives a single executable status artifact for the remaining mission.
- It makes the final proof path crisp enough to run without debate once external
  material arrives.

Why it is not special:

- It does not add human/expert review.
- It does not add real/anonymized user material.
- It does not run a new model experiment.

Next gate:

- Pass V38 with completed human/expert review rows.
- Pass V39 with a real/anonymized user pack, then run that pack through a proof
  audit.

## Milestone 51: V41 Blind Review Human-Attestation Hardening

Status: reached as false-positive hardening; human review remains incomplete

Artifacts:

- `docs/runs/v37_blind_review_readiness_audit_20260630.json`
- `docs/runs/v37_blind_review_readiness_audit_20260630.md`
- `docs/runs/v38_blind_review_consensus_audit_20260630.json`
- `docs/runs/v38_blind_review_consensus_audit_20260630.md`
- `docs/runs/v40_external_validity_status_audit_20260630.json`
- `docs/runs/v40_external_validity_status_audit_20260630.md`

What changed:

- Added `reviewer_manifest_template.json` to the public blind-review bundle.
- Updated reviewer instructions to require reviewer identity, reviewer type,
  domain expertise, independence, answer-key blindness, and conflict-of-interest
  attestation.
- Hardened `scripts/domain_learning_blind_review_consensus_audit.py` so the
  consensus gate requires:
  - reviewer manifest entries for completed reviewer IDs,
  - human/domain-expert reviewer type or human reviewer with domain expertise,
  - independence and no answer-key access,
  - no conflict of interest,
  - no placeholder reviewer metadata.
- Added tests that machine/LLM reviewer rows and placeholder reviewer manifests
  cannot satisfy the blind human/expert review gate.
- Regenerated V37, V38, and V40 artifacts. V40 remains
  `external_validity_open`.

Why it is special:

- It closes a serious critique: before V41, a machine-generated row file with two
  reviewer IDs could potentially satisfy the shape of the consensus gate.
- It makes "human/expert review" operationally enforceable rather than implied
  by a filename.
- It reduces false-positive risk in the final external-validity claim.

Why it is not special:

- It is not completed human/expert review.
- It does not add real/anonymized user material.
- It does not add a new model capability run.

Next gate:

- Collect completed review rows plus reviewer manifests from at least two
  independent human/domain-expert reviewers and pass V38, or
- pass V39 with a real/anonymized user pack and then run that pack through a
  proof audit.

## Milestone 52: V42 Real User Proof Admission Gate

Status: reached as same-pack proof-admission gate; real-user proof remains incomplete

Audit:

- `docs/runs/v42_real_user_proof_admission_audit_20260630.json`
- `docs/runs/v42_real_user_proof_admission_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_real_user_proof_admission_audit.py`.
- Added tests that prove the audit:
  - waits for proof artifacts after a pack passes intake,
  - rejects a proof run whose `manifest_snapshot.json` points to a different
    pack than the one that passed intake,
  - passes a same-pack proof with enough held-out cases, weak base, material
    factory lift, production cleanliness, and layer-isolation lanes,
  - rejects proofs missing source/RAG, tools, or LoRA/weights isolation lanes.
- Regenerated V42 using the current real-user template intake. It correctly
  reports `real_user_proof_not_ready`.
- Regenerated V40 so the integrated external-validity rule now requires V42
  same-pack proof admission.

Admission gate:

| requirement | threshold |
|---|---|
| intake | V39 `goal_requirement_satisfied: true` |
| proof artifacts | matrix and proof audit present |
| proof audit | passed |
| pack linkage | every proof run manifest points to the intake pack |
| held-out cases | at least 16 |
| base weakness | base mean at most 0.60 |
| factory lift | selected route delta at least +0.20 and wins all cases |
| production quality | all selected cases clean |
| layer isolation | base, source/RAG, tools, adapter-only, adapter+tools, and full lanes present |

Why it is special:

- It closes a second serious external-validity critique: passing intake on one
  pack and proving a different pack.
- It makes the real-user lane reproducible: intake, run, proof matrix, proof
  audit, admission audit.
- It preserves the original goal's layer-isolation requirement for real-user
  material.

Why it is not special:

- It is not real-user evidence yet.
- It does not run a new model experiment.
- It does not complete external validation.

Next gate:

- Provide a real/anonymized user pack, pass V39, run the exact same pack through
  the proof matrix/audit, and pass V42; or
- collect completed blind review rows plus reviewer manifests and pass V38.

## Milestone 53: V43 Real User External Proof Pipeline

Status: reached as proof-path orchestration; real-user proof remains incomplete

Audit:

- `docs/runs/v43_real_user_external_pipeline_20260630/real_user_external_pipeline.json`
- `docs/runs/v43_real_user_external_pipeline_20260630/real_user_external_pipeline.md`

What changed:

- Added `scripts/domain_learning_real_user_proof_pipeline.py`.
- Added tests that prove the pipeline:
  - waits when a real-user pack passes intake but proof artifacts are missing,
  - completes only when same-pack proof artifacts and blind-review consensus are
    both present,
  - rejects proof artifacts whose run manifest points to a different pack.
- Generated V43 against the current real-user template. It correctly reports
  `real_user_pipeline_not_ready`.
- The V43 run writes child artifacts for:
  - real-user pack intake,
  - same-pack proof admission,
  - external-validity status.
- The V43 run emits exact next commands for manifest creation, trial execution,
  proof matrix creation, proof audit, and rerunning the pipeline with artifacts.

Why it is special:

- It turns the remaining real-user proof into one reproducible command path.
- It reduces false-positive risk from disconnected status files.
- It gives a product-shaped view of where a user's domain proof is blocked:
  intake, proof execution, proof admission, human review, or final status.

Why it is not special:

- It is not a new model experiment.
- It does not add real/anonymized material.
- It does not complete blind human/expert review.
- It does not make weights/LoRA positive; weights remain exercised but not
  promoted.

Next gate:

- Replace the template with a real/anonymized user pack, pass intake, run the
  exact same pack through the trial/proof matrix/proof audit, and rerun V43 with
  `--matrix` and `--proof-audit`; or
- collect completed blind review rows plus reviewer manifests and pass V38.

## Milestone 54: V44 Weights Contribution Audit

Status: reached as contribution accounting; LoRA remains unpromoted

Audit:

- `docs/runs/v44_weights_contribution_audit_20260630.json`
- `docs/runs/v44_weights_contribution_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_weights_contribution_audit.py`.
- Added tests that prove the audit:
  - passes only as `weights_contribution_audited_not_promoted`,
  - fails if weights are marked promoted without same-surface support,
  - fails if the deterministic guard no longer saturates adapter and
    no-adapter routes equally.
- Generated V44 over:
  - V32 formal proof matrix,
  - V34 layer-isolation audit,
  - V32 induced-guard LoRA aggregate.

Current accounting:

- Adapter lanes were present in 8/8 formal runs and 92/92 cases.
- Adapter-only vs base: +0.116 mean delta, 45/92 positive cases, 13/92
  negative cases, 34/92 zero-ish cases.
- Adapter+tools vs tools: -0.003 mean delta, not promotion-safe.
- Adapter-selected vs selected: -0.001 mean delta, not production-required.
- Tool-contract adapter+source+tool vs source+tool: +0.181 mean delta and +22
  clean seed-cases before the induced guard.
- Induced guard adapter route vs no-adapter route: +0.000 mean delta and no
  clean-case delta; both reach 72/72 clean seed-cases.

Why it is special:

- It answers the user's layer-attribution question directly: how much came from
  weights, and how much came from source/RAG, tools, repair, and selection.
- It preserves the narrow positive LoRA evidence instead of erasing it.
- It prevents the narrow positive evidence from becoming a false global
  promotion claim.

Why it is not special:

- It is not a fresh model run.
- It does not make LoRA production-promoted.
- It does not add real/anonymized material or human/expert review.
- It still leaves weights as an experimental layer to gate per domain/surface.

Next gate:

- For weights-positive proof, run a fresh held-out domain where deterministic
  tools do not saturate the task, and require adapter+same-surface controls to
  beat no-adapter controls with no large regressions; or
- continue the external-validity path with a real/anonymized pack or completed
  blind human/domain-expert review.

## Milestone 55: V45 Evaluator Falsification Audit

Status: reached as validator false-positive hardening; external proof remains incomplete

Audit:

- `docs/runs/v45_evaluator_falsification_audit_20260630.json`
- `docs/runs/v45_evaluator_falsification_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_evaluator_falsification_audit.py`.
- Added tests covering:
  - normal GDP-style domain mutation auditing,
  - strict tool-contract mutation auditing.
- Generated V45 over the same V32 proof matrix used by the main proof.
- During the first V45 run, 13 mutation false positives appeared because the
  required-token mutation removed only the first duplicate occurrence. After
  tightening the mutation to remove all occurrences, one real executable
  mutation gap remained: adjacent JSON decision blocks could leave a valid block
  behind. The audit mutation was hardened with line-based fence stripping, then
  regenerated.

Final result:

- Runs: 8.
- Cases: 92.
- Mutations caught: 308/308.
- False-positive mutated passes: 0.
- Original selected validation failures: 0.

Mutation classes:

- Dropped artifacts.
- Removed required tokens.
- Injected forbidden tokens.
- Injected placeholder/meta language.
- Corrupted SQL/decision JSON.
- Corrupted strict tool-call JSON.
- Corrupted tool names.
- Corrupted numeric/schema inputs.

Why it is special:

- It directly addresses the critique that local validators might be accepting
  obvious bad outputs.
- It tests the selected production routes, not only base or intermediate lanes.
- It found and resolved an audit-method weakness before producing the final
  passing artifact.

Why it is not special:

- It is still deterministic mutation testing, not blind human/expert review.
- It does not prove semantic quality beyond the tested corruption classes.
- It does not add real/anonymized user material.

Next gate:

- Continue the external-validity path with a real/anonymized pack or completed
  blind human/domain-expert review.
- Keep adding adversarial evaluator mutations when new domains or validators are
  introduced.

## Milestone 56: V46 Evidence Ledger Audit

Status: reached as proof-chain consistency ledger; external proof remains incomplete

Audit:

- `docs/runs/v46_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v46_learning_factory_evidence_ledger_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_evidence_ledger_audit.py`.
- Added tests that prove the ledger:
  - passes when the synthetic proof chain is consistent and external gates are
    correctly open,
  - fails when layer-audit case counts drift from the proof matrix,
  - fails when evaluator falsification no longer passes.
- Generated V46 over the current proof chain:
  - V32 proof matrix,
  - V32 proof audit,
  - V33 extraction provenance,
  - V34 layer isolation,
  - V35 claim boundary,
  - V36 goal status,
  - V38 blind-review consensus,
  - V43 real-user pipeline,
  - V44 weights contribution,
  - V45 evaluator falsification.

Final result:

- Status: `evidence_ledger_verified_external_validity_open`.
- Passed: true.
- Goal complete: false.
- Core synthetic proof complete: true.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.
- Artifact hashes recorded for all ten proof-chain JSON artifacts.

Why it is special:

- It turns many scattered audits into one current consistency ledger.
- It verifies that the latest layer, weights, falsification, and goal-status
  artifacts agree on the same 8-run, 92-case proof.
- It makes overclaiming harder: the same artifact that verifies the core proof
  also says the full goal is not complete.

Why it is not special:

- It is not a new model experiment.
- It does not add real/anonymized user material.
- It does not complete blind human/domain-expert review.
- It verifies current evidence consistency; it does not replace external
  validation.

Next gate:

- Move from synthetic/local proof to external validity with a real/anonymized
  pack or completed blind human/domain-expert review.

## Milestone 57: V47 Split Contamination Audit

Status: reached as stronger no-overfit and split-hygiene evidence; external proof remains incomplete

Audit:

- `docs/runs/v47_split_contamination_audit_20260630.json`
- `docs/runs/v47_split_contamination_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_split_contamination_audit.py`.
- Added tests that detect:
  - exact held-out prompt leakage,
  - high-similarity train/held-out near duplicates,
  - hidden answer-row leakage,
  - tool-contract train/held-out input overlap.
- Generated V47 over the same V32 proof matrix used by the main proof.
- The first draft flagged generic owner labels in training data. The detector
  was tightened to treat unique answer IDs, full required rows, expected facts,
  and tool input tuples as contamination signals while leaving ordinary domain
  vocabulary alone.

Final result:

- Status: `split_contamination_audit_passed`.
- Runs: 8.
- Training examples inspected: 90.
- Held-out tasks inspected: 92.
- Record tasks inspected: 92.
- Train/held-out ID overlaps: 0.
- Exact prompt/title leaks: 0.
- High-similarity near duplicates: 0.
- Hidden answer-row leaks: 0.
- Tool-contract input tuple overlaps: 0.

Why it is special:

- It directly answers the critique that the synthetic win could come from
  train/held-out leakage or near-duplicate cases.
- It covers both domain-pack runs and tool-contract runs instead of only one
  domain family.
- It audits the actual 8-run, 92-case proof matrix used by the current claim.

Why it is not special:

- It is still lexical and exact-answer contamination screening.
- It cannot prove that no semantic overlap exists.
- It does not add real/anonymized user material or completed human/expert
  review.

Next gate:

- Move from synthetic/local proof to external validity with a real/anonymized
  pack or completed blind human/domain-expert review.

## Milestone 58: V48 External Proof Dossier

Status: reached as user-facing proof packaging and claim-boundary hardening; external proof remains incomplete

Audit:

- `docs/runs/v48_external_proof_dossier_20260630.json`
- `docs/runs/v48_external_proof_dossier_20260630.md`

What changed:

- Added `scripts/domain_learning_external_proof_dossier.py`.
- Added tests proving that the dossier:
  - passes the current valid-but-open external state,
  - fails if split contamination fails,
  - rejects a false external-completion claim,
  - can admit a future complete external proof when blind review and same-pack
    real-user proof are both satisfied.
- Generated V48 over the current proof chain, including V47 split contamination.

Final result:

- Status: `core_proof_ready_external_admission_open`.
- Passed: true.
- Goal complete: false.
- External complete: false.
- Artifacts hash-recorded: 12.
- Failed checks: 0.
- External open requirements:
  - `blind_human_or_expert_review`
  - `real_or_anonymized_user_domain_material`

Why it is special:

- It converts the proof chain into a single user-facing admission packet with
  hashes, evidence summary, checks, verdict, next action, and forbidden claims.
- It includes split hygiene, evaluator falsification, layer attribution, weights
  accounting, external gate state, and completion-claim consistency in one
  machine-checkable readout.
- It protects against a subtle product failure: calling the proof complete just
  because the synthetic core is strong.

Why it is not special:

- It is not a fresh model experiment.
- It does not add real/anonymized user material.
- It does not complete blind human/domain-expert review.
- It packages and guards evidence; it does not replace external evidence.

Next gate:

- Move from synthetic/local proof to external validity with a real/anonymized
  pack or completed blind human/domain-expert review.

## Milestone 59: V49 External Evidence Collection Kit

Status: reached as external-evidence handoff readiness; external proof remains incomplete

Audit:

- `docs/runs/v49_external_evidence_collection_kit_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v49_external_evidence_collection_kit_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v49_external_evidence_collection_kit_20260630/FIELD_GUIDE.md`

What changed:

- Fixed `scripts/domain_learning_blind_review_readiness_audit.py` so the public
  reviewer bundle manifest hashes reviewer files but not `PUBLIC_MANIFEST.json`
  itself.
- Regenerated the V37 public reviewer bundle and readiness audit.
- Added `scripts/domain_learning_external_evidence_kit.py`.
- Added tests proving that the kit:
  - passes a clean external handoff,
  - fails if the public reviewer bundle leaks `answer_key.json`,
  - fails if public bundle checksums drift,
  - fails if a dossier overclaims external completion.
- Generated V49 over the current V37 reviewer bundle, V43 real-user pipeline,
  and V48 external proof dossier.

Final result:

- Status: `external_evidence_collection_ready`.
- Passed: true.
- Goal complete: false.
- Reviewer items ready: 8.
- Public reviewer bundle: key-free and checksum-clean.
- Real-user pack template: scaffold present, not admitted evidence.
- Open requirements:
  - `blind_human_or_expert_review`
  - `real_or_anonymized_user_domain_material`

Why it is special:

- It converts the remaining external gap into a concrete field handoff: what to
  send to reviewers, what to send to a domain owner, and what to rerun when the
  evidence returns.
- It found and fixed a real trust defect in the public reviewer manifest: a
  stale self-checksum.
- It protects against treating templates, blank reviewer bundles, or overclaimed
  dossiers as completed proof.

Why it is not special:

- It is not returned human review.
- It is not real/anonymized user material.
- It makes evidence collection ready; it does not create the external evidence.

Next gate:

- Collect completed blind human/domain-expert review rows, and/or
- replace the real-user template with an authorized anonymized user-domain pack,
  then run V43 and rerun V48/V49.

## Milestone 60: V50 External Evidence Intake

Status: reached as returned-evidence admission automation; external proof remains incomplete

Audit:

- `docs/runs/v50_external_evidence_intake_20260630/external_evidence_intake.json`
- `docs/runs/v50_external_evidence_intake_20260630/external_evidence_intake.md`
- `docs/runs/v50_external_evidence_intake_20260630/external_validity_status_audit.json`
- `docs/runs/v50_external_evidence_intake_20260630/external_proof_dossier.json`

What changed:

- Added `scripts/domain_learning_external_evidence_intake.py`.
- Added tests proving that the intake:
  - waits cleanly when no external evidence has returned,
  - accepts completed blind-review rows but keeps the real-user gate open,
  - can complete the external proof when completed blind reviews and same-pack
    real-user proof artifacts are supplied.
- Added an intake-local `goal_status_after_external_intake.json` overlay so a
  future completed intake can regenerate a self-consistent dossier without
  mutating old V36 history.
- Generated V50 over the current live state with no returned external evidence.

Final result:

- Status: `waiting_for_external_evidence`.
- Passed: true.
- Goal complete: false.
- External evidence supplied: false.
- Failed checks: 0.
- Recomputed external status: `external_validity_open`.
- Recomputed dossier: `core_proof_ready_external_admission_open`.

Why it is special:

- It turns the last mile into an executable intake gate instead of a manual
  checklist.
- It wires blind-review scoring, consensus, real-user same-pack proof admission,
  external-validity recomputation, and dossier regeneration into one path.
- It proves the future completion path in tests without fabricating external
  evidence in the live artifact.

Why it is not special:

- No external evidence has returned yet.
- It is not itself human review.
- It is not itself real/anonymized user material.

Next gate:

- Run V50 with completed reviewer rows and an authorized anonymized same-pack
  proof, or collect those external materials if they are not yet available.

## Milestone 61: V51 External Evidence Inbox

Status: reached as nontechnical returned-evidence drop-zone; external proof remains incomplete

Audit:

- `docs/runs/v51_external_evidence_inbox_20260630/external_evidence_inbox_audit.json`
- `docs/runs/v51_external_evidence_inbox_20260630/external_evidence_inbox_audit.md`
- `docs/runs/v51_external_evidence_inbox_20260630/inbox/README.md`

What changed:

- Added `scripts/domain_learning_external_evidence_inbox.py`.
- Added tests proving that the inbox:
  - initializes the expected drop-zone folders and waits with no evidence,
  - discovers returned reviewer results and reviewer manifests,
  - discovers real-user packs plus proof artifacts,
  - rejects ambiguous reviewer manifests and private `answer_key.json` leakage,
  - requires a reviewer manifest when review rows are returned.
- Generated V51 over the live inbox with no returned external evidence.

Final result:

- Status: `external_evidence_inbox_waiting`.
- Passed: true.
- Goal complete: false.
- Evidence supplied: false.
- Failed checks: 0.
- Underlying V50 intake status: `waiting_for_external_evidence`.

Why it is special:

- It makes the external-evidence return path usable by a nontechnical person:
  drop files into named folders, rerun one audit, and let V50 do the strict
  admission work.
- It closes a workflow gap between sending external packets and admitting
  returned evidence.
- It blocks common unsafe returns, especially ambiguous manifests and private
  answer-key leakage.

Why it is not special:

- No reviewer rows or real-user proof artifacts have returned yet.
- It is an intake UX and safety layer, not external evidence.

Next gate:

- Drop completed external reviewer files and/or authorized real-user proof
  artifacts into the V51 inbox, then rerun V51.

## Milestone 62: V52 External Reviewer Form

Status: reached as reviewer-return usability; external proof remains incomplete

Audit:

- `docs/runs/v52_external_reviewer_form_20260630/external_reviewer_form_audit.json`
- `docs/runs/v52_external_reviewer_form_20260630/external_reviewer_form_audit.md`
- `docs/runs/v52_external_reviewer_form_20260630/review_form.html`
- `docs/runs/v52_external_reviewer_form_20260630/REVIEW_FORM_README.md`

What changed:

- Added `scripts/domain_learning_reviewer_form.py`.
- Added tests proving that the form:
  - builds from the public key-free review bundle,
  - covers every review item,
  - emits expected review-results and reviewer-manifest fields,
  - fails if answer-key/lane/score markers leak,
  - fails if form item coverage drifts from the manifest.
- Generated V52 over the current V37 public review bundle.

Final result:

- Status: `external_reviewer_form_ready`.
- Passed: true.
- Goal complete: false.
- Review items covered: 8.
- Failed checks: 0.
- Forbidden answer-key/lane/score markers: 0.
- Form checksum recorded.

Why it is special:

- It removes JSONL editing from the human-review workflow.
- It emits exactly the file types V51 and V50 expect:
  `review_results_<reviewer_id>.jsonl` and
  `reviewer_manifest_<reviewer_id>.json`.
- It keeps the answer key out of the reviewer form while still collecting the
  human/expert attestations required by the consensus gate.

Why it is not special:

- It is not completed review.
- It does not create reviewer decisions.
- It does not add real/anonymized user material.

Next gate:

- Send the form to independent reviewers, drop returned files into the V51
  inbox, then rerun V51/V50.

## Milestone 63: V53 Real-User Pack Builder

Status: reached as domain-owner pack assembly/preflight; external proof remains incomplete

Audit:

- `docs/runs/v53_real_user_pack_builder_20260630/real_user_pack_builder_audit.json`
- `docs/runs/v53_real_user_pack_builder_20260630/real_user_pack_builder_audit.md`
- `docs/runs/v53_real_user_pack_builder_20260630/real_user_pack_intake_audit.json`
- `docs/runs/v53_real_user_pack_builder_20260630/inbox/README.md`

What changed:

- Added `scripts/domain_learning_real_user_pack_builder.py`.
- Added tests proving that the builder:
  - initializes a domain-owner inbox and waits honestly with placeholders,
  - assembles a ready pack when authorized anonymized inputs pass intake,
  - surfaces PII and train/held-out overlap failures from the pack audit,
  - reports malformed pack files without crashing.
- Generated V53 over a live scaffold inbox and assembled pack.

Final result:

- Status: `real_user_pack_builder_waiting_for_material`.
- Passed: true.
- Goal complete: false.
- Pack goal requirement satisfied: false.
- Pack intake status: `real_user_pack_not_ready`.
- Expected scaffold failures: missing anonymization attestation, missing eval
  consent, too few supported source files, too few training examples, too few
  held-out tasks, and template placeholders.

Why it is special:

- It makes the real-user material path usable by a nontechnical domain owner:
  fill an inbox, run one builder, and receive a concrete intake verdict.
- It closes a practical gap between a blank template and the same-pack proof
  pipeline.
- It keeps the evidence boundary intact by passing the builder machinery while
  refusing to treat placeholders as real/anonymized proof.

Why it is not special:

- It is not real/anonymized user material.
- It is not a same-pack real-user proof run.
- It does not complete blind human/domain-expert review.
- It is proof-path infrastructure, not a new model-capability result.

Next gate:

- Replace the scaffold with an authorized anonymized pack, rerun V53 until pack
  intake passes, then run V43/V50 with same-pack proof artifacts.

## Milestone 64: V54 Cross-Domain Negative Control

Status: reached as synthetic-proof false-positive hardening; external proof remains incomplete

Audit:

- `docs/runs/v54_cross_domain_negative_control_audit_20260630.json`
- `docs/runs/v54_cross_domain_negative_control_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_cross_domain_negative_control_audit.py`.
- Added tests proving that the audit:
  - passes when wrong-domain outputs fail target validators,
  - fails when a permissive target validator accepts wrong-domain output,
  - fails if the source selected outputs are not clean in their own domain.
- Generated V54 over the current V32 proof matrix.

Final result:

- Status: `cross_domain_negative_control_passed`.
- Passed: true.
- Goal complete: false.
- Domain-pack runs: 5.
- Clean selected source cases: 20/20.
- Cross-domain validations: 320.
- Wrong-domain passes: 0.
- Max wrong-domain score: 0.341.
- Mean wrong-domain score: 0.209.

Why it is special:

- It directly addresses a strong critique: maybe the validators are so generic
  that polished wrong-domain answers pass anyway.
- The current result says no: every selected output that passes its own domain
  fails every other synthetic domain's held-out validator.
- It strengthens the system-learning claim by showing domain specificity at the
  validator boundary.

Why it is not special:

- It is not a new model generation run.
- It does not test generation with intentionally wrong sources.
- It is not human review and not real/anonymized user material.

Next gate:

- Add wrong-source generation controls, or move to actual external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 65: V55 Wrong-Source Dependency Audit

Status: reached as source/RAG extraction attribution hardening; external proof remains incomplete

Audit:

- `docs/runs/v55_wrong_source_dependency_audit_20260630.json`
- `docs/runs/v55_wrong_source_dependency_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_wrong_source_dependency_audit.py`.
- Added tests proving that the audit:
  - passes when correct sources pass and wrong sources fail,
  - fails when a compatible wrong source satisfies the target task,
  - fails when the correct source itself cannot pass.
- Generated V55 over `member_benefits_v4_noisy_manual` and
  `field_ops_v5_adversarial_scanned_pdf_sources`.

Final result:

- Status: `wrong_source_dependency_passed`.
- Passed: true.
- Goal complete: false.
- Decision tasks: 8.
- Correct-source passes: 8/8.
- Wrong-source controls: 16.
- Empty-source passes: 0/8.
- Cross-pack wrong-source passes: 0/8.

Why it is special:

- It directly tests whether the extracted decision/tool route depends on the
  correct source material.
- It extends V33's stripped/poisoned answer-field provenance with a stronger
  source dependency check: empty sources and swapped-domain sources do not pass.
- It strengthens the source/RAG layer attribution for the machine-checkable
  decision domains.

Why it is not special:

- It covers extracted decision domains, not every open-ended artifact domain.
- It is not a full wrong-source generation run.
- It is not real/anonymized user material or blind human/domain-expert review.

Next gate:

- Add broader wrong-source generation controls for open-ended artifact domains,
  or move to actual external evidence: returned blind-review files and an
  authorized anonymized real-user pack.

## Milestone 66: V56 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v56_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v56_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v56_external_proof_dossier_20260630.json`
- `docs/runs/v56_external_proof_dossier_20260630.md`

What changed:

- Updated `scripts/domain_learning_evidence_ledger_audit.py` so the ledger now
  gates split contamination, V54 cross-domain negative controls, and V55
  wrong-source dependency controls.
- Updated `scripts/domain_learning_external_proof_dossier.py` so the dossier
  includes V54/V55 artifacts and points at the refreshed V56 ledger.
- Added tests proving the ledger and dossier fail when the negative-control
  layer fails.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 13.
- Dossier artifacts: 14.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- It keeps the official proof packet synchronized with the latest critique
  hardening work.
- It hash-records the current matrix, attribution, weights accounting,
  falsification, split screening, cross-domain negative controls, and
  wrong-source dependency controls in one dossier.
- It reduces product risk by keeping the external-validity boundary visible in
  the same artifact that summarizes the strongest proof.

Why it is not special:

- It is a proof-chain packaging and consistency milestone, not a new generation
  or model-capability run.
- It still does not add real/anonymized user material.
- It still does not complete blind human/domain-expert review.

Next gate:

- Add broader wrong-source generation controls for open-ended artifact domains,
  or move to actual external evidence: returned blind-review files and an
  authorized anonymized real-user pack.

## Milestone 67: V57 Open-Ended Source Mutation Audit

Status: reached as broader source/fact dependency hardening; external proof remains incomplete

Audit:

- `docs/runs/v57_open_ended_source_mutation_audit_20260630.json`
- `docs/runs/v57_open_ended_source_mutation_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_open_ended_source_mutation_audit.py`.
- Added tests proving that the audit:
  - mutates source labels and source-backed facts,
  - passes when mutation breaks validation,
  - fails when there are no source-backed terms to mutate,
  - excludes non-textual PDF-style lanes instead of overclaiming coverage.
- Generated V57 over the current V32 proof matrix.

Final result:

- Status: `open_ended_source_mutation_passed`.
- Passed: true.
- Goal complete: false.
- Domains: architect, analytics SQL, founder-comms.
- Clean textual selected cases: 12.
- Mutated outputs passing validation: 0.
- Source/fact/citation failures: 12/12.
- Exclusions: 0.

Why it is special:

- It broadens source-dependency hardening beyond the extracted-decision domains
  covered by V55.
- It tests whether open-ended selected outputs still pass after source labels
  and source-backed facts are swapped to wrong-source decoys.
- Every mutated output fails validation for source/fact/citation reasons.

Why it is not special:

- It is mutation-based, not a fresh wrong-source generation run.
- It audits clean textual selected lanes, not every binary artifact surface.
- It is not real/anonymized user material or blind human/domain-expert review.

Next gate:

- Run actual wrong-source generation controls, or move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 68: V58 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v58_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v58_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v58_external_proof_dossier_20260630.json`
- `docs/runs/v58_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to include V57 open-ended source mutation checks.
- Updated the external proof dossier to include V57 in the negative-control
  gate and to point at the refreshed V58 ledger.
- Updated V50 intake tests so returned-evidence recomputation uses the current
  dossier contract.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 14.
- Dossier artifacts: 15.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now includes split screening, cross-domain negative
  controls, extracted-decision wrong-source dependency, and open-ended source
  mutation controls.
- It keeps the strongest proof summary synchronized with the newest critique
  hardening work.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work, not a new model run.
- It does not add external real-user or human-review evidence.

Next gate:

- V59 did run actual wrong-source generation controls; now move to external
  evidence: returned blind-review files and an authorized anonymized real-user
  pack.

## Milestone 69: V59 Wrong-Source Generation Probe

Status: reached as a small actual-generation source-dependency control; external proof remains incomplete

Audit:

- `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json`
- `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.md`
- `docs/runs/v59_wrong_source_generation_probe_20260630/artifacts/artifacts/analytics_holdout_001_activation_channel_wrong_source_generation.docx`
- `docs/runs/v59_wrong_source_generation_probe_20260630/artifacts/artifacts/arch_holdout_001_rowhouse_annex_wrong_source_generation.pdf`
- `docs/runs/v59_wrong_source_generation_probe_20260630/artifacts/artifacts/founder_holdout_001_churn_spike_wrong_source_generation.docx`

What changed:

- Added `scripts/domain_learning_wrong_source_generation_probe.py`.
- Added `tests/test_domain_learning_wrong_source_generation_probe.py`.
- Ran local `google/gemma-4-E4B-it` on three selected tasks while giving each
  task the wrong domain sources.
- Validated both artifact creation and strict domain/source correctness.

Final result:

- Status: `wrong_source_generation_passed`.
- Cases: 3.
- Requested artifacts created: 3/3.
- Strict wrong-source passes: 0/3.
- Source/fact/citation or executable-source failures: 3/3.
- Mean domain score: 0.553.
- Max domain score: 0.735.
- Model load seconds: 16.88.
- Goal complete: false.

Why it is special:

- It is the first small control in this proof chain that uses fresh model
  generation with intentionally wrong sources, not only cross-validation or
  mutation of already selected outputs.
- It exercises the user-visible path: model output plus requested PDF/DOCX
  artifacts plus strict validators.
- It directly attacks the critique that source/RAG may be decorative by showing
  wrong-source generations still fail source-grounded validation.

Why it is not special:

- It is only three cases.
- It is still synthetic/local evidence.
- It does not replace real-user packs, blind human/domain-expert review, or a
  full wrong-source generation benchmark across every domain.

Next gate:

- Fold V59 into the official ledger/dossier, then move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 70: V60 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v60_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v60_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v60_external_proof_dossier_20260630.json`
- `docs/runs/v60_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to require V59 wrong-source generation probing.
- Updated the external proof dossier to include V59 in the negative-control
  gate and to point at the refreshed V60 ledger.
- Updated V50 intake tests so returned-evidence recomputation uses the current
  dossier contract.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 15.
- Dossier artifacts: 16.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now includes split screening, cross-domain negative
  controls, extracted-decision wrong-source dependency, open-ended source
  mutation controls, and actual wrong-source generation probing.
- It keeps the strongest proof summary synchronized with the newest critique
  hardening work.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work around V59, not an additional model run.
- It does not add external real-user or human-review evidence.

Next gate:

- V61 did expand the actual wrong-source generation control; now move to
  external evidence: returned blind-review files and an authorized anonymized
  real-user pack.

## Milestone 71: V61 Expanded Wrong-Source Generation Control

Status: reached as expanded actual-generation source-dependency control; external proof remains incomplete

Audit:

- `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json`
- `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.md`
- `docs/runs/v61_wrong_source_generation_expanded_20260630/artifacts/artifacts/`

What changed:

- Extended `scripts/domain_learning_wrong_source_generation_probe.py` with a
  named `expanded` case set.
- Ran local `google/gemma-4-E4B-it` over all 12 V57 open-ended/domain tasks
  across architect, analytics SQL, and founder-comms while giving each domain
  the wrong source pack.
- Created requested DOCX, PDF, and XLSX artifacts before strict validation.

Final result:

- Status: `wrong_source_generation_passed`.
- Cases: 12.
- Requested artifacts created: 12/12.
- Strict wrong-source passes: 0/12.
- Source/fact/citation or executable-source failures: 12/12.
- Mean domain score: 0.544.
- Max domain score: 0.735.
- Model load seconds: 16.12.
- Goal complete: false.

Why it is special:

- It turns V59 from a small 3-case smoke test into the full open-ended task set
  used by the source mutation audit.
- It includes spreadsheet-requesting cases, so the path covers more than simple
  text-only artifacts.
- It directly shows that wrong sources can still lead to files, but not to
  strict source-grounded domain success.

Why it is not special:

- It is still synthetic/local evidence.
- It covers three current open-ended/domain families, not every possible future
  user domain.
- It does not replace blind human/domain-expert review or real/anonymized user
  material.

Next gate:

- Fold V61 into the official ledger/dossier, then move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 72: V62 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v62_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v62_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v62_external_proof_dossier_20260630.json`
- `docs/runs/v62_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to require V61 expanded wrong-source generation.
- Updated the external proof dossier to include V61 in the negative-control
  gate and to point at the refreshed V62 ledger.
- Updated V50 intake tests so returned-evidence recomputation uses the current
  dossier contract.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 16.
- Dossier artifacts: 17.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now includes expanded actual wrong-source generation
  on top of split screening, cross-domain negative controls, extracted-decision
  wrong-source dependency, and open-ended source mutation controls.
- It is the strongest local/synthetic proof packet so far.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work around V61, not an additional model run.
- It does not add external real-user or human-review evidence.

Next gate:

- V63 did turn the layer/weights evidence into a per-domain user
  contribution audit, then move to external evidence: returned blind-review
  files and an authorized anonymized real-user pack.

## Milestone 73: V63 User Contribution Audit

Status: reached as user-facing contribution isolation; external proof remains incomplete

Audit:

- `docs/runs/v63_user_contribution_audit_20260630.json`
- `docs/runs/v63_user_contribution_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_user_contribution_audit.py`.
- Added `tests/test_domain_learning_user_contribution_audit.py`.
- Converted V32/V34/V44 evidence into a per-domain user view of source/RAG,
  tools/execution, repair/selection, and LoRA/weights.
- Added fail-closed checks so the audit fails if source/tool/repair attribution
  is weak or if weights are globally promoted.

Final result:

- Status: `user_contribution_view_verified`.
- Runs: 8.
- Cases: 92.
- Base mean: 0.344.
- Selected mean: 1.0.
- Source/RAG mean delta: +0.415.
- Tools/execution mean delta: +0.526.
- Repair/selection mean delta: +0.094.
- Adapter-only mean delta: +0.116.
- Adapter+tools mean delta: -0.003.
- Adapter-selected mean delta: -0.001.
- Tool-selected cases: 84/92.
- Repair/selection-selected cases: 92/92.
- Adapter-selected cases: 3/92.
- Goal complete: false.

Why it is special:

- It packages the system in the user's view: the lift comes mostly from source
  grounding, tools/execution, repair, and strict selection.
- It isolates LoRA/weights without overclaiming them.
- It gives a reviewer a concrete answer to "how much was weights vs RAG vs
  tools?"

Why it is not special:

- It is an audit over existing evidence, not a new model run.
- It does not add real/anonymized user evidence or human/domain-expert review.

Next gate:

- Fold V63 into the official ledger/dossier, then move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 74: V64 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v64_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v64_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v64_external_proof_dossier_20260630.json`
- `docs/runs/v64_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to require V63 user contribution accounting.
- Updated the external proof dossier to include V63 in the layer/weights
  attribution gate and to point at the refreshed V64 ledger.
- Updated V50 intake tests so returned-evidence recomputation uses the current
  dossier contract.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 17.
- Dossier artifacts: 18.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now requires the user-facing contribution audit in
  addition to the negative controls, split screening, evaluator falsification,
  and source-dependency checks.
- It is the clearest current packet for a nontechnical user because it separates
  source/RAG, tools, repair/selection, and weights.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work around V63, not an additional model run.
- It does not add external real-user or human-review evidence.

Next gate:

- V65 did add an eval-surface coverage audit; now move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 75: V65 Eval Surface Coverage Audit

Status: reached as validator/eval coverage hardening; external proof remains incomplete

Audit:

- `docs/runs/v65_eval_surface_coverage_audit_20260630.json`
- `docs/runs/v65_eval_surface_coverage_audit_20260630.md`

What changed:

- Added `scripts/domain_learning_eval_surface_coverage_audit.py`.
- Added `tests/test_domain_learning_eval_surface_coverage_audit.py`.
- Audited the validator categories for every selected case in the formal
  8-run, 92-case proof matrix.
- Fixed the audit to infer failed tool-contract issues from failed checks when
  a validator does not populate an explicit `issues` list.

Final result:

- Status: `eval_surface_coverage_verified`.
- Runs: 8.
- Cases: 92.
- Selected outputs passing validator surface: 92/92.
- Minimum selected checks: 11.
- Mean selected checks: 16.554.
- Rubric cases with artifact/structure/source/safety coverage: 20/20.
- Executable cases: 84.
- Base substantive failures: 92/92.
- Goal complete: false.

Why it is special:

- It strengthens the answer to false-positive/false-negative critiques.
- It shows the eval surface covers artifact, structure, source/fact,
  safety/forbidden-language, SQL, decision, and tool-contract execution checks.
- It shows the weak base fails substantively, not only because files are
  missing.

Why it is not special:

- It is still machine-validator evidence.
- It does not replace external human/domain-expert review for subjective
  open-ended quality.
- It does not add real/anonymized user material.

Next gate:

- Fold V65 into the official ledger/dossier, then move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 76: V66 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v66_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v66_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v66_external_proof_dossier_20260630.json`
- `docs/runs/v66_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to require V65 eval-surface coverage.
- Updated the external proof dossier to include V65 in the evaluator/eval
  coverage gate and to point at the refreshed V66 ledger.
- Updated V50 intake tests so returned-evidence recomputation uses the current
  dossier contract.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 18.
- Dossier artifacts: 19.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now requires eval surface coverage in addition to
  user contribution accounting, negative controls, split screening, evaluator
  falsification, and source-dependency checks.
- It makes the current local/synthetic proof more reviewer-ready.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work around V65, not an additional model run.
- It does not add external real-user or human-review evidence.

Next gate:

- Move to external evidence: returned blind-review files and an authorized
  anonymized real-user pack.

## Milestone 77: V67 Matrix Breadth Audit

Status: reached as breadth critique audit; external proof remains incomplete

Audit:

- `docs/runs/v67_matrix_breadth_audit_20260630.json`
- `docs/runs/v67_matrix_breadth_audit_20260630.md`

What changed:

- Added a matrix breadth audit over the formal 8-run, 92-case proof matrix.
- Required at least 6 families and at least 5 non-tool families.
- Required DOCX/PDF/XLSX artifact coverage.
- Required markdown, PDF, scanned/OCR, adversarial OCR, and synthetic
  tool-contract source modalities.
- Required executable surface breadth and all learning-layer surfaces across all
  runs.

Final result:

- Status: `matrix_breadth_verified`.
- Runs: 8.
- Cases: 92.
- Families: 6.
- Non-tool families: 5.
- Artifact types: DOCX, PDF, XLSX.
- Source modalities: 5.
- Executable cases: 84.
- Selected passed: 92/92.
- Goal complete: false.

Why it is special:

- It directly answers the critique that the proof could be a narrow or
  overfit-looking demo.
- It audits the matrix as an object, not only the selected model outputs.
- It verifies that the proof spans domains, artifact types, source types,
  executable checks, and learning layers.

Why it is not special:

- It is an audit over existing synthetic/internal runs, not fresh external
  evidence.
- It does not prove subjective quality by human/domain experts.
- It does not promote LoRA/weights globally.

Next gate:

- Fold V67 into the official ledger/dossier, then move to external evidence:
  returned blind-review files and an authorized anonymized real-user pack.

## Milestone 78: V68 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Audit:

- `docs/runs/v68_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v68_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v68_external_proof_dossier_20260630.json`
- `docs/runs/v68_external_proof_dossier_20260630.md`

What changed:

- Updated the evidence ledger to require V67 matrix breadth.
- Updated the external proof dossier to include V67 in the core synthetic proof
  readiness gate and to point at the refreshed V68 ledger.
- Generated a refreshed ledger and dossier over the current proof chain.

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 19.
- Dossier artifacts: 20.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now requires matrix breadth in addition to eval
  surface coverage, user contribution accounting, negative controls, split
  screening, evaluator falsification, and source-dependency checks.
- It makes the current local/synthetic proof easier to inspect and harder to
  misread as a single-domain demo.
- It continues to forbid external-complete claims in the same artifact that
  presents the strongest synthetic proof.

Why it is not special:

- It is packaging and consistency work around V67, not an additional model run.
- It does not add external real-user or human-review evidence.

Next gate:

- Move to external evidence: returned blind-review files and an authorized
  anonymized real-user pack.

## Milestone 79: V69 Finance Spreadsheet Execution Matrix

Status: reached as new synthetic domain and executable workbook-content proof;
external proof remains incomplete

Artifacts:

- `docs/domain_packs/finance_recon_v1/heldout_tasks.json`
- `docs/runs/domain_finance_recon_v1_gemma4_v1_spreadsheet_execution/summary.md`
- `docs/runs/domain_finance_recon_v1_gemma4_v1_spreadsheet_execution/domain_gate.md`
- `docs/runs/v69_domain_learning_proof_matrix_20260630.json`
- `docs/runs/v69_learning_factory_goal_proof_audit_20260630.json`
- `docs/runs/v69_eval_surface_coverage_audit_20260630.json`
- `docs/runs/v69_matrix_breadth_audit_20260630.json`

What changed:

- Added `finance_recon_v1`, a sixth non-tool synthetic user-domain pack.
- Added domain-level `spreadsheet_validation` that opens real XLSX artifacts and
  checks exact workbook rows.
- Ran local `google/gemma-4-E4B-it` across base, source, tools, adapter,
  repair, decision-tool, and selection lanes.
- Fixed a real false-positive risk found by the run: bad model-written decision
  tables can poison XLSX output even when repaired JSON is correct. Spreadsheet
  repair now replaces bad decision tables for spreadsheet-validated tasks.

Final result:

- Finance base mean: 0.293.
- Finance production-selected mean: 1.000.
- Finance delta vs base: +0.707.
- Finance production-clean cases: 4/4.
- Matrix: 9 runs, 96 cases, 7 families, 6 non-tool families.
- Matrix base mean: 0.342.
- Matrix selected mean: 1.000.
- Matrix selected wins: 96/96.
- Matrix production-clean cases: 96/96.
- Eval surface now includes 4 spreadsheet-execution cases.

Why it is special:

- It moves beyond "XLSX file exists" to "XLSX contains exact validated numeric
  rows."
- It exercises the user view of a real office workflow: finance reconciliation,
  accrual cutoff, expense exception review, and cash application.
- It produced a useful evaluator/repair improvement from an actual local-model
  failure mode.

Why it is not special:

- It is still synthetic/internal material.
- It does not close the blind human/domain-expert review gate.
- It does not make LoRA globally promotion-safe.

## Milestone 80: V70 Refreshed Attribution And Controls

Status: reached as 96-case control refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v70_layer_isolation_audit_20260630.json`
- `docs/runs/v70_weights_contribution_audit_20260630.json`
- `docs/runs/v70_user_contribution_audit_20260630.json`
- `docs/runs/v70_evaluator_falsification_audit_20260630.json`
- `docs/runs/v70_split_contamination_audit_20260630.json`
- `docs/runs/v70_cross_domain_negative_control_audit_20260630.json`
- `docs/runs/v70_claim_boundary_audit_20260630.json`
- `docs/runs/v70_goal_status_audit_20260630.json`
- `docs/runs/v70_external_validity_status_audit_20260630.json`

Final result:

- User contribution audit: passed over 9 runs and 96 cases.
- Source/RAG mean delta: +0.403.
- Tools mean delta: +0.510.
- Repair/selection mean delta: +0.106.
- Adapter-only mean delta: +0.111.
- Adapter+tools mean delta: -0.003.
- Adapter-selected mean delta: -0.001.
- Cross-domain negative control: 480 wrong-domain validations, 0 passes.
- Goal status: synthetic system proof verified; external validity open.

Why it is special:

- It keeps attribution aligned with the new matrix instead of mixing 96-case
  evidence with old 92-case accounting.
- It shows the finance extension did not change the contribution story: tools,
  sources, repair, and selection still dominate the user-visible lift.

Why it is not special:

- It is control/attribution refresh work, not external admission.
- Open-ended source mutation remains the existing 12-case V57 control because
  the finance task is not an open-ended source-mutation domain.

## Milestone 81: V71 Refreshed Evidence Ledger And Proof Dossier

Status: reached as current-proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v71_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v71_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v71_external_proof_dossier_20260630.json`
- `docs/runs/v71_external_proof_dossier_20260630.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 19.
- Dossier artifacts: 20.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official proof packet now includes the 96-case matrix and spreadsheet
  execution evidence while preserving the external-validity boundary.

Why it is not special:

- It is still a synthetic/local proof packet.
- It does not add real/anonymized user material or completed human review.

## Milestone 82: V72 Six-Domain Blind Review Packet

Status: reached as external human-review handoff refresh; review not completed

Artifacts:

- `docs/runs/v72_blind_review_packet_six_domains_20260630/review_packet.md`
- `docs/runs/v72_blind_review_packet_six_domains_20260630/review_items.jsonl`
- `docs/runs/v72_blind_review_packet_six_domains_20260630/review_results_template.jsonl`
- `docs/runs/v72_blind_review_public_bundle_six_domains_20260630`
- `docs/runs/v72_blind_review_readiness_audit_20260630.json`
- `docs/runs/v72_blind_review_readiness_audit_20260630.md`

Final result:

- Status: `blind_review_ready`.
- Reviewer items: 24.
- Covered non-tool domains: 6/6 current synthetic user-domain proof runs.
- Public bundle excludes `answer_key.json`.

Why it is special:

- The human-review packet now matches the current proof surface instead of only
  architect/founder communications.
- Independent reviewers can critique finance, SQL, benefits, OCR field ops,
  architecture, and founder-comms outputs without seeing which response came
  from the factory.

Why it is not special:

- It is a ready review bundle, not completed human/domain-expert review.
- It does not satisfy the external-validity gate until completed reviewer rows
  and reviewer attestations pass consensus.

## Milestone 83: V73 Real User External Pipeline Refresh

Status: reached as historical external pipeline refresh; superseded by V138; real-user proof not ready

Artifacts:

- `docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.json`
- `docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.md`
- `docs/runs/v73_real_user_external_pipeline_20260630/real_user_pack_intake_audit.json`
- `docs/runs/v73_real_user_external_pipeline_20260630/real_user_proof_admission_audit.json`
- `docs/runs/v73_real_user_external_pipeline_20260630/external_validity_status_audit.json`

Final result:

- Status: `real_user_pipeline_not_ready`.
- Goal complete: false.
- Pipeline points at the then-current V70 goal-status artifact.
- The placeholder real-user template is not admitted as evidence.

Why it is special:

- It keeps the real-user external path executable and aligned with the current
  proof packet.
- It proves the pipeline still refuses the easiest false positive: treating a
  scaffold/template as real user material.

Why it is not special:

- No authorized real/anonymized user pack has been supplied yet.
- It is readiness infrastructure, not external proof.

## Milestone 84: V74 External Evidence Collection Kit Refresh

Status: reached as current reviewer/domain-owner handoff; external proof open

Artifacts:

- `docs/runs/v74_external_evidence_collection_kit_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v74_external_evidence_collection_kit_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v74_external_evidence_collection_kit_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V72 six-domain public bundle.
- Real-user pipeline: V73 current pipeline.
- External dossier: V71 current proof packet.

Why it is special:

- It gives the nontechnical user the current collection path: send the public
  reviewer bundle, collect completed review rows/manifests, and replace the
  template with an authorized anonymized domain pack.
- It preserves the proof boundary: ready-to-collect evidence is not counted as
  collected evidence.

Why it is not special:

- It does not add any completed human review.
- It does not add any real/anonymized user material.

## Milestone 85: V75 Artifact-Backed Blind Review Packet

Status: reached as stricter external human-review handoff; review not completed

Artifacts:

- `docs/runs/v75_blind_review_packet_six_domains_artifact_backed_20260630/review_packet.md`
- `docs/runs/v75_blind_review_packet_six_domains_artifact_backed_20260630/review_items.jsonl`
- `docs/runs/v75_blind_review_packet_six_domains_artifact_backed_20260630/artifact_manifest.json`
- `docs/runs/v75_blind_review_public_bundle_six_domains_artifact_backed_20260630`
- `docs/runs/v75_blind_review_readiness_audit_20260630.json`
- `docs/runs/v75_blind_review_readiness_audit_20260630.md`

Final result:

- Status: `blind_review_ready`.
- Reviewer items: 24.
- Required domains present: 6/6.
- Artifact-backed items: 24/24.
- Artifact refs: 35.
- Public bundle files: 41.
- Response order has both positions: factory A in 9 items, B in 15.
- Public bundle excludes `answer_key.json`.

Why it is special:

- Reviewers can now inspect actual neutral-copied DOCX/PDF/XLSX deliverables,
  not only clipped markdown text.
- The readiness gate requires all six current non-tool proof domains and
  artifact refs on every item, so a narrow or text-only packet cannot pass this
  stricter current handoff.

Why it is not special:

- It is still readiness for external review, not completed review.
- It does not add real/anonymized user material.

## Milestone 86: V76 Artifact-Backed External Evidence Kit

Status: reached as current collection handoff; external proof still open

Artifacts:

- `docs/runs/v76_external_evidence_collection_kit_artifact_backed_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v76_external_evidence_collection_kit_artifact_backed_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v76_external_evidence_collection_kit_artifact_backed_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V75 artifact-backed public bundle.
- Real-user pipeline: V73 current pipeline.
- Dossier status: `core_proof_ready_external_admission_open`.

Why it is special:

- The nontechnical handoff now points at the artifact-backed reviewer bundle,
  not the older text-only packet.
- It keeps the external-evidence collection flow aligned with the current proof
  matrix and current real-user pipeline.

Why it is not special:

- It does not add completed external evidence.
- It correctly keeps the goal incomplete.

## Milestone 87: V77 Refreshed Ledger And Dossier

Status: reached as current official proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v77_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v77_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v77_external_proof_dossier_20260630.json`
- `docs/runs/v77_external_proof_dossier_20260630.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 19.
- Dossier artifacts: 20.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official packet now points at the current V73 real-user pipeline and the
  artifact-backed external evidence handoff.
- It keeps the 96-case proof, contribution accounting, controls, and
  external-validity boundary in one current packet.

Why it is not special:

- It is not admitted human/domain-expert review.
- It is not an admitted real/anonymized user-domain proof.

## Milestone 88: V78 GDP-Style Eval-Case Audit

Status: reached as GDP-style case-quality gate; external proof still open

Artifacts:

- `docs/runs/v78_gdp_style_eval_case_audit_20260630.json`
- `docs/runs/v78_gdp_style_eval_case_audit_20260630.md`

Final result:

- Status: `gdp_style_eval_cases_verified`.
- Non-tool runs: 6.
- Non-tool held-out cases: 24.
- GDP-style ready cases: 24/24.
- Families: analytics SQL, architecture, benefits policy, field ops/OCR,
  finance reconciliation, founder communications.
- Artifact types: DOCX, PDF, XLSX.
- Source modalities: adversarial OCR, markdown, PDF, scanned/OCR.
- Open-ended cases: 8.
- Executable cases: 16.
- Max base score: 0.56.

Why it is special:

- It turns the claim "GDP-style held-out domain eval cases" into an explicit
  audit gate.
- It verifies professional workflow prompts, source grounding, rubrics,
  structured eval hooks, negative constraints, frozen held-out policy, no exact
  training overlap, weak base behavior, and clean selected outputs for every
  non-tool case.

Why it is not special:

- It is still a local/synthetic case-structure audit.
- It does not replace official external GDPval, real-user material, or blind
  human/domain-expert review.

## Milestone 89: V79 GDP-Gated Ledger And Dossier

Status: reached as official proof-packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v79_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v79_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v79_external_proof_dossier_20260630.json`
- `docs/runs/v79_external_proof_dossier_20260630.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger artifacts: 20.
- Dossier artifacts: 21.
- Failed checks: 0.
- Goal complete: false.
- External complete: false.

Why it is special:

- The official packet now requires the GDP-style eval-case audit to pass.
- The top-level dossier exposes the GDP-style status alongside layer,
  contribution, breadth, falsification, split, and negative-control evidence.

Why it is not special:

- It still preserves the external-validity boundary.
- It does not admit final proof without real/anonymized user material and human
  review.

## Milestone 90: V80 GDP-Gated External Evidence Kit

Status: reached as current collection handoff; external proof still open

Artifacts:

- `docs/runs/v80_external_evidence_collection_kit_gdp_style_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v80_external_evidence_collection_kit_gdp_style_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v80_external_evidence_collection_kit_gdp_style_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V75 artifact-backed public bundle.
- Real-user pipeline: V73 current pipeline.
- External dossier: V79 current GDP-gated dossier.

Why it is special:

- The external handoff now points at the GDP-gated proof dossier and the
  artifact-backed reviewer bundle.
- It gives a domain owner/reviewer collection path that matches the current
  proof packet.

Why it is not special:

- It is still collection readiness, not returned external evidence.
- The same two external gates remain open.

## Milestone 91: V81 Previewed Blind Review Packet

Status: reached as stricter human-review handoff; review not completed

Artifacts:

- `docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/review_packet.md`
- `docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/review_items.jsonl`
- `docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/artifact_manifest.json`
- `docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`
- `docs/runs/v81_blind_review_readiness_audit_20260630.json`
- `docs/runs/v81_blind_review_readiness_audit_20260630.md`

Final result:

- Status: `blind_review_ready`.
- Reviewer items: 24.
- Required domains present: 6/6.
- Artifact-backed items: 24/24.
- Artifact refs: 35.
- Missing artifact previews: 0.
- Unreadable artifact previews: 0.
- Public bundle files: 41.
- Public bundle excludes `answer_key.json`.

Why it is special:

- The public reviewer bundle is now not only artifact-backed but preview-readable:
  DOCX/PDF text previews and XLSX row previews are embedded in the neutral A/B
  packet.
- The readiness gate fails if artifact refs exist but previews are missing or
  unreadable, closing another quiet false-positive path.

Why it is not special:

- It is still review readiness, not returned human/domain-expert judgments.
- It does not add real/anonymized user material.

## Milestone 92: V82 Previewed External Evidence Kit

Status: reached as current collection handoff; external proof still open

Artifacts:

- `docs/runs/v82_external_evidence_collection_kit_previewed_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v82_external_evidence_collection_kit_previewed_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v82_external_evidence_collection_kit_previewed_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V81 previewed public bundle.
- Real-user pipeline: V73 current pipeline.
- External dossier: V79 current GDP-gated dossier.

Why it is special:

- The current external handoff now points at the preview-readable reviewer
  bundle and GDP-gated dossier.
- It gives reviewers a more inspectable package without exposing the answer key.

Why it is not special:

- It is still collection readiness, not completed external evidence.
- The final external gates remain open.

## Milestone 93: V83 Rubric Traceability Audit

Status: reached as evaluator-hardening gate; external proof still open

Artifacts:

- `docs/runs/v83_rubric_traceability_audit_20260630.json`
- `docs/runs/v83_rubric_traceability_audit_20260630.md`

Final result:

- Status: `rubric_traceability_verified`.
- Non-tool held-out cases: 24.
- Families: analytics SQL, architecture, benefits policy, field ops/OCR,
  finance reconciliation, founder communications.
- Rubric items: 167.
- Traceable rubric items: 167/167.
- Untraced rubric items: 0.
- Category coverage: artifact 24/24, structure 36/36, source/fact 117/117,
  safety 5/5, SQL execution 4/4, JSON decision execution 26/26, spreadsheet
  execution 4/4.

Why it is special:

- It closes a reviewer critique that the eval might pass while leaving rubric
  promises uncovered.
- The audit traces each rubric item to concrete validator checks and task-schema
  hooks, rather than only counting coarse case-level surfaces.
- It is a falsifiable gate: removing source hooks or executable hooks makes the
  tests fail.

Why it is not special:

- It is evaluator traceability, not a new model capability run.
- It still cannot replace blind human/domain judgment on qualitative quality.

## Milestone 94: V84 Traceability-Gated Ledger And Dossier

Status: reached as current official proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v84_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v84_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v84_external_proof_dossier_20260630.json`
- `docs/runs/v84_external_proof_dossier_20260630.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger core synthetic proof complete: true.
- Dossier external complete: false.
- Goal complete: false.

Why it is special:

- The top-level proof packet now requires the V83 rubric-traceability gate.
- The user-facing dossier exposes rubric traceability alongside GDP-style case
  readiness, evaluator falsification, split hygiene, negative controls, layer
  attribution, and weights accounting.

Why it is not special:

- It does not add returned human review.
- It does not add admitted real/anonymized user-domain material.

## Milestone 95: V85 Traceability-Gated External Evidence Kit

Status: reached as current collection handoff; external proof still open

Artifacts:

- `docs/runs/v85_external_evidence_collection_kit_traceable_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v85_external_evidence_collection_kit_traceable_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v85_external_evidence_collection_kit_traceable_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V81 preview-readable public bundle.
- Real-user pipeline: V73 current pipeline.
- External dossier: V84 traceability-gated dossier.

Why it is special:

- The external handoff now points at the stricter traceability-gated dossier.
- It keeps reviewer collection, real-user pack intake, and proof admission
  aligned with the current evidence chain.

Why it is not special:

- It is still collection readiness, not completed external evidence.
- The same two external gates remain open.

## Milestone 96: V86 Rubric Item-Anchor Audit

Status: reached as stricter evaluator-hardening gate; external proof still open

Artifacts:

- `docs/runs/v86_rubric_item_anchor_audit_20260630.json`
- `docs/runs/v86_rubric_item_anchor_audit_20260630.md`

Final result:

- Status: `rubric_item_anchors_verified`.
- Non-tool held-out cases: 24.
- Families: analytics SQL, architecture, benefits policy, field ops/OCR,
  finance reconciliation, founder communications.
- Rubric items: 167.
- Anchored rubric items: 167/167.
- Unanchored rubric items: 0.
- Required anchor kinds present: artifact type, section/table structure, source
  labels, forbidden-term safety, SQL execution, JSON decision execution, XLSX
  execution, and schema/check term overlap.

Why it is special:

- It tightens V83 from category traceability to item-specific anchors.
- It answers the sharper critique that an item might be counted as covered only
  because the task has some broad category hook.
- It is falsifiable: tests fail when artifact, source-label, or executable
  anchors are removed.

Why it is not special:

- It is still machine-readable proof hardening, not a new model run.
- It still does not replace human/domain review for qualitative usefulness.

## Milestone 97: V87 Anchor-Gated Ledger And Dossier

Status: reached as current official proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v87_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v87_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v87_external_proof_dossier_20260630.json`
- `docs/runs/v87_external_proof_dossier_20260630.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Ledger core synthetic proof complete: true.
- Dossier external complete: false.
- Goal complete: false.

Why it is special:

- The official proof packet now requires both V83 rubric traceability and V86
  item-specific anchors.
- The dossier keeps the proof stricter without admitting the external gates.

Why it is not special:

- It does not add returned human review.
- It does not add admitted real/anonymized user-domain material.

## Milestone 98: V88 Anchor-Gated External Evidence Kit

Status: reached as current collection handoff; external proof still open

Artifacts:

- `docs/runs/v88_external_evidence_collection_kit_anchor_gated_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v88_external_evidence_collection_kit_anchor_gated_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v88_external_evidence_collection_kit_anchor_gated_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer bundle: V81 preview-readable public bundle.
- Real-user pipeline: V73 current pipeline.
- External dossier: V87 anchor-gated dossier.

Why it is special:

- The external handoff now points at the stricter anchor-gated dossier.
- It keeps external collection aligned with the current evidence chain.

Why it is not special:

- It is still collection readiness, not completed external evidence.
- The same two external gates remain open.

## Milestone 99: V89 Artifact Rubric-Evidence Audit

Status: reached as false-positive hardening; external proof still open

Artifacts:

- `docs/runs/v89_artifact_rubric_evidence_audit_20260630.json`
- `docs/runs/v89_artifact_rubric_evidence_audit_20260630.md`

Final result:

- Status: `artifact_rubric_evidence_verified`.
- Non-tool held-out cases: 24.
- Artifact-readable cases: 24.
- Rubric items: 167.
- Artifact-evidenced rubric items: 167/167.
- Unevidenced rubric items: 0.

Why it is special:

- It found a real false-positive class in finance XLSX artifacts: verified rows
  could exist on a later sheet while the active sheet a user opens first was
  stale or wrong.
- The finance repair path now strips stale draft tables before inserting the
  verified decision table, and the regression checks the active workbook sheet.
- It moves the proof from "validators saw the evidence somewhere" to "the
  selected artifact files visibly carry the evidence a user/reviewer would see."

Why it is not special:

- It is still audit/repair hardening, not a new domain capability by itself.
- It does not replace qualitative human/domain review of whether the artifacts
  are actually useful.

## Milestone 100: V90/V91 Artifact-Evidence-Gated Packet And Kit

Status: reached as current official proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v90_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v90_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v90_external_proof_dossier_20260630.json`
- `docs/runs/v90_external_proof_dossier_20260630.md`
- `docs/runs/v91_external_evidence_collection_kit_artifact_evidence_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v91_external_evidence_collection_kit_artifact_evidence_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v91_external_evidence_collection_kit_artifact_evidence_20260630/FIELD_GUIDE.md`

Final result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Evidence-kit status: `external_evidence_collection_ready`.
- Core synthetic proof complete: true.
- Goal complete: false.

Why it is special:

- The official packet now requires rubric traceability, item-specific anchors,
  and visible artifact evidence.
- The external collection kit points at the artifact-evidence-gated dossier, so
  reviewer/domain-owner handoff cannot silently use the weaker V87/V88 packet.

Why it is not special:

- It does not add returned human review.
- It does not add admitted real/anonymized user-domain material.

## Milestone 101: V92/V93/V94 User Layer-Decision Gate

Status: reached as current official proof packet refresh; external proof remains incomplete

Artifacts:

- `docs/runs/v92_user_layer_decision_audit_20260630.json`
- `docs/runs/v92_user_layer_decision_audit_20260630.md`
- `docs/runs/v93_learning_factory_evidence_ledger_audit_20260630.json`
- `docs/runs/v93_learning_factory_evidence_ledger_audit_20260630.md`
- `docs/runs/v93_external_proof_dossier_20260630.json`
- `docs/runs/v93_external_proof_dossier_20260630.md`
- `docs/runs/v94_external_evidence_collection_kit_user_layer_decision_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v94_external_evidence_collection_kit_user_layer_decision_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v94_external_evidence_collection_kit_user_layer_decision_20260630/FIELD_GUIDE.md`

Final result:

- User layer-decision status: `user_layer_decision_verified`.
- Decision cards: 9/9 current runs.
- Cases covered: 96/96.
- Selected clean cases: 96/96.
- Selected wins vs base: 96/96.
- Route families: constrained repair, decision tool, extracted decision tool,
  source guard/tool, SQL tool.
- Non-tool artifact-visible domains: 6/6.
- Weights decision: `do_not_globally_promote_lora`.
- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Evidence-kit status: `external_evidence_collection_ready`.
- Goal complete: false.

Why it is special:

- It translates layer isolation into a user-facing decision story: what route
  won, which learning layers were measured, how weights behaved, and whether
  selected artifacts visibly carry evidence.
- It proves the current selector is not a single trick: five route families are
  used across domains.
- It keeps LoRA/weights in the product view as measured and explained, while
  preserving the no-global-promotion boundary.

Why it is not special:

- It is still synthetic/local evidence.
- It does not add returned human review.
- It does not add admitted real/anonymized user-domain material.

## Milestone 102: V95 Requirement-By-Requirement Completion Audit

Status: reached for core synthetic objective; full external goal remains incomplete

Artifacts:

- `docs/runs/v95_learning_factory_completion_audit_20260630.json`
- `docs/runs/v95_learning_factory_completion_audit_20260630.md`

Final result:

- Status: `core_synthetic_objective_verified_external_open`.
- Passed: true.
- Goal complete: false.
- Core synthetic objective complete: true.
- External admission complete: false.
- Core requirements satisfied: 11/11.
- External requirements satisfied: 0/2.

Core requirements now satisfied:

- Deliberately weak local base model.
- Material factory lift vs base.
- Held-out GDP-style domain eval cases.
- Source/RAG benefit isolated.
- Tools/execution benefit isolated.
- Repair/selection benefit isolated.
- LoRA/weights exercised and gated.
- Selected outputs production-clean.
- Artifact evidence visible.
- False-positive and leakage controls.
- User-facing layer-decision story.

External requirements still open:

- Real/anonymized user-domain material.
- Blind human/domain-expert review.

Why it is special:

- It stops ambiguity around "are we done?" by separating the core synthetic
  objective from external admission.
- It verifies every explicit layer in the stated objective using the current
  evidence chain rather than relying on a narrative summary.
- It preserves the correct completion decision: the core proof is verified, but
  the full goal must not be marked complete yet.

Why it is not special:

- It does not add new model behavior.
- It does not add returned human review.
- It does not add admitted real/anonymized user-domain material.

## Milestone 103: V96 Completion-Gated External Evidence Kit

Status: reached as current external handoff; external proof remains incomplete

Artifacts:

- `docs/runs/v96_external_evidence_collection_kit_completion_gated_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v96_external_evidence_collection_kit_completion_gated_20260630/external_evidence_collection_kit_audit.md`
- `docs/runs/v96_external_evidence_collection_kit_completion_gated_20260630/FIELD_GUIDE.md`

Final result:

- Status: `external_evidence_collection_ready`.
- Goal complete: false.
- Reviewer items: 24.
- Core synthetic objective complete: true.
- External admission complete: false.
- Completion status: `core_synthetic_objective_verified_external_open`.

Why it is special:

- The external handoff now starts from V95's precise completion split instead
  of only the dossier status.
- It makes the return path harder to misread: collect completed blind review
  rows and a real/anonymized user pack, then rerun V43, V93, V95, and the kit.
- It prevents a collection packet from drifting away from the latest proof
  boundary.

Why it is not special:

- It is still a handoff kit, not returned external evidence.
- It does not add admitted real/anonymized user-domain material.
- It does not add completed human/domain-expert review.

## Milestone 104: V97 Current External Evidence Inbox

Status: reached as current return inbox; external proof remains incomplete

Artifacts:

- `docs/runs/v97_external_evidence_inbox_current_return_20260630/external_evidence_inbox_audit.json`
- `docs/runs/v97_external_evidence_inbox_current_return_20260630/external_evidence_inbox_audit.md`
- `docs/runs/v97_external_evidence_inbox_current_return_20260630/inbox/README.md`

Final result:

- Status: `external_evidence_inbox_waiting`.
- Passed: true.
- Goal complete: false.
- External evidence supplied: false.
- Answer key used by child intake: V81 six-domain previewed packet.
- Goal/pipeline defaults: V70 goal status and V73 real-user external pipeline.

Why it is special:

- It fixes a return-path drift: V50/V51 defaults no longer point at the old
  V27/V36/V43 packet.
- The inbox README now starts from the V95/V96 proof boundary and tells the user
  exactly where to place review rows, reviewer manifests, real/anonymized packs,
  and proof artifacts.

Why it is not special:

- It is still waiting for returned evidence.
- It does not add admitted real/anonymized user-domain material.
- It does not add completed human/domain-expert review.

## Milestone 105: V98 External Return Pipeline

Status: reached as current one-command return path; external proof remains incomplete

Artifacts:

- `docs/runs/v98_external_return_pipeline_20260630/external_return_pipeline.json`
- `docs/runs/v98_external_return_pipeline_20260630/external_return_pipeline.md`
- `docs/runs/v98_external_return_pipeline_20260630/completion/learning_factory_completion_audit.json`
- `docs/runs/v98_external_return_pipeline_20260630/external_evidence_kit/FIELD_GUIDE.md`

Final result:

- Status: `external_return_pipeline_waiting`.
- Passed: true.
- Goal complete: false.
- External evidence supplied: false.
- Child inbox: `external_evidence_inbox_waiting`.
- Child intake: `waiting_for_external_evidence`.
- Child completion: `core_synthetic_objective_verified_external_open`.
- Child external evidence kit: `external_evidence_collection_ready`.

Why it is special:

- It turns the return path into one current command: inbox discovery, V50 intake,
  returned-evidence dossier, V95 completion refresh, and external kit refresh.
- Goal completion follows the refreshed completion audit, not an older child
  status.
- If returned evidence completes the external gates, the collection kit is
  skipped because it is no longer needed.

Why it is not special:

- It is still waiting for returned evidence.
- It does not add admitted real/anonymized user-domain material.
- It does not add completed human/domain-expert review.

## Milestone 106: V99 Weights Lane Admission

Status: reached as stricter LoRA/weights admission; global weights promotion still rejected

Artifacts:

- `docs/runs/v99_weights_lane_admission_audit_20260630.json`
- `docs/runs/v99_weights_lane_admission_audit_20260630.md`
- `scripts/domain_learning_weights_lane_admission_audit.py`
- `tests/test_domain_learning_weights_lane_admission_audit.py`

Final result:

- Status: `weights_lane_exercised_conditional_not_globally_admitted`.
- Passed: true.
- Replayable adapters: true.
- Conditional weight signal admitted: true.
- Weights globally admitted: false.
- Adapter+source vs source mean delta: +0.181.
- Adapter+source vs source clean delta: +22.
- Guard-saturated mean delta: 0.0.
- Adapter artifact identities hash-recorded: 3.
- Minimum adapter artifact model size: 18,192,384 bytes.

Why it is special:

- It checks persisted, hash-recorded, size-gated PEFT adapter artifacts instead
  of trusting lane labels.
- It verifies split-clean tool seeds and adapter lane outputs.
- It admits a narrow weights-with-sources/tools signal while still blocking the
  broad claim that LoRA is production-promoted.

Why it is not special:

- It is not a new real-user domain proof.
- It does not prove reliable weights-only professional learning.
- It does not replace blind human/domain review.

## Milestone 107: V100 Completion Audit With Weights Admission

Status: reached as refreshed completion boundary; external proof remains incomplete

Artifacts:

- `docs/runs/v100_learning_factory_completion_audit_weights_admission_20260630.json`
- `docs/runs/v100_learning_factory_completion_audit_weights_admission_20260630.md`

Final result:

- Status: `core_synthetic_objective_verified_external_open`.
- Passed: true.
- Goal complete: false.
- Core synthetic objective complete: true.
- External admission complete: false.
- Core requirements: 11/11.
- External requirements: 0/2.

Why it is special:

- The LoRA/weights requirement now depends on V99 replayable-adapter admission.
- It keeps the core synthetic proof intact under a stricter weights standard.

Why it is not special:

- It still does not add admitted real/anonymized user material.
- It still does not add completed blind human/domain-expert review.

## Milestone 108: V101 External Return Refresh With Weights Admission

Status: reached as refreshed return path; waiting for external evidence

Artifacts:

- `docs/runs/v101_external_return_pipeline_weights_admission_20260630/external_return_pipeline.json`
- `docs/runs/v101_external_return_pipeline_weights_admission_20260630/external_return_pipeline.md`
- `docs/runs/v101_external_return_pipeline_weights_admission_20260630/completion/learning_factory_completion_audit.json`

Final result:

- Status: `external_return_pipeline_waiting`.
- Passed: true.
- Goal complete: false.
- External evidence supplied: false.

Why it is special:

- The one-command return path now refreshes completion through the stricter V99
  weights admission gate.

Why it is not special:

- It is still waiting for returned evidence.
- It does not complete the full learning-factory mission.

## Milestone 109: V102 External Dossier Requires Weights Admission

Status: reached as refreshed external dossier; external proof remains incomplete

Artifacts:

- `docs/runs/v102_external_proof_dossier_weights_admission_20260630.json`
- `docs/runs/v102_external_proof_dossier_weights_admission_20260630.md`

Final result:

- Status: `core_proof_ready_external_admission_open`.
- Passed: true.
- Goal complete: false.
- External complete: false.
- Artifact manifest includes `docs/runs/v99_weights_lane_admission_audit_20260630.json`.

Why it is special:

- It makes V99 a required dossier artifact, not just a side audit.
- It fails if weights are globally overclaimed or if replayable-adapter
  admission is missing.

Why it is not special:

- It does not supply returned external evidence.
- It does not complete blind human/domain review.

## Milestone 110: V104/V105/V106 External Chain

Status: reached as historical handoff/completion/return chain; waiting for external evidence

Artifacts:

- `docs/runs/v104_external_evidence_collection_kit_weights_admission_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v105_learning_factory_completion_audit_v99_external_chain_20260630.json`
- `docs/runs/v106_external_return_pipeline_v99_external_chain_20260630/external_return_pipeline.json`

Final result:

- V104 status: `external_evidence_collection_ready`.
- V105 status: `core_synthetic_objective_verified_external_open`.
- V106 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- The collection kit, completion audit, and one-command return path now all
  travel through the stricter V99/V102 weights-admission packet.

Why it is not special:

- It is a cleaner waiting state, not external admission.
- It still needs real/anonymized user material and blind human/domain review.

## Milestone 111: V111/V112/V113 Receipt-Aware External Return

Status: reached as user-visible returned-evidence receipt; waiting for external evidence

Artifacts:

- `docs/runs/v111_external_evidence_collection_kit_receipt_text_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v112_learning_factory_completion_audit_receipt_text_20260630.json`
- `docs/runs/v113_external_return_pipeline_receipt_text_20260630/external_return_pipeline.json`
- `docs/runs/v113_external_return_pipeline_receipt_text_20260630/inbox_run/external_evidence_receipt.json`

Final result:

- V111 status: `external_evidence_collection_ready`.
- V112 status: `core_synthetic_objective_verified_external_open`.
- V113 status: `external_return_pipeline_waiting`.
- Receipt status: `returned_evidence_receipt_clean`.
- Review evidence state: `not_supplied`.
- Real-user evidence state: `not_supplied`.
- Goal complete: false.

Why it is special:

- Returned evidence now has a first-class receipt before admission.
- Partial review returns, missing reviewer manifests, partial same-pack proof
  artifacts, and ambiguous files can be explained to a nontechnical user before
  they become proof claims.
- The top-level return pipeline surfaces the receipt path directly.

Why it is not special:

- The receipt is empty today; it proves the return path is clear, not that
  external evidence exists.
- It still needs real/anonymized user material and completed blind review.

## Milestone 112: V114/V115/V117/V118/V119 Hardened External Review Chain

Status: reached as current hardened handoff/completion/return chain; waiting for external evidence

Artifacts:

- `docs/runs/v114_blind_review_consensus_hardened_20260630.json`
- `docs/runs/v115_external_proof_dossier_hardened_review_20260630.json`
- `docs/runs/v117_external_evidence_collection_kit_hardened_review_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v118_learning_factory_completion_audit_hardened_review_20260630.json`
- `docs/runs/v119_external_return_pipeline_hardened_review_20260630/external_return_pipeline.json`
- `docs/runs/v119_external_return_pipeline_hardened_review_20260630/inbox_run/external_evidence_receipt.json`

Final result:

- V114 status: `waiting_for_reviews`.
- V115 status: `core_proof_ready_external_admission_open`.
- V117 status: `external_evidence_collection_ready`.
- V118 status: `core_synthetic_objective_verified_external_open`.
- V119 status: `external_return_pipeline_waiting`.
- Receipt status: `returned_evidence_receipt_clean`.
- Review evidence state: `not_supplied`.
- Real-user evidence state: `not_supplied`.
- Goal complete: false.

Why it is special:

- The blind-review gate now blocks duplicate reviewer manifest IDs.
- It also blocks reviewers whose decisive rows are overwhelmingly tied to the
  visible response side rather than a balanced blinded evaluation.
- The external dossier, completion audit, collection kit, intake defaults, and
  return pipeline now all use this stricter gate.

Why it is not special:

- It is hardening, not new external evidence.
- It does not by itself prove real/anonymized user material.
- It does not by itself complete blind human/domain review.

## Milestone 113: V120/V121/V122/V123/V124/V125 Selection-Integrity Chain

Status: reached as selector-integrity-gated proof chain; superseded by V132-V137 matrix-integrity chain; waiting for external evidence

Artifacts:

- `docs/runs/v120_selection_integrity_audit_20260630.json`
- `docs/runs/v121_learning_factory_evidence_ledger_selection_integrity_20260630.json`
- `docs/runs/v122_external_proof_dossier_selection_integrity_20260630.json`
- `docs/runs/v123_learning_factory_completion_audit_selection_integrity_20260630.json`
- `docs/runs/v124_external_evidence_collection_kit_selection_integrity_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v125_external_return_pipeline_selection_integrity_20260630/external_return_pipeline.json`

Final result:

- V120 status: `selection_integrity_verified`.
- V121 status: `evidence_ledger_verified_external_validity_open`.
- V122 status: `core_proof_ready_external_admission_open`.
- V123 status: `core_synthetic_objective_verified_external_open`.
- V124 status: `external_evidence_collection_ready`.
- V125 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It hardens the selected-route claim itself.
- The audit checks 96/96 selected records and verifies selected wrappers resolve
  to generated candidate leaves in the same record.
- It blocks dangling references, cycles, unapproved selection sources, and
  mismatched selected-wrapper score/pass/artifact fields.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 114: V126/V127/V128/V129/V130/V131 Layer Metric-Integrity Chain

Status: reached as metric-integrity-gated proof chain; superseded by V132-V137 matrix-integrity chain; waiting for external evidence

Artifacts:

- `docs/runs/v126_layer_metric_integrity_audit_20260630.json`
- `docs/runs/v127_learning_factory_evidence_ledger_metric_integrity_20260630.json`
- `docs/runs/v128_external_proof_dossier_metric_integrity_20260630.json`
- `docs/runs/v129_learning_factory_completion_audit_metric_integrity_20260630.json`
- `docs/runs/v130_external_evidence_collection_kit_metric_integrity_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v131_external_return_pipeline_metric_integrity_20260630/external_return_pipeline.json`

Final result:

- V126 status: `layer_metric_integrity_verified`.
- V127 status: `evidence_ledger_verified_external_validity_open`.
- V128 status: `core_proof_ready_external_admission_open`.
- V129 status: `core_synthetic_objective_verified_external_open`.
- V130 status: `external_evidence_collection_ready`.
- V131 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It hardens the layer-attribution claim itself.
- The audit recomputes the recorded layer-isolation metrics from raw records and
  finds zero aggregate diffs and zero per-run diffs.
- It verifies complete 96/96 paired denominators for proof-critical source/RAG,
  tools, adapter, selected, and repair/selection comparisons.
- The ledger, dossier, completion audit, external kit, inbox, and return
  pipeline now depend on this stricter metric-integrity gate.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 115: V132/V133/V134/V135/V136/V137 Proof Matrix-Integrity Chain

Status: reached as matrix-integrity-gated proof chain; superseded as the current outer chain by V138-V142; waiting for external evidence

Artifacts:

- `docs/runs/v132_proof_matrix_integrity_audit_20260630.json`
- `docs/runs/v133_learning_factory_evidence_ledger_matrix_integrity_20260630.json`
- `docs/runs/v134_external_proof_dossier_matrix_integrity_20260630.json`
- `docs/runs/v135_learning_factory_completion_audit_matrix_integrity_20260630.json`
- `docs/runs/v136_external_evidence_collection_kit_matrix_integrity_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v137_external_return_pipeline_matrix_integrity_20260630/external_return_pipeline.json`

Final result:

- V132 status: `matrix_integrity_verified`.
- V133 status: `evidence_ledger_verified_external_validity_open`.
- V134 status: `core_proof_ready_external_admission_open`.
- V135 status: `core_synthetic_objective_verified_external_open`.
- V136 status: `external_evidence_collection_ready`.
- V137 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It hardens the top-level proof matrix claim itself.
- The audit regenerates the recorded V69 matrix from raw run records and finds
  zero aggregate diffs and zero per-run diffs.
- It verifies no missing run inputs and no proof-critical weak-base,
  material-lift, production-clean, or weights-non-promotion issues.
- The ledger, dossier, completion audit, external kit, inbox, and return
  pipeline now depend on this stricter matrix-integrity gate.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 116: V138/V139/V140/V141/V142 Real-User GDP-Style Intake Chain

Status: reached as real-user task-quality and external-return chain; superseded as the current outer chain by V143-V147; waiting for external evidence

Artifacts:

- `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json`
- `docs/runs/v139_external_proof_dossier_real_user_gdp_style_intake_20260630.json`
- `docs/runs/v140_learning_factory_completion_audit_real_user_gdp_style_intake_20260630.json`
- `docs/runs/v141_external_evidence_collection_kit_real_user_gdp_style_intake_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v142_external_return_pipeline_real_user_gdp_style_intake_20260630/external_return_pipeline.json`

Final result:

- V138 status: `real_user_pipeline_not_ready`.
- V139 status: `core_proof_ready_external_admission_open`.
- V140 status: `core_synthetic_objective_verified_external_open`.
- V141 status: `external_evidence_collection_ready`.
- V142 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes a subtle false-positive hole in the real-user lane: a pack no longer
  gets credit merely for having held-out tasks.
- Every held-out task must now look like a GDP-style work sample before proof:
  action-oriented prompt, supported requested artifact, and itemized rubric.
- The current template is rejected with zero GDP-style ready held-out tasks,
  which is the desired behavior until real/anonymized user material arrives.
- The current completion, dossier, evidence kit, inbox, and return path now
  point at this stricter real-user admission boundary.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 117: V143/V144/V145/V146/V147 Layer-Contribution Decision Chain

Status: reached as layer-attribution and external-return chain; ultimately superseded as the current outer chain by V158-V162; waiting for external evidence

Artifacts:

- `docs/runs/v143_layer_contribution_decision_audit_20260630.json`
- `docs/runs/v144_external_proof_dossier_layer_contribution_decision_20260630.json`
- `docs/runs/v145_learning_factory_completion_audit_layer_contribution_decision_20260630.json`
- `docs/runs/v146_external_evidence_collection_kit_layer_contribution_decision_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v147_external_return_pipeline_layer_contribution_decision_20260630/external_return_pipeline.json`

Final result:

- V143 status: `layer_contribution_decision_verified`.
- V144 status: `core_proof_ready_external_admission_open`.
- V145 status: `core_synthetic_objective_verified_external_open`.
- V146 status: `external_evidence_collection_ready`.
- V147 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It turns "the layers helped" into an explicit admission decision.
- It admits source/RAG, tools/execution, repair, final selection, and
  conditional LoRA/weights as separate measured layers over 96 cases with
  complete paired denominators.
- Repair is now separated from selection: 96/96 paired unrepaired-baseline
  comparisons, +0.184 mean delta, 45 positive cases, and 1 negative case.
- Selection is admitted through V120 integrity and V163 bounded policy rather
  than a score-only selected-output claim.
- It preserves the weights boundary: the refreshed V143 gate now requires V158
  selective routing and V193 production-vs-shadow provenance before weights
  count as an isolated layer, recording 3 production adapter selections, 96
  shadow adapter measurements, 3 same-surface wins, 9 adapter artifact
  identities, and no global promotion.
- The completion audit is now stricter: 12/12 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 118: V148/V149/V150/V151/V152 GDP-Style Layer-Coverage Chain

Status: reached as GDP-style slice-attribution and external-return chain; superseded as the current outer chain by V158-V162; waiting for external evidence

Artifacts:

- `docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json`
- `docs/runs/v149_external_proof_dossier_gdp_style_layer_coverage_20260630.json`
- `docs/runs/v150_learning_factory_completion_audit_gdp_style_layer_coverage_20260630.json`
- `docs/runs/v151_external_evidence_collection_kit_gdp_style_layer_coverage_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v152_external_return_pipeline_gdp_style_layer_coverage_20260630/external_return_pipeline.json`

Final result:

- V148 status: `gdp_style_layer_coverage_verified`.
- V149 status: `core_proof_ready_external_admission_open`.
- V150 status: `core_synthetic_objective_verified_external_open`.
- V151 status: `external_evidence_collection_ready`.
- V152 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It prevents a denominator overclaim: the 24 GDP-style non-tool cases and 72
  tool-contract seed cases are now reported separately.
- On the GDP-style slice, source/RAG mean delta is +0.241, repair mean delta is
  +0.123 against unrepaired baselines, finishing/selection mean delta is
  +0.291, tool/execution routes are selected on 16/24 cases, and bounded
  selected-vs-base lift is +0.645 with selected outputs clean on 24/24 cases.
- LoRA/weights are measured and gated on the GDP-style slice, while the stronger
  adapter-only positive signal is explicitly attributed to the separate
  tool-contract seed slice.
- The completion audit is now stricter: 13/13 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 119: V153/V154/V155/V156/V157 Active-Gap Self-Learning Chain

Status: reached as active-gap and external-return chain; superseded as the current outer chain by V158-V162; waiting for external evidence

Artifacts:

- `docs/runs/v153_active_gap_self_learning_audit_20260630.json`
- `docs/runs/v154_external_proof_dossier_active_gap_20260630.json`
- `docs/runs/v155_learning_factory_completion_audit_active_gap_20260630.json`
- `docs/runs/v156_external_evidence_collection_kit_active_gap_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v157_external_return_pipeline_active_gap_20260630/external_return_pipeline.json`

Final result:

- V153 status: `active_gap_learning_verified`.
- V154 status: `core_proof_ready_external_admission_open`.
- V155 status: `core_synthetic_objective_verified_external_open`.
- V156 status: `external_evidence_collection_ready`.
- V157 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It turns "the system knows when it does not know enough" into a measurable
  behavior rather than a slogan.
- Across 8 active-gap cases and 6 domains, shallow/base answering scores 0.300
  overall and 0.067 on underspecified tasks, while the learned specialist
  question policy scores 1.000.
- It catches both false negatives and false positives: 6/6 underspecified tasks
  trigger specialist questions, and 2/2 sufficient-context controls do not
  over-ask.
- The completion audit is now stricter: 14/14 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It is policy/playbook learning evidence, not weights-only internalization.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 120: V158/V159/V160/V161/V162 Weights-Routing Chain

Status: reached as weights-routing and external-return chain; superseded as the current outer chain by V163-V167; waiting for external evidence

Artifacts:

- `docs/runs/v158_weights_routing_decision_audit_20260630.json`
- `docs/runs/v159_external_proof_dossier_weights_routing_20260630.json`
- `docs/runs/v160_learning_factory_completion_audit_weights_routing_20260630.json`
- `docs/runs/v161_external_evidence_collection_kit_weights_routing_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v162_external_return_pipeline_weights_routing_20260630/external_return_pipeline.json`

Final result:

- V158 status: `weights_routing_decision_verified`.
- V159 status: `core_proof_ready_external_admission_open`.
- V160 status: `core_synthetic_objective_verified_external_open`.
- V161 status: `external_evidence_collection_ready`.
- V162 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It turns the weights/LoRA lane from "measured but not promoted" into a
  routing decision a user can understand.
- On the 24 GDP-style non-tool cases, the factory selects 3 adapter-backed
  leaves, and all 3 beat their same-surface non-adapter counterparts.
- It keeps the aggregate GDP-style LoRA result non-promoted:
  adapter-only mean delta is -0.008 and adapter-selected mean delta is -0.005.
- It keeps the stronger adapter-only signal separated on the 72 tool-contract
  seed cases: +0.151, not counted as GDP-style non-tool proof.
- The completion audit is now stricter: 15/15 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It does not turn LoRA into a globally promoted route.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 121: V163/V164/V165/V166/V167 Bounded Selection-Policy Chain

Status: reached as selection-policy and external-return chain; superseded as the current outer chain by V168-V172; waiting for external evidence

Artifacts:

- `docs/runs/v163_selection_policy_audit_20260630.json`
- `docs/runs/v164_external_proof_dossier_selection_policy_20260630.json`
- `docs/runs/v165_learning_factory_completion_audit_selection_policy_20260630.json`
- `docs/runs/v166_external_evidence_collection_kit_selection_policy_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v167_external_return_pipeline_selection_policy_20260630/external_return_pipeline.json`

Final result:

- V163 status: `selection_policy_verified`.
- V164 status: `core_proof_ready_external_admission_open`.
- V165 status: `core_synthetic_objective_verified_external_open`.
- V166 status: `external_evidence_collection_ready`.
- V167 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It directly answers the critique that the selected factory win could be
  cherry-picked after seeing scores.
- Across 96/96 records, materialized selected wrappers follow strict-pass,
  clean, then score ranking, and top-level user selection follows fixed lane
  order.
- It reports, but does not fail on, 8 older records where the optional
  `production_selected` alias is absent and fixed lane order falls back to
  `full_selected`.
- The completion audit is now stricter: 16/16 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It does not add new domain capability; it removes an important proof
  ambiguity.
- It does not supply external evidence.
- It does not prove real/anonymized user material or complete blind review.

## Milestone 122: V168/V169/V170/V171/V172 Playbook-Induction Chain

Status: reached as playbook-induction and external-return chain; superseded as the current outer chain by V173-V177; waiting for external evidence

Artifacts:

- `docs/runs/v168_playbook_induction_audit_20260630.json`
- `docs/runs/v169_external_proof_dossier_playbook_induction_20260630.json`
- `docs/runs/v170_learning_factory_completion_audit_playbook_induction_20260630.json`
- `docs/runs/v171_external_evidence_collection_kit_playbook_induction_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v172_external_return_pipeline_playbook_induction_20260630/external_return_pipeline.json`

Final result:

- V168 status: `playbook_induction_verified`.
- V169 status: `core_proof_ready_external_admission_open`.
- V170 status: `core_synthetic_objective_verified_external_open`.
- V171 status: `external_evidence_collection_ready`.
- V172 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It answers a sharper self-learning critique: V153 showed the system can ask
  expert questions, but V168 shows it can induce the question playbook from
  domain training examples instead of relying only on static hand-authored
  playbooks.
- Across six domains and 12 probes, learned playbooks score 1.000 versus a
  0.367 base, ask correctly on 6/6 underspecified probes, and do not over-ask
  on 6/6 sufficient-context controls.
- Held-out tasks are used only for scoring relevance, not for induction.
- Held-out requirement-type alignment is 0.978 mean / 0.870 minimum.
- The completion audit is now stricter: 17/17 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model run.
- It is not weights-only internalization.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 123: V173/V174/V175/V176/V177 Playbook-Activation Chain

Status: reached as playbook-activation and external-return chain; superseded first by V178-V182, then by V183-V187, and now by V188-V192; waiting for external evidence

Artifacts:

- `docs/runs/v173_playbook_activation_audit_20260630.json`
- `docs/runs/v174_external_proof_dossier_playbook_activation_20260630.json`
- `docs/runs/v175_learning_factory_completion_audit_playbook_activation_20260630.json`
- `docs/runs/v176_external_evidence_collection_kit_playbook_activation_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v177_external_return_pipeline_playbook_activation_20260630/external_return_pipeline.json`

Final result:

- V173 status: `playbook_activation_verified`.
- V174 status: `core_proof_ready_external_admission_open`.
- V175 status: `core_synthetic_objective_verified_external_open`.
- V176 status: `external_evidence_collection_ready`.
- V177 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It answers the sharper product critique: inducing a playbook is not enough if
  the user-facing path never uses it.
- Across six learned domains, the ordinary engine/API path registers 6/6
  induced playbooks, asks learned specialist questions on 6/6 underspecified
  probes, and does not over-ask on 6/6 sufficient-context controls.
- It makes the "self-learn what to ask first" capability visible through
  `Engine.learn_knowledge_gap_playbook -> Engine.diagnose_knowledge_gap` and
  `POST /knowledge-gap/playbooks -> POST /knowledge-gap`.
- The completion audit is now stricter: 18/18 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model-weight run.
- It does not prove persistent playbook storage across process restarts.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 124: V178/V179/V180/V181/V182 Playbook-Persistence Chain

Status: reached as playbook-persistence chain; superseded by V183-V187 and now by V188-V192; waiting for external evidence

Artifacts:

- `docs/runs/v178_playbook_persistence_audit_20260630.json`
- `docs/runs/v179_external_proof_dossier_playbook_persistence_20260630.json`
- `docs/runs/v180_learning_factory_completion_audit_playbook_persistence_20260630.json`
- `docs/runs/v181_external_evidence_collection_kit_playbook_persistence_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v182_external_return_pipeline_playbook_persistence_20260630/external_return_pipeline.json`

Final result:

- V178 status: `playbook_persistence_verified`.
- V179 status: `core_proof_ready_external_admission_open`.
- V180 status: `core_synthetic_objective_verified_external_open`.
- V181 status: `external_evidence_collection_ready`.
- V182 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes the next self-learning loophole: a learned question policy is not
  product learning if it disappears after restart.
- Across six learned domains, 6/6 playbooks persist to SQLite, 6/6 reload into a
  fresh engine, 6/6 underspecified probes still ask learned specialist
  questions after restart, and 6/6 sufficient-context controls still do not
  over-ask.
- It moves the learned active-gap layer from in-memory activation to durable
  product state.
- The completion audit is now stricter: 19/19 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model-weight run.
- It is still policy/playbook persistence, not LoRA/weights internalization.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 125: V183/V184/V185/V186/V187 Unified Learning-Surface Chain

Status: reached as unified learning-surface chain; superseded by V188-V192 answer-guard chain; waiting for external evidence

Artifacts:

- `docs/runs/v183_unified_learning_surface_audit_20260630.json`
- `docs/runs/v184_external_proof_dossier_unified_learning_surface_20260630.json`
- `docs/runs/v185_learning_factory_completion_audit_unified_learning_surface_20260630.json`
- `docs/runs/v186_external_evidence_collection_kit_unified_learning_surface_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v187_external_return_pipeline_unified_learning_surface_20260630/external_return_pipeline.json`

Final result:

- V183 status: `unified_learning_surface_verified`.
- V184 status: `core_proof_ready_external_admission_open`.
- V185 status: `core_synthetic_objective_verified_external_open`.
- V186 status: `external_evidence_collection_ready`.
- V187 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes the next product loophole: a nontechnical user should not need a
  special playbook endpoint to teach the system what context to ask for.
- Across six learned domains, 6/6 normal learn-content payloads route to the
  `knowledge_gap_playbook` lane, 6/6 underspecified probes ask learned
  specialist questions, and 6/6 sufficient-context controls do not over-ask.
- It makes the "learn what to ask first" capability part of the ordinary
  `Engine.learn` / `POST /packs/{pack_id}/learn-content` surface, then activates
  it through the ordinary `Engine.diagnose_knowledge_gap` / `POST /knowledge-gap`
  path.
- At that point, the completion audit was stricter: 20/20 core synthetic requirements passed
  and 0/2 external requirements passed.

Why it is not special:

- It is not a new model-weight run.
- It is still policy/playbook learning, not LoRA/weights internalization.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 126: V188/V189/V190/V191/V192 Active-Gap Answer-Guard Chain

Status: reached as answer-guard chain; superseded by V193-V197 weights-selection-provenance chain; waiting for external evidence

Artifacts:

- `docs/runs/v188_active_gap_answer_guard_audit_20260630.json`
- `docs/runs/v189_external_proof_dossier_answer_guard_20260630.json`
- `docs/runs/v190_learning_factory_completion_audit_answer_guard_20260630.json`
- `docs/runs/v191_external_evidence_collection_kit_answer_guard_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v192_external_return_pipeline_answer_guard_20260630/external_return_pipeline.json`

Final result:

- V188 status: `active_gap_answer_guard_verified`.
- V189 status: `core_proof_ready_external_admission_open`.
- V190 status: `core_synthetic_objective_verified_external_open`.
- V191 status: `external_evidence_collection_ready`.
- V192 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes the next user-facing loophole: learning what to ask is not enough if
  the answer path still bluffs before missing context is supplied.
- Across six learned domains, 6/6 normal learn-content payloads route both the
  active-gap playbook and source/RAG content, 6/6 underspecified requests ask
  before answering, 6/6 sufficient-context requests proceed to an answer, and
  6/6 answers are source-grounded.
- It makes the "I know when I do not know enough" behavior part of
  `Engine.answer_with_knowledge_gap_guard` / `POST /knowledge-gap/answer`, not
  only `Engine.diagnose_knowledge_gap` / `POST /knowledge-gap`.
- The completion audit is now stricter: 21/21 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is not a new model-weight run.
- It is still policy/playbook plus source/RAG answer routing, not LoRA/weights
  internalization.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 127: V193/V194/V195/V196/V197 Weights-Selection-Provenance Chain

Status: reached as weights-provenance chain; superseded by V198-V202 specialist-interview chain; waiting for external evidence

Artifacts:

- `docs/runs/v193_weights_selection_provenance_audit_20260630.json`
- `docs/runs/v194_external_proof_dossier_weights_provenance_20260630.json`
- `docs/runs/v195_learning_factory_completion_audit_weights_provenance_20260630.json`
- `docs/runs/v196_external_evidence_collection_kit_weights_provenance_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v197_external_return_pipeline_weights_provenance_20260630/external_return_pipeline.json`

Final result:

- V193 status: `weights_selection_provenance_verified`.
- V194 status: `core_proof_ready_external_admission_open`.
- V195 status: `core_synthetic_objective_verified_external_open`.
- V196 status: `external_evidence_collection_ready`.
- V197 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes a subtle attribution loophole: shadow adapter-selected records are
  useful counterfactual evidence, but they are not the same as adapter-backed
  production selections seen by a user.
- Across 9 runs and 96 cases, V193 recomputes selected-leaf counts from raw
  records: 3 production adapter selections, 96 shadow adapter-selected records,
  3/3 same-surface wins for production adapter selections, zero count
  mismatches, zero replayable-artifact issues, 9 hash-recorded adapter artifact
  identities, minimum adapter model size 9,115,400 bytes, and no global weights
  promotion.
- It makes the weights story sharper: weights were exercised, sometimes useful,
  selectively routed in a few production cases, and explicitly not globally
  promoted.
- The completion audit is now stricter: 22/22 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It does not add a new LoRA recipe or improve the adapter itself.
- It is an attribution/provenance hardening step, not external validation.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 128: V198/V199/V200/V201/V202 Specialist-Interview Chain

Status: reached as specialist-interview and external-return chain; superseded by V203-V207 interview-context-learning chain; waiting for external evidence

Artifacts:

- `docs/runs/v198_specialist_interview_audit_20260630.json`
- `docs/runs/v199_external_proof_dossier_specialist_interview_20260630.json`
- `docs/runs/v200_learning_factory_completion_audit_specialist_interview_20260630.json`
- `docs/runs/v201_external_evidence_collection_kit_specialist_interview_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v202_external_return_pipeline_specialist_interview_20260630/external_return_pipeline.json`

Final result:

- V198 status: `specialist_interview_verified`.
- V199 status: `core_proof_ready_external_admission_open`.
- V200 status: `core_synthetic_objective_verified_external_open`.
- V201 status: `external_evidence_collection_ready`.
- V202 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It answers the user-point-of-view critique: a learning factory should not
  answer "suggest a better computer" by scraping a few best-of lists; it should
  learn the intake questions a specialist would ask.
- Across 7 learned domains, including a learned computer-recommendation domain,
  V198 verifies 7/7 normal learn-content routes, 7/7 first specialist
  interviews, 7/7 generic retrieval/list baselines rejected, 7/7 answers only
  after learned slots are supplied, and 7/7 interview reuse cases on
  paraphrased future requests.
- The computer recommendation case hits 6 expected specialist terms, including
  workload, budget/region, portability/battery, software ecosystem, GPU/RAM,
  and storage.
- The completion audit is now stricter: 23/23 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is still policy/playbook learning plus source/RAG answering, not
  LoRA/weights internalization.
- It is not live shopping advice or proof of current product-list quality.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 129: V203/V204/V205/V206/V207 Interview-Context Learning Chain

Status: reached as current interview-context-learning and external-return chain; waiting for external evidence

Artifacts:

- `docs/runs/v203_interview_context_learning_audit_20260630.json`
- `docs/runs/v204_external_proof_dossier_interview_context_20260630.json`
- `docs/runs/v205_learning_factory_completion_audit_interview_context_20260630.json`
- `docs/runs/v206_external_evidence_collection_kit_interview_context_20260630/external_evidence_collection_kit_audit.json`
- `docs/runs/v207_external_return_pipeline_interview_context_20260630/external_return_pipeline.json`

Final result:

- V203 status: `interview_context_learning_verified`.
- V204 status: `core_proof_ready_external_admission_open`.
- V205 status: `core_synthetic_objective_verified_external_open`.
- V206 status: `external_evidence_collection_ready`.
- V207 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It closes the user-point-of-view gap between "the system asks better
  questions" and "the system learned from my answers."
- Across 7 learned domains, V203 verifies 7/7 first underspecified requests ask
  before answering, 7/7 interview answer contexts are learned, 7/7 later
  underspecified requests answer from learned context, and 7/7 restart checks
  still answer from reloaded context.
- The computer-recommendation case is present, so the "suggest a better
  computer" workflow now proves specialist intake plus durable reuse instead of
  generic web-list retrieval.
- The completion audit is now stricter: 24/24 core synthetic requirements pass
  and 0/2 external requirements pass.

Why it is not special:

- It is durable context/RAG plus active-gap policy learning, not weights-only
  internalization.
- It is not live shopping advice or proof of current product-list quality.
- It is still synthetic-domain evidence, not admitted real-user proof.
- It does not supply completed blind human/domain-expert review.

## Milestone 130: V208 Hardened Real-User Pack Intake Gate

Status: reached as external-admission hardening; waiting for real/anonymized user material and blind review

Artifacts:

- `docs/runs/v208_real_user_pack_intake_hardened_template_audit_20260630.json`
- `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.json`
- `docs/runs/v204_external_proof_dossier_interview_context_20260630.json`
- `docs/runs/v205_learning_factory_completion_audit_interview_context_20260630.json`
- `docs/runs/v207_external_return_pipeline_interview_context_20260630/external_return_pipeline.json`

Final result:

- V208 status: `real_user_pack_not_ready`.
- V204 status after refresh: `core_proof_ready_external_admission_open`.
- V205 status after refresh: `core_synthetic_objective_verified_external_open`.
- V207 status after refresh: `external_return_pipeline_waiting`.
- Goal complete: false.
- Real-user source-depth gate: at least 40 words per text source, at least 100
  total text-source words, and no near-duplicate source files.

Why it is special:

- It makes the remaining real-user-material gate harder to spoof.
- The intake audit now rejects template/demo identities, missing source-origin
  attestation, short or duplicate source files, US and Brazil-style raw
  identifier patterns, exact prompt/title overlap, and near-duplicate
  training/held-out overlap.
- The current template correctly fails as non-evidence, while the external
  dossier and completion audit remain coherent and non-overclaiming.

Why it is not special:

- It does not provide real/anonymized user material.
- It does not provide completed blind human/domain-expert review.
- It is a gate hardening step, not a new capability lift over the 96-case proof
  matrix.

## Milestone 131: V209/V210/V211/V212/V213 User-Perspective Learning Loop

Status: reached as current user-perspective core proof; waiting for external evidence

Artifacts:

- `docs/runs/v209_user_perspective_learning_loop_audit_20260701.json`
- `docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`
- `docs/runs/v212_external_evidence_collection_kit_user_perspective_loop_20260701/external_evidence_collection_kit_audit.json`
- `docs/runs/v213_external_return_pipeline_user_perspective_loop_20260701/external_return_pipeline.json`

Final result:

- V209 status: `user_perspective_learning_loop_verified`.
- V210 status: `core_proof_ready_external_admission_open`.
- V211 status: `core_synthetic_objective_verified_external_open`.
- V212 status: `external_evidence_collection_ready`.
- V213 status: `external_return_pipeline_waiting`.
- Goal complete: false.

Why it is special:

- It makes the learning factory behavior legible from a nontechnical user's
  point of view instead of only from benchmark metrics.
- Across 7 learned domains, the system exposes a learning plan before
  answering, 7/7 first plans require missing user/specialist context, 7/7 first
  answer attempts ask before answering, 7/7 interview answers become learned
  context, 7/7 later plans are answerable from that context, and 7/7 later
  answers are grounded in learned context.
- It explicitly catches the critique that source/RAG alone is not
  self-learning: first plans still require the user/specialist context before
  answering, while 3/3 executable domains mark tools as required and LoRA/weights
  stay gated.
- The completion audit is now stricter: 26/26 core synthetic requirements pass
  and 0/3 external requirements pass.

Why it is not special:

- It is still synthetic/local evidence.
- It does not supply real/anonymized user material.
- It does not supply completed blind human/domain-expert review.
- It does not globally promote LoRA/weights.

## Milestone 132: V214/V215/V216/V219/V220 User-Loop External Review Path

Status: reached as supplemental external-review readiness; waiting for returned reviewers and real/anonymized evidence

Artifacts:

- `docs/runs/v214_user_perspective_review_packet_20260701/user_perspective_review_packet_audit.json`
- `docs/runs/v215_user_perspective_review_readiness_audit_20260701.json`
- `docs/runs/v216_user_perspective_reviewer_form_20260701/external_reviewer_form_audit.json`
- `docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json`
- `docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/external_return_pipeline.json`

Final result:

- V214 status: `user_perspective_review_packet_built`.
- V215 status: `blind_review_ready`.
- V216 status: `external_reviewer_form_ready`.
- V219 status: `external_evidence_collection_ready`.
- V220 status: `external_return_pipeline_waiting`.
- V211 status after refresh: `26/26` core synthetic requirements and `0/3`
  external gates.
- Goal complete: false.

Why it is special:

- It makes the V209 user-loop behavior externally judgeable instead of only
  internally audited.
- The public review bundle is key-free and compares generic shortcut answers
  against the factory plan/ask/learn-context/reuse loop.
- The evidence kit now tells reviewers how to send the supplemental user-loop
  review without exposing the hidden answer key, using its own reviewer manifest
  and reviewer IDs distinct from the standard review track.
- The return path now refuses final admission unless standard blind review,
  supplemental user-loop interaction review, and real/anonymized same-pack proof
  all pass.

Why it is not special:

- It has not collected completed standard or user-loop reviewer rows yet.
- It does not supply real/anonymized user material.
- It is evidence packaging and admission hardening, not a new model-capability
  lift.

## Milestone 133: V221 External Return False-Positive Audit

Status: reached as return-path false-positive hardening; external proof still open

Artifacts:

- `docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json`
- `docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.md`

Final result:

- V221 status: `external_return_false_positive_audit_passed`.
- Goal complete: false.

Why it is special:

- It replays the V220 return path with no evidence, each single gate, two-gate
  partial combinations, and an all-three positive-control fixture.
- Every partial return is received but not admitted, with the remaining open
  gate visible.
- Swapped standard/user-loop reviewer rows are not admitted as the wrong review
  type, and answer-key leakage fails the return path instead of becoming proof.
- The standard artifact-quality review and supplemental user-loop review now
  require distinct reviewer IDs; reusing the same reviewers across both tracks
  fails closed.
- Bare reviewer choices without 30+ character per-item rationale notes are
  received but not admitted as completed blind review evidence.
- A global review win that hides any held-out item where reviewers prefer the
  base response is received but not admitted.
- The all-three positive control proves the gate mechanics, while the audit
  explicitly forbids treating that fixture as real external evidence.
- That positive-control fixture now also has to clear the stricter source-depth
  gate, so the mechanical admission scenario no longer relies on tiny or
  duplicated source notes.
- V211 now formally depends on these V221 return-path false-positive checks
  inside its completion-audit false-positive/leakage control.

Why it is not special:

- It does not collect real reviewers.
- It does not collect real/anonymized user material.
- It is a guard against false positives in the return machinery, not a new
  model-capability lift.

## Milestone 134: V211 Eval-Surface Completion Gate Refresh

Status: reached as completion-audit hardening; external proof still open

Artifacts:

- `docs/runs/v69_eval_surface_coverage_audit_20260630.json`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`

Final result:

- V69 status: `eval_surface_coverage_verified`.
- V211 status: `core_synthetic_objective_verified_external_open`.
- Goal complete: false.

Why it is special:

- Weak-base and material-lift completion now directly depend on eval-surface
  coverage instead of only aggregate matrix scores.
- The audit requires 96/96 selected outputs to pass validator coverage and
  96/96 base outputs to show substantive failures, with at least 8 selected
  checks per case and 12+ selected checks on average.
- The current artifact exceeds those thresholds: minimum selected checks are
  11, mean selected checks are 17.667, and 88/96 cases cover executable or
  tool-contract surfaces.
- This makes the current proof harder to criticize as score-only, artifact-only,
  or validator-thin.

Why it is not special:

- It does not add real/anonymized user material.
- It does not collect completed human/domain review.
- It hardens the admission logic for the existing synthetic proof; it is not a
  new external-validity result.

## Milestone 135: V222 Evaluator Calibration Audit

Status: reached as false-positive/false-negative calibration hardening; external proof still open

Artifacts:

- `docs/runs/v222_evaluator_calibration_audit_20260701.json`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`

Final result:

- V222 status: `evaluator_calibration_passed`.
- Positive controls: 288/288 benign controls still pass.
- Negative controls: 328/328 harmful controls are rejected.
- V211 status: `core_synthetic_objective_verified_external_open`.
- Goal complete: false.

Why it is special:

- It directly answers the false-negative side of the evaluator critique:
  harmless whitespace, blank-line, footer, pretty-JSON, reordered-JSON, and
  numeric-equivalent JSON perturbations do not break valid selected outputs.
- It keeps the false-positive side in the same artifact: dropped artifacts,
  removed required facts, forbidden/meta injections, corrupted executable
  blocks, invalid tool JSON, wrong tools, and wrong numeric/schema inputs are
  rejected.
- V211 now makes evaluator calibration a core requirement, increasing the
  completion gate from 25/25 to 26/26.

Why it is not special:

- The controls are still deterministic and local.
- It does not add real/anonymized user material.
- It does not replace blind human/domain review.

## Milestone 136: V223 GDP-Style Diversity Audit

Status: reached as GDP-style template-overfit hardening; external proof still open

Artifacts:

- `docs/runs/v223_gdp_style_diversity_audit_20260701.json`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`

Final result:

- V223 status: `gdp_style_diversity_verified`.
- GDP-style non-tool cases: 24.
- Families: 6 families with 4 cases each.
- Duplicate prompt/rubric groups: 0.
- High-similarity prompt/rubric pairs: 0 across 36 same-family and 240
  cross-family comparisons.
- V211 status: `27/27` core synthetic requirements and `0/3` external
  requirements.
- Goal complete: false.

Why it is special:

- It answers a direct overfit critique: the held-out GDP-style set is not just
  repeated prompt or rubric templates.
- It makes GDP-style case diversity a formal completion requirement.
- It separates this local/synthetic diversity claim from external validity.

Why it is not special:

- It is lexical and structural, not a full semantic independence proof.
- It does not add real/anonymized user material.
- It does not replace blind human/domain review.

## Milestone 137: V224 Adversarial Critique Readiness Audit

Status: reached as critique-surface hardening; external proof still open

Artifacts:

- `docs/runs/v224_adversarial_critique_readiness_audit_20260701.json`
- `docs/runs/v224_adversarial_critique_readiness_audit_20260701.md`

Final result:

- V224 status: `adversarial_critique_readiness_verified`.
- Critiques mapped: 11.
- Answered by evidence: 7.
- Bounded/not claimed: 1.
- Open external gates: 3.
- Unanswered high-severity critiques: 0.
- Goal complete: false.

Why it is special:

- It turns "how would people critique this?" into a machine-readable ledger.
- It prevents the proof packet from silently treating real-user material, blind
  human/domain review, or user-loop interaction review as solved.
- It makes the LoRA story safer: weights are measured, hash-backed, and
  selectively routed, but global weights promotion remains explicitly not
  claimed.

Why it is not special:

- It is a proof-boundary audit, not a new model-capability run.
- It does not add real/anonymized user material.
- It does not replace blind human/domain review or external interaction review.

## Milestone 138: V225 GDP-Style Semantic Coverage Audit

Status: reached as semantic anti-template hardening; external proof still open

Artifacts:

- `docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.json`
- `docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.md`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`

Final result:

- V225 status: `gdp_style_semantic_coverage_verified`.
- Non-tool GDP-style cases: 24.
- Specific work intents: 24.
- Specific intents per family: 4 across all six families.
- Workflow intents: 7.
- Reasoning modes: 11.
- Artifact roles: 7.
- Unclassified cases: 0.
- Duplicate semantic signature groups: 0.
- V211 status after V226 refresh: `29/29` core synthetic requirements and `0/3` external
  requirements.
- Goal complete: false.

Why it is special:

- It strengthens V223's lexical/structural anti-template result with a
  deterministic semantic-facet audit.
- It catches a sharper failure mode: cases can avoid duplicate wording while
  still being the same work intent in different clothes.
- V224 now uses V225 when answering the GDP-style template critique.

Why it is not special:

- It is still deterministic local classification, not human semantic review.
- It does not prove external representativeness.
- It does not add real/anonymized user material or blind human/domain review.

## Milestone 139: V226 Domain Balance Anti-Masking Audit

Status: reached as aggregate-masking hardening; external proof still open

Artifacts:

- `docs/runs/v226_domain_balance_audit_20260701.json`
- `docs/runs/v226_domain_balance_audit_20260701.md`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`
- `docs/runs/v224_adversarial_critique_readiness_audit_20260701.json`

Final result:

- V226 status: `domain_balance_verified`.
- Non-tool GDP-style domains/cases: 6 domains, 24 cases.
- Tool-contract seed cases accounted separately: 72.
- Non-tool selected wins/pass cases: 24/24.
- Minimum non-tool domain delta vs base: +0.515.
- Minimum non-tool case delta vs base: +0.440.
- Source/RAG lift positive in all 6 non-tool domains.
- Selected/repair lift positive in all 6 non-tool domains.
- Tool-selected non-tool routes: 16 cases across 4 domains.
- Adapter-selected production routes: 3 cases across 2 domains.
- V211 status: `29/29` core synthetic requirements and `0/3` external
  requirements.
- V224 status: 12 critiques, 8 answered by evidence, 1 bounded LoRA non-claim,
  3 open external gates, 0 unanswered.

Why it is special:

- It answers a sharp reviewer critique: the aggregate gain is not carried by one
  easy GDP-style domain or by the 72 induced tool-contract seed cases.
- It keeps LoRA/tool-contract evidence useful while preventing those seed cases
  from being mistaken for broad GDP-style domain proof.
- It upgrades the completion audit from aggregate lift to per-domain balance.

Why it is not special:

- It is still local/synthetic proof-matrix balance, not external
  representativeness.
- It does not add real/anonymized user material.
- It does not replace blind human/domain review or user-loop interaction review.

## Milestone 140: V227 External Gate Closure Readiness Audit

Status: reached as external-gate handoff hardening; external proof still open

Artifacts:

- `docs/runs/v227_external_gate_closure_readiness_audit_20260701.json`
- `docs/runs/v227_external_gate_closure_readiness_audit_20260701.md`
- `docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.json`
- `docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/external_return_pipeline.json`
- `docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.json`

Final result:

- V227 status: `external_gate_closure_readiness_verified`.
- External gates open in completion/dossier/kit/critique: 3.
- V219 collection-kit checks: 8/8.
- V220 waiting return-pipeline checks: 4/4.
- V221 return false-positive checks: 10/10.
- V221 scenarios covered: 12.
- Non-fixture scenario failures: 0.
- Scenario expectation failures: 0.
- Goal complete: false.

Why it is special:

- It proves the remaining external gates are actionable, not vague TODOs.
- It verifies the standard review, user-loop interaction review, and real-user
  pack paths are separated and key-free before evidence collection.
- It connects the readiness kit, return pipeline, and false-positive replay into
  one audit that forbids scaffold or fixture evidence from closing the goal.

Why it is not special:

- It is not external evidence.
- It does not add real/anonymized user material.
- It does not replace completed blind human/domain review or user-loop
  interaction review.

## Milestone 141: V228 Current Claim Boundary Audit

Status: reached as paper/doc claim-boundary hardening; external proof still open

Artifacts:

- `docs/runs/v228_current_claim_boundary_audit_20260701.json`
- `docs/runs/v228_current_claim_boundary_audit_20260701.md`
- `docs/paper_draft_revised_20260627.md`

Final result:

- V228 status: `current_claim_boundary_verified`.
- V211 core synthetic/local proof: 9 runs, 96 cases, base mean 0.342, selected
  mean 1.000, +0.658 selected lift, 96/96 selected wins, 96/96
  production-clean selected cases, and 30/30 core requirements.
- V211 external status: 0/3 external gates satisfied.
- V226 domain-balance status: all 6 non-tool GDP-style domains independently
  pass, with tool-contract seed cases kept separate.
- V227 external-gate readiness status: collection and return paths are
  actionable and false-positive guarded.
- Goal complete: false.

Why it is special:

- It updates the revised paper from older 24-case and 8-case GDPval-style
  narrative to the current V211/V226/V227/V230/V231/V232/V233/V234 proof
  boundary.
- It makes leaderboard-equivalence, external-complete, real-user-admitted,
  completed-review, and global LoRA/weights-promotion overclaims executable
  audit failures.
- It turns the user's "review carefully" concern into a repeatable guardrail
  across the active paper and top-level docs.

Why it is not special:

- It is not a new capability run.
- It is not external evidence.
- It does not add real/anonymized user material.
- It does not replace completed blind human/domain review or user-loop
  interaction review.

## Milestone 142: V229 Current Claim-Boundary Evidence Ledger

Status: reached as evidence-ledger hardening; external proof still open

Artifacts:

- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json`
- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.md`
- `docs/runs/v228_current_claim_boundary_audit_20260701.json`
- `docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.json`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`

Final result:

- V229 status: `evidence_ledger_verified_external_validity_open`.
- V229 goal complete: false.
- V229 core synthetic proof complete: true.
- New ledger check: `current_claim_boundary_and_docs_safe` passed.
- Refreshed V210 dossier uses V229 as its evidence ledger and remains
  `core_proof_ready_external_admission_open`.
- Refreshed V211 completion remains
  `core_synthetic_objective_verified_external_open` with 30/30 core
  requirements and 0/3 external requirements satisfied.

Why it is special:

- It moves V228 from a standalone claim-safety guard into the hash-recorded
  evidence ledger used by the live proof packet.
- It prevents the current packet from looking complete while relying only on
  the older V70 claim-boundary audit.
- It hardens the paper/doc overclaim boundary without changing the measured
  capability scores.

Why it is not special:

- It is not a new model run.
- It does not add real/anonymized user material.
- It does not complete blind human/domain review or user-loop interaction
  review.
- It is governance/proof-packaging hardening, not external validity.

## Milestone 143: V230 Weights Benefit Boundary Audit

Status: reached as weights-contribution boundary hardening; external proof still open

Artifacts:

- `docs/runs/v230_weights_benefit_boundary_audit_20260701.json`
- `docs/runs/v230_weights_benefit_boundary_audit_20260701.md`
- `docs/runs/v143_layer_contribution_decision_audit_20260630.json`
- `docs/runs/v158_weights_routing_decision_audit_20260630.json`
- `docs/runs/v193_weights_selection_provenance_audit_20260630.json`
- `docs/runs/v226_domain_balance_audit_20260701.json`

Final result:

- V230 status: `weights_benefit_boundary_verified`.
- Shadow adapter measurement cases: 96.
- Production adapter cases: 3.
- Same-surface adapter wins: 3.
- Non-tool adapter-only mean delta: -0.008.
- Tool-contract adapter-only mean delta: +0.151.
- Global weights promotion: false.
- V211 completion now requires V230 and remains 30/30 core requirements
  satisfied with 0/3 external requirements satisfied.

Why it is special:

- It answers exactly how much selected output came from LoRA/weights.
- It prevents shadow adapter measurements from being mistaken for production
  contribution.
- It quarantines the positive tool-contract weight signal from the broader
  GDP-style domain claim.
- It converts the weights story from "maybe useful" prose into an executable
  boundary.

Why it is not special:

- It is not a new adapter recipe or model run.
- It does not make LoRA globally promoted.
- It does not prove the model weights alone learned all GDP-style domains.
- It does not add external evidence.

## Milestone 144: V231 Contribution Budget Audit

Status: reached as non-additive layer-attribution hardening; external proof still open

Artifacts:

- `docs/runs/v231_contribution_budget_audit_20260701.json`
- `docs/runs/v231_contribution_budget_audit_20260701.md`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`
- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json`

Final result:

- V231 status: `contribution_budget_verified`.
- Budget type: `non_additive_layer_evidence_budget`.
- Matrix coverage: 9 runs, 96 cases.
- Selected lift over base: +0.658.
- Whole-matrix measured deltas: source/RAG +0.403, tools +0.510,
  repair +0.184, selection +0.106.
- Non-additive ratio sum: 1.828, which intentionally proves the layer readout
  is not a percentage pie chart.
- Weights remain sparse conditional evidence: 96 shadow adapter measurements,
  3 production same-surface adapter wins, and no global promotion.
- V211 completion now requires V231 and reaches 31/31 core requirements
  satisfied with 0/3 external requirements satisfied.

Why it is special:

- It answers the user's "how much came from weights, RAG, tools, repair, and
  selection?" question without lying about additivity.
- It turns layer attribution into a core gate rather than a narrative appendix.
- It makes the product view clearer: the learning factory improved through
  coordinated layers, not one magic LoRA or one RAG lookup.

Why it is not special:

- It is not a new model run.
- It is not causal Shapley attribution.
- It does not prove external validity.
- It does not change the weights boundary: LoRA/weights remain sparse and
  gated, not globally promoted.

## Milestone 145: V232 Domain Layer Budget Audit

Status: reached as per-domain layer-attribution hardening; external proof still open

Artifacts:

- `docs/runs/v232_domain_layer_budget_audit_20260701.json`
- `docs/runs/v232_domain_layer_budget_audit_20260701.md`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`
- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json`

Final result:

- V232 status: `domain_layer_budget_verified`.
- GDP-style non-tool coverage: 6 domains, 24 cases.
- Minimum selected delta vs base: +0.515.
- Minimum source/RAG delta: +0.131.
- Minimum finishing delta vs full: +0.209.
- Tool-selected domains/cases: 4 domains, 16 cases.
- Adapter-selected domains/cases: 2 domains, 3 cases.
- V211 completion now requires V232 and reaches 32/32 core requirements
  satisfied with 0/3 external requirements satisfied.

Why it is special:

- It moves layer attribution from whole-matrix to per-domain evidence.
- It blocks the critique that one easy GDP-style domain or broad LoRA usage
  explains the selected lift.
- It preserves the non-additive budget boundary while making it easier for a
  nontechnical user to see how each domain behaved.

Why it is not special:

- It is not a new model run.
- It is not external/user evidence.
- It does not claim tools or LoRA mattered equally in every domain.
- It does not turn the layer budget into causal Shapley attribution.

## Milestone 146: V233 Verified Flywheel Asset Audit

Status: reached as factory-flywheel hardening; external proof still open

Artifacts:

- `docs/runs/v233_verified_flywheel_asset_audit_20260701.json`
- `docs/runs/v233_verified_flywheel_asset_audit_20260701.md`
- `docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.json`
- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json`

Final result:

- V233 status: `verified_flywheel_assets_verified`.
- Verified outcome cases: 96.
- Verified asset classes: 7.
- Learning asset domains: 7.
- Adapter artifact hashes: 9.
- Production adapter cases: 3.
- Global weights promotion: false.
- V211 completion now requires V233 and reaches 33/33 core requirements
  satisfied with 0/3 external requirements satisfied.

Why it is special:

- It answers the critique that the proof is only a one-time demo instead of a
  learning factory.
- It shows verified synthetic/local outcomes connected to reusable evals,
  verifier controls, playbooks, learned context, product routing, and gated
  adapter assets.
- It preserves the verification boundary: inference-time experience only
  counts when attached to verifier, split, persistence, and promotion gates.

Why it is not special:

- It is not a new model run.
- It is not external deployment telemetry.
- It does not admit real/anonymized user material or human/domain review.
- It does not claim self-reward is enough without verifiers.

## Milestone 147: V234 External Admission Contract Audit

Status: reached as external-admission contract hardening; external proof still open

Artifacts:

- `docs/runs/v234_external_admission_contract_audit_20260701.json`
- `docs/runs/v234_external_admission_contract_audit_20260701.md`
- `docs/runs/v227_external_gate_closure_readiness_audit_20260701.json`
- `docs/runs/v228_current_claim_boundary_audit_20260701.json`
- `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json`

Final result:

- V234 status: `external_admission_contract_verified`.
- Open external gates: 3.
- Required return groups: standard blind review, user-loop interaction review,
  and real/anonymized same-pack proof.
- Receipt missing count: 3.
- Blocking issue count: 0.
- Goal evidence complete candidate: false.
- The current state remains 33/33 core synthetic requirements satisfied and
  0/3 external requirements satisfied.

Why it is special:

- It makes the final external acceptance contract machine-checkable instead of
  relying on narrative instructions.
- It binds the user-facing proof packet to exactly three returned-evidence
  groups and keeps empty, partial, swapped, leaked, shared-reviewer,
  rationale-free, and item-base-favored returns non-admitted.
- It clarifies the product promise for a nontechnical user: the system can say
  what it still needs before claiming external proof.

Why it is not special:

- It is not a new model run.
- It is not returned external evidence.
- It does not improve the 96-case selected lift.
- It does not close blind review, user-loop review, or real/anonymized user
  material gates.

## Current Frontier

The factory has moved past "can it make files?", past a one-domain demo, into a complete synthetic production-clean proof matrix plus executable proof and breadth audits: 9 authoritative runs, 96 held-out/seed cases, 7 unique domain families, 6 non-tool families, DOCX/PDF/XLSX artifact coverage, 5 source modalities, 88 executable cases, 4 spreadsheet-execution cases, 96/96 user-selected wins vs base, 96/96 production-clean cases, and 9/9 proof-audit checks. It now shows architect constrained completion, production-quality executable SQL repair in analytics after a split-clean rerun, executable extraction in member benefits and adversarial scanned/OCR field operations, strict production selection in one open-ended behavior/style domain, exact finance workbook row validation, and induced-guard tool-contract execution learned from training examples. It also shows policy/constraint extraction that survives benefits wording perturbations, unseen section headings, a longer noisy manual, a second non-benefits domain, embedded PDF source ingestion, scanned/OCR source ingestion, adversarial scanned/OCR source ingestion, independent pairwise semantic corroboration, stricter weights/validator attribution, behavior/style probing, leakage-controlled style-pack generation, verified adapter rejection, manual-audit-driven conflict hardening, verifier-driven constrained repair, strict-aware selection, V120 selector-integrity admission over 96/96 selected records, V163 bounded selection-policy admission over 96/96 records, V168 training-example playbook induction across six domains, V173 product-path activation of induced playbooks across six domains, V178 persistence/reload of induced playbooks across engine restart, V183 normal learn-content surface admission for active-gap playbook learning across six domains, V188 guarded answer-path admission across six domains, V193 weights selection-provenance admission separating 3 production adapter selections from 96 shadow adapter-selected records with hash-recorded, size-gated adapter artifacts, V198 specialist-interview admission across 7 learned domains with generic list/retrieval baseline rejection and reuse on paraphrase, V203 durable interview-context admission across 7 learned domains with later-answer and restart reuse, V209 user-perspective learning-plan admission across 7 learned domains, V214-V216 key-free blind external review readiness for that user-loop behavior, V208 hardened real-user pack intake against spoofed/template external material, V126 layer metric-integrity admission with complete 96/96 paired denominators and zero recomputation diffs, V132 proof matrix-integrity admission with zero aggregate/per-run regeneration diffs and no proof-critical matrix issues, V143 layer-contribution decision admission over source/RAG, tools, repair, bounded selection, and conditional LoRA/weights, V148 GDP-style slice attribution separating 24 GDP-style non-tool cases from 72 tool-contract seed cases, V226 per-domain balance showing all 6 non-tool GDP-style domains independently pass with minimum domain delta +0.515 while keeping tool-contract cases separate, V231 non-additive contribution budgeting over source/RAG, tools, repair, selection, and sparse conditional LoRA/weights, V232 per-domain layer budgeting over all six GDP-style non-tool domains, V233 verified flywheel-asset auditing over reusable evals, verifier controls, playbooks, learned context, product routing, and gated adapter assets, V234 external admission-contract auditing over the three required non-admitted return groups, V153 active-gap self-learning over 8 cases and 6 domains, V158 selective weights routing over GDP-style adapter-backed selected leaves, executable cross-domain attribution, machine-checked split hygiene, stripped/poisoned provenance checks for extracted decision rows, per-case layer isolation, explicit claim boundaries, integrated goal-status accounting, a V81 six-domain previewed artifact-backed key-free blind-review public bundle/scorer plus V114 hardened consensus gate and human-attestation guard, a real-user pack intake template/audit that rejects synthetic or placeholder packs, V138 real-user GDP-style held-out task gating, a same-pack real-user proof admission audit, an external-validity status audit that keeps the final goal open, V211 requirement-by-requirement completion audit, V210/V219/V220 current external chain refresh, V227 external-gate closure readiness over the key-free kit, waiting return pipeline, false-positive replay, and V234 admission contract, V228 current paper/doc claim-boundary verification, V229 hash-recorded evidence-ledger admission of that current claim boundary plus V231/V232/V233 budgets, flywheel assets, and V234 admission contract, V70 weights contribution accounting, V99 replayable and size-gated weights-lane admission, V70 evaluator falsification, V222 evaluator calibration, V223 GDP-style diversity screening, V224 adversarial critique-readiness mapping, V225 semantic-intent coverage screening, V70 split-contamination screening, V50 returned-evidence intake automation, V52 key-free reviewer form readiness, V53 real-user pack builder/preflight readiness, V70 cross-domain negative-control hardening, V55 wrong-source dependency hardening, V57 open-ended source mutation hardening, V59 small actual wrong-source generation probing, V61 expanded actual wrong-source generation control, V70 user-facing contribution audit, V92 user layer-decision audit, V69 eval-surface coverage audit, V69 matrix breadth audit, V78 GDP-style eval-case audit, V83 rubric traceability over 167/167 rubric items, V86 item-specific anchors over 167/167 rubric items, V89 visible artifact evidence over 167/167 rubric items, expanded layered weights-with-sources-and-tools evidence over 72 seed-cases, production-clean hand-written numeric guarding, production-clean finance spreadsheet execution, and production-clean induced numeric/schema guarding. It still needs real/anonymized user material plus completed standard and user-loop human/expert review.

Next hard problems:

- Semantic fidelity for spreadsheet/accounting tasks.
- Better task decomposition before generation.
- Exact report/deck planning before artifact conversion.
- Loss-case auditing to identify whether failures come from reference extraction, prompt planning, model reasoning, or artifact conversion.
- External fresh benchmarks and anonymized real domain packs, because the current domain packs are synthetic.
- Executable validators that catch factual and computational mistakes beyond static keyword checks.
- Tool repair that generalizes from varied uploaded prose into structured rules, not just from one known policy-card format.

## Next External Milestone

Move from synthetic proof infrastructure to admitted external validity:
completed human/blind expert review or one real/anonymized user material pack.

Suggested gate:

- One anonymized real user pack, or scored blind human/expert review.
- 20+ frozen held-out user-domain cases, or 16+ with real-user material.
- Zero lead artifact failures.
- Zero meta failures.
- System full-selected delta greater than +0.20 in every domain.
- Executable validator or independent judge confirms the static score.
- Manual audit of every strict production failure.
