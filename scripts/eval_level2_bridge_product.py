"""v273: LEVEL-2 through the product — the factory diagnoses and repairs its own gap.

The v272b bridge was designed by the experimenter. Here the PRODUCT controller
does it: given only (a) probe tasks with checkers and (b) a bridge-example
generator, controller.diagnose_and_bridge must itself:
  1. probe: knowledge (NL tax questions), skill (code with table given),
     composed (blind tax code) -> diagnose 'composition'
  2. stage the generator's examples, each verified by EXECUTION
  3. run the ordinary train_and_gate (dedupe, F11 framing, merit gate)
Then we verify the deployed weights blind on the unseen eval values.

Run: .venv/bin/python scripts/eval_level2_bridge_product.py
"""
from __future__ import annotations

import json
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
import self_correct_compute as sc  # noqa: E402
import prerequisite_curriculum as pq  # noqa: E402
import bridge_recall_use as br  # noqa: E402
import internalize_real_tax_pt as tax  # noqa: E402

OUT = Path("docs/runs/v273_level2_bridge_product_20260704")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v273_"))
    tmp = Path(tempfile.mkdtemp(prefix="v273e_"))
    s = Settings(db_path=str(tmp / "e.db"),
                 model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                                   device="auto", temperature=0.0, max_new_tokens=500),
                 embedding=EmbeddingConfig(runtime="stub", dim=16),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(tmp / "a")))
    eng = Engine(s)
    eng.llm.set_adapter("docs/runs/v269_real_tax_pt_internalization_20260704/adapter")
    pack = eng.db.create_domain_pack("tax-pt-bridge")

    # gate tasks for train_and_gate's held-out (gdpval_task): blind composed prompts,
    # keyword rubric = the memorized-table markers a correct bridge deliverable exhibits
    # (band limits + deductions) — exactly what the bridge internalization deploys.
    gate_vals = sc.compute_instances(818181, 4)
    # F20 (found here): substring-matched keywords must be DISCRIMINATIVE — "180000" is a
    # substring of "1800000" and "for" is ubiquitous, which inflated the baseline and made
    # the gate blind to a real improvement (first run wrongly rolled back a candidate that
    # scores 1.0 blind). These markers appear only in correct full-table bridge code:
    # F20 final fix: EXECUTABLE rubric — the gate judge runs the deliverable's code and
    # compares the printed ANSWER to mechanical ground truth. Vocabulary can't fool it.
    for it in gate_vals:
        eng.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
            "VALUES (?,?,?,?)",
            (pack, pq.BLIND_TAX.format(q=it["prompt"]),
             br.worked_bridge(it["rbt12"]), json.dumps({"exec_expected": it["answer"]})))
    eng.db.conn.commit()

    # ---- probes (the product's only inputs, besides the generator) ----
    def nl_check(expected):
        return lambda ans: tax.parse(ans) == round(expected, 2)

    def code_check(expected):
        def chk(ans):
            code = sc.extract_code(ans)
            return code is not None and sc.answer_of(pq.run_code(code, work)) == round(expected, 2)
        return chk

    rngk = random.Random(929292)
    knowledge_probes = []
    for _ in range(3):  # NL rule questions (the v269 internalized knowledge)
        v = rngk.choice([250000, 500000, 900000])
        nom, _, _ = tax.band(v)
        knowledge_probes.append((f"Qual a aliquota nominal do Anexo I para RBT12 de R$ {v}?" + tax.FMT,
                                 nl_check(nom)))
    skill_probes = [(it["prompt"], code_check(it["answer"]))
                    for it in pq.prereq_instances(939393, 3)]   # table GIVEN in prompt
    composed_probes = [(pq.BLIND_TAX.format(q=it["prompt"]), code_check(it["answer"]))
                       for it in sc.compute_instances(949494, 3)]  # blind

    # ---- bridge generator + execution verifier ----
    def bridge_generator():
        return br.build_corpus(200)

    def verify(ex):
        inner = ex["ideal_output"].split("```python\n")[1].split("```")[0]
        v = float(inner.split("RBT12 = ")[1].split("\n")[0])
        return sc.answer_of(pq.run_code(inner, work)) == tax.effective(v)

    # ---- THE LEVEL-2 CALL: the product diagnoses and repairs ----
    import learning_core.learning.controller as ctlmod
    result = eng.controller.diagnose_and_bridge(
        pack, {"knowledge": knowledge_probes, "skill": skill_probes,
               "composed": composed_probes},
        bridge_generator, verify)
    print("diagnosis:", json.dumps(result.get("diagnosis")), flush=True)
    print("staged:", json.dumps(result.get("staged")), flush=True)
    print("gate:", json.dumps(result.get("gate", {}).get("status") if isinstance(result.get("gate"), dict) else result.get("gate")), flush=True)
    print("action:", result.get("action"), flush=True)

    # ---- final verification: blind on the standard unseen eval values ----
    blind_after = pq.tax_blind_rate(eng.llm, sc.compute_instances(707070, 12), work)
    result["blind_after_product_loop"] = blind_after
    print(f"blind tax after PRODUCT-driven bridge: {blind_after}", flush=True)
    (OUT / "results.json").write_text(json.dumps(result, indent=1, default=str))
    (OUT / "gate_full.json").write_text(json.dumps(result.get("gate"), indent=1, default=str))
    eng.close()
    print("done", flush=True)


if __name__ == "__main__":
    main()
