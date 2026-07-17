"""Unit tests for reasoning strategies (H2 best_of_n, H3 agentic_solve) — pure composition,
no model. Proves the strategies wire the lanes correctly before we spend cloud/GPU on them."""
from learning_core.learning.reasoning import agentic_solve, best_of_n


class FakeLLM:
    """Scriptable LLM: routes by a marker in the prompt so we can assert control flow."""
    def __init__(self):
        self.prompts = []

    def generate(self, prompt, **kw):
        self.prompts.append(prompt)
        if "BEST CANDIDATE NUMBER" in prompt:
            return "Candidate 2 is best."          # selector picks #2
        if "key sub-questions" in prompt:
            return "1. liability\n2. remedies\n3. next steps"
        if "DEFICIENCIES" in prompt:
            return "- missing escalation criteria"
        if "REVISED final deliverable" in prompt:
            return "FINAL"
        return "DRAFT"

    def set_adapter(self, path):
        pass

    @property
    def active_adapter(self):
        return None


def test_best_of_n_self_selects():
    llm = FakeLLM()
    seen = []

    def answer_fn(task, **kw):
        seen.append(kw.get("temperature"))
        return f"candidate-{len(seen)}"

    out = best_of_n(llm, answer_fn, "do the task", n=4, temperature=0.9)
    assert len(seen) == 4                       # sampled N times
    assert all(t == 0.9 for t in seen)          # temperature forwarded to the system answer
    assert out["selected"] == 1                 # picked candidate #2 (index 1)
    assert out["answer"] == "candidate-2"
    assert len(out["candidates"]) == 4


def test_best_of_n_bad_selection_falls_back():
    class NoNumberLLM(FakeLLM):
        def generate(self, prompt, **kw):
            return "the second one"             # no digit → fallback to index 0
    out = best_of_n(NoNumberLLM(), lambda t, **k: "X", "task", n=3)
    assert out["selected"] == 0


def test_agentic_solve_composes_lanes():
    llm = FakeLLM()
    grounded = []

    def ground_fn(q):
        grounded.append(q)
        return f"facts about {q}"

    verified = []

    def verify_fn(ans):
        verified.append(ans)
        return "0 unsupported claims"

    out = agentic_solve(llm, "draft a memo", skill="CHECKLIST: be rigorous",
                        ground_fn=ground_fn, verify_fn=verify_fn)
    assert out["plan"] == ["liability", "remedies", "next steps"]   # decomposed
    assert grounded == ["liability", "remedies", "next steps"]       # grounded EACH sub-question
    assert out["grounding_used"] is True
    assert verified and verified[0] == out["draft"]                  # verifier ran on the draft
    assert out["answer"] == "FINAL"                                  # returns the revised deliverable
    # skill checklist threaded into draft + revise prompts
    assert any("CHECKLIST: be rigorous" in p for p in llm.prompts)


def test_agentic_solve_runs_without_optional_lanes():
    out = agentic_solve(FakeLLM(), "task")       # no ground_fn / verify_fn
    assert out["answer"] == "FINAL"
    assert out["grounding_used"] is False
