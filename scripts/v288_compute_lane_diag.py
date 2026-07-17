"""Diagnose WHY the v288 finance compute lane missed 0/6. Load the model once,
reproduce compute_via_code with prompt variants, dump the generated code + the
None-reason. Determines: harness artifact (RESPOSTA scaffold) vs genuine lane fail."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from learning_core.learning.production import (  # noqa: E402
    compute_via_code, computational_request, is_safe_compute_code,
    run_sandboxed_compute)
import head2head_v288_finance as f  # noqa: E402

llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                  temperature=0.0, max_new_tokens=800))

# context = the two relevant rules (superset of what retrieval would surface)
CTX_TAX = f.RULE_TAX
CTX_PD = f.RULE_PERDIEM

cases = [
    ("eff_500k_WITH_respfmt", "Calculate the effective rate (aliquota efetiva) under Simples "
     "Nacional Anexo I for a commercial company with RBT12 of R$ 500000." + f.NUM_FMT, CTX_TAX),
    ("eff_500k_BARE", "Calculate the effective rate (aliquota efetiva) under Simples "
     "Nacional Anexo I for a commercial company with RBT12 of R$ 500000.", CTX_TAX),
    ("perdiem_WITH_respfmt", "Calculate the total per-diem for a 5-day domestic trip." + f.NUM_FMT, CTX_PD),
    ("perdiem_BARE", "Calculate the total per-diem for a 5-day domestic trip.", CTX_PD),
]

for name, prompt, ctx in cases:
    print("\n" + "=" * 70)
    print(name, "| computational_request:", computational_request(prompt))
    captured = {}
    orig = llm.generate

    def cap_gen(p, **kw):
        out = orig(p, **kw)
        captured["prompt"] = p
        captured["out"] = out
        return out

    llm.generate = cap_gen
    res = compute_via_code(prompt, ctx, llm.generate, run_sandboxed_compute)
    llm.generate = orig
    print("--- LAST generated text (head 900) ---")
    print((captured.get("out") or "")[:900])
    # try to extract + run the last code block to see the failure precisely
    import re
    m = re.findall(r"```(?:python)?\s*\n(.*?)```", captured.get("out", ""), re.S)
    if m:
        code = m[-1].strip()
        print("--- extracted code ---\n", code)
        print("is_safe:", is_safe_compute_code(code))
        print("sandbox stdout:", repr(run_sandboxed_compute(code)))
    else:
        print("--- NO fenced code block found ---")
    print(">>> compute_via_code returned:", None if res is None else res.get("answer"))
