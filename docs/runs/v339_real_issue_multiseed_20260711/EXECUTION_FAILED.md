# v339 execution failure

The clean baseline completed before training: promotion **0/3**, heldout **0/4**,
general **10/12**, and prior symbolic skills **48/48**.

Seed 33901 stopped before `train_and_gate`. All five corrections verified and
staged, but `stage_bridge_examples` returned the current structured result
`{"staged": 5, "rejected": 0}` while the frozen runner compared it directly to
the integer `5`. No adapter was created and no candidate output was generated.

v340 preserves the corpus, baseline, seeds, hyperparameters, and gates. Its only
behavioral change is a hash-locked compatibility shim that reads the `staged`
field from the structured result.
