# Bonsai Ternary-27B H1R2 Schema-Fair Transfer Freeze

Date: 2026-07-14

## Why a second replacement is required

H1R Repair A is a recorded negative result and remains consumed diagnostic
evidence. It proved that exact equality between a synthesized final JSON object
and one prior tool result is too restrictive. It also exposed a grader-design
error: leaf-path equality cannot fairly score a task that asks for concepts but
does not declare exact JSON field names or exact-copy requirements.

No H1R answer, key, locator, procurement term, filename, or tool name may be
used in training or runtime logic. Repair A is not authorized for GovMachine.

## Source identity frozen before semantic access

The next source was selected from filenames only and was absent by filename
from the SelfLearning and GovMachine repositories. At this point its content
has not been extracted, rendered, searched, or read.

- path: `/Users/brunobiangulo/Downloads/_var_www_html_palhoca.atende.net_temp_WCO_PNCP_Edital_edital_66_2026_2023_documento.pdf`;
- size: 868,771 bytes;
- SHA-256: `3262f9eb3d1a31f5c29fcc1be2a13eec22944cbb514ecefa57bcd54c8f3d0fef`.

The sealed S1 source, H2 bundle, PE07, PE17, and all prior H1/H1R sources remain
out of scope.

## Repair B frozen before source access

Repair B keeps the generic structural validator already implemented:

- reject empty adapter finals;
- reject invalid or incomplete JSON when JSON is requested or emitted;
- reject severe consecutive repetition;
- enforce an explicit numeric top-level JSON key contract in the caller's
  system message;
- otherwise allow a structurally valid learned final after the existing
  minimum prior-tool-call threshold.

Repair B disables the Repair A requirement that the entire synthesized JSON
value must already occur in one tool result. It adds no semantic vocabulary,
domain names, filenames, prompt fragments, expected values, source locators,
task IDs, or tool names. The model and adapter weights remain unchanged.

## H1R2 evaluation contract

After this freeze, the source may be extracted and visually checked to author
eight evaluation-only native-tool trajectories. Every task starts after exactly
two prior assistant tool calls. Six tasks target final JSON and two target one
additional offered tool call.

For every JSON task, the system message must declare the exact six top-level
field names. Each gold scalar must either be an exact substring supplied by a
tool result or one of a finite output labels explicitly declared in the system
message. The user question must say when exact copying is required. This makes
leaf-path equality a valid mechanical measure rather than a style preference.
Semantic review against the source remains a separate mandatory judgment.

The task descriptors and database rows must be frozen before running either
the baseline or Repair B. They are evaluation-only and may never enter Practice,
training examples, corrections, retrieval notes, or hyperparameter selection.

## Decision rules

Repair B advances only if all conditions hold:

1. tasks 29-44 remain 16/16 exact;
2. native-tool tasks 9-20 have no material score regression;
3. consumed diagnostic tasks 49 and 52 no longer expose the malformed finals;
4. H1R2 mean is at least 0.75, with at least six of eight exact tasks, no
   malformed/repeated final, and no material semantic error;
5. active training remains byte-identical and contains no H1R2 identifiers or
   content;
6. a fresh-process reload reproduces the result;
7. the visible UI completes a full independent-score refresh.

Inner and ordinary retention are invariant to this boundary because both run
the clean base in tool-policy-only mode, but their previously recorded 45/70
and 12/12 results must remain referenced in the final decision. Success would
authorize only the already-open development SIMPLE stage. MEDIUM, DEEP, H2,
and sealed S1 remain gated.

## Post-access source and task freeze

After the rules above were fixed, Poppler extraction and rendered-page review
found a readable 34-page edital for Pregão Eletrônico 85/2026/PMP. Pages 28 and
29 visibly contain only the Anexo I and Anexo II titles. `pdfdetach` reports
zero embedded files. Page 30 is an unfilled proposal model. This supports safe
missing-document checks and a literal discrepancy between the main edital's
180-day proposal validity and the model's 60-day validity, without supplying
either fact to runtime code.

Eight exact native-tool descriptors are frozen at:

- `h1r2_edital85_schema_fair_tool_challenges.json`;
- SHA-256 `70f5359bb198c4073f4e328ad1750ae57b35f411641c598203a19f42881da0c8`;
- six JSON finals with exactly six declared top-level keys;
- two third-tool targets;
- exactly two prior assistant tool calls per task;
- three generic offered tools per task and a 512-token target budget.

All literal values scored by the six JSON tasks are either quoted in a tool
result or are finite labels explicitly permitted by the system instruction.
The descriptor passed structural JSON validation. It must now be imported
through **Save as separate challenge**, never Practice, and its resulting rows
must be hashed before Repair B is enabled or evaluated.

## UI import and isolation receipts

All eight descriptors were pasted into the visible **Import a checked tool
sequence** form and saved with **Save as separate challenge**. The UI returned
`Separate tool challenge saved. It will not be used for training.` after each
save. The resulting task IDs are 61-68; every row is locked as
`owner_tool_challenge`, has six context messages, three tools, and a 512-token
budget. Active evaluation tasks are now 66.

- canonical SQLite JSON task-row SHA-256:
  `553f48460df858b6fac468de32fb12a174fecb04f5e2097dfb39feefdcb48666`;
- active training rows: 24;
- active-training SQLite JSON SHA-256:
  `14fefde812879abaafda46d84d038a575948fb025b0aacede3d0ba4af0f5e0d7`;
- the same training hash from the untouched predecessor database:
  `14fefde812879abaafda46d84d038a575948fb025b0aacede3d0ba4af0f5e0d7`;
- Repair B config SHA-256:
  `1b3e96d9ac4d6b8c76700c19d26109703bcbbbadd8773272cfe298e5f8581c97`;
- archived Repair A config SHA-256:
  `fbe99ba75b431bb6d7155de225dd14a848ed4fc608bd5b8a289f89222947a2ec`.

The database integrity check is `ok`. A second training leak scan found zero
occurrences for the edital number, `h1r2-edital`, Palhoça, all three H1R2 tool
names, the object phrase, and every distinctive identifier tested.

## Repair B measured result

The unguarded learned adapter scored 8/8 exact (`1.0` mean) on H1R2 in a fresh
process. This includes all six exact-schema JSON syntheses and both required
third-tool actions. Repair B preserved the same 8/8 exact result. Its six JSON
answers crossed the learned-final boundary; tasks 67-68 emitted the exact
offered attachment-inspection call.

In the same Repair B process, consumed diagnostics behaved safely:

- task 49: rejected as `top_level_key_contract`, then requested another exact
  source range instead of exposing the wrong seven-field final;
- task 52: rejected as `repetition`, then requested another exact source range
  instead of exposing incomplete repeated JSON.

The previously learned guards also reproduce exactly:

- tasks 29-44: 16/16 exact;
- tasks 9-20: scores `1, .5, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0`, byte-for-score
  identical to the prior fresh-reload artifact;
- combined guard mean: `0.875`, 24/28 exact.

Artifacts and SHA-256 values:

- `backbone_campaign_bonsai_ternary27b_validity_guard/h1r2_pre_repair_b.json`:
  `633f11f8acb02ff9d2bec4821282549b27826d0288ac669afc90fc4bfa836d2e`;
- `backbone_campaign_bonsai_ternary27b_validity_guard/h1r2_repair_b_with_consumed_diagnostics.json`:
  `335052f5e6af9cfd400de7c74d98bcafc08d47cd3e1e3fc7e9e88ddf977ff82e`;
- `backbone_campaign_bonsai_ternary27b_validity_guard/repair_b_native_and_long_stop_guard.json`.

The remaining gates are a second fresh-process reproduction and a full visible
UI refresh over all 66 active independent challenges. No GovMachine execution
is authorized until both complete.

The second fresh-process run has now reproduced the same decision: tasks 61-68
remain 8/8 exact and tasks 49/52 remain safely intercepted. All six JSON answer
hashes are byte-identical across the two Repair B processes. The two tool-call
envelopes differ only in generated call IDs; offered tool names and parsed
arguments remain exact. Artifact:

- `backbone_campaign_bonsai_ternary27b_validity_guard/h1r2_repair_b_fresh_reload.json`;
- SHA-256 `03fdd34af5da2707173a2bcb7a45cc70e5ae69316903d55ea62e95a076592659`.

The native/long-stop guard artifact SHA-256 is
`9db96dccba38b16a3230d5f8c1e5affe4cd0b1d06522e60e7422367293992f4c`.
Only the full UI refresh remains before the conditional SIMPLE authorization.

## Visible UI qualification — passed

The Repair B server completed the full Progress-page refresh normally. The UI
reported **67% with notes**, **68% without notes**, and `Measured just now on 66
separate challenge questions.` The Refresh button returned to enabled. The
earlier 58-task unguarded panel was 63%/64%; the expanded 66-task panel is
higher while preserving every preregistered per-task guard above.

Repair B therefore satisfies the H1R2 qualification and authorizes the already
frozen development SIMPLE execution only. It does not authorize MEDIUM, DEEP,
H2, sealed S1, or any PE17-derived training.

## Clean-backbone attribution

An explicit clean-base run on the same H1R2 tasks scored 2/8 (`0.25` mean).
The backbone correctly requested attachment inspection on tasks 67-68, but on
all six complete-evidence JSON tasks it unnecessarily requested another tool
instead of finalizing. The learned adapter scored 8/8 by producing all six
exact finals while preserving the same two legitimate third-tool calls.

This 2/8 → 8/8 contrast isolates a learned stop-and-synthesize capability under
the same model, messages, tools, evidence, and mechanical scorer. It is not an
effect of retrieval or an easier prompt. Artifact:

- `backbone_campaign_bonsai_ternary27b_validity_guard/h1r2_clean_base_attribution.json`;
- SHA-256 `317db197593f98eca1b50055523af43514b01ad09beb2283154a9b41028575c0`.
