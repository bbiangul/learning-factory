# Reproducing the claim-boundary audit against THIS paper

The paper's honesty rests on a machine audit gating its exact claims. To
verify it gates *this* packaged file (not a historical fallback), run from
the repo root:

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_current_claim_boundary_audit.py \
  --doc docs/paper/PAPER.md \
  --out docs/runs/paper_package_audit.json
```

Expected: `"passed": true, "status": "current_claim_boundary_verified"`, with
the audit JSON recording `"paper": "docs/paper/PAPER.md"` under the
`paper_matches_current_boundary` check — i.e. it evaluated THIS file, not a
fallback. `docs/paper/PAPER.md` is byte-identical to
`docs/paper_final_20260703.md` (verify: `diff docs/paper/PAPER.md docs/paper_final_20260703.md`).

Note on the audit's own limits (stated in the paper, Section 9/10): it checks
required and forbidden phrases, not full semantic consistency, and it has
itself failed twice during the project (a stale-path gate, a missing boundary
block) — both caught and disclosed. This command exists specifically so a
reviewer can confirm the gate targets the submitted artifact.
