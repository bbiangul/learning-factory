# External Reviewer Form Audit

- Status: `external_reviewer_form_ready`
- Passed: `True`
- Goal complete: `False`
- Form: `docs/runs/v52_external_reviewer_form_20260630/review_form.html`
- Next action: Send review_form.html to independent reviewers; place downloaded review results and manifest files in the V51 inbox.

## Summary

- Items: `8`
- Inbox target: `docs/runs/v51_external_evidence_inbox_20260630/inbox`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `required_files_present` | `True` | `{"REVIEW_FORM_MANIFEST.json": true, "REVIEW_FORM_README.md": true, "review_form.html": true}` |  |
| `form_item_coverage_matches_manifest` | `True` | `{"duplicate_form_items": [], "form_items": 8, "manifest_items": 8}` |  |
| `form_is_key_free` | `True` | `{"leaked_markers": []}` | The form is built only from the public review items and must not include answer-key labels or scores. |
| `downloads_expected_files` | `True` | `{"has_review_results_download": true, "has_reviewer_manifest_download": true, "required_manifest_fields": ["blind_to_answer_key", "conflict_of_interest", "domain_expertise", "independent", "reviewer_id", "reviewer_type"], "required_output_fields": ["choice", "confidence", "item_id", "notes", "rev...` |  |
| `manifest_checksum_matches_form` | `True` | `{"actual_checksum": "3bd46644ed63952f6ae167de233f1a6fa9779fc7ddb19a81ffec1fd901f5adc7", "manifest_checksum": "3bd46644ed63952f6ae167de233f1a6fa9779fc7ddb19a81ffec1fd901f5adc7"}` |  |

## Forbidden Claims

- The generated form is completed human review.
- Downloaded blank form outputs satisfy the review gate.
- The form includes or reveals the answer key.
