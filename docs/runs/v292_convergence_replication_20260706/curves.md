# v292 convergence replication — 3 new rule domains vs fixed frontier lines

## Domain A: clinic_scheduling

Frontier line (policy pasted): **1.0**  ·  frontier no-def: **0.3**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.0 | 0.5 | 0.7 | 0.9 | 1.0 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.0 | 0.8 | 0.8 | — |

gap@base=1.0  gap@final=0.0  gap-closed=100.0%  iterations-to-cross=4

```
iter0 |                                        | 0.0
iter1 |####################                    | 0.5
iter2 |############################            | 0.7
iter3 |####################################    | 0.9
iter4 |########################################| 1.0  <-- crosses frontier
FRONT |========================================| 1.0
```

## Domain B: warranty_returns

Frontier line (policy pasted): **1.0**  ·  frontier no-def: **0.4**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.0 | 0.4 | 0.7 | 0.9 | 0.8 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.4 | 0.4 | 0.4 | — |

gap@base=1.0  gap@final=0.2  gap-closed=80.0%  iterations-to-cross=None

```
iter0 |                                        | 0.0
iter1 |################                        | 0.4
iter2 |############################            | 0.7
iter3 |####################################    | 0.9
iter4 |################################        | 0.8
FRONT |========================================| 1.0
```

## Domain C: shipping_tiers

Frontier line (policy pasted): **1.0**  ·  frontier no-def: **None**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.1 | 0.5 | 0.4 | 0.7 | 0.5 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — |

gap@base=0.9  gap@final=0.5  gap-closed=44.4%  iterations-to-cross=None

```
iter0 |####                                    | 0.1
iter1 |####################                    | 0.5
iter2 |################                        | 0.4
iter3 |############################            | 0.7
iter4 |####################                    | 0.5
FRONT |========================================| 1.0
```
