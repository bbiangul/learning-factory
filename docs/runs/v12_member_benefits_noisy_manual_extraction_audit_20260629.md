# V12 Member Benefits Noisy Manual Extraction Audit

Date: 2026-06-29

## Run

Pack:

`docs/domain_packs/member_benefits_v4_noisy_manual`

Manifest:

`docs/runs/domain_member_benefits_v4_noisy_manual_manifest_20260629.json`

Run:

`docs/runs/domain_member_benefits_v4_noisy_manual_gemma4_v1`

Model:

`google/gemma-4-E4B-it`

## Purpose

V12 tests whether the policy extraction layer still works when the user source is
a longer, noisier manual instead of clean policy cards or short sections.

The held-out claim tasks and expected decisions are preserved from the benefits
domain, but the source document now includes distracting people-operations,
equipment, payroll, fraud, archival, and communication sections.

## Design

- Created `member_benefits_v4_noisy_manual`.
- Preserved the four frozen held-out benefit claim tasks.
- Replaced the clean policy source with a longer manual containing irrelevant
  sections and alternate wording for caps, thresholds, owners, and rates.
- Required extracted-rule lanes to use policy prose plus prompt case facts, not
  the hand-authored held-out `decision_tool`.
- Ran a fresh Gemma 4 pass, then refreshed only deterministic extracted lanes
  after a generic surface repair.

## Gate Result

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.320 | - | - |
| `source_grounded` | 0.615 | +0.295 | 4 |
| `skill_only` | 0.545 | +0.225 | 4 |
| `tools_only` | 0.356 | +0.036 | 1 |
| `adapter_only` | 0.282 | -0.038 | 0 |
| `adapter_tools` | 0.372 | +0.052 | 3 |
| `full` | 0.760 | +0.440 | 4 |
| `full_repaired` | 0.731 | +0.411 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.680 | 4 |
| `full_selected` | 1.000 | +0.680 | 4 |
| `full_with_adapter` | 0.718 | +0.398 | 4 |
| `full_with_adapter_repaired` | 0.755 | +0.435 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.680 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.680 | 4 |

Production gate:

- System learning gate: passed
- Production quality gate: passed
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- Weights gate: failed

## Manual Audit

The selected lane was `full_extracted_decision_tool` for all four tasks.

Manual row check:

- `benefits_holdout_001_travel_delay`: expected and actual rows matched for
  `T-701`, `T-702`, and `T-703`; DOCX and XLSX artifacts exist.
- `benefits_holdout_002_device_repair`: expected and actual rows matched for
  `D-810`, `D-811`, and `D-812`; PDF artifact exists.
- `benefits_holdout_003_caregiver_backup`: expected and actual rows matched for
  `C-901`, `C-902`, and `C-903`; DOCX and XLSX artifacts exist.
- `benefits_holdout_004_learning_stipend`: expected and actual rows matched for
  `L-410`, `L-411`, `L-412`, and `L-413`; PDF artifact exists.

The manual audit did not find a false positive in the selected V12 lane.

## Failure Found And Fixed

The first V12 gate already passed the system-score threshold but failed
production quality on one surface issue: `benefits_holdout_002_device_repair`
missed the exact title string `Device Repair Batch`.

The repair was deliberately generic: `decision_support_markdown` now appends the
task title when a decision deliverable omits it. After refreshing the
deterministic extracted lanes, V12 passed with zero strict failures.

## Why This Is Special

- It adds long noisy source robustness to the policy extraction proof.
- It moves the nontechnical-user story closer to reality: the user can upload a
  messy manual, not only neat policy cards.
- It shows a separable factory behavior: source parsing plus extracted rules
  plus deterministic validation plus artifact generation plus selection.
- It keeps weights isolated: LoRA was exercised, but the winning lane did not
  depend on promoting weights.

## Why This Is Not Yet Final Proof

- The manual is still synthetic.
- The source is markdown, not arbitrary PDF.
- The hidden tasks still reuse the same benefits decision families.
- There is no independent human or external semantic judge for ambiguous policy
  interpretation.
- The weights gate remains failed, so this is a system-learning proof, not a
  weights-internalization proof.

## Next Gate

- Add one anonymized real user policy/domain pack.
- Add arbitrary PDF or scanned-document ingestion to the policy extraction path.
- Add conflicting or ambiguous clauses and require escalation behavior.
- Add a second domain with executable extracted rules, not just benefits.
- Keep LoRA measured as `adapter_only`, `adapter_tools`, and
  `full_with_adapter`, but promote it only when it beats tool-only and full
  without increasing strict failures.
