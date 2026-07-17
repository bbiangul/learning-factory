# v292 convergence replication — 3 new rule domains vs fixed frontier lines

## Domain C: shipping_tiers

Frontier line (policy pasted): **1.0**  ·  frontier no-def: **None**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.0 | 0.5 | 0.7 | 0.9 | 1.0 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — |

gap@base=1.0  gap@final=0.0  gap-closed=100.0%  iterations-to-cross=4

```
iter0 |                                        | 0.0
iter1 |####################                    | 0.5
iter2 |############################            | 0.7
iter3 |####################################    | 0.9
iter4 |########################################| 1.0  <-- crosses frontier
FRONT |========================================| 1.0
```
