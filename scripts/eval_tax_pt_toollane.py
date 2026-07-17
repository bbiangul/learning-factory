"""v269b: tax ladder through the compute-tool lane (legitimate path C).

Loads the v269 internalized adapter into a real Engine and answers the SAME
Portuguese tax ladder through Engine.answer_production. The compute lane makes
the model write the effective-rate formula FROM ITS INTERNALIZED RULES (no
notes in context) and a sandbox executes the arithmetic — composition of
weight-resident knowledge + tool execution, not memorized arithmetic.

Compares three lanes on the same ladder:
  bare adapter (weights only, v269)  vs  adapter + compute-tool lane.

Run: .venv/bin/python scripts/eval_tax_pt_toollane.py
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import AdapterConfig, EmbeddingConfig, GraderConfig, ModelConfig, Settings  # noqa: E402
from learning_core.engine import Engine  # noqa: E402
import internalize_real_tax_pt as t  # noqa: E402

OUT = Path("docs/runs/v269b_tax_pt_toollane_20260704")
ADAPTER = "docs/runs/v269_real_tax_pt_internalization_20260704/adapter"


def parse_any(text: str):
    """Accept the ladder's RESPOSTA: and the compute lane's ANSWER: outputs."""
    val = t.parse(text)
    if val is not None:
        return val
    ms = re.findall(r"ANSWER:\s*R?\$?\s*([\d.,]+)", text, re.I)
    if not ms:
        return None
    raw = ms[-1].strip().rstrip(".")
    if "," in raw and "." in raw:
        raw = raw.replace(".", "").replace(",", ".")
    elif "," in raw:
        raw = raw.replace(",", ".")
    try:
        return round(float(raw), 2)
    except ValueError:
        return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="v269b_"))
    s = Settings(db_path=str(tmp / "e.db"),
                 model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                                   device="auto", temperature=0.0, max_new_tokens=500),
                 embedding=EmbeddingConfig(runtime="stub", dim=16),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp / "a")))
    eng = Engine(s)
    eng.llm.set_adapter(ADAPTER)  # load the internalized weights
    pack = eng.db.create_domain_pack("tax-pt")

    per = {}
    routes = {}
    for it in t.ladder(t.EVAL_SEED):
        res = eng.answer_production(it["prompt"])
        text = res.get("answer") or res.get("response") or ""
        ok = 1.0 if parse_any(text) == round(float(it["answer"]), 2) else 0.0
        per.setdefault(it["level"], []).append(ok)
        routes[it["id"]] = res.get("route")
        print(f"  {it['id']:20s} {ok} route={res.get('route')}", flush=True)
    scored = {l: round(sum(v) / len(v), 3) for l, v in sorted(per.items())}
    scored["mean"] = round(sum(sum(v) for v in per.values()) / sum(len(v) for v in per.values()), 3)
    print("adapter + compute-tool lane:", json.dumps(scored), flush=True)

    report = {"bare_adapter_v269": {"L0": 0.0, "L1": 1.0, "L2": 0.0, "L3": 1.0, "L4": 0.5, "mean": 0.5},
              "adapter_plus_tool_lane": scored, "routes": routes}
    (OUT / "results.json").write_text(json.dumps(report, indent=1))
    eng.close()
    print("done", flush=True)


if __name__ == "__main__":
    main()
