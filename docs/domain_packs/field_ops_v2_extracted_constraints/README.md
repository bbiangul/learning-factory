# Field Ops V2 Extracted Constraints Domain Pack

This pack extends `field_ops_v1` with an executable ops-state requirement. It is designed to test whether the learning factory can extract operational decision rows from field-operations constraint cards, not just from benefits policy cards.

The held-out tasks preserve the field-ops prompts and source documents, but each task now requires a fenced JSON `ops_state` block with machine-checkable rows. The selected V13 extracted-rule lanes must derive those rows from the uploaded constraint prose plus prompt facts, not from a hand-authored `decision_tool` in the held-out task.

All constraints are synthetic proof data, not real business advice.
