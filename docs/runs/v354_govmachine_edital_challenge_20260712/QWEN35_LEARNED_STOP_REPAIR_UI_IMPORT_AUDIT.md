# Qwen 3.5 learned-stop repair UI import audit

Imported: 2026-07-14 (America/Sao_Paulo), before practice job 5.

## Visible UI protocol

- challenges 37–44 were saved first with **Save as separate challenge**;
- examples 169–176 were saved afterward with **Save for practice**;
- each challenge has 26 context turns and three tools;
- each example has 27 messages including the target and three tools;
- **Start practice** was clicked once and visibly created job 5.

The browser-control session timed out after saving all challenges and examples
169–175. Stored state was inspected before recovery. The textbox still visibly
contained the eighth frozen forestry object, which had not been saved. The page
was reconnected and that single object was saved once, creating example 176.
No duplicate row was created.

## Pre-job integrity

- challenge/read-back targets matched the frozen descriptor: 8/8;
- shared training/challenge tool names: zero;
- GovMachine/editais/model/source identifiers: zero;
- consistent pre-job database snapshot:
  `learning_factory_before_learned_stop_repair_job.db`;
- snapshot SHA-256:
  `c50cb6abbe6a6f8c0555e2c44e7f4337708c92475711ecbe02cc468c200cea39`;
- snapshot integrity: `ok`.

Job 5 starts from champion adapter 1. Adapter 3 remains rolled back and is not a
resume source.
