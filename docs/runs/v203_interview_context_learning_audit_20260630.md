# Interview Context Learning Audit

- Status: `interview_context_learning_verified`
- Passed: `True`
- Domains: `7`
- First ask correct: `7/7`
- Context learning correct: `7/7`
- Later answer from learned context: `7/7`
- Restart answer from learned context: `7/7`
- Generic re-ask after context: `0`
- Computer context cases: `1`
- Weights claimed: `False`

## Checks

- `normal_learn_surface_teaches_interview_and_source`: `True`
- `first_underspecified_request_asks_before_answering`: `True`
- `interview_answers_are_persisted_as_context`: `True`
- `later_underspecified_request_answers_from_learned_context`: `True`
- `learned_context_survives_engine_restart`: `True`
- `computer_recommendation_context_case_present`: `True`
- `no_weights_overclaim`: `True`

## Domains

- `architect_studio_v1`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `analytics_sql_v1`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `member_benefits_v4_noisy_manual`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `field_ops_v5_adversarial_scanned_pdf_sources`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `founder_comms_v2_augmented_style`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `finance_recon_v1`: first `ask_clarifying_questions`, later `answer`, restart `answer`
- `computer_recommendation_learned`: first `ask_clarifying_questions`, later `answer`, restart `answer`
