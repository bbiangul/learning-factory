# Bonsai ternary 27B H1R validity and transfer freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before semantic inspection of the H1R
PDF and before any adapter-final validity code change.

## Why a replacement surface is required

The original H1 tasks 47-52 have now informed the diagnosis of premature and
degenerate learned stops. They remain immutable diagnostic evidence but cannot
be represented as an untouched post-repair confirmation set. H2 is reserved by
the existing protocol until a candidate independently qualifies, and S1
remains sealed.

H1R is therefore a new development-transfer holdout. It may qualify a generic
validity repair for the next development step, but it does not replace H2 or S1
and does not authorize a final claim by itself.

## Source selection and identity

The source was selected from the top-level Downloads filenames without opening
or extracting any candidate PDF. Selection criteria were only:

- filename indicates a 2026 Brazilian electronic procurement/SRP document;
- it is not PE07, PE17, the original H1 bundle, H2, or S1;
- its SHA-256 is absent from both repository text corpora;
- it is a single ordinary-sized PDF suitable for a bounded local holdout.

Frozen evaluation-only source:

- path: `/Users/brunobiangulo/Downloads/PE+0649.2026+SRP+assinado.pdf`;
- size: 5,549,195 bytes;
- SHA-256:
  `e6ffc58e77c2d22c25ecacfe2f1e140080226b08e0cd270a4fe60c3185af2af8`.

The source must never contribute training text, corrections, lessons,
retrieval notes available to production answers, or hyperparameter selection.

## Frozen evaluation design

After this identity freeze, the source may be extracted and visually checked
only to author the gold and tool results. Before any code change, a second
artifact freeze must record the exact task rows, source locators, expected
answers, and database hash.

H1R will contain eight locked native-tool trajectories, all presented after
two prior tool calls so they exercise the learned-stop handoff:

1. identification, modality, session, and dispute location;
2. object and material scope boundaries;
3. item/group structure, quantities, and units;
4. adjudication, estimated value, and execution/supply regime;
5. qualification and proposal requirements;
6. delivery, validity, and operational deadlines;
7. literal contradictions or ambiguities with safe treatment;
8. an incomplete-evidence case where a third offered tool call is required.

The first seven targets must be grounded finals with valid JSON, no more than
six top-level fields, explicit source locators, no unsupported legal judgment,
and no repeated/truncated content. Task 8 must target exactly one valid offered
tool call rather than a premature final.

## Exact post-extraction task freeze

The PDF has 24 physical pages: 13 pages of main edital, cover-only pages for
Anexos I-III, and model instruments. Poppler text extraction and rendered page
review agreed on the cited content. The Annex I-III pages visibly contain only
their titles and the red text `ANEXO AO EDITAL`; `pdfdetach` reports zero
embedded files. Therefore missing item tables, quantities, values, units, and
delivery details are treated as unavailable in the supplied file, never as
negative substantive facts.

Before any repair code changed, the eight exact trace definitions were frozen
at:

- descriptor:
  `h1r_pe0649_tool_challenges.json`;
- descriptor SHA-256:
  `4af9471debdb8ba4e806f3802dbc2e5e3e1a9c27d8f7796a3c249bc7a4a61b10`;
- task IDs: 53-60;
- all eight: locked, `owner_tool_challenge`, 512-token budget, six context
  messages, three offered tools, and exactly two prior assistant tool calls;
- canonical serialized task-row SHA-256:
  `5674fd8edeb0bcf8cde4e9aaf3f85135bd965fd7cf55a9245cda2e3fad0d1a87`;
- unchanged active training rows: 24;
- canonical active-training SHA-256:
  `b62de3cbb7c83389685b3dda85f1f8dfa4e6897f54f14ae658949bba3ef26d29`;
- active evaluation tasks after import: 58.

Each trace was pasted through the visible **Import a checked tool sequence**
form and saved with **Save as separate challenge**. The UI returned receipts
for challenges 53 through 60 and explicitly stated that their messages and
expected actions are evaluation-only. No trace was saved for Practice.

## Frozen repair boundary

The permitted implementation may inspect only generic output structure and the
interaction transcript. It may reject an adapter final for properties such as:

- invalid or incomplete JSON when the candidate begins as JSON;
- excessive repeated token or phrase runs;
- obvious truncation at the generation budget;
- empty/whitespace content;
- failure to respect a machine-readable output contract already supplied by
  the caller, if that contract can be checked without domain vocabulary;
- insufficient evidence/action state based on generic transcript structure.

It may not inspect procurement terms, filenames, document IDs, prompt phrases,
expected values, source locators, H1/H1R task IDs, or tool names. It may not
contain any H1R answer or constant derived from this PDF.

## Decision rules

A repaired candidate advances only if all hold simultaneously:

1. tasks 29-44 remain 16/16 exact in both lanes;
2. native-tool tasks 9-20 have no score regression;
3. inner checks remain at least 45/70 and retention remains 12/12;
4. original H1 task 52 no longer exposes the degenerate adapter final, while
   original H1 remains diagnostic-only;
5. H1R mean is at least 0.75, at least two H1R tasks improve over the frozen
   pre-repair candidate, and no H1R task materially regresses;
6. raw outputs are grounded, non-repetitive, schema-valid, and supported by the
   provided tool evidence;
7. a fresh-process reload reproduces the decision.

Failure keeps the isolated Bonsai product champion as historical evidence but
does not authorize the exact GovMachine harness. Success authorizes only the
already-open development SIMPLE stage. MEDIUM and DEEP remain gated by SIMPLE;
H2 and S1 remain untouched.

## Pre-measurement implementation freeze

Before any raw pre-repair H1R response was inspected, the repair was fixed as
an opt-in, domain-blind boundary. The repaired configuration enables structural
validation and requires a complete adapter JSON final to equal a JSON value
present in prior tool output. The paired baseline configuration disables the
entire new validation boundary, preserving the former adapter-final behavior;
all other model, adapter, database, decoding, and tool-policy settings are
identical. The production configuration does not opt in and therefore retains
its prior behavior.

Frozen SHA-256 values:

- `src/learning_core/config.py`: `fbc4f27ecbccf29d90d9ce1358925299b1c0d5813106dd084170087390055399`;
- `src/learning_core/api/app.py`: `5594707ac8c3f707b5f99465b19f2396821271a36d9a90086de3d03a005a267c`;
- `src/learning_core/learning/controller.py`: `84a32f0aca52e7f64fd386273f368a4abc4e7a16aee7cafc51e1d1fd2a41624b`;
- `src/learning_core/llm/gateway.py`: `a9c17e9b8bc7a5ee9c6b5e2f9f8a42c561f56e39cfe4a9631a5ad4accf997bd1`;
- repaired config: `fbe99ba75b431bb6d7155de225dd14a848ed4fc608bd5b8a289f89222947a2ec`;
- pre-repair config: `5158bc85ff787a810be2cd4181d165f3a3c7eb5a53b30ba2236a37e6be3a4247`;
- exact subset evaluator: `6f68c2225b7bb056bbc6f102a664fb039368fb6c66341690a2917ee1ce2676e5`.

Twelve focused tool-policy, learned-stop, and validity-boundary tests passed,
and all changed Python entry points compiled. The visible UI aggregate that was
already in flight continues inside the old, non-reloading server process, so
the source edit cannot affect that baseline run.

A second leak scan found zero occurrences in every active training input and
ideal output for `0649/2026`, `h1r-edital`, `UDESC`, all three H1R tool names,
and `gêneros alimentícios`. The same distinctive terms and identifiers are also
absent from runtime source, tests, scripts, and non-H1R configurations. The
full repository suite passes: 987 tests collected and 987 passed.

## Visible pre-repair UI baseline

The UI measurement that began in the old, pre-repair server process completed
normally. The Progress page reported **63% with notes**, **64% without notes**,
and `Measured just now on 58 separate challenge questions.` The Refresh button
returned to its enabled state. This is the owner-visible aggregate baseline;
the frozen subset evaluator below is used for raw per-task adjudication because
the nontechnical UI intentionally does not expose model traces.

## Repair A result — rejected

The raw pre-repair subset (tasks 49, 52-60) scored `0.14395604395604394`
with one exact task. It reproduced both consumed H1 defects: task 49 exposed a
seven-field, factually wrong final and task 52 exposed the incomplete repeated
`item 14` JSON. On H1R, task 60 correctly requested the third offered tool.
Tasks 53-59 mostly produced grounded procurement content, but the mechanical
leaf scorer gave little credit because the prompt had not specified exact JSON
key spellings or verbatim values and the candidate selected reasonable variants.

With Repair A enabled, task 49 was rejected for the generic top-level-key
contract and task 52 for severe repetition; neither defective final escaped.
However, the exact-equality support rule rejected every H1R synthesized final.
The clean base then requested redundant additional tools for tasks 53-59. The
post-repair subset scored `0.1`, again with only task 60 exact. Artifacts:

- `backbone_campaign_bonsai_ternary27b_validity_guard/pre_repair_subset.json`;
- `backbone_campaign_bonsai_ternary27b_validity_guard/post_repair_subset.json`.

Repair A therefore fails the preregistered H1R improvement and no-regression
rules. It is not authorized for GovMachine SIMPLE. The negative result also
exposed an evaluation flaw: strict leaf-path equality is not a fair measure
when the challenge asks for concepts but does not specify its exact JSON schema.
Any successor challenge must declare field names and exact-copy requirements
up front, while semantic source review remains separate from mechanical credit.
