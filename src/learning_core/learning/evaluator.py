"""Evaluation — the fitness function (PRD §11.4, §12).

Two tiers:
  * inner-loop EvalCases: exact | contains | judge   (cheap, dense signal)
  * GDPval North-Star: LLM-judge over LOCKED tasks    (the only score that gates deploy)
"""
from __future__ import annotations

import hashlib
import re
import statistics
import unicodedata
from typing import Any, Callable, Optional

AnswerFn = Callable[[str], str]


def _json_value(value: Any) -> Any:
    """Decode JSON arguments/content when possible, preserving ordinary text."""
    if not isinstance(value, str):
        return value
    text = value.strip()
    # Local/hosted chat models commonly wrap an otherwise exact structured
    # answer in a Markdown JSON fence.  Complete-JSON stopping can terminate at
    # the closing brace before the cosmetic closing fence is emitted, so accept
    # both closed and open-only fences.  This is presentation normalization;
    # the enclosed value must still parse as JSON and is graded structurally.
    fence = re.match(r"^```(?:json)?[ \t]*\r?\n", text, flags=re.IGNORECASE)
    if fence:
        text = text[fence.end():].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
    try:
        return __import__("json").loads(text)
    except (TypeError, ValueError):
        return value.strip()


def _json_leaves(value: Any, path: tuple = ()) -> dict[tuple, Any]:
    if isinstance(value, dict):
        out = {}
        for key, child in value.items():
            out.update(_json_leaves(child, path + (str(key),)))
        return out
    if isinstance(value, list):
        out = {}
        for index, child in enumerate(value):
            out.update(_json_leaves(child, path + (index,)))
        return out
    return {path: value}


def score_tool_trajectory_response(answer: dict, target: dict) -> float:
    """Mechanically grade a native next-action trajectory challenge.

    Tool calls are compared structurally (offered name and exact JSON arguments),
    while final JSON answers receive leaf-level partial credit. This avoids the
    keyword grader rewarding a prose mention of a tool or a malformed envelope.
    """
    answer = answer if isinstance(answer, dict) else {"content": str(answer or "")}
    target_calls = target.get("tool_calls") or []
    if target_calls:
        answer_calls = answer.get("tool_calls") or []
        if len(answer_calls) != len(target_calls):
            return 0.0
        scores = []
        for actual, expected in zip(answer_calls, target_calls):
            af = actual.get("function") or {}
            ef = expected.get("function") or {}
            name_score = 0.5 if af.get("name") == ef.get("name") else 0.0
            args_score = 0.5 if _json_value(af.get("arguments", {})) == _json_value(
                ef.get("arguments", {})
            ) else 0.0
            scores.append(name_score + args_score)
        return sum(scores) / len(scores)

    expected_content = _json_value(target.get("content") or "")
    actual_content = _json_value(answer.get("content") or "")
    if isinstance(expected_content, (dict, list)):
        expected = _json_leaves(expected_content)
        actual = _json_leaves(actual_content) if isinstance(actual_content, type(expected_content)) else {}
        return (sum(actual.get(path) == value for path, value in expected.items()) / len(expected)) \
            if expected else float(actual_content == expected_content)
    return float(str(actual_content).strip() == str(expected_content).strip())


def visible_assistant_answer(answer: str) -> str:
    """Return only the user-visible deliverable from a native model response.

    Some reasoning models expose channel tokens in their decoded completion.  A
    truncated ``thought`` channel is not an answer, even when it happens to
    repeat every keyword from the prompt or reference.  Scoring that trace made
    unfinished base-model generations look better than concise learned finals.
    Keep the raw completion in evaluation evidence, but grade only a final
    channel (when present) or ordinary channel-free output.
    """
    text = str(answer or "").strip()
    final_marker = "<|channel>final"
    thought_marker = "<|channel>thought"
    if final_marker in text:
        text = text.rsplit(final_marker, 1)[1].strip()
    elif thought_marker in text:
        return ""

    # Common XML reasoning envelope.  An unclosed trace is likewise an
    # unfinished completion; a closed trace may be followed by a valid answer.
    if "<think>" in text:
        if "</think>" not in text:
            return ""
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    return text


def score_gate(baseline_tasks: list[dict], candidate_tasks: list[dict], *,
               max_loss_fraction: float = 0.25, eps: float = 1e-6) -> dict:
    """Promotion statistics over matched per-task scores.

    Averages alone hid failures in the GDPval factory experiments. This gate
    requires positive mean, more wins than losses, a non-negative median, and
    a bounded fraction of materially losing tasks. Requiring a *positive*
    median made incremental learning mathematically impossible once a cumulative
    suite had many saturated tasks: unchanged correct tasks contribute zero, so
    every later adapter had to improve over half of all historical checks.
    """
    b = {r["task_id"]: float(r["score"]) for r in baseline_tasks}
    c = {r["task_id"]: float(r["score"]) for r in candidate_tasks}
    ids = [tid for tid in b if tid in c]
    if not ids:
        return {"n": 0, "mean_delta": 0.0, "median_delta": 0.0, "wins": 0, "losses": 0,
                "loss_fraction": 0.0, "passed": False, "deltas": []}
    deltas = [c[tid] - b[tid] for tid in ids]
    wins = sum(d > eps for d in deltas)
    losses = sum(d < -eps for d in deltas)
    loss_fraction = losses / len(deltas)
    mean_delta = sum(deltas) / len(deltas)
    median_delta = statistics.median(deltas)
    passed = (mean_delta > eps and wins > losses and median_delta >= -eps
              and loss_fraction <= max_loss_fraction)
    return {
        "n": len(deltas),
        "mean_delta": round(mean_delta, 6),
        "median_delta": round(median_delta, 6),
        "wins": wins,
        "losses": losses,
        "loss_fraction": round(loss_fraction, 6),
        "max_loss_fraction": max_loss_fraction,
        "passed": passed,
        "deltas": [{"task_id": tid, "delta": round(c[tid] - b[tid], 6)} for tid in ids],
    }


def catastrophic_task_regression_guard(baseline_tasks: list[dict],
                                        candidate_tasks: list[dict], *,
                                        max_drop: float = 0.5,
                                        eps: float = 1e-6) -> dict:
    """Refuse an aggregate win that destroys one previously working task.

    Mean scores and win/loss counts deliberately allow small trade-offs, which
    a tiny continually-trained core sometimes needs. They must not allow a few
    large gains to hide one near-total capability collapse. This guard is blind
    to task content and domain: it compares only matched locked-task scores.
    """
    baseline = {int(row["task_id"]): float(row["score"]) for row in baseline_tasks}
    candidate = {int(row["task_id"]): float(row["score"]) for row in candidate_tasks}
    regressions = []
    for task_id in baseline:
        if task_id not in candidate:
            continue
        drop = baseline[task_id] - candidate[task_id]
        if drop >= float(max_drop) - eps:
            regressions.append({
                "task_id": task_id,
                "baseline": baseline[task_id],
                "candidate": candidate[task_id],
                "drop": round(drop, 6),
            })
    return {
        "max_drop": float(max_drop),
        "passed": not regressions,
        "regressions": regressions,
    }


# ── inner-loop grading ──────────────────────────────────────────────────────
def grade_eval_case(answer: str, criteria: dict, judge: Optional["Judge"] = None) -> bool:
    answer = visible_assistant_answer(answer)
    kind = criteria.get("kind", "contains")
    if kind == "exact":
        target = str(criteria.get("value", ""))
        return answer.strip() == target.strip()
    if kind == "regex":
        return re.search(criteria.get("pattern", ""), answer) is not None
    if kind == "contains":
        needles = criteria.get("all", [])
        return all(str(n).lower() in answer.lower() for n in needles)
    if kind == "judge":
        if judge is None:
            raise ValueError("judge criteria requires a Judge")
        return judge.passes(answer, criteria.get("expected", ""), criteria.get("rubric", {}))
    if kind == "python_tests":
        from .code_eval import run_python_function_tests
        result = run_python_function_tests(
            answer, entry_point=criteria.get("entry_point", ""),
            cases=criteria.get("cases", []),
        )
        return bool(result["passed"])
    if kind == "python_repository_tests":
        from .repository_eval import run_python_repository_tests
        result = run_python_repository_tests(
            answer, files=criteria.get("files", {}),
            allowed_paths=criteria.get("allowed_paths", []),
            entry_point=criteria.get("entry_point", ""),
            cases=criteria.get("cases", []),
        )
        return bool(result["passed"])
    if kind == "docker_patch_tests":
        from .docker_patch_eval import run_docker_patch_tests
        contract = {key: value for key, value in criteria.items() if key != "kind"}
        return bool(run_docker_patch_tests(answer, **contract)["passed"])
    if kind == "docker_edit_tests":
        from .docker_edit_eval import run_docker_edit_tests
        contract = {key: value for key, value in criteria.items() if key != "kind"}
        return bool(run_docker_edit_tests(answer, **contract)["passed"])
    raise ValueError(f"unknown pass_criteria kind: {kind}")


# ── the judge (stub deterministic; real = LLM-as-judge) ─────────────────────
class Judge:
    """Scores an answer against a reference + rubric. The North-Star grader (PRD §12).

    Stub: keyword-coverage of the rubric/reference (deterministic, no model). The real
    judge swaps in an LLM-as-judge prompted with the rubric — behind the same interface.
    A 'don't know' / empty answer scores 0, so a freshly-baselined model starts low."""

    def __init__(self, threshold: float = 0.6):
        self.threshold = threshold

    @staticmethod
    def _keywords(rubric: dict, reference: str) -> list[str]:
        kws = list(rubric.get("keywords", []))
        if not kws and reference:
            # fall back to salient words from the reference deliverable
            kws = [w for w in re.findall(r"[A-Za-z0-9_]{4,}", reference)][:12]
        return [k.lower() for k in kws]

    @classmethod
    def _keyword_groups(cls, rubric: dict, reference: str) -> list[list[str]]:
        """Return concepts expressed as one-or-more acceptable surface forms.

        Legacy ``keywords`` remain one required concept each. New rubrics may
        preregister ``keyword_groups`` such as ``[["cannot conclude",
        "does not establish"], ["source", "evidence"]]`` so deterministic
        grading measures concept coverage without requiring one magic phrase.
        """
        raw_groups = rubric.get("keyword_groups")
        if raw_groups is None:
            return [[keyword] for keyword in cls._keywords(rubric, reference)]
        groups = []
        for raw_group in raw_groups:
            options = [raw_group] if isinstance(raw_group, str) else raw_group
            if not isinstance(options, (list, tuple)):
                continue
            normalized = [
                str(option).strip().lower() for option in options
                if str(option).strip()
            ]
            if normalized:
                groups.append(normalized)
        return groups

    @staticmethod
    def _concept_tokens(text: str) -> list[str]:
        """Normalize prose for deterministic concept matching.

        Markdown emphasis and harmless punctuation must not turn ``does not``
        into a different concept from ``does **not**``.  Tokenization also keeps
        matching on word boundaries so short options cannot hit inside unrelated
        words.  This is deliberately lexical: it does not pretend to be a
        semantic judge.
        """
        normalized = unicodedata.normalize("NFKC", str(text or "")).casefold()
        return re.findall(r"[\w]+", normalized, flags=re.UNICODE)

    @classmethod
    def _concept_option_matches(cls, answer_tokens: list[str], option: str,
                                max_gap: int = 1) -> bool:
        """Match option tokens in order, allowing bounded descriptive inserts."""
        def token_matches(actual: str, wanted: str) -> bool:
            if actual == wanted:
                return True
            # Tolerate a regular trailing-s plural without stemming unrelated
            # words or introducing a language/model dependency.
            return ((len(actual) >= 4 and wanted == actual + "s")
                    or (len(wanted) >= 4 and actual == wanted + "s"))

        expected = cls._concept_tokens(option)
        if not expected:
            return False
        if len(expected) == 1:
            return any(token_matches(token, expected[0]) for token in answer_tokens)
        max_gap = max(0, int(max_gap))
        for start, token in enumerate(answer_tokens):
            if not token_matches(token, expected[0]):
                continue
            position = start
            matched = True
            for wanted in expected[1:]:
                stop = min(len(answer_tokens), position + max_gap + 2)
                offset = next(
                    (index for index in range(position + 1, stop)
                     if token_matches(answer_tokens[index], wanted)),
                    None,
                )
                if offset is None:
                    matched = False
                    break
                position = offset
            if matched:
                return True
        return False

    @classmethod
    def _concept_group_hits(cls, answer: str, raw_groups: Any, *,
                            max_gap: int = 1) -> list[bool]:
        """Evaluate preregistered concept groups without domain-specific logic."""
        if not isinstance(raw_groups, (list, tuple)):
            return []
        answer_tokens = cls._concept_tokens(answer)
        hits = []
        for raw_group in raw_groups:
            options = [raw_group] if isinstance(raw_group, str) else raw_group
            if not isinstance(options, (list, tuple)):
                continue
            normalized = [str(option).strip() for option in options
                          if str(option).strip()]
            if normalized:
                hits.append(any(
                    cls._concept_option_matches(answer_tokens, option, max_gap)
                    for option in normalized
                ))
        return hits

    @staticmethod
    def _exec_score(answer: str, rubric: dict) -> float:
        """Executable rubric (F20): keyword matching measures vocabulary, not correctness —
        wrong-band code containing the right words scored 0.9 and blinded the gate to a real
        improvement. For computational deliverables the rubric states the expected printed
        ANSWER; we extract the fenced code, execute it sandboxed, and compare the output.
        Deterministic-validator discipline applied to the gate itself."""
        import subprocess
        import sys as _sys
        import tempfile as _tf
        m = re.findall(r"```(?:python)?\s*\n(.*?)```", answer, re.S)
        if not m:
            return 0.0
        with _tf.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(m[-1].strip())
            path = f.name
        try:
            p = subprocess.run([_sys.executable, path], capture_output=True, text=True,
                               timeout=10)
            out = p.stdout if p.returncode == 0 else ""
        except (subprocess.TimeoutExpired, OSError):
            out = ""
        nums = re.findall(r"ANSWER:\s*(-?[\d.]+)", out or "", re.I)
        if not nums:
            return 0.0
        try:
            got = float(nums[-1].rstrip("."))
        except ValueError:
            return 0.0
        return 1.0 if abs(got - float(rubric["exec_expected"])) <= 0.01 else 0.0

    def score(self, answer: str, reference: str, rubric: dict) -> float:
        answer = visible_assistant_answer(answer)
        if rubric.get("python_tests") is not None:
            from .code_eval import run_python_function_tests
            contract = rubric["python_tests"]
            result = run_python_function_tests(
                answer, entry_point=contract.get("entry_point", ""),
                cases=contract.get("cases", []),
            )
            return (result["pass_count"] / result["total"]) if result["total"] else 0.0
        if rubric.get("python_repository_tests") is not None:
            from .repository_eval import run_python_repository_tests
            contract = rubric["python_repository_tests"]
            result = run_python_repository_tests(
                answer, files=contract.get("files", {}),
                allowed_paths=contract.get("allowed_paths", []),
                entry_point=contract.get("entry_point", ""),
                cases=contract.get("cases", []),
            )
            return (result["pass_count"] / result["total"]) if result["total"] else 0.0
        if rubric.get("docker_patch_tests") is not None:
            from .docker_patch_eval import run_docker_patch_tests
            result = run_docker_patch_tests(answer, **rubric["docker_patch_tests"])
            return (result["pass_count"] / result["total"]) if result["total"] else 0.0
        if rubric.get("docker_edit_tests") is not None:
            from .docker_edit_eval import run_docker_edit_tests
            result = run_docker_edit_tests(answer, **rubric["docker_edit_tests"])
            return (result["pass_count"] / result["total"]) if result["total"] else 0.0
        if rubric.get("exec_expected") is not None:
            return self._exec_score(answer, rubric)
        # Future deterministic rubrics can explicitly opt into token-aware
        # concept matching.  Legacy keyword rubrics retain their frozen exact
        # substring semantics, so adding this feature cannot rewrite completed
        # experiment scores after seeing their outputs.
        if rubric.get("concept_groups") is not None:
            max_gap = int(rubric.get("concept_max_gap", 1))
            forbidden = self._concept_group_hits(
                answer, rubric.get("forbidden_concept_groups", []), max_gap=max_gap,
            )
            if any(forbidden):
                return 0.0
            required = self._concept_group_hits(
                answer, rubric.get("concept_groups", []), max_gap=max_gap,
            )
            return (sum(required) / len(required)) if required else 0.0
        groups = self._keyword_groups(rubric, reference)
        if not groups:
            return 0.0
        a = answer.lower()
        hit = sum(any(option in a for option in group) for group in groups)
        return hit / len(groups)

    def passes(self, answer: str, reference: str, rubric: dict) -> bool:
        return self.score(answer, reference, rubric) >= self.threshold


class LLMJudge(Judge):
    """Real GDPval grader (PRD §12): an LLM scores the answer against rubric + reference.
    Must use a separate/stronger model than the one being trained (anti-circularity, §11.5).
    `judge_llm` is anything with .generate(prompt)->str."""

    def __init__(self, judge_llm, threshold: float = 0.6):
        super().__init__(threshold=threshold)
        self.judge_llm = judge_llm

    def score(self, answer: str, reference: str, rubric: dict) -> float:
        answer = visible_assistant_answer(answer)
        prompt = (
            "You are grading a professional deliverable. Score 0-10 how well the ANSWER "
            "satisfies the RUBRIC and matches the REFERENCE. Reply with ONLY a number.\n"
            f"RUBRIC: {rubric}\nREFERENCE: {reference}\nANSWER: {answer}\nSCORE:")
        out = self.judge_llm.generate(prompt)
        m = re.search(r"\d+(?:\.\d+)?", out or "")
        if not m:
            return 0.0
        return max(0.0, min(1.0, float(m.group()) / 10.0))


def get_judge(grader_cfg, judge_llm=None) -> Judge:
    """Stub keyword judge by default; real LLM-judge when configured (PRD §12)."""
    if getattr(grader_cfg, "runtime", "stub") == "transformers" and judge_llm is not None:
        return LLMJudge(judge_llm)
    return Judge()


# ── GDPval North-Star grader ────────────────────────────────────────────────
class GdpvalGrader:
    """Scores a system-under-test on the LOCKED GDPval task set (PRD §12).

    `answer_fn` is how the system answers — caller wires it to whole-system or
    weights-only so both numbers can be reported (PRD §12.2)."""

    def __init__(self, judge: Optional[Judge] = None):
        self.judge = judge or Judge()

    def score(self, db, domain_pack_id: int, answer_fn: AnswerFn,
              trajectory_answer_fn: Optional[Callable] = None) -> dict:
        rows = db.conn.execute(
            "SELECT id, prompt, reference_deliverable, rubric_json, locked "
            "FROM gdpval_task WHERE domain_pack_id = ?",
            (domain_pack_id,),
        ).fetchall()
        if not rows:
            return {"score": 0.0, "n": 0, "per_task": []}
        per_task = []
        total = 0.0
        for r in rows:
            # integrity guard: North-Star must stay locked (PRD §11.5)
            assert r["locked"] == 1, "GDPval task is not locked — integrity violation"
            import json
            rubric = json.loads(r["rubric_json"] or "{}")
            # Preserve a defective locked record for audit while excluding it
            # from fitness only when benchmark administration explicitly marks
            # it invalid. The answer/reference remain immutable and inspectable.
            if rubric.get("invalidated") is True:
                continue
            max_tokens = rubric.get("max_new_tokens")
            if max_tokens is None and rubric.get("author") == "owner_challenge":
                # Backward-compatible budget for UI challenges created before
                # max_new_tokens was persisted in their rubric.
                max_tokens = 256
            trajectory = rubric.get("tool_trajectory")
            if trajectory:
                if trajectory_answer_fn is None:
                    raise ValueError("tool trajectory challenge requires native chat evaluation")
                ans = trajectory_answer_fn(
                    trajectory.get("messages") or [],
                    trajectory.get("tools") or [],
                    max_new_tokens=int(max_tokens or 512),
                )
                s = score_tool_trajectory_response(ans, trajectory.get("target") or {})
            elif max_tokens is not None:
                import inspect
                params = inspect.signature(answer_fn).parameters.values()
                accepts_budget = any(
                    p.name == "max_new_tokens" or p.kind == inspect.Parameter.VAR_KEYWORD
                    for p in params
                )
                ans = answer_fn(r["prompt"], max_new_tokens=int(max_tokens)) \
                    if accepts_budget else answer_fn(r["prompt"])
            else:
                ans = answer_fn(r["prompt"])
            if not trajectory:
                s = self.judge.score(ans, r["reference_deliverable"] or "", rubric)
            total += s
            import json
            answer_text = json.dumps(ans, ensure_ascii=False, sort_keys=True) \
                if isinstance(ans, dict) else str(ans)
            # Promotion evidence must be auditable at completion level. Scores
            # alone hid harness and semantic failures in earlier campaigns; keep
            # a bounded raw answer plus a full-answer digest for provenance.
            per_task.append({
                "task_id": r["id"], "score": s,
                "answer": answer_text[:16_000],
                "answer_sha256": hashlib.sha256(answer_text.encode()).hexdigest(),
                "answer_truncated": len(answer_text) > 16_000,
            })
        n = len(per_task)
        return {"score": total / n if n else 0.0, "n": n, "per_task": per_task}
