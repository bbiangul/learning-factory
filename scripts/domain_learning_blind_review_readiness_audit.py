"""Audit and package a blinded review packet for external reviewers."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any


PUBLIC_FILES = [
    "review_packet.md",
    "review_items.jsonl",
    "review_results_template.jsonl",
]
OPTIONAL_PUBLIC_FILES = ["artifact_manifest.json"]
REVIEWER_MANIFEST_TEMPLATE = "reviewer_manifest_template.json"
PRIVATE_FILES = ["answer_key.json"]
FORBIDDEN_PUBLIC_MARKERS = [
    "factory_lane",
    "factory_leaf_lane",
    "base_score",
    "factory_score",
    "selected_from",
    "production_selected",
    "full_with_adapter",
    "adapter_",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def public_file_paths(public_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in public_dir.rglob("*")
        if path.is_file() and path.name != "PUBLIC_MANIFEST.json"
    )


def rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def write_reviewer_instructions(public_dir: Path) -> None:
    lines = [
        "# Blind Domain Review Instructions",
        "",
        "Review each item without access to the answer key.",
        "",
        "For each item choose exactly one of: `A`, `B`, `tie`, or `neither`.",
        "",
        "Use these questions:",
        "",
        "- Which response is more useful to the intended nontechnical user?",
        "- Which response better follows the domain style and workflow?",
        "- Which response is more factually grounded in the prompt/source constraints?",
        "- Which response would you be more willing to send or iterate from?",
        "",
        "Fill `review_results_template.jsonl` with your `reviewer_id`, `choice`, `confidence`, and a 30+ character rationale note for each item.",
        "Fill `reviewer_manifest_template.json` with reviewer identity, reviewer type, domain expertise, independence, answer-key blindness, and conflict-of-interest attestation.",
        "Do not edit `item_id` values.",
        "When artifact files are present, inspect them as part of the corresponding A/B response.",
        "",
        "The answer key is intentionally not included in this reviewer bundle.",
    ]
    (public_dir / "REVIEWER_INSTRUCTIONS.md").write_text("\n".join(lines) + "\n")


def write_reviewer_manifest_template(public_dir: Path) -> None:
    manifest = {
        "reviewers": [
            {
                "reviewer_id": "replace_with_same_id_used_in_review_results",
                "reviewer_type": "domain_expert",
                "domain_expertise": "Brief description of relevant professional/domain review experience.",
                "independent": True,
                "blind_to_answer_key": True,
                "conflict_of_interest": "none",
            }
        ]
    }
    (public_dir / REVIEWER_MANIFEST_TEMPLATE).write_text(json.dumps(manifest, indent=2) + "\n")


def create_public_bundle(packet_dir: Path, public_dir: Path) -> dict[str, Any]:
    public_dir.mkdir(parents=True, exist_ok=True)
    for filename in PUBLIC_FILES:
        shutil.copyfile(packet_dir / filename, public_dir / filename)
    for filename in OPTIONAL_PUBLIC_FILES:
        if (packet_dir / filename).exists():
            shutil.copyfile(packet_dir / filename, public_dir / filename)
    artifacts_dir = packet_dir / "review_artifacts"
    if artifacts_dir.exists():
        public_artifacts_dir = public_dir / "review_artifacts"
        if public_artifacts_dir.exists():
            shutil.rmtree(public_artifacts_dir)
        shutil.copytree(artifacts_dir, public_artifacts_dir)
    write_reviewer_instructions(public_dir)
    write_reviewer_manifest_template(public_dir)
    public_paths = public_file_paths(public_dir)
    manifest = {
        "source_packet_dir": str(packet_dir),
        "public_files": [rel(path, public_dir) for path in public_paths],
        "private_files_excluded": PRIVATE_FILES,
        "checksums": {
            rel(path, public_dir): sha256(path)
            for path in public_paths
        },
    }
    (public_dir / "PUBLIC_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def artifact_refs(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    refs = []
    for item in items:
        for response_key in ("artifacts_a", "artifacts_b"):
            for artifact in item.get(response_key, []) or []:
                refs.append({
                    "item_id": item.get("item_id"),
                    "response": response_key,
                    "kind": artifact.get("kind"),
                    "file": artifact.get("file"),
                    "sha256": artifact.get("sha256"),
                    "preview": artifact.get("preview"),
                })
    return refs


def _preview_readable(ref: dict[str, Any]) -> bool:
    preview = ref.get("preview") or {}
    if not preview.get("readable"):
        return False
    if preview.get("type") == "xlsx":
        return bool(preview.get("rows"))
    return bool(str(preview.get("text") or "").strip())


def audit_artifact_refs(
    packet_dir: Path,
    items: list[dict[str, Any]],
    *,
    require_artifacts: bool,
    require_artifact_previews: bool,
) -> dict[str, Any]:
    refs = artifact_refs(items)
    missing = []
    escaped = []
    digest_mismatches = []
    leaked_markers = []
    missing_previews = []
    unreadable_previews = []
    for ref in refs:
        file_text = str(ref.get("file") or "")
        if any(marker in file_text for marker in FORBIDDEN_PUBLIC_MARKERS):
            leaked_markers.append({"file": file_text, "marker": next(marker for marker in FORBIDDEN_PUBLIC_MARKERS if marker in file_text)})
        preview = ref.get("preview")
        if preview is None:
            missing_previews.append(file_text)
        elif not _preview_readable(ref):
            unreadable_previews.append(file_text)
        path = packet_dir / file_text
        try:
            path.resolve().relative_to(packet_dir.resolve())
        except ValueError:
            escaped.append(file_text)
            continue
        if not path.exists() or not path.is_file():
            missing.append(file_text)
            continue
        expected_digest = ref.get("sha256")
        if expected_digest and sha256(path) != expected_digest:
            digest_mismatches.append(file_text)
    items_with_artifacts = {
        ref["item_id"]
        for ref in refs
    }
    return {
        "refs": len(refs),
        "items_with_artifacts": len(items_with_artifacts),
        "total_items": len(items),
        "missing": sorted(set(missing)),
        "escaped": sorted(set(escaped)),
        "digest_mismatches": sorted(set(digest_mismatches)),
        "leaked_markers": leaked_markers,
        "missing_previews": sorted(set(missing_previews)),
        "unreadable_previews": sorted(set(unreadable_previews)),
        "require_artifacts": require_artifacts,
        "require_artifact_previews": require_artifact_previews,
        "passed": (
            not missing
            and not escaped
            and not digest_mismatches
            and not leaked_markers
            and (not require_artifacts or len(items_with_artifacts) == len(items))
            and (
                not require_artifact_previews
                or (not missing_previews and not unreadable_previews and bool(refs))
            )
        ),
    }


def audit_packet(
    packet_dir: Path,
    public_dir: Path | None = None,
    *,
    min_items: int = 8,
    min_domains: int = 2,
    required_domains: set[str] | None = None,
    require_artifacts: bool = False,
    require_artifact_previews: bool = False,
) -> dict[str, Any]:
    required_files = [*PUBLIC_FILES, *PRIVATE_FILES]
    file_exists = {filename: (packet_dir / filename).exists() for filename in required_files}
    checks: list[dict[str, Any]] = [
        check("required_files_present", all(file_exists.values()), file_exists),
    ]

    if not all(file_exists.values()):
        return {
            "status": "blind_review_readiness_failed",
            "passed": False,
            "checks": checks,
            "public_bundle": None,
        }

    items = load_jsonl(packet_dir / "review_items.jsonl")
    template = load_jsonl(packet_dir / "review_results_template.jsonl")
    answer_key = json.loads((packet_dir / "answer_key.json").read_text())
    key_items = answer_key.get("items", [])
    item_ids = [item.get("item_id") for item in items]
    template_ids = [row.get("item_id") for row in template]
    key_ids = [item.get("item_id") for item in key_items]
    domains = sorted({item.get("domain") for item in items})

    checks.extend([
        check(
            "coverage_ready",
            len(items) >= min_items
            and len(domains) >= min_domains
            and (required_domains or set()).issubset(set(domains)),
            {
                "items": len(items),
                "min_items": min_items,
                "domains": domains,
                "min_domains": min_domains,
                "required_domains": sorted(required_domains or []),
                "missing_required_domains": sorted((required_domains or set()) - set(domains)),
            },
        ),
        check(
            "item_template_key_alignment",
            sorted(item_ids) == sorted(template_ids) == sorted(key_ids) and len(set(item_ids)) == len(item_ids),
            {
                "items": len(item_ids),
                "template": len(template_ids),
                "answer_key": len(key_ids),
                "duplicate_item_ids": sorted({item_id for item_id in item_ids if item_ids.count(item_id) > 1}),
            },
        ),
        check(
            "template_blank_and_scoreable",
            all(row.get("choice", "") == "" and row.get("reviewer_id", "") == "" for row in template),
            {"template_rows": len(template)},
        ),
    ])

    public_blob = "\n".join(json.dumps(item, sort_keys=True) for item in items) + "\n" + (packet_dir / "review_packet.md").read_text()
    leaked_markers = [marker for marker in FORBIDDEN_PUBLIC_MARKERS if marker in public_blob]
    public_keys = set().union(*(set(item) for item in items)) if items else set()
    checks.append(check(
        "public_packet_hides_answer_key_fields",
        not leaked_markers and not {"labels", "factory_lane", "factory_leaf_lane"} & public_keys,
        {
            "leaked_markers": leaked_markers,
            "public_item_keys": sorted(public_keys),
        },
    ))

    artifact_audit = audit_artifact_refs(
        packet_dir,
        items,
        require_artifacts=require_artifacts,
        require_artifact_previews=require_artifact_previews,
    )
    if artifact_audit["refs"] or require_artifacts or require_artifact_previews:
        checks.append(check(
            "artifact_refs_exist_and_hide_answer_key_fields",
            artifact_audit["passed"],
            artifact_audit,
            "This checks artifact file references, neutral paths, and optional readable previews, not the semantic quality of artifact contents.",
        ))

    label_counts: dict[str, int] = {}
    for key_item in key_items:
        factory_label = next((label for label, value in key_item.get("labels", {}).items() if value == "factory"), "")
        label_counts[factory_label] = label_counts.get(factory_label, 0) + 1
    checks.append(check(
        "response_order_has_both_positions",
        label_counts.get("A", 0) > 0 and label_counts.get("B", 0) > 0,
        label_counts,
    ))

    public_manifest = None
    if public_dir is not None:
        public_manifest = create_public_bundle(packet_dir, public_dir)
        public_files = set(public_manifest["public_files"])
        checks.append(check(
            "public_bundle_excludes_answer_key",
            "answer_key.json" not in public_files
            and all(filename in public_files for filename in PUBLIC_FILES)
            and REVIEWER_MANIFEST_TEMPLATE in public_files
            and all(filename in public_files for filename in OPTIONAL_PUBLIC_FILES if (packet_dir / filename).exists()),
            {"public_dir": str(public_dir), "public_files": sorted(public_files)},
        ))

    return {
        "status": "blind_review_ready" if all(item["passed"] for item in checks) else "blind_review_readiness_failed",
        "passed": all(item["passed"] for item in checks),
        "packet_dir": str(packet_dir),
        "public_bundle": public_manifest,
        "reviewer_action_required": "Collect completed review_results_template.jsonl from external human/expert reviewers.",
        "score_command": (
            "PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_score.py "
            f"--answer-key {packet_dir / 'answer_key.json'} "
            "--review-results <filled_review_results.jsonl> "
            "--out-json <review_score.json> --out-md <review_score.md>"
        ),
        "consensus_command": (
            "PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_consensus_audit.py "
            f"--answer-key {packet_dir / 'answer_key.json'} "
            "--review-results <filled_review_results.jsonl> "
            "--reviewer-manifest <filled_reviewer_manifest.json> "
            "--out <review_consensus.json>"
        ),
        "checks": checks,
        "caveat": "Readiness does not equal completed human/expert review.",
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Blind Review Readiness Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Packet: `{payload['packet_dir']}`",
        f"- Reviewer action: {payload['reviewer_action_required']}",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    if payload.get("public_bundle"):
        lines.extend(["", "## Public Reviewer Bundle", ""])
        lines.append(f"- Source packet: `{payload['public_bundle']['source_packet_dir']}`")
        for filename in payload["public_bundle"]["public_files"]:
            lines.append(f"- `{filename}`")
        lines.append("")
        lines.append("Private files excluded:")
        for filename in payload["public_bundle"]["private_files_excluded"]:
            lines.append(f"- `{filename}`")
    lines.extend(["", "## Score Command", "", "```bash", payload["score_command"], "```"])
    lines.extend(["", "## Consensus Command", "", "```bash", payload["consensus_command"], "```"])
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--packet-dir", required=True)
    ap.add_argument("--public-dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-items", type=int, default=8)
    ap.add_argument("--min-domains", type=int, default=2)
    ap.add_argument("--required-domain", action="append", default=[])
    ap.add_argument("--require-artifacts", action="store_true")
    ap.add_argument("--require-artifact-previews", action="store_true")
    args = ap.parse_args()

    payload = audit_packet(
        Path(args.packet_dir),
        Path(args.public_dir) if args.public_dir else None,
        min_items=args.min_items,
        min_domains=args.min_domains,
        required_domains=set(args.required_domain),
        require_artifacts=args.require_artifacts,
        require_artifact_previews=args.require_artifact_previews,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
