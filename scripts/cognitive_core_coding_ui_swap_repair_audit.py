"""v329: preserve v328, then rerun after removing redundant same-adapter swaps."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import cognitive_core_coding_ui_decode_repair_audit as audit  # noqa: E402
from cognitive_core_external_domain_author import _sha  # noqa: E402


V328 = audit.OUT
OUT = ROOT / "docs/runs/v329_cognitive_core_ui_swap_repair_20260710"
audit.OUT = OUT
audit.DB_PATH = OUT / "audit_ui_swap.db"
audit.PREREG = OUT / "preregistration.json"
audit.RESULTS = OUT / "results.json"


def prepare_phase() -> None:
    audit.prepare_phase()
    prereg = json.loads(audit.PREREG.read_text())
    prereg.update({
        "protocol": "scoped_ui_canonical_decode_same_adapter_noop_v2",
        "source_v328_failed_results_sha256": _sha(
            json.loads((V328 / "results.json").read_text())
        ),
        "mutation": (
            "scope_terms_json backfill, canonical scored decoding, and no-op binding when "
            "the requested LoRA is already active; no training and no adapter weight writes"
        ),
    })
    audit.PREREG.write_text(json.dumps(prereg, indent=2) + "\n")
    print(json.dumps({"status": "v329_prepared",
                      "failed_v328_bound": prereg["source_v328_failed_results_sha256"]},
                     indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    prepare_phase() if args.phase == "prepare" else audit.run_phase()


if __name__ == "__main__":
    main()
