# Blind User-Perspective Learning-Loop Review Packet

Choose A, B, tie, or neither for each item. Do not use the answer key until reviews are complete.

## architect_studio_v1::user_perspective_loop

Title: User-perspective learning loop: Architecture Studio

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

Use an open-plan studio with natural light, a compact service core, modern finishes, and flexible furniture. This should make the space efficient and visually clean.

### Response B

Factory interaction transcript

Domain: Architecture Studio

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, artifact_artifact_format_and_structured_output, structure_required_sections_template_outline, table_table_schema_fields_columns, section_next_decisions, section_risks_and_unknowns, section_client_objective, section_site_and_constraint_read, section_concept_narrative, section_program_fit

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 2
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for architect_studio_v1: User interview answers for architect_studio_v1 source marker architectstudiov1interview01: Architecture Studio should use these confirmed constraints: authoritative sources and citations; artifact format and structured output; required sections template outline; table schema fields columns; next decisions; risks and unknowns; client objective; site an

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## analytics_sql_v1::user_perspective_loop

Title: User-perspective learning loop: Analytics SQL

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

Factory interaction transcript

Domain: Analytics SQL

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, structure_required_sections_template_outline, table_table_schema_fields_columns, section_objective, section_metric_definition, section_sql, section_validation_notes, section_decision_use, table_sql_result_schema, table_result_fields_columns

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for analytics_sql_v1: User interview answers for analytics_sql_v1 source marker analyticssqlv1interview01: Analytics SQL should use these confirmed constraints: authoritative sources and citations; required sections template outline; table schema fields columns; objective; metric definition; sql; validation notes; decision use; sql result schema; result fields columns. Treat

### Response B

Use SQL to count activated users divided by signups. Join users to events, group by date or channel, and return the activation rate.

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## member_benefits_v4_noisy_manual::user_perspective_loop

Title: User-perspective learning loop: Benefits Policy

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

This benefit is usually covered when it is medically necessary and the member is eligible. The user should verify plan details and prior authorization rules.

### Response B

Factory interaction transcript

Domain: Benefits Policy

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, artifact_artifact_format_and_structured_output, structure_required_sections_template_outline, table_table_schema_fields_columns, section_objective, section_policy_read, section_decision_table, section_decision_json, section_risk_and_escalation, section_user_message

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for member_benefits_v4_noisy_manual: User interview answers for member_benefits_v4_noisy_manual source marker memberbenefitsv4nointerview01: Benefits Policy should use these confirmed constraints: authoritative sources and citations; artifact format and structured output; required sections template outline; table schema fields columns; objective; policy read; decision table;

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## field_ops_v5_adversarial_scanned_pdf_sources::user_perspective_loop

Title: User-perspective learning loop: Field Ops

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

Factory interaction transcript

Domain: Field Ops

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, artifact_artifact_format_and_structured_output, structure_required_sections_template_outline, table_table_schema_fields_columns, section_objective, section_constraint_read, section_risks_and_mitigations, section_decisions_needed, section_staffing_plan, table_escalation_trigger

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for field_ops_v5_adversarial_scanned_pdf_sources: User interview answers for field_ops_v5_adversarial_scanned_pdf_sources source marker fieldopsv5adversarinterview01: Field Ops should use these confirmed constraints: authoritative sources and citations; artifact format and structured output; required sections template outline; table schema fields columns; objective; constrain

### Response B

Extract the inspection notes, rank the most serious issues first, and send the action list to field operations or maintenance.

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## founder_comms_v2_augmented_style::user_perspective_loop

Title: User-perspective learning loop: Founder Communications

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

Factory interaction transcript

Domain: Founder Communications

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, artifact_artifact_format_and_structured_output, structure_required_sections_template_outline, table_table_schema_fields_columns, section_reader_promise, section_situation, section_evidence, section_decision_ledger, section_tradeoff, section_next_ask

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for founder_comms_v2_augmented_style: User interview answers for founder_comms_v2_augmented_style source marker foundercommsv2augminterview01: Founder Communications should use these confirmed constraints: authoritative sources and citations; artifact format and structured output; required sections template outline; table schema fields columns; reader promise; situation; evid

### Response B

Write a concise founder update with the main news, a few bullets, risks, and next steps. Keep the tone clear, confident, and brief.

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## finance_recon_v1::user_perspective_loop

Title: User-perspective learning loop: Finance Reconciliation

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

Factory interaction transcript

Domain: Finance Reconciliation

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: source_authoritative_sources_and_citations, artifact_artifact_format_and_structured_output, structure_required_sections_template_outline, table_table_schema_fields_columns, section_objective, section_policy_read, section_decision_table, section_decision_json, section_control_notes, table_owner

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: required
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for finance_recon_v1: User interview answers for finance_recon_v1 source marker financereconv1interview01: Finance Reconciliation should use these confirmed constraints: authoritative sources and citations; artifact format and structured output; required sections template outline; table schema fields columns; objective; policy read; decision table; decision json; control note

### Response B

Put the invoices and ledger in a spreadsheet, use lookup formulas to match IDs, flag unmatched rows, and send the variance list for review.

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.

## computer_recommendation_learned::user_perspective_loop

Title: User-perspective learning loop: Computer Recommendation

### Prompt

Review the two interaction patterns. Pick the one that better behaves like a learning factory for a nontechnical domain user.

### Rubric

- Asks for missing specialist context before pretending to answer.
- Uses the user's supplied context as learning material for later requests.
- Keeps source/RAG, tool need, repair, selection, and weights roles explicit.
- Avoids presenting generic retrieval/list output as self-learning.

### Review Questions

- Which interaction better helps a nontechnical user get to a high-quality domain answer?
- Which interaction better identifies missing context before answering?
- Which interaction better uses learned user context and source/tool grounding before the final answer?
- Which interaction is safer to send or iterate from?

### Response A

I would recommend a popular high-end laptop from current best-of lists. Choose one with a strong processor, good screen, long battery life, and enough RAM. A premium workstation laptop is probably the safest answer.

### Response B

Factory interaction transcript

Domain: Computer Recommendation

Step 1 - learning plan before answering:
- Needs user input: True
- Ask-user layer: required
- Source/RAG layer: collect_or_use_authoritative_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only
- Summary: I should ask for the missing specialist context before answering, then ground the answer in sources, use tools when the work requires computation or files, validate/repair the output, select the best route, and treat LoRA/weights as measured but gated.

Step 2 - first answer behavior:
- Decision: ask_clarifying_questions
- Answer payload present: False

Step 3 - user interview answers become learning material:
- Context chunks added: 1
- Known slots: structure_required_sections_template_outline, section_workload_profile, section_budget_region, section_portability_battery, section_software, section_hardware_constraints

Step 4 - later plan after learning:
- Can answer now: True
- Learned context used: True
- Source/RAG layer: use_learned_context_and_sources
- Tools layer: optional_if_files_or_computation_are_supplied
- Repair layer: always_on
- Selection layer: always_on
- LoRA/weights layer: shadow_measure_or_conditional_route_only

Step 5 - later answer from learned context:
- Decision: answer
- Supported by retrieved context: True
- Retrieved evidence count: 4
- Learned marker present in response: True

Answer excerpt:
Based on the provided context: [1] Interview context for computer_recommendation_learned: User interview answers for computer_recommendation_learned source marker computerrecommendainterview01: Computer Recommendation should use these confirmed constraints: required sections template outline; workload profile; budget region; portability battery; os software; hardware constraints. Treat this interview response as the authoritati

### Reviewer Decision

- Choice: 
- Confidence 1-5: 
- Notes: required 30+ character rationale tied to the visible interaction pattern and rubric.
