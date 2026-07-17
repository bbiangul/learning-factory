"""Engine.learn / learn_from_episodes — the single self-improvement orchestrator (I1) proven on
the stub backend: route → prepare → apply per lane → train+gate → re-measure, plus the
failure→lesson→relearn loop. (Gate internals are proven in test_self_improvement.py.)"""
import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine
from learning_core.learning.prepare import WeightsRecipe

DIM = 64
KWS = '["shear", "bending", "moment", "reinforcement"]'

# A >120-word exemplar memorandum (way-of-working cues + the domain keywords) → weights lane;
# exemplar + augment=False means prepare needs no llm.tok, so it runs on the stub.
MEMO = ("MEMORANDUM\nRe: reinforced concrete beam design conventions. This memorandum documents the "
        "structure, format, and professional register our firm uses when presenting a beam design "
        "deliverable. The analysis must lead with how shear and bending moment govern member capacity, "
        "then show how reinforcement resists tension at the critical section. The expected register is "
        "precise and quantitative, and the format always states assumptions, then the governing shear "
        "and bending checks, then the reinforcement schedule, then the moment capacity conclusion. This "
        "is the way an expert engineer drafts and presents the deliverable, and the conventions here "
        "describe the tone, structure, and ordering rather than any single lookup fact about shear or "
        "bending or moment or reinforcement values.")


@pytest.fixture
def engine(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "t.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    eng = Engine(settings)
    pack = eng.db.create_domain_pack("structural-eng", occupation="structural engineer")
    eng.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Design a reinforced concrete beam.", "", '{"keywords": %s}' % KWS))
    eng.db.conn.commit()
    yield eng, pack
    eng.close()


def test_learn_routes_and_applies_each_lane(engine):
    eng, pack = engine
    content = [
        {"text": "A bending moment is defined as the internal moment that causes a beam to bend."},
        {"text": "As of today, rebar prices are $1,200 per ton, up 3% this quarter."},
        {"text": "Procedure: 1. First, compute loads. 2. Then size reinforcement. Follow this checklist."},
        {"text": MEMO},
    ]
    res = eng.learn(pack, content, recipe=WeightsRecipe(augment=False, target_examples=4),
                    auto_train=False)
    lanes = {d["lane"] for d in res["routed"]}
    assert {"rag", "agentic_rag", "skill", "weights"} <= lanes        # all four lanes exercised
    assert res["applied"]["rag"]["chunks_added"] >= 1                 # fact ingested to RAG
    assert "skill_id" in res["applied"]["skill"]                      # skill persisted
    assert res["applied"]["weights"]["examples_staged"] >= 1          # weights examples staged
    # staged examples really landed in the DB for the trainer
    n = eng.db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?", (pack,)).fetchone()["c"]
    assert n >= 1


def test_learn_trains_and_gates_weights(engine):
    eng, pack = engine
    res = eng.learn(pack, [{"text": MEMO}],
                    recipe=WeightsRecipe(augment=False, target_examples=4), auto_train=True)
    assert res["gate"] is not None
    assert res["gate"]["status"] in ("deployed", "rolled_back")       # the gate actually decided
    assert "score_gates" in res["gate"]
    assert "median_delta" in res["gate"]["score_gates"]["wholesystem"]
    assert "wholesystem" in res["score_before"] and "wholesystem" in res["score_after"]
    # the decision was persisted to the pack's score history (the climb the UI graphs)
    hist = eng.db.conn.execute("SELECT score_history_json FROM domain_pack WHERE id=?",
                               (pack,)).fetchone()["score_history_json"]
    assert res["gate"]["status"] in hist


def test_learn_from_episodes_closes_the_failure_loop(engine):
    eng, pack = engine
    from learning_core.learning.tools import log_episode
    log_episode(eng.db, task="ask", user_request="How is shear capacity checked?",
                result="I don't know.", success_score=0.0)        # a failure to learn from
    out = eng.learn_from_episodes(pack, since_id=0, auto_train=False)
    assert out["lessons"] >= 1                                     # mined a lesson from the failure
    assert out["learned"] is not None                             # and routed it back through learn()
    assert out["learned"]["routed"]                               # the lesson was routed to a lane
