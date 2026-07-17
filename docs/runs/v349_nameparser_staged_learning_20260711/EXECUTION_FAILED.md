# v349 seed 34901 execution failure

Seed 34901 completed all three frozen training and promotion stages. The
surviving database records low/medium/high candidate scores of 0.25, 0.00, and
0.00, with decisions deployed, rolled back, and rolled back respectively.

The same process then evaluated the final high-stage candidate on both heldouts
(both failed) and terminated without a Python exception while beginning the
deployed UI evaluation. No `result.json` was written, so v349 seed 34901 is not
classified as complete and the three-seed result cannot be claimed.

At diagnosis time macOS reported 14.7 GiB of 16 GiB swap in use after repeated
training and adapter swaps. This supports, but does not prove, accumulated MPS
memory pressure as the termination cause. v350 freezes the surviving DB and
adapter hashes and performs post-training measurements in separate fresh
processes; it adds no training steps and does not alter the recorded decisions.
