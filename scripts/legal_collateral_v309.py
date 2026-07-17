"""v309 collateral: what did legal specialization do to CODING?

Biderman symmetry check — full FT should forget more outside the taught
domain than LoRA. Both v309 artifacts (lora adapter, fullft checkpoint) are
evaluated on the frozen v306 coding probes (base = 7/10, measured v307/308).

  .venv/bin/python scripts/legal_collateral_v309.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coding_convergence_v306 import eval_pool, pools_306  # noqa: E402
from legal_threeway_v309 import FULLFT_DIR, OUT, make_llm  # noqa: E402

BASE_CODING_PROBE = 7  # measured, v307/v308 identical walls


def main() -> None:
    _, probes, _ = pools_306()
    res = {"base_coding_probe": BASE_CODING_PROBE}

    llm = make_llm()
    llm.set_adapter(str(OUT / "adapters" / "lora"))
    r = eval_pool(llm, probes, "coding-probe/legal-lora")
    res["lora_coding_probe"] = r["passed"]
    res["lora_rows"] = [{"task_id": x["task_id"], "pass": x["pass"]} for x in r["rows"]]
    del llm

    llm = make_llm(str(FULLFT_DIR))
    r = eval_pool(llm, probes, "coding-probe/legal-fullft")
    res["fullft_coding_probe"] = r["passed"]
    res["fullft_rows"] = [{"task_id": x["task_id"], "pass": x["pass"]} for x in r["rows"]]

    (OUT / "collateral.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if not k.endswith("_rows")},
                     indent=1))


if __name__ == "__main__":
    main()
