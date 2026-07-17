import json

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                  ModelConfig, Settings)
from learning_core.engine import Engine
from learning_core.learning.trainer import (derive_adapter_scope_terms,
                                            promote_champion, register_adapter)


def _engine(tmp_path):
    return Engine(Settings(
        db_path=str(tmp_path / "scope.db"), model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    ))


def test_adapter_scope_is_induced_from_arbitrary_verified_inputs(tmp_path):
    engine = _engine(tmp_path)
    pack = engine.db.create_domain_pack("arbitrary private SDK")
    ids = []
    for index in range(12):
        token = "VORLAX" if index % 2 == 0 else "BETRIX"
        ids.append(engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by) "
            "VALUES (?,?,?,'user')",
            (pack, f"Implement the private Python pipeline using {token}(width=3); "
             "return a code block built containing prose.",
             "verified code"),
        ).lastrowid)
    engine.db.conn.commit()
    terms = derive_adapter_scope_terms(engine.db, ids)
    assert "vorlax" in terms and "betrix" in terms
    assert "python" not in terms and "pipeline" not in terms
    assert not ({"block", "built", "containing", "prose"} & set(terms))

    artifact = tmp_path / "scoped-adapter.json"
    artifact.write_text(json.dumps({
        "base_model": "stub", "pairs": {}, "knowledge": ["private_capability"],
    }))
    adapter_id = register_adapter(
        engine.db, domain_pack_id=pack, name="arbitrary-scope", path=str(artifact),
        base_model="stub", train_example_ids=ids,
    )
    promote_champion(engine.db, adapter_id)
    engine.llm.set_adapter(str(artifact))

    assert engine._pack_adapter_for_question(pack, "Apply VORLAX(width=4).") == str(artifact)
    assert engine._pack_adapter_for_question(pack, "What is 7 + 8?") is None
    general = engine.ask("What is 7 + 8?", domain_pack_id=pack, closed_book=True)
    assert general["adapter_scope"] == {"available": True, "applied": False}
    assert general["grounding"]["level"] == "base_weights"
    assert engine.llm.active_adapter == str(artifact)
    specialist = engine.ask(
        "Apply BETRIX(width=2).", domain_pack_id=pack, closed_book=True,
    )
    assert specialist["adapter_scope"] == {"available": True, "applied": True}
    assert specialist["grounding"]["level"] == "trained_weights"
    engine.close()


def test_scope_induction_is_name_invariant(tmp_path):
    engine = _engine(tmp_path)
    results = []
    for pack_name, token in (("first", "QANVOR"), ("second", "ZELTRIX")):
        pack = engine.db.create_domain_pack(pack_name)
        ids = []
        for _ in range(8):
            ids.append(engine.db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by) "
                "VALUES (?,?,?,'user')",
                (pack, f"Complete the workflow with {token}(bias=2).", "verified"),
            ).lastrowid)
        engine.db.conn.commit()
        results.append(derive_adapter_scope_terms(engine.db, ids))
    assert results[0] == ["qanvor"]
    assert results[1] == ["zeltrix"]
    engine.close()


def test_scope_induction_uses_repeated_proper_name_not_lowercase_instructions(tmp_path):
    engine = _engine(tmp_path)
    pack = engine.db.create_domain_pack("proper-name")
    ids = []
    for _ in range(8):
        ids.append(engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by) "
            "VALUES (?,?,?,'user')",
            (pack, 'Complete a private workflow for Ashvane Loom.\n"""Named policy."""\n'
                   '"""Public service."""', "verified"),
        ).lastrowid)
    engine.db.conn.commit()

    assert derive_adapter_scope_terms(engine.db, ids) == ["ashvane"]
    engine.close()


def test_scope_induction_uses_explicit_repository_identifiers(tmp_path):
    engine = _engine(tmp_path)
    pack = engine.db.create_domain_pack("repository-work")
    ids = []
    for repository in ("owner/python-nameparser", "org/oemof-solph",
                       "team/mc-server-dashboard-v2"):
        ids.append(engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by) "
            "VALUES (?,?,?,'user')",
            (pack, f"QUESTION: Maintain repository `{repository}`.\n"
                   "ISSUE\nBOUNDED RELEVANT SOURCE CONTEXT", "verified patch"),
        ).lastrowid)
    engine.db.conn.commit()

    terms = derive_adapter_scope_terms(engine.db, ids)
    assert set(terms) == {"python-nameparser", "oemof-solph", "mc-server-dashboard-v2"}
    assert not ({"question", "issue", "bounded", "relevant", "source", "context"} & set(terms))
    assert engine._scope_matches(terms, "Fix owner/python-nameparser issue 10")
    assert not engine._scope_matches(terms, "Fix an unrelated Python repository")
    engine.close()


def test_legacy_adapter_scope_is_backfilled_without_retraining(tmp_path):
    engine = _engine(tmp_path)
    pack = engine.db.create_domain_pack("legacy")
    ids = []
    for _ in range(6):
        ids.append(engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by) "
            "VALUES (?,?,?,'user')",
            (pack, "Apply KELVORA(boost=2) in the private workflow.", "verified"),
        ).lastrowid)
    engine.db.conn.commit()
    artifact = tmp_path / "legacy-adapter.json"
    artifact.write_text(json.dumps({"base_model": "stub", "pairs": {},
                                    "knowledge": ["legacy_capability"]}))
    adapter_id = register_adapter(
        engine.db, domain_pack_id=pack, name="legacy-adapter", path=str(artifact),
        base_model="stub", train_example_ids=ids,
    )
    promote_champion(engine.db, adapter_id)
    # A non-empty stale scope must also be recalibrated, not only old NULL/[] rows.
    engine.db.conn.execute(
        "UPDATE adapter SET scope_terms_json='[\"public\"]' WHERE id=?", (adapter_id,)
    )
    engine.db.conn.commit()
    engine.close()

    reopened = _engine(tmp_path)
    row = reopened.db.conn.execute(
        "SELECT scope_terms_json FROM adapter WHERE id=?", (adapter_id,),
    ).fetchone()
    assert json.loads(row["scope_terms_json"]) == ["kelvora"]
    assert reopened._pack_adapter_for_question(pack, "Use KELVORA(boost=1).") == str(artifact)
    assert reopened._pack_adapter_for_question(pack, "What is 2 + 2?") is None
    reopened.close()
