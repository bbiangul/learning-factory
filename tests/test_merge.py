"""Adapter merging / composition (PRD §17b): union of stub adapters, the end-to-end
multi-domain retention payoff, and the real PEFT 'cat' merge."""
import tempfile
from pathlib import Path

import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.db import Database
from learning_core.learning.controller import SelfImprovementController
from learning_core.learning.trainer import StubTrainer, merge_stub_adapters
from learning_core.llm.embedder import StubEmbedder
from learning_core.llm.gateway import StubLLM

DIM = 64


def test_merge_stub_adapters_unions_pairs_and_knowledge(tmp_path):
    StubTrainer().train([{"input": "teach alpha", "ideal_output": "The alpha principle."}],
                        tmp_path / "a", "m")
    StubTrainer().train([{"input": "teach beta", "ideal_output": "The beta rule."}],
                        tmp_path / "b", "m")
    merged = merge_stub_adapters([str(tmp_path / "a" / "adapter.json"),
                                  str(tmp_path / "b" / "adapter.json")], tmp_path / "m")
    import json
    data = json.loads(Path(merged).read_text())
    assert "alpha" in data["knowledge"] and "beta" in data["knowledge"]


def _setup(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb, llm = StubEmbedder(dim=DIM), StubLLM()
    settings = Settings(model=ModelConfig(runtime="stub"),
                        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
                        adapter=AdapterConfig(registry_dir=str(tmp_path / "ad")))
    ctrl = SelfImprovementController(db, llm, emb, settings)
    return db, llm, ctrl


def _make_pack(db, name, keyword, fact):
    pid = db.create_domain_pack(name)
    db.conn.execute("INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
                    (pid, f"task {name}", '{"keywords": ["%s"]}' % keyword))
    db.conn.execute("INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                    "approved_by) VALUES (?,?,?, 'user')", (pid, f"teach {keyword}", fact))
    db.conn.commit()
    return pid


def test_merge_and_evaluate_retains_all_domains(tmp_path):
    db, llm, ctrl = _setup(tmp_path)
    pack_a = _make_pack(db, "alpha-dom", "alpha", "The alpha principle governs systems.")
    pack_b = _make_pack(db, "beta-dom", "beta", "The beta rule constrains outputs.")

    ra = ctrl.train_and_gate(pack_a)
    rb = ctrl.train_and_gate(pack_b)
    assert ra["status"] == "deployed" and rb["status"] == "deployed"

    # FORGETTING: with only adapter B active, domain A regresses (single adapter ≠ both)
    assert ctrl.measure(pack_a)["weightsonly"] == 0.0

    # MERGE: compose both → the merged adapter must retain BOTH domains
    out = ctrl.merge_and_evaluate([ra["adapter_id"], rb["adapter_id"]])
    assert out["per_pack"][pack_a]["weightsonly"] > 0.0   # domain A recovered
    assert out["per_pack"][pack_b]["weightsonly"] > 0.0   # domain B retained
    assert out["mean_wholesystem"] > 0.0
    # the merged adapter is registered and deployed
    row = db.conn.execute("SELECT status FROM adapter WHERE id=?",
                          (out["merged_adapter_id"],)).fetchone()
    assert row["status"] == "champion"
    db.close()


# ── real PEFT merge ──────────────────────────────────────────────────────────
def test_real_peft_cat_merge(tmp_path):
    pytest.importorskip("torch")
    pytest.importorskip("peft")
    from learning_core.llm.gateway import TransformersLLM
    from learning_core.learning.trainer import PeftTrainer, merge_peft_adapters

    TINY = "hf-internal-testing/tiny-random-LlamaForCausalLM"
    try:
        llm = TransformersLLM(ModelConfig(name=TINY, device="cpu", temperature=0.0))
    except Exception as e:
        pytest.skip(f"model unavailable: {e}")

    a = PeftTrainer(epochs=2, lr=1e-2, r=4).train(
        [{"input": "Q: a?", "ideal_output": "A: alpha"}], tmp_path / "a", TINY)
    b = PeftTrainer(epochs=2, lr=1e-2, r=4).train(
        [{"input": "Q: b?", "ideal_output": "A: beta"}], tmp_path / "b", TINY)
    merged = merge_peft_adapters(TINY, [a, b], tmp_path / "merged", combination_type="cat")

    assert (Path(merged) / "adapter_model.safetensors").exists()
    # the merged adapter loads and generates through our gateway
    llm.set_adapter(merged)
    assert isinstance(llm.generate("Q: a?\n", max_new_tokens=4), str)
    llm.set_adapter(None)
