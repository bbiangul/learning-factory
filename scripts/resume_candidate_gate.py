#!/usr/bin/env python3
"""Resume an interrupted promotion gate without retraining its saved candidate.

The normal controller is still responsible for baseline measurement, candidate
measurement, retention checks, score gates, and promotion/rollback.  This tool
only replaces the already-completed optimizer call and adapter registration
with the candidate artifact that the interrupted job had persisted first.
"""

from __future__ import annotations

import argparse
import json
import os
import traceback
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--job-id", type=int, required=True)
    parser.add_argument("--candidate-id", type=int, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    os.environ["LEARNING_CORE_CONFIG"] = str(args.config.resolve())
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

    from learning_core.engine import Engine
    from learning_core.learning import controller as controller_module

    engine = Engine()
    db = engine.db
    job = db.conn.execute(
        "SELECT * FROM learning_job WHERE id=?", (args.job_id,),
    ).fetchone()
    candidate = db.conn.execute(
        "SELECT * FROM adapter WHERE id=?", (args.candidate_id,),
    ).fetchone()
    if job is None:
        raise SystemExit(f"job {args.job_id} does not exist")
    if candidate is None:
        raise SystemExit(f"candidate {args.candidate_id} does not exist")
    if job["type"] != "train" or job["status"] != "running":
        raise SystemExit(
            f"job {args.job_id} must be a running train job, got "
            f"{job['type']}/{job['status']}"
        )
    if job["result_json"]:
        raise SystemExit(f"job {args.job_id} already has a result")
    if candidate["status"] != "candidate":
        raise SystemExit(
            f"adapter {args.candidate_id} must be a candidate, got "
            f"{candidate['status']}"
        )
    if int(candidate["domain_pack_id"]) != int(job["domain_pack_id"]):
        raise SystemExit("candidate and interrupted job belong to different packs")
    candidate_path = Path(candidate["path"]).resolve()
    if not (candidate_path / "adapters.safetensors").is_file():
        raise SystemExit(f"candidate weights are missing from {candidate_path}")
    expected_lineage = {
        int(value) for value in
        json.loads(candidate["train_example_ids_json"] or "[]")
    }
    check = {
        "job_id": int(job["id"]),
        "job_progress": float(job["progress"]),
        "candidate_id": int(candidate["id"]),
        "candidate_name": candidate["name"],
        "candidate_path": str(candidate_path),
        "lineage_examples": len(expected_lineage),
        "offline": os.environ["HF_HUB_OFFLINE"],
    }
    print(json.dumps({"preflight": check}, indent=2))
    if args.check_only:
        return

    original_train = engine.controller.trainer.train
    original_register = controller_module.register_adapter
    original_next_name = controller_module.next_adapter_name
    reused_optimizer = {"called": False}
    reused_registration = {"called": False}

    def reuse_train(examples, out_dir, base_model, **kwargs):
        if Path(out_dir).resolve() != candidate_path:
            raise RuntimeError(
                f"controller selected unexpected output path {out_dir}; "
                f"expected {candidate_path}"
            )
        reused_optimizer["called"] = True
        return str(candidate_path)

    def reuse_registration(db_arg, *, domain_pack_id, name, path, base_model,
                           train_example_ids):
        actual_lineage = {int(value) for value in train_example_ids}
        if int(domain_pack_id) != int(candidate["domain_pack_id"]):
            raise RuntimeError("controller selected an unexpected domain pack")
        if name != candidate["name"] or Path(path).resolve() != candidate_path:
            raise RuntimeError("controller selected an unexpected candidate artifact")
        if actual_lineage != expected_lineage:
            raise RuntimeError(
                "controller-selected training lineage differs from the saved candidate"
            )
        reused_registration["called"] = True
        return int(candidate["id"])

    engine.controller.trainer.train = reuse_train
    controller_module.register_adapter = reuse_registration
    controller_module.next_adapter_name = lambda *a, **k: candidate["name"]
    try:
        result = engine.controller.train_and_gate(int(job["domain_pack_id"]))
        if not reused_optimizer["called"] or not reused_registration["called"]:
            raise RuntimeError("controller did not traverse the expected candidate path")
        db.conn.execute(
            "UPDATE learning_job SET status='done', progress=1.0, result_json=?, "
            "error=NULL, updated_at=datetime('now') WHERE id=?",
            (json.dumps(result), args.job_id),
        )
        db.conn.commit()
        print(json.dumps({"result": result}, ensure_ascii=False, indent=2))
    except Exception as exc:
        db.conn.execute(
            "UPDATE learning_job SET status='failed', error=?, "
            "updated_at=datetime('now') WHERE id=?",
            (f"{exc}\n{traceback.format_exc()}", args.job_id),
        )
        db.conn.commit()
        raise
    finally:
        engine.controller.trainer.train = original_train
        controller_module.register_adapter = original_register
        controller_module.next_adapter_name = original_next_name


if __name__ == "__main__":
    main()
