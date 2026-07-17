# Qwen 3.5 learned-stop UI import audit

Imported: 2026-07-14 (America/Sao_Paulo), before practice job 4.

## Visible UI result

The existing Learning Factory Practice page at `http://127.0.0.1:8743/` was
used for every write.

1. Eight frozen held-out objects were pasted into **Checked sequence JSON** and
   saved with **Save as separate challenge**.
2. The UI confirmed `Separate tool challenge locked` for challenges 29–36,
   each with 26 context turns and three tools.
3. Eight training objects were pasted into the same control and saved with
   **Save for practice**.
4. The UI confirmed `Checked sequence saved` for examples 161–168, each with
   27 turns including the final target and three tools.
5. **Start practice** was clicked once. The UI created job 4.

No hidden endpoint or direct database insertion was used.

## Stored-state checks before the click

- challenge database IDs: `gdpval_task` 29–36;
- example database IDs: `adapter_training_example` 161–168;
- all challenges locked: 8/8;
- challenge context/tool shape: 26 messages and three tools for every row;
- example context/tool shape: 27 messages and three tools for every row;
- shared tool names between training and challenge splits: zero;
- occurrences of `govmachine`, `edital`, `licita`, `deepseek`, either allowed
  source hash prefix, or the sealed source hash prefix: zero;
- pre-job consistent database snapshot:
  `learning_factory_before_learned_stop_job.db`;
- snapshot SHA-256:
  `82c0a608e28a09ad815a0bafd3f604ccac681d4ef86192d7d4d0ba6a2f71da16`;
- snapshot integrity check: `ok`.

Challenge target values were read back from each locked rubric after import and
matched the frozen campaign descriptor. JSON numeric rendering normalized
integral limits such as `20.0` to `20`, which is structurally equivalent under
the grader and does not alter a value.
