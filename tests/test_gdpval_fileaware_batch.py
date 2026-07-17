from scripts.gdpval_fileaware_batch import (
    artifact_signature,
    lane_prompt,
    select_stratified_random_tasks,
    unsupported_task_reasons,
)
from scripts.gdpval_factory_batch import (
    artifact_count_expectations,
    artifact_file_count_expectations,
    artifact_file_count_labels,
    create_artifacts,
    markdown_slide_count,
    multi_artifact_markdown,
    repair_artifact_markdown,
    validate_artifact_output,
)


def _task(
    task_id: str,
    prompt: str,
    occupation: str = "Test Occupation",
    reference_files: list[str] | None = None,
    rubric_json: str = "[]",
):
    return {
        "task_id": task_id,
        "prompt": prompt,
        "occupation": occupation,
        "reference_files": reference_files or ["ref.xlsx"],
        "reference_file_hf_uris": ["hf://datasets/example@main/ref.xlsx"],
        "rubric_json": rubric_json,
    }


def test_artifact_signature_uses_rubric_required_artifacts():
    task = _task(
        "sar",
        "Prepare the SAR as a professional memorandum in Word.",
        rubric_json=(
            '[{"criterion": "Provides the SAR as a professional memorandum in Word."},'
            '{"criterion": "Provides supporting transaction records as an Excel workbook (.xlsx)"}]'
        ),
    )

    assert artifact_signature(task) == "docx+xlsx"


def test_stratified_random_selection_is_seeded_and_covers_artifact_signatures():
    tasks = [
        _task("a", "Create an Excel workbook.", "Ops"),
        _task("b", "Create a PDF report.", "Ops"),
        _task("c", "Create a Microsoft Word document.", "Legal"),
        _task("d", "Create a PDF and Excel workbook.", "Finance"),
        _task("e", "Create an Excel workbook.", "Finance"),
    ]

    selected1, meta1 = select_stratified_random_tasks(tasks, n=4, seed=7, exclude_task_ids={"e"})
    selected2, meta2 = select_stratified_random_tasks(tasks, n=4, seed=7, exclude_task_ids={"e"})

    assert [t["task_id"] for t in selected1] == [t["task_id"] for t in selected2]
    assert "e" not in {t["task_id"] for t in selected1}
    assert {artifact_signature(t) for t in selected1} == {"xlsx", "pdf", "docx", "pdf+xlsx"}
    assert meta1["selected_artifact_signature_counts"] == meta2["selected_artifact_signature_counts"]


def test_stratified_random_selection_can_exclude_artifact_kinds():
    tasks = [
        _task("a", "Create an Excel workbook.", "Ops"),
        _task("b", "Create a PDF report.", "Ops"),
        _task("c", "Create a moodboard in PNG format.", "Creative"),
        _task("d", "Create a Microsoft Word document.", "Legal"),
    ]

    selected, meta = select_stratified_random_tasks(
        tasks,
        n=3,
        seed=11,
        exclude_artifact_kinds={"png"},
    )

    assert {artifact_signature(t) for t in selected} == {"xlsx", "pdf", "docx"}
    assert meta["excluded_artifact_kinds"] == ["png"]


def test_unsupported_task_reasons_flags_media_references_outputs_and_web():
    image_task = _task(
        "img",
        "Create an Excel medication list using the attached image.",
        reference_files=["what are these.jpg"],
    )
    audio_task = _task(
        "aud",
        "Output your final mix at 24 bit depth and 48 kHz sampling rate.",
        reference_files=["music.wav"],
    )
    web_task = _task(
        "web",
        "Create an Excel tooling list.",
        rubric_json='[{"criterion":"Every row includes a page link for purchase."}]',
    )
    seo_task = _task(
        "seo",
        "Conduct SEO research using any tool available on the internet and provide links to news articles.",
    )
    article_task = _task(
        "articles",
        "Collect three peer-reviewed journal articles published within the last 10 years and save each article as a PDF.",
    )
    policy_task = _task(
        "policy",
        "Create a slide deck analyzing whether account login credentials disclosed in claims fall under policy language.",
    )
    zip_task = _task(
        "zipref",
        "Create a PDF report using the attached photos.",
        reference_files=["Photographs.zip"],
    )

    assert "unsupported_reference:.jpg" in unsupported_task_reasons(image_task)
    assert "unsupported_output:audio" in unsupported_task_reasons(audio_task)
    assert "unsupported_reference:.wav" in unsupported_task_reasons(audio_task)
    assert "requires_external_web" in unsupported_task_reasons(web_task)
    assert "requires_external_web" in unsupported_task_reasons(seo_task)
    assert "requires_external_web" in unsupported_task_reasons(article_task)
    assert "requires_external_web" not in unsupported_task_reasons(policy_task)
    assert "unsupported_reference:.zip" in unsupported_task_reasons(zip_task)


def test_stratified_random_selection_can_exclude_unsupported_tasks():
    tasks = [
        _task("a", "Create an Excel workbook.", "Ops"),
        _task("b", "Create a PDF report.", "Ops", reference_files=["photo.jpg"]),
        _task("c", "Export the final deliverable as H.264 (.mp4).", "Media"),
        _task("d", "Create a Microsoft Word document.", "Legal"),
    ]

    selected, meta = select_stratified_random_tasks(
        tasks,
        n=2,
        seed=19,
        exclude_unsupported_tasks=True,
    )

    assert {t["task_id"] for t in selected} == {"a", "d"}
    assert meta["excluded_unsupported_tasks"] is True
    assert meta["unsupported_reason_counts"]


def test_lane_prompts_separate_attachment_access_artifact_wrapper_and_skill():
    task = _task("a", "Create a Word document.")
    ref_context = "### Reference\nImportant source value: 42"
    skill = "\n\nSKILL: produce polished documents."

    base = lane_prompt(task, ref_context, skill, "base")
    attachment = lane_prompt(task, ref_context, skill, "attachment_only")
    artifact = lane_prompt(task, ref_context, skill, "attachment_artifact")
    full = lane_prompt(task, ref_context, skill, "full_fileaware")
    memory = lane_prompt(
        task,
        ref_context,
        skill,
        "memory_fileaware",
        memory="Never emit empty spreadsheets.",
    )
    selective_memory = """
## Attachment Grounding
- Treat attachment extracts as the source of truth.
- If the extract is thin or incomplete, say less with higher confidence rather than inventing detailed facts.
- Preserve exact names, dates, IDs, table labels, amounts, and categories from the attachment when rubrics ask for them.

## Spreadsheet Fidelity
- For XLSX tasks, create a real table/workbook, not prose in a spreadsheet.

## Semantic Planning
- Prefer direct fulfillment over explanation of how to fulfill.
"""
    selective = lane_prompt(
        _task("b", "Create an Excel workbook from the attached file."),
        ref_context,
        skill,
        "selective_memory_fileaware",
        memory=selective_memory,
    )

    assert "ATTACHED FILE EXTRACTS" not in base
    assert "Important source value: 42" in attachment
    assert "DELIVERABLE CONTRACT" not in attachment
    assert "DELIVERABLE CONTRACT" in artifact
    assert "SKILL: produce polished documents" not in artifact
    assert "SKILL: produce polished documents" in full
    assert "LEARNING FACTORY MEMORY" not in full
    assert "Never emit empty spreadsheets." in memory
    assert "DELIVERABLE CONTRACT" in memory
    assert "RETRIEVED LEARNING FACTORY MEMORY" in selective
    assert "source of truth" in selective
    assert "For XLSX tasks" in selective
    assert "say less" not in selective


def test_artifact_contract_requires_substantive_sections_for_same_format_roles():
    task = _task(
        "roles",
        "Create two separate Word documents: one internal process and one external guideline.",
        rubric_json=(
            '[{"criterion": "Provides two separate Microsoft Word documents (.docx): '
            'one internal RA process and one external account return guidelines"}]'
        ),
    )
    prompt = lane_prompt(
        task,
        "### Source\nReturn policy details",
        "\n\nSKILL: produce polished documents.",
        "full_fileaware",
        rubric=[
            {
                "criterion": (
                    "Provides two separate Microsoft Word documents (.docx): one internal RA process "
                    "and one external account return guidelines"
                )
            }
        ],
    )

    assert "Separate-file roles required" in prompt
    assert "complete standalone section with substantive body content" in prompt


def test_deep_artifact_validation_opens_generated_workbook(tmp_path):
    prompt = "Create an Excel workbook."
    text = "# Workbook\n\n| Item | Value |\n|---|---:|\n| A | 1 |"

    artifacts = create_artifacts(text, prompt, tmp_path, "case")
    validation = validate_artifact_output(prompt, text, artifacts, deep=True)

    assert validation["passed"] is True
    assert validation["inspection"]["xlsx"]["nonempty_cells"] > 0


def test_deep_artifact_validation_accepts_prose_xlsx_fallback(tmp_path):
    prompt = "Create an Excel workbook schedule."
    text = "# Schedule\n\n- Week 1: Section 1 cleanup\n- Week 2: Section 2 cleanup"

    artifacts = create_artifacts(text, prompt, tmp_path, "prose_schedule")
    validation = validate_artifact_output(prompt, text, artifacts, deep=True)

    assert validation["passed"] is True
    assert validation["inspection"]["xlsx"]["nonempty_cells"] >= 4


def test_deep_artifact_validation_rejects_empty_artifact(tmp_path):
    prompt = "Create an Excel workbook."
    text = "# Workbook\n\n| Item | Value |\n|---|---:|\n| A | 1 |"
    empty = tmp_path / "empty.xlsx"
    empty.touch()

    validation = validate_artifact_output(prompt, text, {"xlsx": str(empty)}, deep=True)

    assert validation["passed"] is False
    assert "xlsx_artifact_empty_or_unreadable" in validation["issues"]


def test_deep_artifact_validation_rejects_one_cell_workbook(tmp_path):
    from openpyxl import Workbook

    one_cell = tmp_path / "one_cell.xlsx"
    wb = Workbook()
    wb.active["A1"] = "Schedule"
    wb.save(one_cell)

    validation = validate_artifact_output("Create an Excel workbook.", "Schedule", {"xlsx": str(one_cell)}, deep=True)

    assert validation["passed"] is False
    assert "xlsx_artifact_empty_or_unreadable" in validation["issues"]


def test_deep_artifact_validation_flags_pdf_deck_count_mismatch(tmp_path):
    prompt = "Design a modern PDF presentation deck of approximately 15-18 slides."
    text = "# Deck\n\n## Slide 1\n\nShort content."

    artifacts = create_artifacts(text, prompt, tmp_path, "short_deck")
    validation = validate_artifact_output(prompt, text, artifacts, deep=True)

    assert validation["passed"] is False
    assert "pdf_slide_page_count_mismatch" in validation["issues"]


def test_slide_repair_expands_pptx_to_required_count(tmp_path):
    prompt = "Create an exactly 8 slide PowerPoint presentation."
    rubric = [{"score": 2, "criterion": "The deck contains exactly 8 slides."}]
    text = "### Slide 1: Title\n- Opening\n\n---\n### Slide 2: Overview\n- Summary"

    repaired = repair_artifact_markdown(text, prompt, rubric)
    artifacts = create_artifacts(repaired, prompt, tmp_path, "deck", rubric=rubric)
    validation = validate_artifact_output(prompt, repaired, artifacts, deep=True, rubric=rubric)

    assert markdown_slide_count(repaired) == 8
    assert validation["passed"] is True
    assert validation["inspection"]["pptx"]["slides"] == 8


def test_slide_repair_expands_pdf_deck_pages(tmp_path):
    prompt = "Design a PDF presentation deck of approximately 5-6 slides."
    rubric = [{"score": 2, "criterion": "Deck length is approximately 5-6 slides."}]
    text = "### Slide 1: Title\n- Opening\n\n---\n### Slide 2: Overview\n- Summary"

    repaired = repair_artifact_markdown(text, prompt, rubric)
    artifacts = create_artifacts(repaired, prompt, tmp_path, "pdf_deck", rubric=rubric)
    validation = validate_artifact_output(prompt, repaired, artifacts, deep=True, rubric=rubric)

    assert markdown_slide_count(repaired) == 5
    assert validation["passed"] is True
    assert validation["inspection"]["pdf"]["pages"] == 5


def test_slide_repair_strips_wrapper_and_trims_to_exact_count(tmp_path):
    prompt = "Create a PowerPoint file."
    rubric = [{"score": 2, "criterion": "The presentation contains exactly 3 slides."}]
    text = (
        "## Deliverable 1: Monthly Report\n\n"
        "### Slide 1: Title\n- Opening\n\n---\n"
        "### Slide 2: Overview\n- Summary\n\n---\n"
        "### Slide 3: Risks\n- Risk review\n\n---\n"
        "### Slide 4: Extra\n- Should be trimmed"
    )

    repaired = repair_artifact_markdown(text, prompt, rubric)
    artifacts = create_artifacts(repaired, prompt, tmp_path, "trimmed_deck", rubric=rubric)
    validation = validate_artifact_output(prompt, repaired, artifacts, deep=True, rubric=rubric)

    assert markdown_slide_count(repaired) == 3
    assert validation["passed"] is True
    assert validation["inspection"]["pptx"]["slides"] == 3


def test_slide_count_detection_handles_word_and_with_forms(tmp_path):
    prompt = "Create a PowerPoint presentation with 5 slides."
    rubric = [{"score": 2, "criterion": "The presentation contains exactly five slides in total."}]
    text = (
        "### Slide 1: Title\n- Opening\n\n---\n"
        "### Slide 2: Activity Analysis\n- Summary\n\n---\n"
        "### Slide 3: Margin Impact\n- Summary\n\n---\n"
        "### Slide 4: Time Sensitivity\n- Summary\n\n---\n"
        "### Slide 5: Strategic Level\n- Summary\n\n---\n"
        "### Slide 6: Extra Appendix\n- Should fail validation"
    )

    artifacts = create_artifacts(text, prompt, tmp_path, "overlong_deck", rubric=rubric)
    validation = validate_artifact_output(prompt, text, artifacts, deep=True, rubric=rubric)

    assert artifact_count_expectations(prompt, rubric)["slides"] == (5, 5)
    assert validation["inspection"]["pptx"]["slides"] == 6
    assert validation["passed"] is False
    assert "pptx_slide_count_mismatch" in validation["issues"]


def test_file_count_detection_ignores_repeated_single_workbook_rubric_mentions():
    prompt = (
        'Create an Excel file titled "Daily Closed Operational Report June 27, 2025.xlsx" '
        "including summary metrics and category breakdowns."
    )
    rubric = [
        {"criterion": "Provides an Excel workbook (.xlsx) in the deliverable"},
        {
            "criterion": (
                'Provides an Excel workbook (.xlsx) named exactly '
                '"Daily Closed Operational Report June 27, 2025.xlsx" in the deliverable'
            )
        },
        {"criterion": "Provides exactly one worksheet in excel deliverable"},
    ]

    assert artifact_file_count_expectations(prompt, rubric) == {}


def test_file_count_detection_requires_explicit_separate_same_format_files():
    prompt = (
        "Create two separate Word documents: 1) an internal RA process and "
        "2) external-facing return guidelines."
    )
    rubric = [
        {
            "criterion": (
                "Provides two separate Microsoft Word documents (.docx): one internal RA process "
                "and one external account return guidelines"
            )
        }
    ]

    assert artifact_file_count_expectations(prompt, rubric) == {"docx": 2}
    assert artifact_file_count_labels(prompt, rubric)["docx"] == [
        "internal RA process",
        "external account return guidelines",
    ]


def test_multi_artifact_split_prefers_numbered_deliverable_sections():
    prompt = (
        "Create two separate Word documents: 1) an internal RA process and "
        "2) external-facing return guidelines."
    )
    rubric = [
        {
            "criterion": (
                "Provides two separate Microsoft Word documents (.docx): one internal RA process "
                "and one external account return guidelines"
            )
        }
    ]
    text = (
        "## Deliverable 1: Internal Standard Operating Procedure: Key Account Return Authorization Process\n\n"
        "Internal process content.\n\n"
        "## Deliverable 2: External Key Account Return Authorization Guidelines\n\n"
        "External guideline content."
    )

    second = multi_artifact_markdown(text, "docx", 2, 2, prompt, rubric)

    assert "Deliverable 2" in second
    assert "External guideline content" in second
    assert "Internal process content" not in second


def test_multi_artifact_validation_rejects_title_only_or_missing_role_file(tmp_path):
    prompt = (
        "Create two separate Word documents: 1) an internal RA process and "
        "2) external-facing return guidelines."
    )
    rubric = [
        {
            "criterion": (
                "Provides two separate Microsoft Word documents (.docx): one internal RA process "
                "and one external account return guidelines"
            )
        }
    ]
    text = (
        "## Deliverable 1: Standardized Internal Return Authorization Process\n\n"
        "# Standardized Return Authorization Process\n\n"
        "Internal process content with steps, roles, timelines, escalation, and credit handling. "
        "This content is intentionally only about the internal process and does not provide "
        "a separate external-facing guidelines document body."
    )

    artifacts = create_artifacts(text, prompt, tmp_path, "ra_docs", rubric=rubric)
    validation = validate_artifact_output(prompt, text, artifacts, deep=True, rubric=rubric)

    assert validation["passed"] is False
    assert {
        "docx_artifact_missing_distinct_role_content",
        "docx_artifact_too_thin",
    } & set(validation["issues"])


def test_page_repair_expands_pdf_to_minimum_page_range(tmp_path):
    prompt = "Complete the Social Developmental History Report as a PDF."
    rubric = [{"score": 2, "criterion": "The PDF is between 4 and 6 pages inclusive."}]
    text = "# SOCIAL DEVELOPMENTAL HISTORY\n\nBrief report content."

    repaired = repair_artifact_markdown(text, prompt, rubric)
    artifacts = create_artifacts(repaired, prompt, tmp_path, "expanded_pdf", rubric=rubric)
    validation = validate_artifact_output(prompt, repaired, artifacts, deep=True, rubric=rubric)

    assert validation["passed"] is True
    assert 4 <= validation["inspection"]["pdf"]["pages"] <= 6


def test_deep_artifact_validation_accepts_generated_png(tmp_path):
    prompt = "Create a moodboard in PNG format."
    text = "# Moodboard\n\n| Element | Direction |\n|---|---|\n| Palette | Navy, silver, white |"

    artifacts = create_artifacts(text, prompt, tmp_path, "moodboard")
    validation = validate_artifact_output(prompt, text, artifacts, deep=True)

    assert artifacts.keys() == {"png"}
    assert validation["passed"] is True
    assert validation["inspection"]["png"]["is_png"] is True
