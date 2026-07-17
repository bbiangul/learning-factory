# v272b: The recall->use bridge is learnable — composition was the missing link

The chain investigation (v270 -> v270b -> v272 -> v272b), completed.

| arm | blind tax code (12 unseen values) |
|---|---|
| direct tax adapter (v269/v270b) | 0.0 |
| matched-harvest self-correction (v270b) | 0/40 harvest |
| generic-skill prereq first (v272) | 0.0 |
| prereq + tax rules (v272) | 0.0 |
| **bridge-demonstrating curriculum (v272b)** | **1.0** |

The corpus demonstrated the composition explicitly: worked outputs FIRST write
the Anexo I table from memory as code, THEN the selection loop. 250 examples,
every worked output verified to execute to mechanical ground truth; eval on
values never trained. Result: perfect blind first-attempt code on all 12
unseen values, where four prior arms scored 0.0.

## Honest trade-off (interference, reported)
The natural-language rule ladder DROPPED after bridge training: mean 0.5 ->
0.4 (L1 1.0 -> 0.667; L3 word-problems 1.0 -> 0.0; L4 0.5 -> 1.0). The bridge
skill was bought at the cost of some NL rule application — same interference
family as F12. A balance-tuned mixed curriculum may recover both; not chased
here to avoid metric-hunting. Single run, n=12, scorer-bound (same caveats as
all bridge results).

## The finding (for the self-improvement chapter)
Capability chains break at COMPOSITION links, not only at missing basics:
the model had the rules (v269: NL answers 1.0) and the generic coding skill
(v272: 1.0 on unseen tables) yet scored 0.0 combining them — and no amount of
practice, self-correction, or basic-skill training fixed it. What fixed it,
completely, was a curriculum that DEMONSTRATES the composition (F11's lesson
generalized: the data must exhibit the exact behavior you want the weights to
acquire). Bruno's step-back-to-basics intuition, refined by three experiments
into its precise working form: step back to the missing LINK — which may be a
composition, not a basic — and generate the bridge curriculum for it.
Level-2 follow-on (open): can the factory AUTO-diagnose which link is missing
from its own failure pattern (skill present + knowledge present + composed
task fails -> generate bridge curriculum automatically).
