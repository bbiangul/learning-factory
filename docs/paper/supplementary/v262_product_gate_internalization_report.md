# v262: Internalization Pipeline Wired as Product Default — and Verified

Date: 2026-07-03. The v256 recipe is now the default weights path in
`train_and_gate`: dedupe-before-training (F5), optional min_train_examples
volume guard (factorial-informed), validated hyperparameters (lr 2e-4, r16),
chat-template rendering (F11) + per-epoch shuffling (F12) in PeftTrainer,
and QUESTION-frame alignment matching the product's answer paths. Suite
643/643; functional evals: 30 dup rows -> 3 unique -> insufficient_examples
without a wasted cycle; guard-off preserves legacy behavior.

End-to-end evidence through the SHIPPING product path (no research scripts):
verified corpus staged into adapter_training_example as the playground
would -> train_and_gate -> GATE: DEPLOYED (the first merit-based deployment
in the project's history; v1 without frame alignment: deployed at 0.6) ->
deployed adapter, bare lane (retrieval off, notes absent):

  L0 1.0 | L1 1.0 | L2 1.0 | L3 1.0 | L4 1.0 | mean 1.000

The loop the project set out to prove is now closed inside the product:
verified practice -> staged examples -> gated training -> deployed weights
that carry the knowledge.
