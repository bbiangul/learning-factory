"""v293 — DOMAIN C RE-RUN with the F43-fixed compute-lane router.

v292 found domain C (Zephyr Freight shipping tiers) closed only 44.4% of the gap to
the fixed frontier line — NOT because the teach->retrieve catch-up failed (its
chat-routed held-out was 5/5) but because of a PRODUCT ROUTING PATHOLOGY: half of C's
held-out prompts embed a bare digit ("Zone 4", "6 kg") next to the mandatory
"ANSWER:" format token, which tripped computational_request() and misrouted single-
fact rule LOOKUPS into the F40 compute lane -> compute_failed.

F43 (committed separately) made the router precise: the compute lane fires only on
genuine arithmetic-over-data (pasted multi-row table, or a real compute verb + an
operand), never on a lone digit beside "ANSWER:". This script re-runs ONLY domain C's
convergence curve (base->iter4) on a FRESH clean DB with the F43-fixed router, reusing
everything else unchanged from convergence_v292:

  * the SAME frozen held-out (10 tasks), F41-fixed scorers, F42 route-quality gate,
    the same teaching docs / curriculum / practice generators, and the same in-process
    real Engine/SelfImprovementController factory;
  * the FRONTIER LINE IS REUSED FROM CACHE (v292 state.json, deepseek paste = 1.00) —
    the frontier is NOT re-called.

Usage (single command runs the whole C curve, then results + audit):
  caffeinate -is .venv/bin/python scripts/convergence_v293.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import convergence_v292 as V292

V292_OUT = ROOT / "docs/runs/v292_convergence_replication_20260706"
OUT = ROOT / "docs/runs/v293_domainC_rerun_20260706"


def _repoint_to_v293() -> None:
    """Redirect the v292 harness module's output/state/transcript paths to the v293 dir
    and restrict its domain registry to C only, so build_results/run_audit cover C alone
    (A/B are untouched — this is a targeted C re-run, not a full 3-domain repeat)."""
    OUT.mkdir(parents=True, exist_ok=True)
    V292.OUT = OUT
    V292.TRANSCRIPTS = OUT / "transcripts.jsonl"
    V292.STATE_PATH = OUT / "state.json"
    V292.DOMAINS = {"C": V292.DOMAINS["C"]}


def _seed_cached_frontier() -> None:
    """Copy domain C's cached frontier record (deepseek paste line = 1.00) from the
    v292 state into the fresh v293 state. The frontier is REUSED, never re-called."""
    state_path = OUT / "state.json"
    st = json.loads(state_path.read_text()) if state_path.exists() else {}
    v292_state = json.loads((V292_OUT / "state.json").read_text())
    frontier_C = v292_state["frontier"]["C"]
    st.setdefault("frontier", {})["C"] = frontier_C
    state_path.write_text(json.dumps(st, indent=1))
    print(f"v293: reused cached frontier line for C (paste _mean="
          f"{frontier_C['paste']['_mean']}) — frontier NOT re-called", flush=True)


def main() -> None:
    _repoint_to_v293()
    _seed_cached_frontier()
    V292.run_factory_domain("C")
    V292.build_results()
    V292.run_audit()


if __name__ == "__main__":
    main()
