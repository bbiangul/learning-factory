from scripts.gdpval_factory_batch import (
    artifact_file_count_expectations,
    artifact_file_count_labels,
    artifact_plaintext,
    clean_artifact_markdown,
    create_artifacts,
    ensure_source_urls,
    requested_artifacts,
    rubric_requested_artifacts,
    validate_artifact_output,
)


def test_artifact_cleaner_removes_meta_refusal_lines(tmp_path):
    artifact = tmp_path / "deliverable.docx"
    artifact.touch()
    raw = """```markdown
To fulfill this request, here is structured markdown format.

# Cost Estimate

I cannot physically create or upload the file in this environment.

| Item | Cost |
|---|---:|
| ACP IMM | 1200 |
```"""

    cleaned = clean_artifact_markdown(raw)

    assert "To fulfill this request" not in cleaned
    assert "cannot physically create" not in cleaned
    assert "```" not in cleaned
    assert "# Cost Estimate" in cleaned
    assert validate_artifact_output(
        "Create a Word document cost estimate.",
        cleaned,
        {"docx": str(artifact)},
    )["passed"] is True


def test_artifact_cleaner_removes_photo_placeholders_and_code_fences(tmp_path):
    artifact = tmp_path / "deliverable.pdf"
    artifact.touch()
    raw = """# Brochure

**(Imagine a photo here: A beautiful Sarasota home)**

## Deployment

```bash
npm install
```

Use the checklist below.
"""

    cleaned = clean_artifact_markdown(raw)

    assert "Imagine a photo here" not in cleaned
    assert "```" not in cleaned
    assert "npm install" in cleaned
    assert validate_artifact_output(
        "Create a PDF brochure.",
        cleaned,
        {"pdf": str(artifact)},
    )["passed"] is True


def test_source_urls_are_appended_when_prompt_requires_links(tmp_path):
    artifact = tmp_path / "deliverable.pdf"
    artifact.touch()
    text = "# Wildlife Photo Sources\n\nUse the following royalty-free images."
    prompt = "Create a PDF with royalty-free photo source links."
    sources = [
        {"title": "Example", "url": "https://example.com/photo"},
        {"title": "Other", "url": "https://example.com/other"},
    ]

    with_urls = ensure_source_urls(text, prompt, sources)
    validation = validate_artifact_output(prompt, with_urls, {"pdf": str(artifact)})

    assert "https://example.com/photo" in with_urls
    assert validation["passed"] is True


def test_source_urls_can_come_from_prompt_links(tmp_path):
    artifact = tmp_path / "deliverable.pdf"
    artifact.touch()
    prompt = "Create a PDF and include this disclosure link: https://example.com/disclosures"
    text = "# Product Summary\n\nDisclosure section included."

    with_urls = ensure_source_urls(text, prompt, [])
    validation = validate_artifact_output(prompt, with_urls, {"pdf": str(artifact)})

    assert "https://example.com/disclosures" in with_urls
    assert validation["passed"] is True


def test_generic_internal_source_language_does_not_require_url(tmp_path):
    artifact = tmp_path / "deliverable.docx"
    artifact.touch()
    text = "# Schedule\n\n| Time | Activity | Details/Tracker |\n|---|---|---|\n| Daily | Renewals | Pull from attached PM duties. |"

    validation = validate_artifact_output(
        "Create a Word schedule with a Details/Tracker column showing what source to pull from.",
        text,
        {"docx": str(artifact)},
    )

    assert validation["passed"] is True


def test_optional_open_source_images_do_not_require_url(tmp_path):
    artifact = tmp_path / "deliverable.pdf"
    artifact.touch()
    prompt = (
        "Please submit the launch deck as a PDF. The deck can include "
        "open-source images, original visuals, or free-to-use graphics."
    )
    text = "# Launch Deck\n\nUse original visuals and simple icon callouts."

    validation = validate_artifact_output(prompt, text, {"pdf": str(artifact)})

    assert validation["passed"] is True


def test_requested_artifacts_ignore_reference_file_extensions_for_powerpoint_prompt():
    prompt = """
Prepare a monthly project report in a PowerPoint file format.

The following input files are attached as reference materials:
- INPUT 1 Project Summary.docx
- INPUT 2 Spend Profile.xlsx
- INPUT 3 Risk Register.xlsx
"""

    assert requested_artifacts(prompt) == ["pptx"]


def test_requested_artifacts_pdf_deck_is_not_pptx_or_reference_docx():
    prompt = """
Create a professional, client-ready presentation deck.
Design a modern PDF presentation deck using the supporting documentation
(SERVICESV5.docx).
"""

    assert requested_artifacts(prompt) == ["pdf"]


def test_requested_artifacts_pdf_deck_ignores_generic_slide_deck_wording():
    prompt = """
Design a modern PDF presentation deck of approximately 15-18 slides.
Keep formatting consistent throughout the slide deck.
"""

    assert requested_artifacts(prompt) == ["pdf"]


def test_requested_artifacts_preserve_multi_output_request():
    prompt = "Create a PDF summary and an Excel workbook using the attached data."

    assert requested_artifacts(prompt) == ["pdf", "xlsx"]


def test_requested_artifacts_pdf_report_with_attached_docx_template():
    prompt = """
Create a concise, presentation-ready 4 page Lease Rate Analysis Report in PDF format,
in similar format as the attached reference file "Lease_Rate_Analysis_Template.docx".
"""

    assert requested_artifacts(prompt) == ["pdf"]


def test_requested_artifacts_pdf_report_ignores_attached_word_template_mentions():
    prompt = """
Review the attached notes in the Word document titled "Notes for JOHN SMITH."
Complete the Social Developmental History Report using the attached Word template
titled "Social Developmental History Template." The final report should be 8-15
pages in length and submitted as a PDF.
"""

    assert requested_artifacts(prompt) == ["pdf"]


def test_requested_artifacts_powerpoint_ignores_attached_pdf_and_excel_sources():
    prompt = """
You've been tasked to create a PowerPoint presentation (<10 slides).
The attached Order List PDF file contains images of the current wholesale selections,
and the attached Purchase Order Excel file includes wholesale pricing.
"""

    assert requested_artifacts(prompt) == ["pptx"]


def test_requested_artifacts_excel_tracker_ignores_attached_word_protocols():
    prompt = """
Using the attached Word document titled 'Patient Lab Reports', please complete data
entry of each patient's annual lab results into the attached Excel spreadsheet titled
'Monthly Tracker- Patient Lab Results'.
"""

    assert requested_artifacts(prompt) == ["xlsx"]


def test_requested_artifacts_excel_document_means_xlsx_not_docx():
    prompt = "You are to create an excel document that is a one page recap."

    assert requested_artifacts(prompt) == ["xlsx"]


def test_requested_artifacts_excel_file_with_hyphen_means_xlsx():
    prompt = (
        "The quotation must be saved as an Excel-file with the following file "
        "name: 'Quotation Q6533211 - BO-757820 (Inter-Aid).xlsx'"
    )

    assert requested_artifacts(prompt) == ["xlsx"]


def test_requested_artifacts_png_moodboard_is_png_not_docx():
    prompt = "Create a moodboard (in PNG format) based on these notes."

    assert requested_artifacts(prompt) == ["png"]


def test_requested_artifacts_video_export_is_mp4_not_docx():
    prompt = "Export the final deliverable as H.264 (.mp4 at 1920x1080)."

    assert requested_artifacts(prompt) == ["mp4"]


def test_requested_artifacts_audio_track_is_audio_not_docx():
    prompt = "Create a new instrumental track and provide the final deliverable as a WAV file."

    assert requested_artifacts(prompt) == ["audio"]


def test_requested_artifacts_attached_audio_source_can_still_request_docx():
    prompt = """
Using the attached WAV file named "interview.wav", create a Microsoft Word
document containing a timestamped transcript and summary.
"""

    assert requested_artifacts(prompt) == ["docx"]


def test_requested_artifacts_final_mix_without_extension_is_audio():
    prompt = """
Attached are WAV files with the instrumental bed and raw saxophone stem.
After resyncing the sax audio, output your final mix at 24 bit depth,
48 kHz sampling rate, -16 LUFS average loudness, and below -0.1 dBTP.
"""

    assert requested_artifacts(prompt) == ["audio"]


def test_requested_artifacts_zip_audio_stem_package_is_unsupported_bundle():
    prompt = """
Provide the final deliverable in a zip folder that includes an approximately
2:17 long Master Track and stem tracks for Guitars, Synths, Bridge, and Bass,
all as WAV files.
"""

    assert requested_artifacts(prompt) == ["zip", "audio"]


def test_requested_artifacts_explicit_multi_deliverable_package():
    prompt = """
The package should include: i) a revised organizational chart (deliver in PDF),
ii) an updated FTE Report (deliver in excel), and iii) a briefing note
with narratives (deliver in word).
"""

    assert requested_artifacts(prompt) == ["pdf", "docx", "xlsx"]


def test_requested_artifacts_adds_rubric_hidden_supporting_workbook():
    prompt = "Prepare a SAR as a professional memorandum in Word."
    rubric = [
        {"criterion": "Provides the SAR as a professional memorandum in Word."},
        {"criterion": "Provides supporting transaction records as an Excel workbook (.xlsx)"},
        {"criterion": "Both deliverable files (SAR Word document and Excel workbook) are present."},
    ]

    assert requested_artifacts(prompt, rubric) == ["docx", "xlsx"]


def test_requested_artifacts_adds_rubric_hidden_pdf_diagram():
    prompt = "Create a proposed architecture summary in a Word document."
    rubric = [
        {"criterion": "Provides a Word (.docx) document that contains the Proposed Architecture Summary"},
        {"criterion": "Provides a PDF (.pdf) diagram representing the proposed GCP architecture"},
        {"criterion": "Provides a Word (.docx) document describing a Proof of Concept (POC)."},
    ]

    assert requested_artifacts(prompt, rubric) == ["docx", "pdf"]
    assert artifact_file_count_expectations(prompt, rubric) == {"docx": 2}


def test_validate_artifact_output_rejects_missing_duplicate_format_file(tmp_path):
    docx = tmp_path / "summary.docx"
    pdf = tmp_path / "diagram.pdf"
    docx.touch()
    pdf.touch()
    prompt = "Create a proposed architecture summary in a Word document."
    rubric = [
        {"criterion": "Provides a Word (.docx) document that contains the Proposed Architecture Summary"},
        {"criterion": "Provides a PDF (.pdf) diagram representing the proposed GCP architecture"},
        {"criterion": "Provides a Word (.docx) document describing a Proof of Concept (POC)."},
    ]

    validation = validate_artifact_output(prompt, "Architecture deliverable", {"docx": str(docx), "pdf": str(pdf)}, rubric=rubric)

    assert validation["passed"] is False
    assert "missing_docx_artifact_count" in validation["issues"]


def test_create_artifacts_emits_duplicate_format_files_when_required(tmp_path):
    prompt = "Create a proposed architecture summary in a Word document."
    rubric = [
        {"criterion": "Provides a Word (.docx) document that contains the Proposed Architecture Summary"},
        {"criterion": "Provides a PDF (.pdf) diagram representing the proposed GCP architecture"},
        {"criterion": "Provides a Word (.docx) document describing a Proof of Concept (POC)."},
    ]

    text = (
        "## Deliverable 1: Proposed Architecture Summary\n\n"
        "This architecture summary contains enough substantive text for artifact inspection. "
        "It describes the proposed GCP architecture, the main application boundary, network "
        "controls, identity model, data flow, operational monitoring, and expected deployment "
        "path. The summary is intended to stand alone as a readable architecture document for "
        "technical and business stakeholders.\n\n"
        "## Deliverable 2: Proof of Concept Plan\n\n"
        "This proof of concept plan describes validation steps, owners, and success criteria. "
        "It lists the prototype scope, test environments, acceptance criteria, implementation "
        "milestones, risk checks, and decision gates required before scaling the design into "
        "production. The plan is intentionally separate from the architecture summary."
    )
    artifacts = create_artifacts(text, prompt, tmp_path, "arch", rubric=rubric)
    validation = validate_artifact_output(prompt, text, artifacts, deep=True, rubric=rubric)

    assert sorted(artifacts) == ["docx", "docx_2", "pdf"]
    assert validation["passed"] is True
    assert artifact_plaintext(artifacts["docx"], "docx") != artifact_plaintext(artifacts["docx_2"], "docx")


def test_deep_validation_rejects_identical_duplicate_format_files(tmp_path):
    from learning_core.learning.documents import markdown_to_docx

    prompt = "Prepare two required Word files."
    rubric = [
        {"criterion": "Provides two separate .docx files: one escalation email and one vendor assessment report."},
        {"criterion": "The escalation email is delivered as a .docx file."},
        {"criterion": "The vendor assessment report is delivered as a .docx file."},
    ]
    first = markdown_to_docx("# Escalation Email\n\nSame content.", tmp_path / "one.docx")
    second = markdown_to_docx("# Escalation Email\n\nSame content.", tmp_path / "two.docx")

    validation = validate_artifact_output(
        prompt,
        "Escalation email only.",
        {"docx": first, "docx_2": second},
        deep=True,
        rubric=rubric,
    )

    assert validation["passed"] is False
    assert "docx_artifact_duplicate_content" in validation["issues"]
    assert "docx_artifact_missing_distinct_role_content" in validation["issues"]


def test_artifact_file_count_labels_extract_distinct_roles():
    prompt = "Prepare the required files."
    rubric = [
        {"criterion": "Provides two updated layout PDFs as separate files: one for the Arena and one for the Meeting Room."},
        {"criterion": "Provides two separate .docx files: one escalation email and one vendor assessment report."},
    ]

    assert artifact_file_count_labels(prompt, rubric) == {
        "pdf": ["Arena", "Meeting Room"],
        "docx": ["escalation email", "vendor assessment report"],
    }


def test_requested_artifacts_adds_rubric_hidden_word_summary_for_workbook():
    prompt = "Audit the orders and provide an Excel workbook."
    rubric = [
        {"criterion": "Provides an Excel workbook file (.xlsx or .xls)"},
        {"criterion": "Provides a Word document file (.docx or .doc) as a brief summary"},
    ]

    assert requested_artifacts(prompt, rubric) == ["xlsx", "docx"]


def test_requested_artifacts_preserves_extension_format_examples_in_rubric():
    prompt = "Submit the cleanup memo as a PDF."
    rubric = [
        {"criterion": "A memo file in PDF format ('.pdf') is submitted."},
        {"criterion": "An Excel schedule file in XLSX format ('.xlsx') is submitted."},
    ]

    assert requested_artifacts(prompt, rubric) == ["pdf", "xlsx"]


def test_artifact_file_count_expectations_do_not_double_count_summary_presence():
    prompt = "Prepare a SAR as a professional memorandum in Word."
    rubric = [
        {"criterion": "Provides the SAR as a professional memorandum in Word."},
        {"criterion": "Provides supporting transaction records as an Excel workbook (.xlsx)"},
        {"criterion": "Both deliverable files (SAR Word document and Excel workbook) are present and contain substantive content."},
    ]

    assert artifact_file_count_expectations(prompt, rubric) == {}


def test_artifact_file_count_expectations_parse_numbered_separate_files():
    rubric = [
        {"criterion": "Provides three separate bulk forms in Excel and three separate email templates in Word as deliverables."},
        {"criterion": "Provides two updated layout PDFs as separate files: one for the Arena and one for the Meeting Room."},
        {
            "criterion": (
                "In both the spreadsheet deliverable and the arena layout deliverable, "
                "the business Ally's Jewelry Shop is at one of the allowed arena tables."
            )
        },
    ]

    assert artifact_file_count_expectations("Prepare the required files.", rubric) == {"docx": 3, "pdf": 2, "xlsx": 3}


def test_rubric_requested_artifacts_ignores_source_file_references():
    rubric = [
        {
            "criterion": (
                "The schedule includes every prepaid services invoice appearing in "
                "Aurisic_Prepaid_Expenses_Jan25.pdf and values match Processing Data.xlsx."
            )
        },
        {
            "criterion": (
                "Includes a citation or link to the primary study referenced, or to the "
                "provided PDF of the study."
            )
        },
    ]

    assert rubric_requested_artifacts(rubric) == []


def test_rubric_requested_artifacts_ignores_negated_and_alternative_formats():
    rubric = [
        {"criterion": "The deliverable is a single Word document (.docx) rather than multiple files or a PDF."},
        {"criterion": "The deliverable is provided as a single Word (.docx) or PDF (.pdf) document."},
    ]

    assert rubric_requested_artifacts(rubric) == ["docx"]
