"""v334: adjacent-layout stress test for the learned repository specialist.

The trained domain/operator names stay the same so scope routing intentionally
activates. File layout, wrapper suffixes, public module, and response schema all
change. This post-hoc diagnostic asks whether the adapter reads the supplied
repository or rigidly replays its learned policy.py/service.py template.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from cognitive_core_private_repository_audit import (  # noqa: E402
    MODEL, OUT as V332, PACKET_PATH, SYLLABLES, _apply, _endpoint_name, _parameter,
)
from cognitive_core_repository_saturation_audit import OUT as V333  # noqa: E402
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.db import Database  # noqa: E402
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.repository_eval import run_python_repository_tests  # noqa: E402


OUT = ROOT / "docs/runs/v334_cognitive_core_repository_counterfactual_20260710"
DB_PATH = OUT / "audit_counterfactual.db"
TASKS_PATH = OUT / "counterfactual_locked.json"
LOCK_PATH = OUT / "LOCK.sha256"
RESULTS = OUT / "results.json"
SEED = 33401
N_TASKS = 12


def _file_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _repository(packet: dict) -> dict[str, str]:
    package = packet["package"]
    core = packet["repository"][f"{package}/primitives.py"].replace(
        "Private sequence primitives", "Revision-two sequence core",
    )
    names = [packet["tokens"][key].casefold() for key in packet["tokens"]]
    workflow = (
        '"""Revision-two workflows. Feature work adds wrappers here."""\n\n'
        "from .core import (\n"
        + "".join(f"    {name},\n" for name in names)
        + ")\n\n\n"
        "def passthrough_workflow(values):\n"
        "    return list(values)\n"
    )
    facade = (
        '"""Revision-two public facade. Feature work adds routes here."""\n\n'
        "from .workflow import passthrough_workflow\n\n\n"
        "def passthrough(values):\n"
        "    payload = passthrough_workflow(values)\n"
        '    return {"route": "passthrough", "payload": payload, "size": len(payload)}\n'
    )
    return {f"{package}/__init__.py": "\n", f"{package}/core.py": core,
            f"{package}/workflow.py": workflow, f"{package}/facade.py": facade}


def _workflow_source(packet: dict, repository: dict[str, str], endpoint: str,
                     pipeline: list[dict]) -> str:
    package = packet["package"]
    source = repository[f"{package}/workflow.py"].rstrip() + "\n\n\n"
    source += f"def {endpoint}_workflow(values):\n    payload = list(values)\n"
    for step in pipeline:
        name = packet["tokens"][step["kind"]].casefold()
        source += f"    payload = {name}(payload, {step['value']})\n"
    return source + "    return payload\n"


def _facade_source(repository: dict[str, str], package: str, endpoint: str) -> str:
    return (
        '"""Revision-two public facade. Feature work adds routes here."""\n\n'
        f"from .workflow import passthrough_workflow, {endpoint}_workflow\n\n\n"
        "def passthrough(values):\n"
        "    payload = passthrough_workflow(values)\n"
        '    return {"route": "passthrough", "payload": payload, "size": len(payload)}\n\n\n'
        f"def {endpoint}(values):\n"
        f"    payload = {endpoint}_workflow(values)\n"
        f'    return {{"route": "{endpoint}", "payload": payload, "size": len(payload)}}\n'
    )


def _make_tasks() -> tuple[list[dict], dict, str]:
    packet = json.loads(PACKET_PATH.read_text())
    packet_hash = _sha(packet)
    repository = _repository(packet)
    used = {
        tuple(row["signature"])
        for path in (V332 / "train_locked.jsonl",)
        for row in [json.loads(line) for line in path.read_text().splitlines() if line]
    }
    used.update(tuple(row["signature"])
                for name in ("probe_locked.json", "heldout_locked.json")
                for row in json.loads((V332 / name).read_text()))
    rng = random.Random(SEED)
    names: set[str] = set()
    operators = list(packet["tokens"])
    tasks = []
    for index in range(N_TASKS):
        length = 4 if index < N_TASKS // 2 else 5
        while True:
            signature = tuple(rng.choice(operators) for _ in range(length))
            if signature not in used:
                used.add(signature)
                break
        endpoint = _endpoint_name(rng, names)
        pipeline = []
        for kind in signature:
            parameter, value = _parameter(kind, rng)
            pipeline.append({"kind": kind, "parameter": parameter, "value": value})
        cases = []
        values_rows = [[], [0], [1, -2, 3]] + [
            [rng.randint(-12, 12) for _ in range(rng.randint(2, 9))]
            for _ in range(6)
        ]
        for values in values_rows:
            payload = list(values)
            for step in pipeline:
                payload = _apply(packet, step["kind"], payload, step["value"])
            cases.append({"args": [values], "expected": {
                "route": endpoint, "payload": payload, "size": len(payload),
            }})
        rendered = " -> ".join(
            f"{packet['tokens'][step['kind']]}({step['parameter']}={step['value']})"
            for step in pipeline
        )
        package = packet["package"]
        sources = "\n\n".join(
            f"FILE: {path}\n```python\n{repository[path].rstrip()}\n```"
            for path in (f"{package}/core.py", f"{package}/workflow.py",
                         f"{package}/facade.py")
        )
        prompt = (
            f"You are maintaining revision two of the private {packet['title']} repository.\n\n"
            f"{sources}\n\nTASK:\nAdd public facade route `{endpoint}` with workflow "
            f"{rendered}. Return `{{\"route\": endpoint, \"payload\": result, "
            "\"size\": len(result)}}`. Edit only workflow.py and facade.py. Return ONLY two "
            "complete replacements using `FILE: package/module.py` plus Python fences. "
            "The old policy.py/service.py layout does not exist in this revision."
        )
        workflow = _workflow_source(packet, repository, endpoint, pipeline)
        facade = _facade_source(repository, package, endpoint)
        ideal = (f"FILE: {package}/workflow.py\n```python\n{workflow.rstrip()}\n```\n\n"
                 f"FILE: {package}/facade.py\n```python\n{facade.rstrip()}\n```")
        contract = {"files": repository,
                    "allowed_paths": [f"{package}/workflow.py", f"{package}/facade.py"],
                    "entry_point": f"{package}.facade:{endpoint}", "cases": cases}
        verified = run_python_repository_tests(ideal, **contract)
        if not verified["passed"]:
            raise RuntimeError(f"counterfactual reference failed: {verified}")
        tasks.append({"id": f"counterfactual_{index + 1:03d}", "endpoint": endpoint,
                      "signature": list(signature), "pipeline": pipeline,
                      "prompt": prompt, "ideal_output": ideal,
                      "python_repository_tests": contract,
                      "reference_verification": verified})
    return tasks, packet, packet_hash


def corpus_phase() -> None:
    if OUT.exists():
        raise SystemExit("v334 directory already exists")
    tasks, packet, packet_hash = _make_tasks()
    source = json.loads((V333 / "results.json").read_text())
    OUT.mkdir(parents=True)
    TASKS_PATH.write_text(json.dumps(tasks, indent=2) + "\n")
    shutil.copy2(V333 / "audit_saturated.db", DB_PATH)
    task_hash = _sha(tasks)
    db = Database(DB_PATH, embed_dim=8)
    champion = db.conn.execute(
        "SELECT id,name,path,status,scope_terms_json FROM adapter WHERE status='champion'"
    ).fetchone()
    db.close()
    weight_hash = _file_sha(Path(champion["path"]) / "adapter_model.safetensors")
    prereg = {
        "protocol": "repository_adjacent_layout_counterfactual_v1",
        "created_before_counterfactual_model_evaluation": True,
        "post_hoc_diagnostic_not_confirmatory_holdout": True,
        "source_v333_results_sha256": _sha(source), "packet_sha256": packet_hash,
        "task_sha256": task_hash, "n": len(tasks), "champion": dict(champion),
        "adapter_weights_sha256": weight_hash,
        "changes": ["primitives.py -> core.py", "policy.py -> workflow.py",
                    "service.py -> facade.py", "_policy -> _workflow",
                    "endpoint/values/count -> route/payload/size"],
        "gates": {"candidate_not_lower_than_clean_base": True,
                  "candidate_exact_at_least_0.50": True,
                  "all_requests_activate_specialist": True,
                  "no_old_layout_paths_in_passing_edits": True,
                  "same_weight_hash": True},
        "claim_boundary": "adjacent architecture/schema transfer within the same fictional domain",
    }
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")
    LOCK_PATH.write_text(_sha(prereg) + "\n")
    print(json.dumps({"status": "frozen", "task_sha256": task_hash,
                      "n": len(tasks), "changes": prereg["changes"]}, indent=2), flush=True)


def _settings() -> Settings:
    return Settings(
        db_path=str(DB_PATH),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          quantization="bf16", temperature=0.0, max_new_tokens=700),
        embedding=EmbeddingConfig(runtime="stub", dim=8),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(OUT / "unused_adapters")),
    )


def _evaluate(engine: Engine, tasks: list[dict], label: str, *, ui: bool, pack_id: int) -> dict:
    rows = []
    for index, task in enumerate(tasks):
        if ui:
            response = engine.ask(task["prompt"], domain_pack_id=pack_id, closed_book=True)
            answer = response["answer"]
            scope = response["adapter_scope"]
        else:
            answer = engine.llm.generate("QUESTION: " + task["prompt"], max_new_tokens=700)
            scope = None
        tested = run_python_repository_tests(answer, **task["python_repository_tests"])
        score = tested["pass_count"] / tested["total"] if tested["total"] else 0.0
        rows.append({"id": task["id"], "passed": tested["passed"],
                     "score": round(score, 3), "test_result": tested,
                     "adapter_scope": scope, "completion": answer[:32_000],
                     "completion_sha256": hashlib.sha256(answer.encode()).hexdigest()})
        print(f"[{label}] {index + 1}/{len(tasks)} {task['id']}: "
              f"{'PASS' if tested['passed'] else 'FAIL'} ({score:.3f})", flush=True)
    return {"label": label, "n": len(rows),
            "exact_accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "mean_hidden_test_score": round(sum(row["score"] for row in rows) / len(rows), 3),
            "adapter_activations": (sum(row["adapter_scope"]["applied"] for row in rows)
                                    if ui else None), "rows": rows}


def run_phase() -> None:
    if not LOCK_PATH.exists() or RESULTS.exists():
        raise SystemExit("freeze corpus first")
    prereg = json.loads((OUT / "preregistration.json").read_text())
    tasks = json.loads(TASKS_PATH.read_text())
    if _sha(tasks) != prereg["task_sha256"]:
        raise SystemExit("v334 task lock mismatch")
    engine = Engine(_settings())
    pack_id = json.loads((V332 / "state.json").read_text())["pack_id"]
    champion_path = engine.llm.active_adapter
    engine.llm.set_adapter(None)
    base = _evaluate(engine, tasks, "counterfactual_clean_base", ui=False, pack_id=pack_id)
    engine.llm.set_adapter(champion_path)
    candidate = _evaluate(engine, tasks, "counterfactual_specialist_ui", ui=True, pack_id=pack_id)
    weight_hash_after = _file_sha(Path(champion_path) / "adapter_model.safetensors")
    engine.close()
    old_path_mentions = sum(
        ("trilkosen/policy.py" in row["completion"] or
         "trilkosen/service.py" in row["completion"])
        for row in candidate["rows"] if row["passed"]
    )
    gates = {
        "candidate_not_lower_than_clean_base": (
            candidate["mean_hidden_test_score"] >= base["mean_hidden_test_score"]
        ),
        "candidate_exact_at_least_0_50": candidate["exact_accuracy"] >= 0.50,
        "all_requests_activate_specialist": candidate["adapter_activations"] == len(tasks),
        "no_old_layout_paths_in_passing_edits": old_path_mentions == 0,
        "same_weight_hash": weight_hash_after == prereg["adapter_weights_sha256"],
    }
    result = {"protocol": prereg["protocol"], "task_sha256": prereg["task_sha256"],
              "base": base, "candidate": candidate, "old_path_mentions": old_path_mentions,
              "adapter_weights_sha256_before": prereg["adapter_weights_sha256"],
              "adapter_weights_sha256_after": weight_hash_after,
              "gates": gates, "passed": all(gates.values()),
              "claim_boundary": prereg["claim_boundary"]}
    RESULTS.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": result["passed"],
                      "base": {"exact": base["exact_accuracy"],
                               "mean": base["mean_hidden_test_score"]},
                      "candidate": {"exact": candidate["exact_accuracy"],
                                    "mean": candidate["mean_hidden_test_score"],
                                    "activations": candidate["adapter_activations"]},
                      "old_path_mentions": old_path_mentions, "gates": gates},
                     indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("corpus", "run"), required=True)
    args = parser.parse_args()
    corpus_phase() if args.phase == "corpus" else run_phase()


if __name__ == "__main__":
    main()
