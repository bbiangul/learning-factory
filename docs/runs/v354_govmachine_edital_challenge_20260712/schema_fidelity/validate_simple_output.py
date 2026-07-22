#!/usr/bin/env python3
"""Score a GovMachine SIMPLE result JSON against the real EditalSimpleSchema
shape (structure only, not factual correctness). Usage:

    python3 validate_simple_output.py <result.json> [<result.json> ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from edital_simple_schema import validate


def main() -> None:
    for path in sys.argv[1:]:
        payload = json.loads(Path(path).read_text())
        report = validate(payload)
        print(f"=== {path} ===")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        print()


if __name__ == "__main__":
    main()
