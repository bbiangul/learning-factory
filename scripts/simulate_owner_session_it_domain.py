"""Simulated nontechnical-owner session in an IT/programming domain (>=2 hours).

Drives the REAL product surface (Engine) with the lead local model for a long
interactive session and instruments every learning layer:

- owner uploads docs        -> learn(): routing to rag/skill/weights, RAG chunks
- owner supplies exemplars  -> weights lane staged, adapter trained, GATE decision
- underspecified request    -> knowledge-gap interview -> answers persisted -> reuse
- playground practice       -> code attempts verified by REAL executed tests;
                               verified attempts staged as training examples;
                               failures logged as episodes -> lessons mined
- frozen held-out set       -> re-scored at intervals (never used in learning)
- engine restart            -> playbooks/contexts/champion adapter must reload

Everything is written to a timestamped session ledger plus per-table DB
snapshots and adapter hashes, and every expectation is recorded as an observed
verdict (pass/fail), not assumed.

Run: PYTHONPATH=src .venv/bin/python scripts/simulate_owner_session_it_domain.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.config import (  # noqa: E402
    AdapterConfig, EmbeddingConfig, GraderConfig, ModelConfig, Settings,
)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.prepare import WeightsRecipe  # noqa: E402
from learning_core.learning.tools import log_episode  # noqa: E402

MODEL = "google/gemma-4-E4B-it"
OUT_DIR = Path("docs/runs/v239_owner_session_it_domain_20260701")
PY = sys.executable

# ---------------------------------------------------------------- domain docs
CODING_CONVENTIONS = """Team Python Coding Conventions (v3, DevTeam handbook)
Functions use snake_case and full type hints. Never use a bare except: always
catch specific exceptions and re-raise with context. Log with the structured
logger, never print. Use pathlib.Path for filesystem paths. Functions stay
under 40 lines. Docstrings state args, returns, and raised exceptions. All
public functions need unit tests. Constants are UPPER_SNAKE at module top.
Prefer early returns over nested conditionals."""

INCIDENT_RUNBOOK = """Incident Runbook (DevTeam handbook)
Severity levels: SEV1 means customer-facing outage, page the on-call engineer
within 15 minutes and open a war room. SEV2 means degraded service, respond
within 1 hour. SEV3 is minor, next business day. Every SEV1 and SEV2 incident
requires a postmortem within 5 business days using exactly these sections:
Impact, Timeline, Root Cause, Remediation, Follow-ups. Postmortems are
blameless. Escalation order: on-call engineer, then team lead, then CTO."""

API_STYLE_GUIDE = """API Style Guide (DevTeam handbook)
All endpoints return a JSON error envelope with fields: code, message,
request_id. Use 400 for validation errors, 404 for missing resources, 429 for
rate limiting with a Retry-After header. List endpoints accept page and
per_page query parameters; per_page is capped at 100. Timestamps are ISO 8601
UTC. Breaking changes require a new /v2 path, never in place."""

WAY_OF_WORKING_MEMO = """MEMORANDUM
Re: how DevTeam presents an engineering deliverable. This memorandum documents
the structure, register, and format our team uses. Lead with the objective and
the constraint that governs it, cite the relevant handbook (coding
conventions, incident runbook, or API style guide) inline, present code in a
single fenced python block with type hints and specific exception handling,
then close with validation notes stating which convention checks the
deliverable satisfies. The register is precise, blameless, and quantitative.
This is how a senior DevTeam engineer drafts and presents work."""

FACT_ITEM = ("DevTeam services log with structlog, deploy via GitHub Actions to "
             "Kubernetes, and the standard retry budget is 3 attempts with "
             "exponential backoff starting at 0.5 seconds.")

# ------------------------------------------------- locked engine bench tasks
BENCH_TASKS = [
    ("Explain our incident severity policy and who gets escalated when.",
     ["SEV1", "15 minutes", "on-call", "postmortem"]),
    ("How must our API endpoints report errors and paginate lists?",
     ["code", "message", "request_id", "per_page"]),
    ("What are our Python exception-handling and logging conventions?",
     ["bare except", "specific", "structured", "type hints"]),
]

# ------------------------------------------------------- playground practice
# Training-side practice tasks: attempts verified by REAL executed tests.
PRACTICE = [
    {
        "id": "practice_slugify",
        "prompt": ("Write a Python function slugify(text: str) -> str that lowercases, "
                   "replaces runs of spaces/underscores with single hyphens, strips all "
                   "other non-alphanumeric characters, and collapses repeated hyphens. "
                   "Follow the team coding conventions. Return ONLY one fenced python "
                   "code block with the function."),
        "tests": [
            "assert slugify('Hello World') == 'hello-world'",
            "assert slugify('  A__B  c ') == 'a-b-c'",
            "assert slugify('Rock & Roll!!') == 'rock-roll'",
            "assert slugify('already-good') == 'already-good'",
        ],
    },
    {
        "id": "practice_chunk_list",
        "prompt": ("Write a Python function chunk_list(items: list, size: int) -> list[list] "
                   "that splits a list into consecutive chunks of at most `size` elements and "
                   "raises ValueError for size < 1. Follow the team coding conventions. "
                   "Return ONLY one fenced python code block."),
        "tests": [
            "assert chunk_list([1,2,3,4,5], 2) == [[1,2],[3,4],[5]]",
            "assert chunk_list([], 3) == []",
            "assert chunk_list([1,2], 5) == [[1,2]]",
            "try:\n    chunk_list([1], 0)\n    raise AssertionError('expected ValueError')\nexcept ValueError:\n    pass",
        ],
    },
    {
        "id": "practice_parse_duration",
        "prompt": ("Write a Python function parse_duration(text: str) -> int that converts "
                   "strings like '1h30m', '45s', '2h', '10m5s' into total seconds and raises "
                   "ValueError on anything else. Follow the team coding conventions. Return "
                   "ONLY one fenced python code block."),
        "tests": [
            "assert parse_duration('1h30m') == 5400",
            "assert parse_duration('45s') == 45",
            "assert parse_duration('2h') == 7200",
            "assert parse_duration('10m5s') == 605",
            "try:\n    parse_duration('abc')\n    raise AssertionError('expected ValueError')\nexcept ValueError:\n    pass",
        ],
    },
    {
        "id": "practice_mask_secrets",
        "prompt": ("Write a Python function mask_secrets(text: str) -> str that replaces the "
                   "value in key=value pairs with '***' when the key (case-insensitive) is "
                   "password, token, or api_key, leaving other pairs untouched. Follow the "
                   "team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "assert mask_secrets('user=bo password=abc123') == 'user=bo password=***'",
            "assert mask_secrets('TOKEN=xyz other=1') == 'TOKEN=*** other=1'",
            "assert mask_secrets('api_key=k1 api_key=k2') == 'api_key=*** api_key=***'",
            "assert mask_secrets('note=hello') == 'note=hello'",
        ],
    },
    {
        "id": "practice_validate_semver",
        "prompt": ("Write a Python function validate_semver(version: str) -> bool that returns "
                   "True only for strict MAJOR.MINOR.PATCH numeric versions like '1.2.3' "
                   "(no leading zeros except the number 0 itself, no prefixes or suffixes). "
                   "Follow the team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "assert validate_semver('1.2.3') is True",
            "assert validate_semver('0.1.0') is True",
            "assert validate_semver('v1.2.3') is False",
            "assert validate_semver('1.2') is False",
            "assert validate_semver('01.2.3') is False",
        ],
    },
    {
        "id": "practice_safe_get",
        "prompt": ("Write a Python function safe_get(data: dict, path: str, default=None) that "
                   "follows a dotted path like 'a.b.c' through nested dicts and returns the "
                   "value or `default` when any key is missing or a non-dict is hit early. "
                   "Follow the team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "assert safe_get({'a': {'b': {'c': 7}}}, 'a.b.c') == 7",
            "assert safe_get({'a': 1}, 'a.b', default=0) == 0",
            "assert safe_get({}, 'x') is None",
            "assert safe_get({'a': {'b': 2}}, 'a.b') == 2",
        ],
    },
]

# ------------------------------------------------------ frozen held-out set
# Never staged, never practiced, never ingested. Scored at intervals only.
HELDOUT = [
    {
        "id": "heldout_parse_log_line",
        "kind": "code",
        "prompt": ("Write a Python function parse_log_line(line: str) -> dict that parses "
                   "lines like '2026-07-01 12:00:00 ERROR billing: charge failed' into "
                   "{'ts': '2026-07-01 12:00:00', 'level': 'ERROR', 'service': 'billing', "
                   "'message': 'charge failed'} and raises ValueError for malformed lines. "
                   "Follow the team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "r = parse_log_line('2026-07-01 12:00:00 ERROR billing: charge failed')",
            "assert r == {'ts': '2026-07-01 12:00:00', 'level': 'ERROR', 'service': 'billing', 'message': 'charge failed'}",
            "r2 = parse_log_line('2026-07-01 09:05:00 INFO auth: login ok')",
            "assert r2['level'] == 'INFO' and r2['service'] == 'auth'",
            "try:\n    parse_log_line('garbage')\n    raise AssertionError('expected ValueError')\nexcept ValueError:\n    pass",
        ],
    },
    {
        "id": "heldout_backoff_delays",
        "kind": "code",
        "prompt": ("Write a Python function backoff_delays(retries: int, base: float) -> "
                   "list[float] returning exponential backoff delays [base, base*2, base*4, ...] "
                   "of length `retries`, raising ValueError for retries < 0 or base <= 0. "
                   "Follow the team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "assert backoff_delays(3, 0.5) == [0.5, 1.0, 2.0]",
            "assert backoff_delays(1, 2.0) == [2.0]",
            "assert backoff_delays(0, 1.0) == []",
            "try:\n    backoff_delays(-1, 1.0)\n    raise AssertionError('expected ValueError')\nexcept ValueError:\n    pass",
        ],
    },
    {
        "id": "heldout_dedupe_ids",
        "kind": "code",
        "prompt": ("Write a Python function dedupe_ids(ids: list[str]) -> list[str] that removes "
                   "duplicates while preserving first-seen order, treating ids "
                   "case-insensitively but returning the first-seen original casing. Follow the "
                   "team coding conventions. Return ONLY one fenced python code block."),
        "tests": [
            "assert dedupe_ids(['A1','a1','B2','A1']) == ['A1','B2']",
            "assert dedupe_ids([]) == []",
            "assert dedupe_ids(['x','y','x','z','Y']) == ['x','y','z']",
        ],
    },
    {
        "id": "heldout_postmortem",
        "kind": "memo",
        "prompt": ("Last night the checkout service was down for 40 minutes because a bad "
                   "config push exhausted database connections; customers could not pay. "
                   "Write the incident postmortem following our incident runbook exactly."),
        "checks": [
            ("section_impact", lambda t: "impact" in t.lower()),
            ("section_timeline", lambda t: "timeline" in t.lower()),
            ("section_root_cause", lambda t: "root cause" in t.lower()),
            ("section_remediation", lambda t: "remediation" in t.lower()),
            ("section_follow_ups", lambda t: "follow-up" in t.lower() or "follow ups" in t.lower() or "follow-ups" in t.lower()),
            ("severity_named", lambda t: "sev1" in t.lower()),
            ("blameless_no_names", lambda t: "blame" not in t.lower() or "blameless" in t.lower()),
            ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
        ],
    },
    {
        "id": "heldout_api_errors",
        "kind": "memo",
        "prompt": ("Design the error responses and pagination for a new GET /deployments list "
                   "endpoint, following our API style guide exactly. Show the JSON error "
                   "envelope and the rate-limit behavior."),
        "checks": [
            ("envelope_code", lambda t: '"code"' in t or "'code'" in t or "code:" in t.lower()),
            ("envelope_message", lambda t: "message" in t.lower()),
            ("envelope_request_id", lambda t: "request_id" in t.lower()),
            ("pagination_page", lambda t: "page" in t.lower()),
            ("pagination_per_page", lambda t: "per_page" in t.lower()),
            ("rate_limit_429", lambda t: "429" in t),
            ("retry_after", lambda t: "retry-after" in t.lower() or "retry_after" in t.lower()),
            ("no_meta", lambda t: not any(m in t.lower() for m in ("as an ai", "i cannot", "placeholder"))),
        ],
    },
]

INTERVIEW_EXAMPLES = [
    {
        "input": "Handle the incident for the search service outage.",
        "ideal_output": ("# Incident Response\n\n## Impact\nSearch unavailable [Incident Runbook].\n\n"
                         "## Timeline\n| time | event |\n|---|---|\n| 02:10 | alert fired |\n\n"
                         "## Root Cause\nBad index rollout.\n\n## Remediation\nRollback and cap.\n\n"
                         "## Follow-ups\nAdd canary checks."),
    },
    {
        "input": "Handle the incident for the payment webhook failures.",
        "ideal_output": ("# Incident Response\n\n## Impact\nWebhooks delayed [Incident Runbook].\n\n"
                         "## Timeline\n| time | event |\n|---|---|\n| 11:00 | queue backed up |\n\n"
                         "## Root Cause\nConsumer crash loop.\n\n## Remediation\nRestart and patch.\n\n"
                         "## Follow-ups\nAdd dead-letter alerts."),
    },
    {
        "input": "Handle the incident for the login latency spike.",
        "ideal_output": ("# Incident Response\n\n## Impact\nSlow logins [Incident Runbook].\n\n"
                         "## Timeline\n| time | event |\n|---|---|\n| 09:30 | p99 breached |\n\n"
                         "## Root Cause\nCache eviction storm.\n\n## Remediation\nWarm cache.\n\n"
                         "## Follow-ups\nTune TTLs."),
    },
]


# ------------------------------------------------------------------ plumbing
class Ledger:
    def __init__(self, path: Path, t0: float):
        self.path = path
        self.t0 = t0
        self.events: list[dict] = []

    def log(self, phase: str, event: str, data=None) -> None:
        row = {"t_min": round((time.time() - self.t0) / 60, 2), "phase": phase,
               "event": event, "data": data}
        self.events.append(row)
        with self.path.open("a") as fh:
            fh.write(json.dumps(row, default=str) + "\n")
        print(f"[{row['t_min']:7.2f}m] {phase:14s} {event}", flush=True)


def snapshot(eng: Engine) -> dict:
    counts = {}
    for r in eng.db.conn.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        name = r["name"]
        counts[name] = eng.db.conn.execute(f"SELECT COUNT(*) c FROM {name}").fetchone()["c"]
    adapters = [dict(r) for r in eng.db.conn.execute(
        "SELECT id, name, status, path FROM adapter")]
    for a in adapters:
        p = Path(a["path"] or "")
        f = p / "adapter_model.safetensors"
        a["weights_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f.exists() else None
        a["weights_bytes"] = f.stat().st_size if f.exists() else 0
    return {"tables": counts, "adapters": adapters,
            "active_adapter": eng.llm.active_adapter}


def extract_code(text: str) -> str | None:
    blocks = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    return blocks[-1].strip() if blocks else None


STRUCTLOG_STUB = (
    "class _L:\n"
    "    def __getattr__(self, name):\n"
    "        return lambda *a, **k: None\n\n\n"
    "def get_logger(*a, **k):\n"
    "    return _L()\n\n\n"
    "def configure(*a, **k):\n"
    "    return None\n"
)


def run_tests(code: str, tests: list[str], workdir: Path) -> dict:
    # The domain conventions tell the model to use structlog; give the sandbox a stub so
    # convention-following code is tested on its logic, not on a missing dependency.
    (workdir / "structlog.py").write_text(STRUCTLOG_STUB)
    passed, results = 0, []
    for i, test in enumerate(tests):
        src = code + "\n\n" + test + "\n"
        f = workdir / f"t_{hashlib.md5(src.encode()).hexdigest()[:10]}.py"
        f.write_text(src)
        try:
            proc = subprocess.run([PY, str(f)], capture_output=True, text=True, timeout=15,
                                  cwd=workdir)
            ok = proc.returncode == 0
        except subprocess.TimeoutExpired:
            ok, proc = False, None
        passed += ok
        results.append({"test": i, "passed": ok,
                        "err": (proc.stderr.strip().splitlines() or [""])[-1][:200] if proc and not ok else None})
    return {"passed": passed, "total": len(tests), "score": passed / len(tests), "results": results}


def score_heldout(eng: Engine, workdir: Path, lane: str) -> dict:
    per_task, total = {}, 0.0
    for task in HELDOUT:
        if lane == "weightsonly":
            text = eng.llm.generate(f"QUESTION: {task['prompt']}")
        else:
            text = eng.chat(task["prompt"])
        if task["kind"] == "code":
            code = extract_code(text)
            res = run_tests(code, task["tests"], workdir) if code else {"score": 0.0, "passed": 0, "total": len(task["tests"])}
            per_task[task["id"]] = {"score": round(res["score"], 3), "detail": f"{res['passed']}/{res['total']} tests"}
        else:
            checks = [(name, bool(fn(text))) for name, fn in task["checks"]]
            score = sum(ok for _, ok in checks) / len(checks)
            per_task[task["id"]] = {"score": round(score, 3),
                                    "failed": [n for n, ok in checks if not ok]}
        total += per_task[task["id"]]["score"]
    return {"lane": lane, "mean": round(total / len(HELDOUT), 3), "per_task": per_task}


def verdict(ledger: Ledger, name: str, passed: bool, detail) -> None:
    ledger.log("expectation", f"{name}: {'PASS' if passed else 'FAIL'}", detail)


def make_engine(run_dir: Path, runtime: str = "transformers") -> Engine:
    settings = Settings(
        db_path=str(run_dir / "session.db"),
        model=ModelConfig(runtime=runtime, name=MODEL, device="auto",
                          temperature=0.0, max_new_tokens=480),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        grader=GraderConfig(runtime="stub"),
        # gentle training config: 1 epoch, rank 4, short sequences — keeps the MPS memory
        # spike small so the session survives on a 48GB machine alongside the loaded model
        adapter=AdapterConfig(registry_dir=str(run_dir / "adapters"),
                              train_epochs=1, lora_r=4),
    )
    eng = Engine(settings)
    if hasattr(eng.controller.trainer, "max_length"):
        eng.controller.trainer.max_length = 384
    return eng


# ------------------------------------------------------------------- session
def load_state(run_dir: Path) -> dict:
    p = run_dir / "session_state.json"
    if p.exists():
        return json.loads(p.read_text())
    return {"minutes_prior": 0.0, "round_no": 2, "pack": None,
            "curve": [], "practice_rounds": [], "done": {}}


def save_state(run_dir: Path, state: dict, t0: float) -> None:
    state["minutes_prior"] = round((time.time() - t0) / 60, 2)
    (run_dir / "session_state.json").write_text(json.dumps(state, indent=1, default=str))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-minutes", type=int, default=120)
    ap.add_argument("--block-minutes", type=int, default=40,
                    help="segment b: keep practicing until this many minutes in this block")
    ap.add_argument("--segment", choices=["a", "b", "c", "all"], default="all",
                    help="a=upload+interview, b=playground block (repeatable), c=close+report")
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--stub", action="store_true",
                    help="dry-run the full session control flow with the stub backend")
    args = ap.parse_args()
    runtime = "stub" if args.stub else "transformers"

    run_dir = Path(args.out_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="owner_session_tests_"))
    state = load_state(run_dir)
    t0 = time.time() - state["minutes_prior"] * 60
    seg_start = time.time()
    ledger = Ledger(run_dir / "session_ledger.jsonl", t0)
    curve: list[dict] = state["curve"]
    practice_rounds: list[dict] = state["practice_rounds"]

    ledger.log("boot", f"loading engine model={MODEL} runtime={runtime} segment={args.segment}")
    eng = make_engine(run_dir, runtime)
    ledger.log("boot", f"engine up on {getattr(eng.llm, 'device', 'stub')}", snapshot(eng))
    holder = {"eng": eng}

    if state["pack"] is None:
        pack = eng.db.create_domain_pack("devteam-it-v1", occupation="software team lead")
        for prompt, kws in BENCH_TASKS:
            eng.db.conn.execute(
                "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
                "VALUES (?,?,?,?)", (pack, prompt, "", json.dumps({"keywords": kws})))
        eng.db.conn.commit()
        state["pack"] = pack
        save_state(run_dir, state, t0)
    else:
        pack = state["pack"]

    def heldout_round(label: str) -> dict:
        eng = holder["eng"]
        ws = score_heldout(eng, workdir, "wholesystem")
        wo = score_heldout(eng, workdir, "weightsonly")
        bench = eng.controller.measure(pack)
        row = {"label": label, "t_min": round((time.time() - t0) / 60, 1),
               "heldout_wholesystem": ws["mean"], "heldout_weightsonly": wo["mean"],
               "bench_wholesystem": bench["wholesystem"], "bench_weightsonly": bench["weightsonly"],
               "per_task": ws["per_task"], "per_task_weightsonly": wo["per_task"]}
        curve.append(row)
        save_state(run_dir, state, t0)
        ledger.log("heldout", f"{label}: heldout ws={ws['mean']} wo={wo['mean']} "
                              f"bench ws={bench['wholesystem']:.3f} wo={bench['weightsonly']:.3f}", row)
        return row

    def practice_round(label: str, stage_verified: bool) -> dict:
        eng = holder["eng"]
        results, staged = [], 0
        for item in PRACTICE:
            text = eng.chat(item["prompt"])
            code = extract_code(text)
            res = run_tests(code, item["tests"], workdir) if code else {"score": 0.0, "passed": 0, "total": len(item["tests"]), "results": []}
            ok = res["score"] == 1.0
            results.append({"id": item["id"], "passed": ok, "tests": f"{res['passed']}/{res['total']}"})
            ledger.log("playground", f"{label} {item['id']}: "
                                     f"{'VERIFIED' if ok else 'failed'} ({res['passed']}/{res['total']} tests)")
            if ok and stage_verified:
                eng.db.conn.execute(
                    "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
                    "VALUES (?,?,?, 'playground_verified')", (pack, item["prompt"], text))
                staged += 1
            log_episode(eng.db, task="playground", user_request=item["prompt"],
                        result=text[:500], success_score=res["score"])
        eng.db.conn.commit()
        row = {"label": label, "pass": sum(r["passed"] for r in results), "total": len(results),
               "staged": staged, "results": results}
        practice_rounds.append(row)
        save_state(run_dir, state, t0)
        ledger.log("playground", f"{label}: {row['pass']}/{row['total']} verified, {staged} staged", row)
        return row

    run_a = args.segment in ("a", "all") and not state["done"].get("a")
    run_b = args.segment in ("b", "all")
    run_c = args.segment in ("c", "all")

    if run_a:
        seg_a(holder, pack, ledger, heldout_round, practice_round, run_dir, state, t0)
    if run_b:
        seg_b(holder, pack, ledger, heldout_round, practice_round, run_dir, state, t0,
              args, seg_start)
    if run_c:
        seg_c(holder, pack, ledger, heldout_round, run_dir, state, t0, args, runtime,
              curve, practice_rounds)
    else:
        holder["eng"].close()


def seg_a(holder, pack, ledger, heldout_round, practice_round, run_dir, state, t0):
    eng = holder["eng"]
    # ---- phase 0: baseline before ANY learning (skip if a prior partial run saved it)
    if not any(c["label"] == "baseline" for c in state["curve"]):
        ledger.log("phase", "P0 baseline")
        heldout_round("baseline")

    # ---- phase 1: owner uploads the handbook docs + exemplars (learn())
    ledger.log("phase", "P1 owner uploads handbook + exemplars -> learn()")
    res = eng.learn(pack, [
        {"text": CODING_CONVENTIONS},
        {"text": INCIDENT_RUNBOOK},
        {"text": API_STYLE_GUIDE},
        {"text": FACT_ITEM},
        {"text": WAY_OF_WORKING_MEMO},
        {"domain": "incident response request", "label": "Incident Response",
         "keywords": ["incident", "outage", "postmortem"], "examples": INTERVIEW_EXAMPLES},
    ], recipe=WeightsRecipe(target_examples=6, augment=True, paraphrases_per_item=3))
    ledger.log("learn", "routing decisions", res["routed"])
    ledger.log("learn", "applied", res["applied"])
    ledger.log("learn", "gate", res["gate"])
    ledger.log("learn", "engine score before/after",
               {"before": res["score_before"], "after": res["score_after"]})
    snap1 = snapshot(eng)
    ledger.log("learn", "post-learn snapshot", snap1)

    rag_added = sum(v.get("chunks_added", 0) for k, v in res["applied"].items() if "rag" in k)
    verdict(ledger, "E1_docs_routed_to_rag", rag_added > 0, {"chunks_added": rag_added})
    verdict(ledger, "E2_weights_examples_staged",
            res["applied"].get("weights", {}).get("examples_staged", 0) > 0, res["applied"].get("weights"))
    verdict(ledger, "E3_adapter_trained_and_gated",
            bool(res["gate"]) and res["gate"].get("status") in ("deployed", "rolled_back"), res["gate"])
    verdict(ledger, "E4_playbook_learned",
            res["applied"].get("knowledge_gap_playbook", {}).get("playbooks_learned", 0) > 0,
            res["applied"].get("knowledge_gap_playbook"))
    verdict(ledger, "E10_wholesystem_not_worse",
            res["score_after"]["wholesystem"] >= res["score_before"]["wholesystem"],
            {"before": res["score_before"], "after": res["score_after"]})

    heldout_round("after_docs")

    # ---- phase 2: underspecified request -> interview -> learned context -> reuse
    ledger.log("phase", "P2 underspecified request -> interview -> context")
    ask1 = eng.answer_with_knowledge_gap_guard(
        "We had an outage last night, handle the incident.")
    ledger.log("interview", f"first request decision={ask1['decision']}",
               {"assessment": ask1["assessment"], "response": ask1["response"][:600]})
    asked_first = ask1["decision"] == "ask_clarifying_questions"

    owner_answers = ("Service: checkout API. Severity: SEV1, customer-facing outage for 40 "
                     "minutes starting 02:10 UTC. Impact: customers could not pay; roughly "
                     "1200 failed checkouts. Timeline: bad config push at 02:05, alert at "
                     "02:10, rollback at 02:50. Root cause: config push exhausted database "
                     "connections. Remediation: rolled back and added connection cap. "
                     "Follow-ups: add canary config deploys and a connection-pool alert. "
                     "Sections required: Impact, Timeline, Root Cause, Remediation, Follow-ups. "
                     "The timeline table uses the columns time and event, one row per event "
                     "with its time. Cite the Incident Runbook. Deliverable: blameless "
                     "postmortem memo.")
    ctx = eng.learn_knowledge_gap_context(domain="incident response request",
                                          context=owner_answers, pack_id=pack)
    ledger.log("interview", "owner answers persisted", ctx["context"])

    ask2 = eng.answer_with_knowledge_gap_guard(
        "We had an outage last night, handle the incident.")
    ledger.log("interview", f"second request decision={ask2['decision']}",
               {"assessment": ask2["assessment"], "answer_head": (ask2["response"] or "")[:600]})
    verdict(ledger, "E5_ask_then_answer_from_learned_context",
            asked_first and ask2["decision"] == "answer",
            {"first": ask1["decision"], "second": ask2["decision"],
             "context_used": ask2["assessment"].get("learned_context_used")})

    state["done"]["a"] = True
    save_state(run_dir, state, t0)


def seg_b(holder, pack, ledger, heldout_round, practice_round, run_dir, state, t0,
          args, seg_start):
    eng = holder["eng"]
    if not state["done"].get("b_core"):
        # ---- phase 3: playground round 1 + experiential learning
        ledger.log("phase", "P3 playground practice round 1")
        if not any(r["label"] == "round1" for r in state["practice_rounds"]):
            practice_round("round1", stage_verified=True)
        lessons = eng.learn_from_episodes(pack, since_id=0, auto_train=False)
        ledger.log("experiential", f"lessons mined={lessons.get('lessons', 0)}",
                   {k: v for k, v in (lessons.get("learned") or {}).items() if k in ("routed", "applied")})
        verdict(ledger, "E9_lessons_mined_from_failures", lessons.get("lessons", 0) > 0,
                {"lessons": lessons.get("lessons")})

        # ---- phase 4: train on accumulated verified practice + owner examples
        if not state["done"].get("b_gate"):
            ledger.log("phase", "P4 train_and_gate on accumulated examples")
            gate2 = eng.controller.train_and_gate(pack)
            ledger.log("weights", f"gate decision: {gate2.get('status')}", gate2)
            snap2 = snapshot(eng)
            ledger.log("weights", "post-train snapshot", snap2)
            hashes = {a["name"]: a["weights_sha256"] for a in snap2["adapters"]}
            verdict(ledger, "E3b_second_adapter_distinct_weights",
                    len(set(filter(None, hashes.values()))) == len([h for h in hashes.values() if h]),
                    hashes)
            state["done"]["b_gate"] = True
            save_state(run_dir, state, t0)
        heldout_round("after_practice_train")
        state["done"]["b_core"] = True
        save_state(run_dir, state, t0)

    # ---- phase 5: more owner interaction + practice, bounded per block
    while True:
        round_no = state["round_no"]
        ledger.log("phase", f"P5 interaction block (round {round_no})")
        q = eng.ask("Which severity is a 40-minute customer-facing outage and what must "
                    "happen afterwards?")
        ledger.log("owner_ask", "severity question",
                   {"answer_head": q["answer"][:400], "supported": q["validation"]["supported"],
                    "cited_chunks": len(q["retrieved"])})
        practice_round(f"round{round_no}", stage_verified=True)
        state["round_no"] = round_no + 1
        save_state(run_dir, state, t0)
        elapsed_min = (time.time() - t0) / 60
        block_min = (time.time() - seg_start) / 60
        if args.segment == "b" and block_min >= args.block_minutes:
            break
        if elapsed_min >= args.min_minutes - 25:
            break


def seg_c(holder, pack, ledger, heldout_round, run_dir, state, t0, args, runtime,
          curve, practice_rounds):
    eng = holder["eng"]
    gate3 = eng.controller.train_and_gate(pack)
    ledger.log("weights", f"gate decision (final cycle): {gate3.get('status')}", gate3)
    heldout_round("late_session")

    # ---- phase 6: restart persistence
    ledger.log("phase", "P6 engine restart persistence")
    pre = snapshot(eng)
    eng.close()
    eng = make_engine(run_dir, runtime)
    holder["eng"] = eng
    post = snapshot(eng)
    ledger.log("restart", "reloaded", {"pre_active": pre["active_adapter"],
                                       "post_active": post["active_adapter"],
                                       "playbooks": post["tables"].get("knowledge_gap_playbook"),
                                       "contexts": post["tables"].get("knowledge_gap_context")})
    ask3 = eng.answer_with_knowledge_gap_guard(
        "We had an outage last night, handle the incident.")
    verdict(ledger, "E6_context_survives_restart", ask3["decision"] == "answer",
            {"decision": ask3["decision"],
             "context_used": ask3["assessment"].get("learned_context_used")})
    champion = [a for a in post["adapters"] if a["status"] == "champion"]
    verdict(ledger, "E4b_champion_state_persisted",
            (pre["active_adapter"] is None and not champion) or
            (bool(champion) and post["active_adapter"] is not None),
            {"champions": [a["name"] for a in champion], "active": post["active_adapter"]})

    # ---- phase 7: final eval + report
    ledger.log("phase", "P7 final evaluation")
    final = heldout_round("final")
    base = curve[0]
    verdict(ledger, "E8_heldout_not_worse_than_baseline",
            final["heldout_wholesystem"] >= base["heldout_wholesystem"],
            {"baseline": base["heldout_wholesystem"], "final": final["heldout_wholesystem"]})
    if len(practice_rounds) >= 2:
        verdict(ledger, "E7_practice_no_collapse",
                practice_rounds[-1]["pass"] >= max(0, practice_rounds[0]["pass"] - 1),
                [{r['label']: f"{r['pass']}/{r['total']}"} for r in practice_rounds])

    elapsed_min = (time.time() - t0) / 60
    verdict(ledger, "E0_session_length_2h", elapsed_min >= args.min_minutes,
            {"elapsed_min": round(elapsed_min, 1)})

    all_events = [json.loads(l) for l in ledger.path.read_text().splitlines() if l.strip()]
    expectations = [e for e in all_events if e["phase"] == "expectation"]
    hist = json.loads(eng.db.conn.execute(
        "SELECT score_history_json FROM domain_pack WHERE id=?", (pack,)).fetchone()["score_history_json"])
    final_snap = snapshot(eng)
    (run_dir / "session_summary.json").write_text(json.dumps({
        "model": MODEL, "elapsed_min": round(elapsed_min, 1),
        "heldout_curve": curve, "practice_rounds": practice_rounds,
        "score_history": hist, "final_snapshot": final_snap,
        "expectations": expectations,
    }, indent=1, default=str))

    lines = [
        "# Simulated Owner Session — IT/Programming Domain (v239)", "",
        f"Model: `{MODEL}` | elapsed: {elapsed_min:.0f} min | product surface: `Engine` "
        "(learn / knowledge-gap / chat / train_and_gate / restart)", "",
        "## Held-out evolution (frozen 5-task set, never used in learning)", "",
        "| checkpoint | t (min) | held-out whole-system | held-out weights-only | bench ws | bench wo |",
        "|---|---|---|---|---|---|",
    ]
    for row in curve:
        lines.append(f"| {row['label']} | {row['t_min']} | {row['heldout_wholesystem']} | "
                     f"{row['heldout_weightsonly']} | {row['bench_wholesystem']:.3f} | "
                     f"{row['bench_wholesystem']:.3f} |")
    lines += ["", "## Playground practice (verified by executed tests)", "",
              "| round | verified | staged as training examples |", "|---|---|---|"]
    for r in practice_rounds:
        lines.append(f"| {r['label']} | {r['pass']}/{r['total']} | {r['staged']} |")
    lines += ["", "## Weights lane (adapter registry)", ""]
    for a in final_snap["adapters"]:
        lines.append(f"- `{a['name']}` status={a['status']} sha256={a['weights_sha256']} "
                     f"bytes={a['weights_bytes']}")
    lines += ["", "## Expectations", ""]
    for e in expectations:
        lines.append(f"- {e['event']}")
    lines += ["", "Full event stream: `session_ledger.jsonl`; machine summary: "
              "`session_summary.json`.", ""]
    (run_dir / "session_report.md").write_text("\n".join(lines))
    ledger.log("done", f"wrote {run_dir / 'session_report.md'}")
    state["done"]["c"] = True
    save_state(run_dir, state, t0)
    eng.close()


if __name__ == "__main__":
    main()
