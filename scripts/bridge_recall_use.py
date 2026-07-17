"""v272b: teach the recall->use BRIDGE explicitly.

v272 isolated the broken link: generic branch-coding skill 1.0 (unseen
tables), tax rules in weights (v269), but blind tax code 0.0 in every arm —
the model cannot COMPOSE recalled knowledge with the skill. Hypothesis
(F11-shaped): the composition must be demonstrated in the training data.
Corpus: blind tax prompts whose worked output FIRST writes the Anexo I table
from memory, THEN the selection loop. If the bridge is learnable, blind
first-attempt jumps off 0.0; unseen RBT12 values keep it honest (the loop
must compute, not memorize answers).

Run: .venv/bin/python scripts/bridge_recall_use.py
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

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
import self_correct_compute as sc  # noqa: E402
import prerequisite_curriculum as pq  # noqa: E402
import internalize_real_tax_pt as tax  # noqa: E402

OUT = Path("docs/runs/v272b_bridge_recall_use_20260704")

TABLE_CODE = ("TABELA = [(180000.00, 4.00, 0), (360000.00, 7.30, 5940), "
              "(720000.00, 9.50, 13860), (1800000.00, 10.70, 22500)]")


def worked_bridge(v: float) -> str:
    return ("```python\n"
            "# Anexo I (de memoria): (limite superior, aliquota nominal %, parcela a deduzir)\n"
            f"{TABLE_CODE}\n"
            f"RBT12 = {v:.2f}\n"
            "for limite, nominal, deducao in TABELA:\n"
            "    if RBT12 <= limite:\n"
            "        efetiva = (RBT12 * nominal/100 - deducao) / RBT12 * 100\n"
            "        break\n"
            "print('ANSWER:', round(efetiva, 2))\n```")


def build_corpus(n: int = 250):
    rng = random.Random(454545)
    out = []
    for _ in range(n):
        v = round(rng.uniform(60000, 1750000), 2)
        out.append({"input": pq.BLIND_TAX.format(
                        q=f"Calcule a aliquota efetiva do Anexo I para RBT12 de R$ {v:.2f}."),
                    "ideal_output": worked_bridge(v)})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v272b_"))
    corpus = build_corpus()
    # verify: every worked output executes to the mechanical ground truth
    for e in corpus[:20]:
        inner = e["ideal_output"].split("```python\n")[1].split("```")[0]
        v = float(inner.split("RBT12 = ")[1].split("\n")[0])
        got = sc.answer_of(pq.run_code(inner, work))
        assert got == tax.effective(v), (got, tax.effective(v))
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    print(f"corpus {len(corpus)} bridge examples; worked outputs execute to ground truth", flush=True)

    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=500))
    tax_eval = sc.compute_instances(707070, 12)  # unseen values (same eval as v270/v270b/v272)

    if not (OUT / "adapter" / "adapter_config.json").exists():
        # bridge corpus + the v269 rule corpus (keep the rule knowledge fresh)
        rule_corpus = [json.loads(l) for l in
                       Path("docs/runs/v269_real_tax_pt_internalization_20260704/corpus.jsonl").read_text().splitlines()]
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16, target_modules=language_lora_targets(llm) or None,
                    max_length=640).train(
            [{"input": chat(llm, "QUESTION: " + e["input"]), "ideal_output": e["ideal_output"]}
             for e in corpus + rule_corpus],
            OUT / "adapter", llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("trained bridge adapter", flush=True)

    llm.set_adapter(str(OUT / "adapter"))
    blind = pq.tax_blind_rate(llm, tax_eval, work)
    # also confirm rule knowledge survived (L1-style spot check via the v269 ladder)
    rules_ok = tax.run(llm, str(OUT / "adapter"), tax.EVAL_SEED, "rule-ladder (post-bridge)")
    res = {"blind_tax_after_bridge": blind,
           "reference": {"direct/prereq/prereq+tax (v272)": 0.0, "v270 regressed": 0.0},
           "rule_ladder_post_bridge": rules_ok,
           "verdict": ("BRIDGE LEARNED — composition was the missing link" if blind >= 0.5 else
                       "bridge partially learned" if blind > 0.1 else
                       "bridge NOT learned — composition remains the ceiling")}
    (OUT / "results.json").write_text(json.dumps(res, indent=1))
    print(f"blind tax after BRIDGE training: {blind} (was 0.0 in all v272 arms)", flush=True)
    print(res["verdict"], flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
