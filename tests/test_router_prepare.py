"""The automatic pipeline's two linchpins: content router + data preparation (docs/automation_design.md)."""
from learning_core.learning.router import route_content
from learning_core.learning.prepare import WeightsRecipe, prepare, prepare_weights_examples


def test_router_sends_each_content_type_to_its_lane():
    # facts → rag
    assert route_content("A testamentary trust is defined as a trust created by a will, per "
                         "Section 112 of the Texas Estates Code.")["lane"] == "rag"
    # live → agentic_rag
    assert route_content("As of today the stock price is $182.40, up 3% year-to-date.")["lane"] == "agentic_rag"
    # procedure → skill
    assert route_content("Step 1. Greet the customer. Step 2. Verify ID. Step 3. Confirm the "
                         "reservation. This procedure must be followed for every rental.")["lane"] == "skill"
    # domain way-of-working (exemplar deliverable) → weights
    memo = ("**MEMORANDUM**\nTO: Board\nRE: Fiduciary duties. WHEREAS the directors owe a duty of "
            "care and loyalty, this memorandum analyzes the structure and reasoning a court applies, "
            "in the register expected of corporate counsel, across the following sections ...")
    assert route_content(memo)["lane"] == "weights"


def test_router_uses_llm_when_ambiguous():
    # weak heuristic signal → consult the LLM classifier
    seen = {}
    def judge(p):
        seen["called"] = True
        return "STYLE"
    r = route_content("Some general notes about the area.", generate_fn=judge)
    assert seen.get("called") and r["lane"] == "weights" and r["confidence"] == "llm"


def test_prepare_weights_uses_completion_format_not_qa():
    # Q&A format teaches fact-dumping; the recipe defaults to completion (input="")
    recipe = WeightsRecipe(augment=False)
    items = [{"text": "**MEMORANDUM** RE: a long exemplar deliverable " + "word " * 130, "prompt": "draft a memo"}]
    ex = prepare_weights_examples(items, llm=None, recipe=recipe)
    assert ex and all(e["input"] == "" for e in ex)          # completion, not (question→answer)
    assert ex[0]["ideal_output"].startswith("**MEMORANDUM**")  # the exemplar IS the way-of-working


def test_prepare_dispatches_by_lane():
    assert prepare("rag", [{"text": "a fact"}])["action"] == "ingest"
    assert prepare("skill", [{"text": "step 1 do x"}])["action"] == "write_skill"
    out = prepare("weights", [{"text": "**MEMO** " + "w " * 130}], llm=None, recipe=WeightsRecipe(augment=False))
    assert out["action"] == "train_lora" and out["examples"] and "recipe" in out
