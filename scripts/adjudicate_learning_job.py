#!/usr/bin/env python3
"""Adjudicate changed promotion tasks with one bounded frontier-model call."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import sqlite3
import urllib.request
from pathlib import Path


def _load_key(env_file: Path | None) -> str:
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("API_KEY_OPENROUTER")
    if key:
        return key
    if env_file is not None:
        for raw in env_file.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            name, sep, value = line.partition("=")
            if sep and name.strip() in {"OPENROUTER_API_KEY", "API_KEY_OPENROUTER"}:
                parsed = shlex.split(value.strip())
                if parsed:
                    return parsed[0]
    raise SystemExit("OpenRouter API key not found")


def _task_map(rows: list[dict]) -> dict[int, dict]:
    return {int(row["task_id"]): row for row in rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--job-id", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--model", default="z-ai/glm-5.2")
    parser.add_argument("--max-tokens", type=int, default=2500)
    args = parser.parse_args()

    with sqlite3.connect(args.db) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT result_json FROM learning_job WHERE id=?", (args.job_id,),
        ).fetchone()
        if row is None or not row["result_json"]:
            raise SystemExit("learning job has no result")
        result = json.loads(row["result_json"])
        tasks = {
            int(task["id"]): dict(task)
            for task in conn.execute(
                "SELECT id,prompt,reference_deliverable,rubric_json "
                "FROM gdpval_task ORDER BY id"
            )
        }

    measurements = result["task_measurements"]
    comparisons = []
    for lane in ("wholesystem", "weightsonly"):
        baseline = _task_map(measurements["baseline"][f"{lane}_tasks"])
        candidate = _task_map(measurements["candidate"][f"{lane}_tasks"])
        for task_id in sorted(set(baseline) & set(candidate)):
            if float(baseline[task_id]["score"]) == float(candidate[task_id]["score"]):
                continue
            task = tasks[task_id]
            comparisons.append({
                "task_id": task_id,
                "lane": lane,
                "prompt": task["prompt"],
                "reference_deliverable": task["reference_deliverable"],
                "rubric": json.loads(task["rubric_json"]),
                "baseline": {
                    "automated_score": baseline[task_id]["score"],
                    "answer": baseline[task_id]["answer"],
                },
                "candidate": {
                    "automated_score": candidate[task_id]["score"],
                    "answer": candidate[task_id]["answer"],
                },
            })
    if not comparisons:
        raise SystemExit("job has no changed task scores to adjudicate")

    system = (
        "You are an independent evaluation adjudicator. Judge semantic task "
        "satisfaction, not literal keyword overlap. Use only the prompt, reference, "
        "and rubric supplied for each item. Penalize unsupported factual or legal "
        "claims, failure to follow output-form instructions, and missing requested "
        "actions. Score baseline and candidate independently from 0 to 1 in increments "
        "of 0.25. Return JSON only with keys items and summary. Each items entry must "
        "contain task_id, lane, baseline_score, candidate_score, preferred "
        "(baseline|candidate|tie), and concise_reason."
    )
    user = json.dumps({"comparisons": comparisons}, ensure_ascii=False)
    payload = {
        "model": args.model,
        "temperature": 0,
        "max_tokens": args.max_tokens,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    request_bytes = json.dumps(payload, ensure_ascii=False).encode()
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=request_bytes,
        headers={
            "Authorization": f"Bearer {_load_key(args.env_file)}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/learning-factory",
            "X-Title": "Learning Factory evaluation adjudication",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=240) as response:
        raw = json.loads(response.read())
    content = raw["choices"][0]["message"]["content"]
    adjudication = json.loads(content)
    computed_summary = {
        "baseline_wins": 0,
        "candidate_wins": 0,
        "ties": 0,
        "unrecognized": 0,
    }
    summary_key = {
        "baseline": "baseline_wins",
        "candidate": "candidate_wins",
        "tie": "ties",
    }
    for item in adjudication.get("items", []):
        key = summary_key.get(str(item.get("preferred", "")).strip().lower())
        computed_summary[key or "unrecognized"] += 1
    artifact = {
        "schema": "learning-factory-frontier-adjudication/v1",
        "model": raw.get("model") or args.model,
        "job_id": args.job_id,
        "changed_comparisons": len(comparisons),
        "input_sha256": hashlib.sha256((system + "\n" + user).encode()).hexdigest(),
        "usage": raw.get("usage", {}),
        "adjudication": adjudication,
        # Do not trust model-generated arithmetic: derive totals from the
        # inspectable item judgments and preserve the raw summary beside it.
        "computed_summary": computed_summary,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(artifact, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "model": artifact["model"],
        "comparisons": len(comparisons),
        "usage": artifact["usage"],
        "raw_summary": adjudication.get("summary"),
        "computed_summary": computed_summary,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
