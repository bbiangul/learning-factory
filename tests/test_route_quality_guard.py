"""F42 (v292): the merit gate must refuse an adapter that raises the AGGREGATE score
while REGRESSING a working lane/route.

Root cause (v291 domain-2 iter4): train_and_gate deployed an adapter that lifted the
aggregate whole-system/weights numbers but turned 8/8 held-out compute tasks into
compute_failed — the gate is blind to per-route quality. The route-quality guard
re-answers a set of route probes with baseline vs candidate and vetoes promotion if a
probe the baseline answered correctly (via a real route) the candidate now fails."""
import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.db import Database
from learning_core.learning.controller import SelfImprovementController
from learning_core.learning.production import compute_failed_answer
from learning_core.llm.embedder import StubEmbedder
from learning_core.llm.gateway import StubLLM

DIM = 64
RUBRIC_KWS = ["shear", "bending", "moment", "reinforcement"]


@pytest.fixture
def setup(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb = StubEmbedder(dim=DIM)
    llm = StubLLM()
    settings = Settings(
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    pack = db.create_domain_pack("structural-eng", occupation="structural engineer")
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Design a reinforced concrete beam for the given span.", "",
         '{"keywords": %s}' % str(RUBRIC_KWS).replace("'", '"')))
    db.add_chunk(text="Shear and bending govern beam design.",
                 embedding=emb.embed(["shear bending beam"])[0], domain_pack_id=pack)
    for inp, out in [
        ("What governs beam capacity?",
         "Bending moment and shear force govern; reinforcement resists tension."),
        ("Explain reinforcement in concrete.",
         "Steel reinforcement resists bending and shear in reinforced concrete.")]:
        db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
            "VALUES (?,?,?, 'user')", (pack, inp, out))
    db.conn.commit()
    ctrl = SelfImprovementController(db, llm, emb, settings)
    yield db, llm, ctrl, pack
    db.close()


# A frozen compute probe: baseline (bare model, active_adapter is None) answers it via
# the compute_tool route; the candidate adapter (active_adapter set) breaks the lane.
PROBE = [{"id": "compute_500", "prompt": "Compute the per-diem total.",
          "expected": 500.0, "kind": "num"}]


def test_candidate_that_breaks_the_compute_lane_is_rolled_back(setup):
    """The v291 D2 failure, reproduced: aggregate rises (would deploy) BUT the candidate
    turns a working compute route into compute_failed → the guard vetoes → rolled_back."""
    db, llm, ctrl, pack = setup

    def route_answer_fn(prompt, pack_id):
        # baseline = bare model (no adapter) answers correctly via compute_tool;
        # candidate = trained adapter active → the lane now fails loudly.
        if llm.active_adapter is None:
            return "ANSWER: 500.0", "compute_tool"
        return compute_failed_answer(prompt), "compute_failed"

    ctrl.route_probes = PROBE
    ctrl.route_answer_fn = route_answer_fn

    result = ctrl.train_and_gate(pack)

    # the aggregate gate on its own WOULD have deployed (north-star rose)…
    assert result["north_star_up"] is True
    assert result["candidate"]["wholesystem"] > result["baseline"]["wholesystem"]
    # …but the route guard caught a working lane regressing and vetoed the promotion.
    assert result["status"] == "rolled_back"
    rg = result["route_guard"]
    assert rg is not None and len(rg["lane_regressions"]) == 1
    reg = rg["lane_regressions"][0]
    assert reg["baseline_route"] == "compute_tool"
    assert reg["candidate_route"] == "compute_failed"
    # the adapter was actually rolled back and the prior (base) restored
    assert llm.active_adapter is None
    rolled = db.conn.execute("SELECT status FROM adapter WHERE id=?",
                             (result["adapter_id"],)).fetchone()
    assert rolled["status"] == "rolled_back"


def test_genuinely_better_candidate_still_deploys(setup):
    """When the candidate keeps every working lane (no route regresses), a real aggregate
    improvement still deploys — the guard only blocks regressions, never gains."""
    db, llm, ctrl, pack = setup

    def route_answer_fn(prompt, pack_id):
        return "ANSWER: 500.0", "compute_tool"      # both baseline and candidate pass

    ctrl.route_probes = PROBE
    ctrl.route_answer_fn = route_answer_fn

    result = ctrl.train_and_gate(pack)
    assert result["status"] == "deployed"
    assert result["route_guard"]["lane_regressions"] == []
    champ = db.conn.execute("SELECT status FROM adapter WHERE id=?",
                            (result["adapter_id"],)).fetchone()
    assert champ["status"] == "champion"


def test_probe_provider_may_be_a_callable(setup):
    """route_probes may be a callable(pack_id) -> list, resolved per gate call."""
    db, llm, ctrl, pack = setup
    seen = {}

    def provider(pid):
        seen["pack"] = pid
        return PROBE

    def route_answer_fn(prompt, pack_id):
        if llm.active_adapter is None:
            return "ANSWER: 500.0", "compute_tool"
        return compute_failed_answer(prompt), "compute_failed"

    ctrl.route_probes = provider
    ctrl.route_answer_fn = route_answer_fn
    result = ctrl.train_and_gate(pack)
    assert seen["pack"] == pack
    assert result["status"] == "rolled_back"


def test_no_probes_is_a_clean_noop_guard(setup):
    """With no route probes wired the guard never fires — the aggregate gate is unchanged
    and a real improvement deploys exactly as before (backward compatibility)."""
    db, llm, ctrl, pack = setup
    result = ctrl.train_and_gate(pack)           # route_probes left at default (None)
    assert result["status"] == "deployed"
    assert result["route_guard"] is None
