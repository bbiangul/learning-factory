# v269b: Legitimate path C — compute-tool lane on internalized tax rules

Question: does routing math to a compute tool let the internalized model
(which knows the RULES but not the arithmetic) reach the L2 effective-rate
rung by writing the formula and letting a sandbox compute it?

## Result (Portuguese tax ladder, internalized v269 adapter)

| lane | L0 | L1 | L2 (arithmetic) | L3 | L4 | mean |
|---|---|---|---|---|---|---|
| bare adapter (weights only) | 0.0 | 1.0 | 0.0 | 1.0 | 0.5 | 0.500 |
| adapter + blind compute-tool (no context) | 1.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.400 |
| adapter + rules-in-context + tool (L2 only) | - | - | **1/3** | - | - | - |

## The honest finding (a boundary, not a win)
- Blind weights+tool REGRESSED (0.4 vs 0.5): for multi-branch rules the 4B
  writes plausible-but-BUGGY code. Diagnostic case (RBT12=700000, faixa 3):
  the model's generated script grabbed faixa 4's values (10.75%/22500 instead
  of 9.50%/13860) and emitted a fraction (0.075) not a percent — the tool
  executed faithfully, garbage in / garbage out. Blind routing also hijacked
  the L1/L3 lookups that worked bare.
- With the exact rule TABLE in context, the tool lane recovered L2 partially
  (1/3) — the code that picks the right bracket now has the table to read.

## Conclusion (composition, layered thesis confirmed)
Multi-branch computation needs ALL THREE layers together: internalized recall
(fast, robust for lookups), the exact rule table in RAG (correct branch
values), and the tool (exact arithmetic). No single layer suffices — blind
weights+tool fails on branch logic; weights alone fails on arithmetic. This is
exactly why the v265 legal PRODUCTION loop (weights + retrieved rules +
contract/repair) reached 1.000 while any lane alone did not. The residual
limit for tax is the 4B's code-writing robustness (1/3 even with the table),
a capability boundary — not a routing gap.

Product note: in real usage the owner's rules ARE in RAG (they uploaded
them), so answer_production's compute lane gets the table; v269b's blind-
internalized-only case is deliberately harsh. The safe routing lesson: engage
the compute lane WITHIN the retrieval-grounded path, not blind.
