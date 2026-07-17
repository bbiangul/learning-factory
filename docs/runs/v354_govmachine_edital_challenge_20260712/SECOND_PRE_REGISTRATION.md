# Second sealed cycle — preregistration

Frozen on 2026-07-12 before reading either newly assigned PDF.

## Why a second cycle is required

The first promoted adapter passed the Learning Factory's corrected internal
gate but failed the exact GovMachine harness on the first sealed PE 07/2026
test. The run is immutable evidence: 9/9 JSON files existed, 0/9 conformed to
the requested schema, and the model made zero executable tool calls. Six files
contained only a bare `get_bundle_index` intent and three were `{}`.

PE 07/2026, its extracted text, outputs, gold and errors are now retired test
evidence. They may be audited and reported, but must never enter corrections,
documents, examples, adapter data, prompt templates or curriculum selection.
It will not be rerun as a tuning target.

## Frozen split

### Development documents

1. Existing TERRACAP development edital:
   `/Users/brunobiangulo/Downloads/Edital TERRACAP - SEI 199809775 07.05.pdf`
2. New development expansion (content not read before this freeze):
   `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`
   - 43 pages
   - 318,217 bytes
   - SHA-256 `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`

Development documents may be run through the exact harness, inspected, scored,
and converted into UI-entered training trajectories.

### New sealed held-out

`/Users/brunobiangulo/Downloads/bcb71a997f524a3ba46f62abe03a3489Edital+e+Anexos.pdf`

- 105 pages
- 2,311,335 bytes
- PDF 1.6
- SHA-256 `385679602f075db4d55043b4dd0e7c7156971f30d3f587c791647fe0f9e26b47`

Before the final promoted run, permitted operations are limited to existence,
file size, PDF metadata and hash checks. Do not extract text, render pages,
search strings, run Docling, call an LLM, or create gold from this file.

## Frozen engineering repair

Before this split was chosen, the first sealed run exposed a model-neutral
transport defect: a valid bare `{name, arguments}` intent was not converted to
an OpenAI tool call. The repair accepts a bare intent only when `name` exactly
matches a function offered by the current request and `arguments` is an object.
It contains no GovMachine tool name, edital fact or held-out identifier. Focused
gateway/evaluator tests pass.

## Required development evidence before another sealed run

1. The repaired bridge must return an OpenAI `tool_calls` response in a
   synthetic offered-tool smoke test.
2. The exact GovMachine harness on development material must execute document
   tools, not merely print their JSON arguments.
3. A promoted adapter must produce all nine parseable, schema-conformant outputs
   on an independent development/fresh gate.
4. The adapter training directory and staged examples must pass contamination
   scans for both retired PE 07/2026 and the new sealed held-out.
5. General retention may not regress.

Only then may the new sealed edital receive one SIMPLE+MEDIUM+DEEP run.
