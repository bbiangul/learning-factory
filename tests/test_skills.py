"""P2 — skills, self-authored validators, inner-suite runner, regression gate (PRD §10.1,§11)."""
import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.db import Database
from learning_core.learning.controller import SelfImprovementController
from learning_core.learning.skills import (create_skill, extract_skill_from_text,
                                           propose_validator, run_inner_suite,
                                           validate_skill_structure)
from learning_core.llm.embedder import StubEmbedder
from learning_core.llm.gateway import StubLLM

DIM = 32


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db", embed_dim=DIM)
    yield d
    d.close()


def test_extract_skill_from_numbered_text():
    card = extract_skill_from_text("1. Open the file\n2. Read the header\n3. Save output")
    assert len(card["steps"]) == 3
    assert card["steps"][0]["intent"] == "Open the file"


def test_intent_only_skill_stays_draft(db):
    pack = db.create_domain_pack("p")
    card = extract_skill_from_text("1. do a thing\n2. do another")
    sid = create_skill(db, domain_pack_id=pack, name=card["name"], steps=card["steps"])
    # no tool/postcondition → not replayable → stays draft (PRD §10.1)
    assert validate_skill_structure(db, sid) is False
    assert db.conn.execute("SELECT status FROM skill WHERE id=?", (sid,)).fetchone()["status"] == "draft"


def test_skill_with_postconditions_becomes_tested(db):
    pack = db.create_domain_pack("p")
    steps = [{"intent": "download edital", "tool": "download_file",
              "args": {"url": "x"}, "expected_postcondition": "file exists"}]
    sid = create_skill(db, domain_pack_id=pack, name="dl", steps=steps)
    assert validate_skill_structure(db, sid) is True
    assert db.conn.execute("SELECT status FROM skill WHERE id=?", (sid,)).fetchone()["status"] == "tested"


def test_self_authored_validator_and_provenance(db):
    pack = db.create_domain_pack("p")
    eid = propose_validator(db, domain_pack_id=pack, question_or_task="2+2?",
                            pass_criteria={"kind": "contains", "all": ["4"]}, author="model")
    row = db.conn.execute("SELECT author, status FROM eval_case WHERE id=?", (eid,)).fetchone()
    assert row["author"] == "model" and row["status"] == "draft"


def test_inner_suite_grades_against_answer_fn(db):
    pack = db.create_domain_pack("p")
    propose_validator(db, domain_pack_id=pack, question_or_task="say four",
                      pass_criteria={"kind": "contains", "all": ["four"]}, author="model")
    propose_validator(db, domain_pack_id=pack, question_or_task="say five",
                      pass_criteria={"kind": "contains", "all": ["five"]}, author="model")
    out = run_inner_suite(db, pack, answer_fn=lambda q: "the answer is four")
    assert out["total"] == 2 and out["passed"] == 1


def test_regression_gate_blocks_deploy_that_breaks_a_test(tmp_path):
    """Even if GDPval would rise, a candidate that regresses an inner test is rolled back."""
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb, llm = StubEmbedder(dim=DIM), StubLLM()
    settings = Settings(model=ModelConfig(runtime="stub"),
                        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
                        adapter=AdapterConfig(registry_dir=str(tmp_path / "ad")))
    ctrl = SelfImprovementController(db, llm, emb, settings)
    pack = db.create_domain_pack("p")
    db.conn.execute("INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
                    (pack, "task", '{"keywords":["alpha"]}'))
    # an inner test the BASE model passes but a trained adapter would break:
    # base answers "I don't know..." (no 'alpha'); require the answer to NOT contain 'alpha'
    propose_validator(db, domain_pack_id=pack, question_or_task="control",
                      pass_criteria={"kind": "regex", "pattern": "^(?!.*alpha).*$"}, author="user")
    db.conn.execute("UPDATE eval_case SET status='approved' WHERE domain_pack_id=?", (pack,))
    # training example injects 'alpha' into all answers → raises GDPval but breaks the control
    db.conn.execute("INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                    "approved_by) VALUES (?,?,?, 'user')", (pack, "q", "alpha alpha"))
    db.conn.commit()

    res = ctrl.train_and_gate(pack)
    assert res["north_star_up"] is True            # GDPval did improve
    assert res["no_regression"] is False           # but a test regressed
    assert res["status"] == "rolled_back"          # → blocked
    db.close()
