"""Generate a key-free static reviewer form for blind external review."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from typing import Any


DEFAULT_PUBLIC_BUNDLE = "docs/runs/v37_blind_review_public_bundle_architect_founder_20260630"
FORBIDDEN_MARKERS = [
    "answer_key.json",
    "factory_lane",
    "factory_leaf_lane",
    "base_score",
    "factory_score",
    "production_selected",
    "adapter_",
]
REQUIRED_OUTPUT_FIELDS = {"reviewer_id", "item_id", "choice", "confidence", "notes"}
REQUIRED_MANIFEST_FIELDS = {
    "reviewer_id",
    "reviewer_type",
    "domain_expertise",
    "independent",
    "blind_to_answer_key",
    "conflict_of_interest",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _json_for_script(payload: Any) -> str:
    # Prevent accidental script termination if reviewer text contains HTML-like text.
    return (
        json.dumps(payload, ensure_ascii=True)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )


def _render_item(item: dict[str, Any], idx: int) -> str:
    questions = "\n".join(f"<li>{html.escape(question)}</li>" for question in item.get("review_questions", []))
    rubric = "\n".join(f"<li>{html.escape(str(row))}</li>" for row in item.get("rubric", []))
    item_id = html.escape(str(item["item_id"]))
    title = html.escape(str(item.get("title", item["item_id"])))
    prompt = html.escape(str(item.get("prompt", "")))
    response_a = html.escape(str(item.get("response_a", "")))
    response_b = html.escape(str(item.get("response_b", "")))
    return f"""
      <section class="item" data-item-id="{item_id}">
        <header>
          <p class="eyebrow">Item {idx + 1}</p>
          <h2>{title}</h2>
          <p class="item-id">{item_id}</p>
        </header>
        <details>
          <summary>Prompt and rubric</summary>
          <h3>Prompt</h3>
          <p>{prompt}</p>
          <h3>Rubric</h3>
          <ul>{rubric}</ul>
          <h3>Review questions</h3>
          <ul>{questions}</ul>
        </details>
        <div class="responses">
          <article>
            <h3>Response A</h3>
            <pre>{response_a}</pre>
          </article>
          <article>
            <h3>Response B</h3>
            <pre>{response_b}</pre>
          </article>
        </div>
        <fieldset>
          <legend>Decision</legend>
          <label><input type="radio" name="choice-{idx}" value="A"> A</label>
          <label><input type="radio" name="choice-{idx}" value="B"> B</label>
          <label><input type="radio" name="choice-{idx}" value="tie"> Tie</label>
          <label><input type="radio" name="choice-{idx}" value="neither"> Neither</label>
        </fieldset>
        <label class="confidence">Confidence
          <select name="confidence-{idx}">
            <option value="">Select</option>
            <option value="1">1</option>
            <option value="2">2</option>
            <option value="3">3</option>
            <option value="4">4</option>
            <option value="5">5</option>
          </select>
        </label>
        <label>Notes (required rationale)
          <textarea name="notes-{idx}" rows="3" minlength="30" required placeholder="Briefly explain why this choice better satisfies the rubric."></textarea>
        </label>
      </section>
    """


def render_form(items: list[dict[str, Any]]) -> str:
    item_sections = "\n".join(_render_item(item, idx) for idx, item in enumerate(items))
    items_json = _json_for_script(items)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Blind Learning Factory Review</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f7f5;
      --ink: #1f2933;
      --muted: #5c6570;
      --line: #d9ded8;
      --accent: #216869;
      --paper: #ffffff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 24px; }}
    header.top {{ display: grid; gap: 12px; margin-bottom: 24px; }}
    h1 {{ font-size: 28px; margin: 0; }}
    h2 {{ font-size: 20px; margin: 0; }}
    h3 {{ font-size: 15px; margin: 0 0 8px; }}
    p {{ margin: 0; }}
    .panel, .item {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 16px;
    }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
    @media (max-width: 820px) {{
      main {{ padding: 14px; }}
      .grid, .responses {{ grid-template-columns: 1fr; }}
    }}
    label {{ display: grid; gap: 6px; font-weight: 650; color: var(--ink); }}
    input, textarea, select {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 9px 10px;
      font: inherit;
      background: #fff;
      color: var(--ink);
    }}
    input[type="checkbox"], input[type="radio"] {{ width: auto; }}
    .checkline, fieldset label {{ display: flex; align-items: center; gap: 8px; font-weight: 550; }}
    fieldset {{
      border: 1px solid var(--line);
      border-radius: 8px;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      margin: 14px 0;
      padding: 12px;
    }}
    legend {{ font-weight: 700; }}
    .responses {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 12px; }}
    article {{ border: 1px solid var(--line); border-radius: 8px; padding: 12px; min-width: 0; }}
    pre {{ white-space: pre-wrap; overflow-wrap: anywhere; font: inherit; margin: 0; color: var(--ink); }}
    details {{ margin-top: 12px; color: var(--muted); }}
    summary {{ cursor: pointer; color: var(--accent); font-weight: 700; }}
    .eyebrow, .item-id, .muted {{ color: var(--muted); font-size: 13px; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
    button {{
      border: 0;
      border-radius: 6px;
      padding: 10px 14px;
      font-weight: 750;
      background: var(--accent);
      color: white;
      cursor: pointer;
    }}
    .status {{ min-height: 24px; color: var(--muted); font-weight: 650; }}
  </style>
</head>
<body>
<main>
  <header class="top">
    <h1>Blind Learning Factory Review</h1>
    <p class="muted">Choose A, B, tie, or neither for each item. The answer key is not included in this form.</p>
  </header>
  <section class="panel">
    <h2>Reviewer Attestation</h2>
    <div class="grid">
      <label>Reviewer ID<input id="reviewer-id" autocomplete="off" placeholder="e.g. reviewer_1"></label>
      <label>Reviewer Type
        <select id="reviewer-type">
          <option value="domain_expert">domain_expert</option>
          <option value="human_expert">human_expert</option>
          <option value="expert">expert</option>
          <option value="human">human with domain expertise</option>
        </select>
      </label>
      <label>Domain Expertise<textarea id="domain-expertise" rows="3" placeholder="Brief relevant professional/domain review experience."></textarea></label>
      <label>Conflict of Interest<input id="conflict" value="none"></label>
    </div>
    <p class="checkline"><input type="checkbox" id="independent"> I am independent for this review.</p>
    <p class="checkline"><input type="checkbox" id="blind"> I did not see the answer key before making decisions.</p>
  </section>
  {item_sections}
  <section class="panel">
    <h2>Download Return Files</h2>
    <p class="muted">Download both files and place them in the external evidence inbox.</p>
    <div class="actions">
      <button type="button" id="download-results">Download review results JSONL</button>
      <button type="button" id="download-manifest">Download reviewer manifest JSON</button>
      <span class="status" id="status"></span>
    </div>
  </section>
</main>
<script id="review-items" type="application/json">{items_json}</script>
<script>
const items = JSON.parse(document.getElementById("review-items").textContent);
const statusEl = document.getElementById("status");

function reviewerId() {{
  return document.getElementById("reviewer-id").value.trim();
}}

function slug(value) {{
  return (value || "reviewer").replace(/[^A-Za-z0-9_.-]+/g, "_").replace(/^_+|_+$/g, "") || "reviewer";
}}

function requireReviewerId() {{
  const id = reviewerId();
  if (!id) {{
    statusEl.textContent = "Enter a reviewer ID before downloading.";
    return null;
  }}
  return id;
}}

function collectRows() {{
  const id = requireReviewerId();
  if (!id) return null;
  const rows = [];
  for (let idx = 0; idx < items.length; idx += 1) {{
    const choice = document.querySelector(`input[name="choice-${{idx}}"]:checked`);
    const confidenceRaw = document.querySelector(`select[name="confidence-${{idx}}"]`).value;
    const notes = document.querySelector(`textarea[name="notes-${{idx}}"]`).value.trim();
    if (!choice || !confidenceRaw || notes.length < 30) {{
      statusEl.textContent = `Complete choice, confidence, and a 30+ character rationale for item ${{idx + 1}}.`;
      return null;
    }}
    rows.push({{
      reviewer_id: id,
      item_id: items[idx].item_id,
      choice: choice ? choice.value : "",
      confidence: confidenceRaw ? Number(confidenceRaw) : null,
      notes
    }});
  }}
  return rows;
}}

function collectManifest() {{
  const id = requireReviewerId();
  if (!id) return null;
  return {{
    reviewers: [{{
      reviewer_id: id,
      reviewer_type: document.getElementById("reviewer-type").value,
      domain_expertise: document.getElementById("domain-expertise").value.trim(),
      independent: document.getElementById("independent").checked,
      blind_to_answer_key: document.getElementById("blind").checked,
      conflict_of_interest: document.getElementById("conflict").value.trim() || "none"
    }}]
  }};
}}

function download(filename, text, type) {{
  const blob = new Blob([text], {{ type }});
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
  statusEl.textContent = `Downloaded ${{filename}}`;
}}

document.getElementById("download-results").addEventListener("click", () => {{
  const rows = collectRows();
  if (!rows) return;
  download(`review_results_${{slug(reviewerId())}}.jsonl`, rows.map(row => JSON.stringify(row)).join("\\n") + "\\n", "application/jsonl");
}});

document.getElementById("download-manifest").addEventListener("click", () => {{
  const manifest = collectManifest();
  if (!manifest) return;
  download(`reviewer_manifest_${{slug(reviewerId())}}.json`, JSON.stringify(manifest, null, 2) + "\\n", "application/json");
}});
</script>
</body>
</html>
"""


def build_reviewer_form(public_bundle_dir: Path, out_dir: Path) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    items = load_jsonl(public_bundle_dir / "review_items.jsonl")
    html_path = out_dir / "review_form.html"
    html_path.write_text(render_form(items))
    manifest = {
        "source_public_bundle": str(public_bundle_dir),
        "review_form": str(html_path),
        "item_count": len(items),
        "item_ids": [item["item_id"] for item in items],
        "checksums": {
            "review_form.html": sha256(html_path),
        },
        "return_files_expected": [
            "review_results_<reviewer_id>.jsonl",
            "reviewer_manifest_<reviewer_id>.json",
        ],
        "inbox_target": "docs/runs/v51_external_evidence_inbox_20260630/inbox",
    }
    manifest_path = out_dir / "REVIEW_FORM_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    write_instructions(manifest, out_dir / "REVIEW_FORM_README.md")
    return audit_reviewer_form(out_dir)


def audit_reviewer_form(out_dir: Path) -> dict[str, Any]:
    html_path = out_dir / "review_form.html"
    manifest_path = out_dir / "REVIEW_FORM_MANIFEST.json"
    readme_path = out_dir / "REVIEW_FORM_README.md"
    required = {
        "review_form.html": html_path.exists(),
        "REVIEW_FORM_MANIFEST.json": manifest_path.exists(),
        "REVIEW_FORM_README.md": readme_path.exists(),
    }
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    html_text = html_path.read_text(errors="ignore") if html_path.exists() else ""
    leaked_markers = [marker for marker in FORBIDDEN_MARKERS if marker in html_text]
    item_ids_in_form = re.findall(r'data-item-id="([^"]+)"', html_text)
    expected_item_ids = manifest.get("item_ids", [])
    checks = [
        check("required_files_present", all(required.values()), required),
        check(
            "form_item_coverage_matches_manifest",
            bool(expected_item_ids)
            and sorted(item_ids_in_form) == sorted(expected_item_ids)
            and len(item_ids_in_form) == len(set(item_ids_in_form)),
            {
                "form_items": len(item_ids_in_form),
                "manifest_items": len(expected_item_ids),
                "duplicate_form_items": sorted({item_id for item_id in item_ids_in_form if item_ids_in_form.count(item_id) > 1}),
            },
        ),
        check(
            "form_is_key_free",
            not leaked_markers,
            {"leaked_markers": leaked_markers},
            "The form is built only from the public review items and must not include answer-key labels or scores.",
        ),
        check(
            "downloads_expected_files",
            "review_results_" in html_text
            and "reviewer_manifest_" in html_text
            and all(field in html_text for field in REQUIRED_OUTPUT_FIELDS)
            and all(field in html_text for field in REQUIRED_MANIFEST_FIELDS),
            {
                "required_output_fields": sorted(REQUIRED_OUTPUT_FIELDS),
                "required_manifest_fields": sorted(REQUIRED_MANIFEST_FIELDS),
                "has_review_results_download": "review_results_" in html_text,
                "has_reviewer_manifest_download": "reviewer_manifest_" in html_text,
            },
        ),
        check(
            "form_requires_substantive_review_notes",
            'minlength="30"' in html_text
            and "30+ character rationale" in html_text
            and "notes.length < 30" in html_text,
            {
                "minlength_attribute_present": 'minlength="30"' in html_text,
                "download_validation_present": "notes.length < 30" in html_text,
                "reviewer_guidance_present": "30+ character rationale" in html_text,
            },
            "Aligns the reviewer form with the consensus gate's substantive-rationale requirement.",
        ),
        check(
            "manifest_checksum_matches_form",
            bool(manifest.get("checksums", {}).get("review_form.html"))
            and html_path.exists()
            and manifest["checksums"]["review_form.html"] == sha256(html_path),
            {
                "manifest_checksum": manifest.get("checksums", {}).get("review_form.html"),
                "actual_checksum": sha256(html_path) if html_path.exists() else None,
            },
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "external_reviewer_form_ready" if passed else "external_reviewer_form_failed",
        "passed": passed,
        "goal_complete": False,
        "form_dir": str(out_dir),
        "review_form": str(html_path),
        "review_form_manifest": str(manifest_path),
        "review_form_readme": str(readme_path),
        "checks": checks,
        "summary": {
            "item_count": manifest.get("item_count"),
            "inbox_target": manifest.get("inbox_target"),
            "return_files_expected": manifest.get("return_files_expected", []),
        },
        "next_action": (
            "Send review_form.html to independent reviewers; place downloaded review results and manifest files in the V51 inbox."
        ),
        "forbidden_claims": [
            "The generated form is completed human review.",
            "Downloaded blank form outputs satisfy the review gate.",
            "The form includes or reveals the answer key.",
        ],
    }


def write_instructions(manifest: dict[str, Any], path: Path) -> None:
    lines = [
        "# Blind Reviewer Form",
        "",
        "Open `review_form.html` in a browser.",
        "",
        "Reviewer steps:",
        "",
        "1. Fill the reviewer attestation fields.",
        "2. Choose A, B, tie, or neither for every item.",
        "3. Pick confidence 1-5 for every item.",
        "4. Add a 30+ character rationale note for every item.",
        "5. Download both return files.",
        "",
        "Return files:",
    ]
    for filename in manifest["return_files_expected"]:
        lines.append(f"- `{filename}`")
    lines.extend([
        "",
        f"Place returned files in `{manifest['inbox_target']}`:",
        "",
        "- JSONL review results go in `review_results/`.",
        "- Reviewer manifest JSON goes at `reviewer_manifest.json`.",
        "",
        "The answer key is not included in this form.",
    ])
    path.write_text("\n".join(lines).rstrip() + "\n")


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# External Reviewer Form Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal complete: `{payload['goal_complete']}`",
        f"- Form: `{payload['review_form']}`",
        f"- Next action: {payload['next_action']}",
        "",
        "## Summary",
        "",
        f"- Items: `{payload['summary'].get('item_count')}`",
        f"- Inbox target: `{payload['summary'].get('inbox_target')}`",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 300:
            evidence = evidence[:297] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    lines.extend(["", "## Forbidden Claims", ""])
    for claim in payload["forbidden_claims"]:
        lines.append(f"- {claim}")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public-bundle-dir", default=DEFAULT_PUBLIC_BUNDLE)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    payload = build_reviewer_form(Path(args.public_bundle_dir), Path(args.out_dir))
    out = Path(args.out_dir) / "external_reviewer_form_audit.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"], "goal_complete": payload["goal_complete"]}, indent=2))


if __name__ == "__main__":
    main()
