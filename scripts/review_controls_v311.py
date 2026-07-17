"""v311: two controls demanded by the adversarial review of v308/v309.

A) v309 token-budget symmetry: the in-context lane's single zero was caused
   by the 512-token cap, while the frontier lane got 4096 after its identical
   failure was called a harness bug. Re-run the in-context lane at 2048 so
   both lanes face the same failure mode budget.
B) v308 load-path round-trip: base was evaluated via gateway (adapter=None)
   but the full-FT candidate via a from-directory checkpoint load. Save the
   UNTRAINED base with save_pretrained, reload from directory, eval the same
   10 coding probes: 7/10 clears the load path of the 'forgetting' blame.

  .venv/bin/python scripts/review_controls_v311.py --phase incontext|roundtrip
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = ROOT / "docs/runs/v311_review_controls_20260709"


def incontext_2048() -> None:
    import simulate_owner_session_legal as legal
    from legal_threeway_v309 import OUT as V309, eval_lane, incontext_prompt
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    held = json.loads((V309 / "state.json").read_text())["held"]
    llm = get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                              device="auto", temperature=0.0, max_new_tokens=2048))
    r = eval_lane(lambda t: llm.generate(incontext_prompt(t["clause"])),
                  held, "held/base_incontext_2048")
    (OUT / "incontext_2048.json").write_text(json.dumps(r, indent=1))


def roundtrip() -> None:
    import torch
    from coding_convergence_v306 import eval_pool, pools_306
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tmp = OUT / "base_roundtrip"
    if not (tmp / "config.json").exists():
        m = AutoModelForCausalLM.from_pretrained("google/gemma-4-E4B-it",
                                                 dtype=torch.bfloat16)
        m.save_pretrained(str(tmp), safe_serialization=True)
        AutoTokenizer.from_pretrained("google/gemma-4-E4B-it").save_pretrained(str(tmp))
        del m
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    _, probes, _ = pools_306()
    llm = get_llm(ModelConfig(runtime="transformers", name=str(tmp), device="auto",
                              temperature=0.0, max_new_tokens=512))
    r = eval_pool(llm, probes, "probe/base-roundtrip")
    (OUT / "roundtrip.json").write_text(json.dumps(
        {"passed": r["passed"], "expected_if_loadpath_innocent": 7,
         "rows": [{"task_id": x["task_id"], "pass": x["pass"]} for x in r["rows"]]},
        indent=1))
    print(f"round-trip base probe: {r['passed']}/10 (in-process base was 7)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["incontext", "roundtrip"], required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    incontext_2048() if args.phase == "incontext" else roundtrip()


if __name__ == "__main__":
    main()
