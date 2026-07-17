"""Stub-only server for browser-testing the verified-formula UI wiring.

The real external compiler is evidenced in v319. This server replaces only the
proposal model with a deterministic days*rate expression so the browser smoke is
fast and reproducible; production code, verification, persistence, routing, and
UI behavior remain real.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import uvicorn

from learning_core.api.app import create_app
from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,
                                  ModelConfig, Settings)
from learning_core.engine import Engine


def make_app():
    work = Path(tempfile.mkdtemp(prefix="formula_ui_smoke_"))
    engine = Engine(Settings(
        db_path=str(work / "core.db"), model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(work / "adapters")),
    ))
    numeric_expression = {"op": "mul", "args": [{"field": "days"}, {"field": "rate"}]}
    decision_expression = {"op": "if", "args": [
        {"op": "or", "args": [
            {"op": "gt", "args": [{"field": "score"}, 10]},
            {"field": "override"},
        ]},
        "RED",
        "GREEN",
    ]}
    engine.llm.generate = lambda prompt, **kw: json.dumps({
        "expression": decision_expression if "OUTPUT TYPE: text" in prompt
        else numeric_expression,
    })
    return create_app(engine)


if __name__ == "__main__":
    uvicorn.run(make_app(), host="127.0.0.1", port=8765, log_level="warning")
