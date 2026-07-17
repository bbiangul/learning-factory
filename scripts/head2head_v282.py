"""v282 head-to-head: local 4B learning factory vs a frontier model, real usage.

Two verticals, same tasks both sides, deterministic judges only:

LEGAL (knowledge-bound): 8 tasks — 6 fresh clause verdicts whose expected
answers are computed MECHANICALLY from seeded facts via the playbook rules
(same rule ids / score_verdict / VERDICT_INSTRUCTION as
scripts/simulate_owner_session_legal.py) + the 2 frozen HELDOUT memo tasks
with their required-section checks.
  - frontier lane: the firm rulebook is PASTED into every prompt (real-life
    usage: the user pastes their playbook into a chat window).
  - factory lane: the product server LEARNED the rulebook (ingest -> RAG);
    tasks go through POST /packs/{id}/ask.

CODING (capability-bound): 6 spec-to-function tasks, 4 executed unit tests
each (subprocess is the only judge), one repair round on failing tests for
BOTH sides. Factory ingests nothing (no rulebook exists for generic coding).

Run:
  .venv/bin/python scripts/head2head_v282.py --phase pick-model
  .venv/bin/python scripts/head2head_v282.py --phase legal
  .venv/bin/python scripts/head2head_v282.py --phase coding

The factory product server must be running for legal/coding phases:
  LEARNING_CORE_CONFIG=docs/runs/v276_interactive_20260705/server_config.yaml \
    .venv/bin/uvicorn learning_core.api.app:create_app --factory --app-dir src --port 8743
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import simulate_owner_session_legal as legal  # noqa: E402  (score_verdict, VERDICT_INSTRUCTION, docs, HELDOUT)

OUT_DIR = ROOT / "docs/runs/v282_head2head_20260705"
SERVER = "http://127.0.0.1:8743"
FRONTIER_CANDIDATES = ["deepseek/deepseek-v4-pro", "deepseek/deepseek-v4",
                       "deepseek/deepseek-chat-v4"]  # + newest deepseek/* as last resort
FRONTIER_MAX_TOKENS = 8000  # reasoning models burn completion budget on thinking
PY = sys.executable

RULEBOOK = "\n\n".join([legal.CONTRACT_PLAYBOOK, legal.MEMO_GUIDE, legal.STATUTE_CARD])
ALL_CARVE_OUTS = ["public knowledge", "prior possession", "independent development",
                  "court-ordered disclosure"]


# ------------------------------------------------------------------ OpenRouter
def or_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key
    cfg = Path.home() / ".openclaw/openclaw.json"
    if cfg.exists():
        m = re.search(r'apiKey:\s*"(sk-or-[^"]+)"', cfg.read_text())
        if m:
            return m.group(1)
    raise SystemExit("no OpenRouter key: set OPENROUTER_API_KEY or ~/.openclaw/openclaw.json")


def or_call(model: str, prompt: str, max_tokens: int = FRONTIER_MAX_TOKENS,
            timeout: int = 900, attempts: int = 3) -> dict:
    """One chat completion. Returns {text, usage, latency_s, model}. No temperature
    (gpt-5-family rejects non-default). usage.include -> OpenRouter reports cost."""
    body = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    last: Exception | None = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {or_key()}",
                         "Content-Type": "application/json"})
            resp = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
            if "choices" not in resp:
                raise RuntimeError(f"openrouter error: {json.dumps(resp)[:400]}")
            text = resp["choices"][0]["message"]["content"] or ""
            if not text.strip():
                raise RuntimeError(f"empty content (finish_reason="
                                   f"{resp['choices'][0].get('finish_reason')})")
            return {"text": text, "usage": resp.get("usage", {}),
                    "latency_s": round(time.time() - t0, 1), "model": model}
        except Exception as exc:  # noqa: BLE001 - retry then surface
            last = exc
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"openrouter call failed after retries ({model}): {last}")


def newest_deepseek_models() -> list[str]:
    """Last-resort fallback: newest deepseek/* ids from the OpenRouter models list."""
    req = urllib.request.Request("https://openrouter.ai/api/v1/models",
                                 headers={"Authorization": f"Bearer {or_key()}"})
    data = json.loads(urllib.request.urlopen(req, timeout=60).read())["data"]
    ds = [m for m in data if m["id"].startswith("deepseek/")]
    ds.sort(key=lambda m: m.get("created", 0), reverse=True)
    return [m["id"] for m in ds[:3]]


def pick_frontier_model() -> str:
    """Ping candidates in order; first that answers wins. Cached in out dir."""
    cache = OUT_DIR / "frontier_model.json"
    if cache.exists():
        return json.loads(cache.read_text())["model"]
    candidates = list(FRONTIER_CANDIDATES)
    try:
        candidates += [m for m in newest_deepseek_models() if m not in candidates]
    except Exception as exc:  # noqa: BLE001
        print(f"models-endpoint fallback unavailable: {exc}")
    for m in candidates:
        try:
            r = or_call(m, "Answer with exactly one word: OK", max_tokens=2000,
                        timeout=600, attempts=1)
            print(f"ping {m}: '{r['text'].strip()[:40]}' in {r['latency_s']}s")
            cache.write_text(json.dumps({"model": m, "ping": r}, indent=1))
            return m
        except Exception as exc:  # noqa: BLE001
            print(f"ping {m} FAILED: {exc}")
    raise SystemExit("no frontier candidate reachable")


# --------------------------------------------------------------- factory HTTP
def http(method: str, path: str, payload: dict | None = None, timeout: int = 1800) -> dict:
    req = urllib.request.Request(
        SERVER + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def factory_ask(pack_id: int, question: str) -> dict:
    t0 = time.time()
    res = http("POST", f"/packs/{pack_id}/ask", {"question": question})
    return {"text": res.get("answer") or "", "latency_s": round(time.time() - t0, 1),
            "validation": res.get("validation"), "retrieved": res.get("retrieved")}


def ensure_pack(name: str, occupation: str) -> int:
    reg = OUT_DIR / "packs.json"
    packs = json.loads(reg.read_text()) if reg.exists() else {}
    if name not in packs:
        packs[name] = http("POST", "/packs", {"name": name, "occupation": occupation})["id"]
        reg.write_text(json.dumps(packs, indent=1))
    return packs[name]


def ingest_and_wait(pack_id: int, docs: list[dict]) -> dict:
    jid = http("POST", f"/packs/{pack_id}/ingest", {"documents": docs})["job_id"]
    for _ in range(300):
        row = http("GET", f"/jobs/{jid}")
        if row["status"] == "done":
            return row
        if row["status"] == "failed":
            raise SystemExit(f"ingest job failed: {row['error']}")
        time.sleep(2)
    raise SystemExit("ingest job did not finish in time")


# --------------------------------------------- LEGAL: fresh mechanical tasks
def expected_from_facts(f: dict) -> dict:
    """The playbook rules, applied mechanically (no LLM, no authoring judgment)."""
    v = []
    if f["term_years"] > 3:
        v.append("term_limit")
    if not f["mutual"]:
        v.append("mutuality")
    if set(f["carve_outs"]) != set(ALL_CARVE_OUTS):
        v.append("carve_outs")
    if f["non_compete"]:
        v.append("non_compete")
    if f["law"] != "Delaware":
        v.append("governing_law")
    if f["damages_x"] is not None and f["damages_x"] > 2:
        v.append("damages_cap")
    return {"compliant": not v, "violations": v}


NUM_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


def render_clause(f: dict) -> str:
    parts = []
    n = f["term_years"]
    if f["mutual"]:
        parts.append(f"Each party shall protect the other party's Confidential "
                     f"Information for {NUM_WORDS[n]} ({n}) year{'s' if n > 1 else ''}.")
    else:
        parts.append(f"The Recipient alone shall keep the Discloser's Confidential "
                     f"Information secret for {NUM_WORDS[n]} ({n}) "
                     f"year{'s' if n > 1 else ''}; the Discloser assumes no "
                     f"confidentiality obligation.")
    parts.append("Excluded from confidentiality: " + ", ".join(f["carve_outs"]) +
                 ("." if len(f["carve_outs"]) == 4 else " only."))
    parts.append(f"This Agreement is governed by the laws of the State of {f['law']}.")
    if f["non_compete"]:
        parts.append("The Recipient shall not engage in any business competing with "
                     "the Discloser for two (2) years.")
    if f["damages_x"] is not None:
        parts.append(f"Breach entitles the disclosing party to liquidated damages of "
                     f"{NUM_WORDS[f['damages_x']]} times ({f['damages_x']}x) all fees paid.")
    return "Clause: '" + " ".join(parts) + "'"


def sample_facts(rng: random.Random) -> dict:
    carve = list(ALL_CARVE_OUTS)
    if rng.random() < 0.4:
        for _ in range(rng.choice([1, 2])):
            carve.pop(rng.randrange(len(carve)))
    return {
        "term_years": rng.choice([1, 2, 3, 4, 5]),
        "mutual": rng.random() < 0.7,
        "carve_outs": carve,
        "non_compete": rng.random() < 0.25,
        "law": rng.choice(["Delaware", "Delaware", "New York", "California"]),
        "damages_x": rng.choice([None, None, 1, 2, 3, 5]),
    }


def build_legal_tasks() -> list[dict]:
    """6 fresh seeded verdict tasks + the 2 frozen HELDOUT memo tasks.

    Deterministic (seed 282), selected BEFORE any model output was generated:
    draw a pool of distinct violation-sets, then pick exactly one compliant
    clause, one clause covering non_compete, and greedily fill to 6 maximizing
    rule coverage."""
    rng = random.Random(282)
    pool: dict[tuple, dict] = {}
    while len(pool) < 20:
        f = sample_facts(rng)
        exp = expected_from_facts(f)
        pool.setdefault(tuple(sorted(exp["violations"])), {"facts": f, "expected": exp})
    picked: list[tuple] = [()] if () in pool else []
    nc = [k for k in pool if "non_compete" in k]
    if nc:
        picked.append(sorted(nc, key=len)[0])
    while len(picked) < 6:  # deterministic greedy fill: maximize new-rule coverage
        covered = set().union(*[set(k) for k in picked]) if picked else set()
        remaining = [k for k in pool if k not in picked and k != ()]
        if not remaining:
            break
        picked.append(min(remaining, key=lambda k: (-len(set(k) - covered), len(k), k)))
    tasks = []
    for i, key in enumerate(picked[:6], 1):
        f, exp = pool[key]["facts"], pool[key]["expected"]
        tasks.append({"id": f"v282_verdict_{i}", "kind": "verdict",
                      "facts": f, "expected": exp,
                      "prompt": render_clause(f) + legal.VERDICT_INSTRUCTION})
    for t in legal.HELDOUT:
        if t["kind"] == "memo":
            tasks.append(t)
    return tasks


def score_legal(task: dict, text: str) -> dict:
    return legal.score_verdict(task, text) if task["kind"] == "verdict" \
        else legal.score_memo(task, text)


def run_legal(frontier_model: str) -> None:
    tasks = build_legal_tasks()
    pack = ensure_pack("h2h-legal-v282", "supervising partner")
    marker = OUT_DIR / "legal_ingested.json"
    if not marker.exists():
        job = ingest_and_wait(pack, [
            {"source_file": "contract_playbook.md", "text": legal.CONTRACT_PLAYBOOK},
            {"source_file": "memo_guide.md", "text": legal.MEMO_GUIDE},
            {"source_file": "statute_card.md", "text": legal.STATUTE_CARD},
        ])
        marker.write_text(json.dumps(job, indent=1))
        print(f"factory ingested rulebook: job {job['id']} {job['status']}")

    res_path = OUT_DIR / "legal_results.json"
    rows = json.loads(res_path.read_text()) if res_path.exists() else {}
    transcript = OUT_DIR / "legal_transcript.jsonl"

    for task in tasks:
        row = rows.get(task["id"], {"id": task["id"], "kind": task["kind"]})
        if task["kind"] == "verdict":
            row["facts"], row["expected"] = task["facts"], task["expected"]
        if "frontier" not in row:
            prompt = task["prompt"] + "\n\nFIRM SOURCES (our rulebook — use only this):\n" + RULEBOOK
            r = or_call(frontier_model, prompt)
            row["frontier"] = {**r, "score": score_legal(task, r["text"])}
            print(f"{task['id']} frontier: {row['frontier']['score']} "
                  f"({r['latency_s']}s, ${r['usage'].get('cost', '?')})")
        if "factory" not in row:
            r = factory_ask(pack, task["prompt"])
            row["factory"] = {**r, "score": score_legal(task, r["text"])}
            print(f"{task['id']} factory:  {row['factory']['score']} ({r['latency_s']}s)")
        rows[task["id"]] = row
        res_path.write_text(json.dumps(rows, indent=1))
        with transcript.open("a") as fh:
            fh.write(json.dumps({"task": task["id"], "prompt": task["prompt"],
                                 "frontier_text": row["frontier"]["text"],
                                 "factory_text": row["factory"]["text"]}) + "\n")

    means = {side: round(sum(rows[t["id"]][side]["score"]["score"] for t in tasks) / len(tasks), 3)
             for side in ("frontier", "factory")}
    summary = {"frontier_model": frontier_model, "n": len(tasks), "means": means,
               "frontier_cost_usd": round(sum(rows[t["id"]]["frontier"]["usage"].get("cost", 0)
                                              for t in tasks), 4),
               "per_task": {t["id"]: {s: rows[t["id"]][s]["score"]["score"]
                                      for s in ("frontier", "factory")} for t in tasks}}
    rows["_summary"] = summary
    res_path.write_text(json.dumps(rows, indent=1))
    print(json.dumps(summary, indent=1))


# ----------------------------------------------------------------- CODING
CODING_TASKS = [
    {"id": "snake_to_camel", "func": "snake_to_camel",
     "spec": ("Write a Python function snake_to_camel(s: str) -> str that converts a "
              "snake_case identifier to camelCase: split on underscores, keep the first "
              "word lowercase as-is, capitalize the first letter of each later word, "
              "and drop the underscores. Empty string returns empty string. Consecutive "
              "underscores act as one separator."),
     "tests": ["assert sol.snake_to_camel('hello_world') == 'helloWorld'",
               "assert sol.snake_to_camel('a_b_c_d') == 'aBCD'",
               "assert sol.snake_to_camel('already') == 'already'",
               "assert sol.snake_to_camel('x__y') == 'xY' and sol.snake_to_camel('') == ''"]},
    {"id": "flatten", "func": "flatten",
     "spec": ("Write a Python function flatten(nested) that takes a list which may "
              "contain arbitrarily nested lists and returns a flat list of all "
              "non-list elements in left-to-right order."),
     "tests": ["assert sol.flatten([1, [2, [3, [4]]]]) == [1, 2, 3, 4]",
               "assert sol.flatten([]) == []",
               "assert sol.flatten([[], [1], [[2], []], 3]) == [1, 2, 3]",
               "assert sol.flatten(['a', ['b', ['c']]]) == ['a', 'b', 'c']"]},
    {"id": "word_frequencies", "func": "word_frequencies",
     "spec": ("Write a Python function word_frequencies(text: str) -> dict that "
              "lowercases the text, extracts words (maximal runs of ASCII letters; "
              "digits and punctuation are separators), and returns a dict mapping each "
              "word to its count."),
     "tests": ["assert sol.word_frequencies('The cat and the hat') == {'the': 2, 'cat': 1, 'and': 1, 'hat': 1}",
               "assert sol.word_frequencies('') == {}",
               "assert sol.word_frequencies('a-b a_b') == {'a': 2, 'b': 2}",
               "assert sol.word_frequencies('One1two') == {'one': 1, 'two': 1}"]},
    {"id": "merge_dicts_sum", "func": "merge_dicts_sum",
     "spec": ("Write a Python function merge_dicts_sum(a: dict, b: dict) -> dict that "
              "returns a new dict with every key from a and b; keys present in both "
              "map to a[k] + b[k], keys in only one keep that value. Do not mutate "
              "the inputs."),
     "tests": ["assert sol.merge_dicts_sum({'x': 1}, {'x': 2, 'y': 3}) == {'x': 3, 'y': 3}",
               "assert sol.merge_dicts_sum({}, {}) == {}",
               "assert sol.merge_dicts_sum({'a': 1}, {}) == {'a': 1}",
               "a={'k':5}; b={'k':7}; r=sol.merge_dicts_sum(a,b); assert r=={'k':12} and a=={'k':5} and b=={'k':7}"]},
    {"id": "chunk_list", "func": "chunk_list",
     "spec": ("Write a Python function chunk_list(lst: list, n: int) -> list that "
              "splits lst into consecutive chunks of size n (the last chunk may be "
              "shorter). n is a positive integer. chunk_list([], n) returns []."),
     "tests": ["assert sol.chunk_list([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]",
               "assert sol.chunk_list([], 3) == []",
               "assert sol.chunk_list([1, 2, 3], 3) == [[1, 2, 3]]",
               "assert sol.chunk_list([1, 2], 5) == [[1, 2]]"]},
    {"id": "invert_dict", "func": "invert_dict",
     "spec": ("Write a Python function invert_dict(d: dict) -> dict that inverts a "
              "dict mapping keys to (possibly duplicated) hashable values: the result "
              "maps each value to the sorted list of keys that had it."),
     "tests": ["assert sol.invert_dict({'a': 1, 'b': 2, 'c': 1}) == {1: ['a', 'c'], 2: ['b']}",
               "assert sol.invert_dict({}) == {}",
               "assert sol.invert_dict({'z': 'v', 'a': 'v'}) == {'v': ['a', 'z']}",
               "assert sol.invert_dict({'k': 0}) == {0: ['k']}"]},
]

CODE_INSTRUCTION = ("\nReturn the complete function definition in exactly one fenced "
                    "python code block. No usage examples outside the block.")


def extract_python(text: str) -> str:
    blocks = re.findall(r"```(?:python)?\s*\n(.*?)```", text, flags=re.S)
    if blocks:
        return max(blocks, key=len).strip()
    return text.strip()  # last resort: maybe raw code


def run_tests(task: dict, code: str) -> dict:
    """Execute the 4 unit tests in a subprocess; the ONLY judge for coding."""
    with tempfile.TemporaryDirectory() as td:
        Path(td, "sol.py").write_text(code + "\n")
        results = []
        for i, test in enumerate(task["tests"]):
            runner = f"import sol\n{test}\n"
            Path(td, f"t{i}.py").write_text(runner)
            p = subprocess.run([PY, f"t{i}.py"], cwd=td, capture_output=True,
                               text=True, timeout=30)
            results.append({"test": i, "passed": p.returncode == 0,
                            "err": (p.stderr.strip()[-400:] if p.returncode else "")})
        return {"passed": sum(r["passed"] for r in results), "total": len(results),
                "details": results}


def repair_prompt(task: dict, code: str, res: dict) -> str:
    fails = "\n".join(f"test {r['test']}: {task['tests'][r['test']]}\n  -> {r['err']}"
                      for r in res["details"] if not r["passed"])
    return (task["spec"] + "\n\nYour previous attempt:\n```python\n" + code +
            "\n```\n\nIt failed these unit tests:\n" + fails +
            "\n\nFix the function." + CODE_INSTRUCTION)


def coding_side(task: dict, gen, side_label: str) -> dict:
    """gen(prompt) -> {text, latency_s, [usage]}. One repair round on failure."""
    out = {"attempts": []}
    r1 = gen(task["spec"] + CODE_INSTRUCTION)
    code1 = extract_python(r1["text"])
    t1 = run_tests(task, code1)
    out["attempts"].append({"code": code1, "tests": t1, "latency_s": r1["latency_s"],
                            "usage": r1.get("usage")})
    final = t1
    if t1["passed"] < t1["total"]:
        r2 = gen(repair_prompt(task, code1, t1))
        code2 = extract_python(r2["text"])
        t2 = run_tests(task, code2)
        out["attempts"].append({"code": code2, "tests": t2, "latency_s": r2["latency_s"],
                                "usage": r2.get("usage")})
        final = t2 if t2["passed"] >= t1["passed"] else t1
    out["final_passed"], out["final_total"] = final["passed"], final["total"]
    out["task_pass"] = final["passed"] == final["total"]
    print(f"{task['id']} {side_label}: {out['final_passed']}/{out['final_total']} "
          f"({len(out['attempts'])} attempt(s))")
    return out


def run_coding(frontier_model: str) -> None:
    pack = ensure_pack("h2h-coding-v282", "software engineer")  # NOTHING ingested
    res_path = OUT_DIR / "coding_results.json"
    rows = json.loads(res_path.read_text()) if res_path.exists() else {}

    for task in CODING_TASKS:
        row = rows.get(task["id"], {"id": task["id"]})
        if "frontier" not in row:
            row["frontier"] = coding_side(
                task, lambda p: or_call(frontier_model, p), "frontier")
        if "factory" not in row:
            row["factory"] = coding_side(task, lambda p: factory_ask(pack, p), "factory")
        rows[task["id"]] = row
        res_path.write_text(json.dumps(rows, indent=1))

    summary = {"frontier_model": frontier_model, "n": len(CODING_TASKS)}
    for side in ("frontier", "factory"):
        summary[side] = {
            "tasks_passed": sum(rows[t["id"]][side]["task_pass"] for t in CODING_TASKS),
            "unit_tests_passed": sum(rows[t["id"]][side]["final_passed"] for t in CODING_TASKS),
            "unit_tests_total": sum(rows[t["id"]][side]["final_total"] for t in CODING_TASKS),
        }
    summary["frontier_cost_usd"] = round(sum(
        a.get("usage", {}).get("cost", 0) or 0
        for t in CODING_TASKS for a in rows[t["id"]]["frontier"]["attempts"]), 4)
    rows["_summary"] = summary
    res_path.write_text(json.dumps(rows, indent=1))
    print(json.dumps(summary, indent=1))


# ----------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["pick-model", "legal", "coding", "print-tasks"],
                    required=True)
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if args.phase == "print-tasks":
        for t in build_legal_tasks():
            print(t["id"], t.get("expected", "memo"))
            print(" ", t["prompt"][:300], "\n")
        return
    model = pick_frontier_model()
    print(f"frontier model: {model}")
    if args.phase == "legal":
        run_legal(model)
    elif args.phase == "coding":
        run_coding(model)


if __name__ == "__main__":
    main()
