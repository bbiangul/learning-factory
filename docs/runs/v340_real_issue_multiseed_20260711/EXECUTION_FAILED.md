# v340 execution failure

The structured staging compatibility fix worked: all five corrections staged and
the ordinary controller reached LoRA training. The first forward pass at the
preregistered 2,560-token sequence length failed before epoch 1 with an MPS
out-of-memory error: 63.46 GiB allocated against a 63.65 GiB safety limit while
requesting another 20 MiB. No adapter artifact was saved.

The MPS safety watermark was not disabled. The next protocol revision may only
proceed with a smaller, independently verified training correction and a newly
frozen sequence length; v340's seeds and gates remain unchanged.
