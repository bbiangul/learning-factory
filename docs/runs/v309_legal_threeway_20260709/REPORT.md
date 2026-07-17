# v309 — Legal three-way: the update-mechanism × domain matrix closes

**Question:** the coding arc (v305-308) measured LoRA/full-FT/frontier on
high-entropy generation. Same comparison on KNOWLEDGE-dense material — the
v245 firm playbook, 6 mechanical rules — where the routing thesis predicts
weights internalize well.

## Protocol

Pools frozen at gen time (seeds 309/30901/30902, disjoint by facts-tuple):
held 20 clause-verdict tasks (2 compliant / 18 violating), probes 8 (merit
gate), corpus 116 (110 clause→verdict pairs whose expected verdicts are
computed MECHANICALLY from the playbook rules — correct by construction,
zero LLM authoring — plus 6 rule-recitation QA). Scoring: the v245/v282
`score_verdict` (JSON present / compliant flag / exact violation set),
deterministic, greedy decoding everywhere. Training inputs use the bare
deploy prompt (v270). LoRA = product trainer (r=16, lr 2e-4, masked loss).
Full-FT = v308 recipe (bf16, Adafactor 1e-5, grad checkpointing, embedding
family frozen). Frontier = DeepSeek v4 Pro with the playbook pasted per
prompt, cost metered.

## Result

| lane | held-out (20) | marginal cost | collateral: coding probe (base 7/10) |
|---|---|---|---|
| base, bare | 0.467 | — | 7 (by definition) |
| base + playbook in-context (512 tok) | 0.950 | playbook re-pasted per query | 7 |
| base + playbook in-context (2048 tok, v311 control) | **1.000** | playbook re-pasted per query | 7 |
| LoRA r=16, bare eval | 0.833 — deployed (probe 0.375→0.958) | zero | **7 — zero collateral** |
| **full-FT, bare eval** | **1.000 — deployed (probe 0.375→1.0)** | **zero** | **6 — one coding task broken** |
| DeepSeek v4 Pro + playbook | 1.000 | $0.02505 / 20 tasks ($0.00125/query, forever) | n/a |

**Headline (reworded after the adversarial review + v311 token-budget
control): full-FT, the token-fair in-context lane, and the frontier all
reach this exam's ceiling (1.000). What separates them is not accuracy but
economics and deployment: full-FT answers with an EMPTY prompt at zero
marginal cost; in-context re-ships the playbook every query; the frontier
charges $0.00125/query forever and sees the data. The original "closes the
last 17 points" framing was an artifact of the 512-token cap punishing the
in-context lane for the same failure mode the frontier was forgiven
(re-run at 4096) — the v311 control at 2048 removed it: 20/20.**

The statistically solid quality contrast in this run is LoRA 0.833 vs
full-FT 1.000 (9-0 discordant tasks, exact p≈0.004); "parity with the
frontier" should be read as "reached the ceiling of a saturated,
same-generator exam" (n=20; 95% CI for 20/20 is [0.83, 1.0]) — not as
general legal competence.

## Manual review findings (all completions read)

- **LoRA's 9 failures are ONE systematic bug**: it hallucinates `term_limit`
  on compliant terms (1-3 years) while correctly flagging 4-5-year
  violations — it internalized the rule's direction but not its numeric
  threshold. Full-FT nailed the threshold exactly. "LoRA learns less"
  localized to a decision boundary.
- **Full-FT is genuinely perfect**, including exact 4-violation sets on
  unseen fact combinations — within-family generalization (new combinations
  of the 6 rules), which is precisely what "internalizing a rulebook" means.
- **In-context's single zero is a context tax**: with the playbook occupying
  the prompt, one answer exceeded the 512-token cap before emitting its JSON.
- **Frontier harness lesson (archived as `frontier_v1_flawed` in state.json)**:
  DeepSeek v4 Pro is a reasoning model — at max_tokens=512 it consumed the
  entire budget thinking and returned EMPTY content; the fallback captured
  truncated reasoning text and scored 0.383. An absurd score is a harness bug
  until proven otherwise (third confirmation of the rule: v305 RLIMIT_AS,
  v307b hp-mismatch, now this). At 4096 tokens: 1.000.

## Reading — the matrix, both cells now measured

| | coding (high entropy) | legal rules (low entropy) |
|---|---|---|
| LoRA | +1 probe, held flat (v307) | 0.833, threshold blur, **zero collateral** |
| full-FT | ROLLED BACK, held 0.700→0.550 (v308) | **1.000 = frontier**, −1 coding task |

"LoRA learns less and forgets less" (Biderman 2024) held in every cell and
both directions. The asymmetry that decides routing: in low entropy,
learning more is pure in-domain win and the collateral is the only price;
in high entropy, there is nothing to buy — forgetting is the whole
transaction. Product recommendation, now measured rather than opined: LoRA
as the default learning mechanism (zero-collateral, 30 MB, gate-cheap);
full-FT reserved for deliberate single-domain specialization where a −1
out-of-domain probe task is an acceptable trade for prompt-free,
zero-marginal-cost operation at the exam ceiling (the "last 17 points"
over in-context vanished under the v311 token-fair control — the remaining
full-FT advantages over in-context are economic, not accuracy).

Economics footnote: the frontier lane's 1.000 costs $0.00125/query forever
and requires shipping the playbook off-machine per question; the full-FT
1.000 is local, private, and free after one ~40-minute consumer-hardware
training run.

Bounds: n=20/8 tasks, one seed per mechanism, one domain family
(clause-verdict), synthetic clauses rendered from mechanical facts; the
collateral probe is n=10 coding tasks. Within-family generalization only —
no claim about novel rule TYPES. Adversarial-review additions: held and
corpus share the same generator and a small violation-set label space
(13 of the held set's 15 distinct violation-sets appear as training
labels), so full-FT is supervised on dense near-neighbors while the
frontier is zero-shot from the rules text — "reached the exam ceiling",
not "equal legal ability"; an OOD probe (novel templates, paraphrased
renderings, unseen rule types) is the required upgrade before any parity
language. Output budgets also differ across the arc (local lanes 512-2048,
frontier 4096 here, uncapped in the v306 coding line) — a cap-sensitivity
note now attaches to cross-lane comparisons.

Artifacts: state.json (all five lanes, per-task rows + completions,
flawed frontier v1 preserved), collateral.json, run.log, adapters/lora/,
fullft/ (10 GB, gitignored).
