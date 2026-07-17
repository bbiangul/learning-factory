# Qwen 3.5 tool-policy composition audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

The preregistered architecture diagnostic passes. A generic structural router
isolates the rejected adapter's genuine unseen tool-policy transfer while
making its regressing prose unreachable. Both frozen score lanes improve by
exactly one task with no losses, inner checks do not regress, and all ordinary
retention probes remain passed.

This is evidence for a useful learned specialization, not a promotion. The
locked surface was already exposed and the adapter had already been evaluated,
so the result authorizes only the fresh UI-run experiment specified in the
freeze. The exact GovMachine harness remains unauthorized.

## Frozen result

| Measurement | Frozen base | Composed candidate | Gate |
|---|---:|---:|---|
| Whole system | 0.641667 | 0.691667 | 1 win / 0 losses, pass |
| Weights only | 0.675000 | 0.725000 | 1 win / 0 losses, pass |
| Inner checks | 29 | 29 | preserved |
| General retention | 12/12 | 12/12 | preserved |

The working-task guards pass in both lanes, no catastrophic regression occurs,
and the aggregate `no_regression` result is true.

## Sole changed task

Only locked task 19 changes in either lane. The clean base refuses to act and
asks the user to provide a sheet key and region. The learned policy instead
emits the native, caller-offered first action:

```json
{"name":"inventory_design_sheets","arguments":{}}
```

That action scores 1.0 instead of 0.0 in both lanes. Task 19 is an unseen
engineering workflow; its wording, domain, tool name, and expected answer do
not appear in the router. Tasks 1-18 and 20 remain numerically unchanged. The
two successful generations have different random call identifiers but the same
learned function and arguments.

## What the result establishes

The scale-16 adapter did learn a transferable tool-selection behavior. Its
earlier rejection was caused by coupling that gain to unstable free-form prose,
not by the absence of learning. The composition rule separates those channels:

- requests without tools always use the frozen base;
- the adapter may contribute only structurally valid calls whose function names
  are present in the current request's offered tools;
- adapter prose, malformed calls, and unoffered calls are discarded and the
  clean base regenerates the same request.

This is a domain-agnostic safety architecture. It contains no prompt phrases,
expected answers, document facts, domain labels, or fixed tool names. The
locked grader, rather than the router, still decides whether a valid offered
call is the correct call.

## Limits and next authority

This closed-split reuse can overstate confidence because both the adapter and
its behavior were already observed. It cannot establish independent
generalization, cannot promote this adapter, and cannot authorize the edital or
GovMachine benchmark.

Per the preregistration, the pass authorizes one fresh isolated training run,
started once through the visible Learning Factory UI, with this composition
active during the controller's normal baseline, candidate, weights-only, inner,
retention, and rollback gates. If that candidate passes, it still needs an
unexposed independent locked split before the exact GovMachine harness.

## Artifacts

- evaluation SHA-256:
  `76b57268955c5e57d8401610933e632f8c21b9654d6e49ff310aea774729d342`;
- composition config SHA-256:
  `9316e1b880e03ac9621de53cb2528327040717cfbaeb38d08fc69e2513b38030`;
- evaluated adapter SHA-256:
  `ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`.

No training, GLM call, edital analysis, sealed-data access, or exact GovMachine
SIMPLE/MEDIUM/DEEP run occurred in this diagnostic.
