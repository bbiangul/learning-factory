# Learning Factory User Contribution View

Date: 2026-06-29

## User-Level Question

When the user sees a better answer, which part of the factory earned the improvement?

The answer must separate:

- frozen base model
- LoRA / weights
- prompt skill
- attachment grounding
- artifact tools
- memory
- validator-triggered repair

## Latest Weights Exercise

Model:

`google/gemma-4-E4B-it`

Latest contribution audit:

`docs/runs/v70_weights_contribution_audit_20260630.md`

Latest admission audit:

`docs/runs/v99_weights_lane_admission_audit_20260630.md`

Current weights conclusion:

- Promotion decision: `do_not_globally_promote_lora`.
- Adapter lanes were exercised in 9/9 formal runs and 96/96 formal cases.
- Adapter-only vs base has a real but unstable signal: +0.111 mean delta,
  45/96 positive cases, 13/96 negative cases.
- Adapter+tools vs tools does not pass the same-surface gate: -0.003 mean delta.
- In the narrow tool-contract probe, adapter+source+tool beat source+tool by
  +0.181 mean delta and +22 clean seed-cases before the induced guard.
- Once the induced guard is present, adapter and no-adapter routes both reach
  72/72 clean seed-cases, so the production route does not require LoRA.
- V99 verifies the referenced LoRA adapter artifacts are still present,
  replayable, hash-recorded, and above the anti-stub model-size floor for the
  tool-contract seeds, while still blocking global weights promotion.
- V193 verifies the current proof matrix uses adapters in only 3 production-
  selected leaves, while 96 adapter-selected shadow records remain a separate
  counterfactual measurement; the two counts are not treated as the same thing,
  and the matrix adapter artifacts are hash-recorded and size-gated.

Task slice:

- GDPval text-only
- Occupation: Lawyers
- 2 sibling training tasks
- 1 held-out task
- Retrieval disabled
- Real PEFT LoRA adapter trained locally on MPS
- LoRA targets found: 132
- Adapter artifact: `docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1/adapters/lawyers`

Runs:

- `docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1`
- `docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1_full_adapter_on`

## Isolated Weights Result

First smoke run, full lane did not use LoRA:

| lane | judge score | delta vs base | reading |
|---|---:|---:|---|
| base | 0.186 | - | frozen model |
| skill_only | 0.236 | +0.050 | tiny prompt gain |
| adapter_only | 0.029 | -0.157 | weights-only hurt |
| retrieval_only | 0.029 | -0.157 | retrieval was disabled, control only |
| adapter_retrieval | 0.000 | -0.186 | adapter without real retrieval hurt |
| full | 0.386 | +0.200 | skill + artifact/tool path helped |

Paired run, full lane used LoRA:

| lane | judge score | delta vs base | reading |
|---|---:|---:|---|
| base | 0.250 | - | frozen model variance visible |
| skill_only | 0.236 | -0.014 | no reliable gain |
| adapter_only | 0.650 | +0.400 | weights-only can help on this seed/run |
| retrieval_only | 0.043 | -0.207 | retrieval disabled, control only |
| adapter_retrieval | 0.114 | -0.136 | adapter plus empty retrieval not useful |
| full | 0.336 | +0.086 | full with adapter underperformed prior full without adapter |

## Interpretation

The LoRA path is real:

- A PEFT adapter was trained.
- It produced adapter files.
- The generator hot-swapped the adapter for adapter lanes.
- The judge scored adapter-only separately from base and full.

But the current LoRA recipe is not yet a reliable additive lever:

- In one run, adapter-only was much worse than base.
- In the paired run, adapter-only was much better than base.
- Full with adapter scored lower than full without adapter on the comparable smoke setup.
- This instability is expected with a tiny 2-example, self-distilled adapter.

## Current Contribution Map

| Technique | Current evidence | User-visible effect | Status |
|---|---|---|---|
| Base frozen model | GDPval base lanes | often refuses files, incomplete artifacts, missing grounding | reference baseline |
| Prompt skill | V3 judge: +0.199 mean delta, 3/3 wins | reduces refusal and shapes deliverables | robust contributor on small slice |
| LoRA weights | V99: replayable, hash-recorded, size-gated adapters verified; adapter-only +0.111 mean but mixed; adapter+source+tool +0.181 before guard; 0/9 weights-promoted runs | weak alone, sometimes useful with sources/tools before stronger guards | conditional signal admitted, not globally promoted |
| Attachment grounding | file-aware runs use extracted reference files | gives task-specific source material | necessary for file-aware tasks |
| Artifact tools | V21/V22/V24 structural gains | creates real DOCX/PDF/XLSX/PPTX files | major proven lever |
| Memory | V24g memory lane passed promotion | improves semantic behavior over full non-memory lane on remaining slice | proven on small GDPval slice |
| Role-wise repair | V24f fixed two-DOCX failure | decomposes multi-file tasks into per-file jobs | new unblocking capability |
| Numeric/schema guard | V32 induced tool-contract route: 72/72 clean seed-cases | learns domain-labeled number extraction from examples | proven synthetic product layer |
| Decision extraction provenance | V33: 8/8 stripped/poisoned extracted-decision tasks pass | verifies rows are not copied from hidden held-out answer fields | audit-proven, not domain-generic |
| Layer selection | V34: selected beats base 92/92 and is clean 92/92 | chooses the best verified route per case | proven synthetic selector |
| Claim boundary | V35: weights optional/experimental claim verified | prevents product overclaiming | governance proof |
| Goal status | V36: 10/12 requirements satisfied | shows exactly what remains before completion | current-state audit |
| Blind review readiness | V37: key-free reviewer bundle passed readiness | enables external expert review without answer-key leakage | ready, not completed |
| Blind review consensus | V114: hardened six-domain consensus audit is waiting for reviewers | prevents incomplete, duplicate-identity, dirty, or side-biased human review rows from satisfying the goal | gate ready, not completed |
| Real user intake | V39: real/anonymized pack template and audit are ready | prevents synthetic or placeholder packs from satisfying the real-user goal | gate ready, not completed |
| Real-user GDP-style intake | V138: real-user held-out tasks must be action-oriented work samples with supported artifacts and itemized rubrics | prevents a thin or placeholder task list from satisfying the real-user goal | stricter gate ready, not completed |
| External validity status | V40: integrated external-validity audit says open | prevents readiness gates from being mistaken for final proof | current-state audit |
| Human-review attestation | V41: reviewer manifest required | prevents machine/internal/placeholder rows from satisfying human review | false-positive hardening |
| Real-user proof admission | V42: same-pack proof admission audit says not ready | prevents proving one pack after passing intake on another | gate ready, not completed |
| Real-user external pipeline | V43: one-command intake/admission/external wrapper says not ready | prevents disconnected proof steps from being mistaken for completion | orchestration ready, not completed |
| Weights contribution audit | V44: LoRA signal audited but promotion rejected | answers how much came from weights versus source/tool/repair/selection | contribution accounting |
| Evaluator falsification | V45: 308/308 selected-output corruptions caught | tests whether validators admit obvious false positives | falsification passed |
| Evidence ledger | V46: proof artifacts hash-recorded and internally consistent | gives one current readout of proof status and remaining gaps | core synthetic proof complete, external open |
| Split contamination | V47: no exact/near train-heldout leaks over 92 records | strengthens no-overfit confidence | leakage audit passed |
| External proof dossier | V48: 12-artifact admission packet passes while keeping goal open | gives a nontechnical proof/verdict view without overclaiming | core proof ready, external open |
| External evidence kit | V49: reviewer bundle and real-user handoff are checksum-clean and executable | gives the user the exact next external-evidence collection path | collection ready, not evidence |
| External evidence intake | V50: returned evidence can be scored, admitted, rejected, and re-dossiered | turns external evidence return into one auditable path | waiting for evidence |
| External evidence inbox | V51: drop-zone discovers returned files and runs V50 | removes manual path-finding for nontechnical users | inbox waiting |
| External reviewer form | V52: key-free HTML form emits V50/V51 return files | makes human review easier without exposing the answer key | form ready, not review |
| Real-user pack builder | V53: domain-owner inbox assembles and preflights a real/anonymized pack | makes real-user material intake executable without overclaiming | builder waiting |
| Cross-domain negative control | V54: selected outputs are validated against other domains' held-out tasks | checks that validators are not generic pass machines | negative control passed |
| Wrong-source dependency | V55: extraction routes are rerun with empty and swapped source packs | checks that source/RAG extraction depends on the right domain material | dependency control passed |
| Open-ended source mutation | V57: source labels and facts are mutated in clean selected open-ended outputs | checks broader source/fact dependence outside extracted-decision domains | mutation control passed |
| Wrong-source generation | V59: local Gemma generates with swapped sources for 3 open-ended/domain tasks | checks actual generation does not pass with wrong domain material | generation control passed |
| Expanded wrong-source generation | V61: local Gemma generates with swapped sources for 12 open-ended/domain tasks | checks the broader generation path, including spreadsheet-requesting cases | expanded generation control passed |
| User contribution audit | V63: per-domain user view over source/RAG, tools, repair/selection, and weights | explains what actually helped from the user's point of view | contribution view verified |
| Eval surface coverage | V65: validator surfaces checked across all 92 selected cases | strengthens false-positive/false-negative discipline | eval surface verified |
| Matrix breadth | V67: 6 families, 5 non-tool families, DOCX/PDF/XLSX, and 5 source modalities | checks that the proof matrix is broad enough to support the claim | breadth verified |
| Refreshed proof packet | V68: evidence ledger and dossier include V54/V55/V57/V59/V61/V63/V65/V67 controls | keeps the current proof packet hash-recorded and boundary-safe | packet ready, external open |
| Finance spreadsheet execution | V69: finance reconciliation adds exact XLSX row validation | proves the factory can close a harder workbook-content gap, not just create files | production clean, synthetic |
| Refreshed V69 controls | V70: layer, weights, user contribution, falsification, split, and cross-domain controls rerun on 96 cases | keeps attribution and controls aligned with the expanded matrix | controls verified |
| Refreshed proof packet | V71: evidence ledger and dossier include V69/V70 controls | keeps the current 96-case proof packet hash-recorded and boundary-safe | packet ready, external open |
| Previewed blind-review packet | V81: public reviewer bundle covers all 6 non-tool domains, 24 blinded A/B items, copied DOCX/PDF/XLSX artifacts, and readable previews | makes human review broad enough to critique the current proof, including inspectable deliverables | ready, not completed review |
| Real-user pipeline refresh | V73: external pipeline points at the current goal status and still rejects placeholders | keeps real-user admission executable without overclaiming | not ready until real pack |
| GDP-style eval-case audit | V78: 24/24 non-tool held-out cases pass GDP-style work-sample criteria | answers whether the eval set is realistic enough to support the claim | verified synthetic/local |
| Refreshed proof packet | V79: evidence ledger and dossier include the GDP-style audit | keeps the official packet current without claiming external completion | packet ready, external open |
| External evidence kit refresh | V82: handoff kit wraps V81/V73/V79 and passes | gives the user the current collection path for reviewers and domain owners | collection ready, external open |
| Rubric traceability | V83: 167/167 non-tool held-out rubric items trace to validators and task-schema hooks | prevents broad rubric promises from being counted without a machine-checkable hook | traceability verified |
| Rubric item anchors | V86: 167/167 non-tool held-out rubric items have item-specific anchors | prevents category-level coverage from hiding item-level gaps | anchors verified |
| Artifact rubric evidence | V89: 167/167 non-tool rubric items are visibly evidenced in selected artifacts | catches cases where the validator passes but the file a user opens is stale, hidden, or incomplete | artifact evidence verified |
| Artifact-evidence-gated packet | V90: ledger and dossier require traceability, anchors, and visible artifact evidence | gives the product a stricter proof packet without claiming external completion | packet ready, external open |
| Artifact-evidence-gated collection kit | V91: external collection handoff points at the V90 dossier | keeps reviewer/domain-owner handoff aligned with the strongest current proof | collection ready, external open |
| User layer-decision audit | V92: 9/9 domain decision cards explain selected routes, measured layers, weights behavior, and artifact visibility | turns layer isolation into a nontechnical user-facing capability story | layer decision verified |
| User-layer-gated packet | V93: ledger and dossier require the user layer-decision audit | prevents the official packet from proving scores without explaining how the factory learned for the user | packet ready, external open |
| User-layer-gated collection kit | V94: external collection handoff points at the V93 dossier | keeps reviewer/domain-owner handoff aligned with the strongest current proof | collection ready, external open |
| Completion audit | V95: 11/11 core synthetic requirements satisfied, 0/2 external requirements satisfied | separates "core proof verified" from "full external mission complete" | core complete, external open |
| Completion-gated collection kit | V96: external handoff requires V95's core-complete/external-open split | makes the two missing returns explicit for reviewers and domain owners | collection ready, external open |
| Current evidence inbox | V97: return inbox uses the V81 six-domain answer key and V70/V73 defaults | prevents returned evidence from being admitted against stale proof artifacts | inbox waiting |
| External return pipeline | V98: runs inbox, intake/dossier, completion refresh, and kit refresh in one path | makes returned evidence admission a single auditable command | pipeline waiting |
| Weights lane admission | V99: verifies persisted, hash-recorded, size-gated LoRA adapters, split-clean tool seeds, conditional adapter+source signal, and GDP gate non-promotion | separates "weights exercised" from "weights globally admitted" | conditional signal admitted, global promotion rejected |
| Completion audit refresh | V100: core completion now depends on V99 replayable-adapter admission | prevents ledger-only weights accounting from satisfying the LoRA/weights requirement | core complete, external open |
| External return refresh | V101: reruns the one-command external return path through V99/V100 | keeps returned-evidence admission aligned with stricter weights evidence | pipeline waiting |
| External dossier refresh | V102: dossier now requires V99 weights-lane admission | prevents external packet from relying only on older contribution accounting | dossier ready, external open |
| Selection integrity | V120: selected outputs resolve to generated candidate leaves in the same record | prevents selection wrappers from hiding dangling, cyclic, or unapproved route choices | selector integrity verified |
| Layer metric integrity | V126: layer-isolation metrics recompute from raw records with 96/96 paired denominators | prevents stale, hand-edited, or partial-denominator layer attribution from satisfying the proof | attribution integrity verified |
| Proof matrix integrity | V132: the top-level proof matrix regenerates from raw records with zero diffs | prevents stale, hand-edited, or unverifiable weak-base/material-lift claims from satisfying the proof | matrix integrity verified |
| Layer contribution decision | V143: source/RAG, tools, repair, selection, and conditional LoRA/weights are admitted as separate layer decisions, with repair measured against unrepaired baselines and weights tied to V158 selective routing plus V193 production-vs-shadow provenance | prevents "one magic layer did it," "repair and selection were conflated," "shadow adapter measurements were production outputs," or "LoRA is globally promoted" overclaims | layer decision verified |
| GDP-style layer coverage | V148: 24 GDP-style non-tool cases separate source/RAG +0.241, repair +0.123, bounded selection +0.645, and 16/24 executable/tool-selected cases from 72 tool-contract seed cases | prevents aggregate layer attribution from hiding which slice carries which signal | slice attribution verified |
| Active gap self-learning | V153: underspecified tasks trigger specialist clarifying questions while sufficient-context controls do not over-ask | separates self-learning behavior from shallow RAG/list answering | active-gap behavior verified |
| Weights routing decision | V158: adapter-backed leaves are selected only when they beat same-surface non-adapter leaves | turns weights from a vague optional lane into a user-visible routing decision | selective weights routing verified |
| Selection policy audit | V163: selected wrappers follow strict-pass, clean, then score ranking and top-level selection follows fixed lane order | prevents the selected win from being explained by post-hoc oracle picking | bounded selection verified |
| Playbook induction audit | V168: domain question playbooks are induced from training examples only across six domains | moves active-gap behavior from static playbooks toward learning what to ask from domain material | playbook induction verified |
| Playbook activation audit | V173: induced domain question playbooks are registered and used by the ordinary engine/API knowledge-gap path | proves the learned question policy reaches the product path instead of living only in an eval harness | playbook activation verified |
| Playbook persistence audit | V178: learned domain question playbooks persist in SQLite and reload into a fresh engine | proves learned question policy survives restart instead of living only in memory | playbook persistence verified |
| Unified learning-surface audit | V183: domain examples sent through normal learn-content induce active-gap playbooks | proves a nontechnical user does not need a special playbook endpoint to teach the system what to ask | unified learn surface verified |
| Active-gap answer guard | V188: learned active-gap playbooks guard the answer path and then answer through source/RAG after context is supplied | proves the system does not just diagnose missing context; it uses the learned policy before deciding whether to answer | guarded answer path verified |
| Weights selection provenance | V193: production adapter selections are recomputed from raw records, separated from shadow adapter-selected records, and backed by hash-recorded, size-gated adapter artifacts | shows the user exactly how much selected output actually came from weights versus a counterfactual adapter measurement | provenance verified, no global promotion |
| Specialist interview | V198: learned interviews reject generic retrieval/list answers, ask first, answer after context, and reuse on paraphrase across seven domains including computer recommendation | proves the user-facing loop behaves like learned domain intake, not just one-shot RAG | interview loop verified |
| User-perspective learning loop | V209: the system exposes a learning plan, asks for missing specialist context, persists user answers, then answers later from learned context while showing source/tool/repair/selection/weights roles | proves the nontechnical user loop is more than RAG retrieval | learning loop verified |
| Evaluator calibration | V222: 288/288 benign controls still pass and 328/328 harmful controls are rejected on the 96-case matrix | tests both false-negative tolerance and false-positive rejection in the scoring surface | calibration verified |
| GDP-style diversity | V223: 24 GDP-style cases span six families with zero duplicate prompt/rubric groups and zero high-similarity pairs | prevents the held-out GDP-style claim from resting on clone-like templates | diversity verified |
| GDP-style semantic coverage | V225: 24 non-tool GDP-style cases map to 24 specific work intents, 7 workflow intents, 11 reasoning modes, and 7 artifact roles with zero duplicate semantic signatures | prevents the held-out GDP-style claim from resting on one-note semantic templates | semantic coverage verified |
| Domain balance | V226: all 6 non-tool GDP-style domains independently pass, 24/24 non-tool selected cases beat base, minimum domain delta is +0.515, and 72 tool-contract seed cases are kept separate | prevents aggregate masking by one easy domain or by tool-contract seed cases | domain balance verified |
| Completion chain refresh | V211: completion uses V209/V210/V219 and keeps V132 matrix integrity, V69 eval-surface coverage, V222 evaluator calibration, V223 GDP-style diversity, V225 semantic coverage, and V226 domain balance in the proof spine | keeps core-complete status tied to matrix integrity, substantive per-case base failures, selected validator coverage, calibration against benign and harmful mutations, non-clone and semantically varied GDP-style held-out cases, no aggregate masking, real-user task quality, layer attribution, GDP-style slice attribution, active-gap behavior, playbook induction, product-path activation, persistence, unified learn surface, guarded answering, specialist interviews, durable interview-context learning, user-perspective learning plans, selective weights routing, weights provenance, bounded selection, and the hardened external packet | core complete, external open |
| External return chain refresh | V220: one-command return path uses the V209/V210/V211/V219 chain plus the V214-V216 user-loop review packet | makes the latest external-return status the current source of truth and keeps the supplemental user-loop review as a gate | pipeline waiting |
| External gate closure readiness | V227: V219 has 8/8 collection-kit checks, V220 has 4/4 waiting return-pipeline checks, V221 has 10/10 false-positive checks across 12 scenarios, and V234 supplies the explicit admission contract | proves the remaining external gates are concrete and guarded without admitting scaffold, contract, or fixture evidence | readiness verified, goal open |
| Current claim-boundary ledger | V229: evidence ledger now hash-records V228 current claim-boundary audit and feeds the refreshed V210/V211 packet | makes paper/doc claim safety part of the live proof packet rather than a standalone guardrail | ledger verified, external open |
| Weights benefit boundary | V230: 96 shadow adapter measurements, 3 production same-surface adapter wins, non-tool adapter-only mean delta -0.008, positive tool-contract signal quarantined, and no global promotion | answers exactly how much selected output came from LoRA/weights and prevents shadow/tool-contract evidence from becoming a broad LoRA claim | weights boundary verified |
| Contribution budget | V231: source/RAG +0.403, tools +0.510, repair +0.184, and selection +0.106 are reported as overlapping measured contrasts, with LoRA/weights sparse at 3 production same-surface wins | gives the user a truthful layer budget without pretending the layers add to 100 percent | contribution budget verified |
| Domain layer budget | V232: six GDP-style non-tool domains each show selected lift, positive source/RAG lift, and positive finishing lift; tools route in 4 domains/16 cases, and adapters route in 2 domains/3 cases | shows the layer story is not carried by one easy domain or by broad LoRA usage | domain budget verified |
| Verified flywheel assets | V233: 96 verified synthetic/local outcomes connect to reusable evals, verifier controls, playbooks, learned context, product routing, and gated adapter assets | shows the proof is a learning-factory asset chain rather than one static demo result | flywheel assets verified |
| External admission contract | V234: standard blind review, user-loop interaction review, and real/anonymized same-pack proof returns are explicit, receipt-checked, and non-admitting until actually supplied | shows the user exactly what evidence remains before the factory can claim external proof | contract verified, external open |
| Real-user intake hardening | V208: real-user pack intake rejects demo/template identities, short or duplicate sources, raw PII, and near-duplicate held-out prompts; text sources must meet 40 words per file and 100 total words | makes the remaining real/anonymized-material gate harder to satisfy with weak or contaminated evidence | template rejected, waiting for real material |
| Returned evidence receipt | V113: return pipeline now emits a user-facing receipt for review rows, reviewer manifest, real-user pack, matrix, and proof audit | prevents ambiguous or partial returns from looking like admitted proof | receipt waiting, goal open |

## V89 Artifact Evidence Finding

What changed:

- The audit found a real false-positive class in finance XLSX artifacts.
- The correct verified rows existed in the workbook, but the active sheet a user
  opens first could still show stale/wrong draft rows.
- The finance repair path now removes stale draft tables before inserting the
  verified decision table, and the regression checks the active sheet directly.

User interpretation:

- This is not a new model-weight skill.
- It is a user-visible learning-system improvement: the factory learned that
  passing a validator is insufficient if the artifact a user opens first is not
  the verified artifact.
- It strengthens the "global learning system" story because the factory is
  learning at the delivery layer too: sources, tools, validators, repair,
  selection, and artifact presentation.

## V92 User Layer-Decision Finding

What changed:

- The audit builds one decision card per current run/domain.
- Each card names the selected route family, confirms the selected route beat
  the weak base and stayed production-clean, accounts for weights/LoRA, and
  records whether artifact evidence is visible for non-tool domains.
- The current packet uses five route families: constrained repair, SQL tool,
  extracted decision tool, decision/spreadsheet tool, and source guard/tool.

User interpretation:

- The factory is not just a bundle of hidden tricks.
- A nontechnical user can be shown which learning layer carried the result in
  their domain and why weights were or were not used.
- This is still synthetic/local proof, but it is closer to the product promise:
  the system learns across layers and exposes that learning in the user's view.

## V95 Completion Split

What changed:

- The audit checks the actual objective requirement by requirement.
- It marks the core synthetic objective complete: weak local base, material
  lift, held-out GDP-style cases, source/RAG, tools, repair/selection,
  LoRA/weights exercise and gating, production-clean outputs, visible artifact
  evidence, false-positive/leakage controls, and user-facing layer decisions.
- It keeps the full goal incomplete because no real/anonymized user material or
  blind human/domain review has been admitted.

User interpretation:

- The current proof is strong enough to say the synthetic/local learning factory
  core works.
- It is not yet strong enough to say the global product mission is externally
  proven.

## V96 External Handoff

What changed:

- The field guide now starts with the V95 status:
  `core_synthetic_objective_verified_external_open`.
- It tells reviewers and domain owners that the core synthetic proof is already
  complete, while external admission is not.
- It names the rerun path after evidence returns: V43 real-user pipeline, V93
  dossier, V95 completion audit, and the external kit.

User interpretation:

- The next work is no longer "run more synthetic proof until it feels enough."
- The next work is evidence collection: real/anonymized domain material plus
  blind human/domain review.

## V97 Current Return Inbox

What changed:

- The external return inbox now uses the current six-domain V81 answer key.
- It uses the V70 goal status and V73 real-user external pipeline defaults.
- Its README states the V95/V96 boundary before asking for returned evidence.

User interpretation:

- Returned review rows will be evaluated against the current 24-item,
  six-domain packet, not an older two-domain review packet.
- The return path is now aligned with the current proof.

## V98 Return Pipeline

What changed:

- One command now runs the current inbox, intake/dossier, V95 completion refresh,
  and external kit refresh.
- If returned evidence completes the external gates, the pipeline follows the
  refreshed completion audit and skips the collection kit.
- With no returned evidence, it cleanly reports `external_return_pipeline_waiting`.

User interpretation:

- After reviewers/domain owners return evidence, there is one auditable route
  to know whether the full goal can be marked complete.

## V99 Weights Lane Admission

Latest audit:

`docs/runs/v99_weights_lane_admission_audit_20260630.md`

What changed:

- The weights lane now has an admission audit, not only contribution accounting.
- It verifies that the tool-contract LoRA runs reference persisted PEFT adapter
  artifacts with `adapter_config.json` and `adapter_model.safetensors`, and now
  records adapter identity hashes.
- It verifies train/held-out split cleanliness for the audited tool seeds.
- It admits the narrow `adapter_source_tool` signal: +0.181 mean delta and +22
  clean seed-cases versus `source_tool`.
- It still blocks global LoRA promotion because deterministic guards erase the
  adapter delta and GDP-style weights gates do not pass.

User interpretation:

- Weights were exercised for real, and the factory can see when they help.
- The best current product claim is still layered learning, not "the model
  weights reliably learned the domain."

## V100/V101 Completion Refresh

Latest completion audit:

`docs/runs/v100_learning_factory_completion_audit_weights_admission_20260630.md`

Latest return pipeline:

`docs/runs/v101_external_return_pipeline_weights_admission_20260630/external_return_pipeline.md`

What changed:

- The completion audit now requires V99 before the LoRA/weights requirement can
  count as satisfied.
- The external return pipeline was rerun through that stricter completion audit.

User interpretation:

- The core synthetic proof still holds after stricter weights admission.
- The full mission is still open until real/anonymized user material and blind
  human/domain review are admitted.

## V102/V105/V106 External Chain Refresh

Latest dossier:

`docs/runs/v102_external_proof_dossier_weights_admission_20260630.md`

Latest completion:

`docs/runs/v105_learning_factory_completion_audit_v99_external_chain_20260630.md`

Latest return pipeline:

`docs/runs/v106_external_return_pipeline_v99_external_chain_20260630/external_return_pipeline.md`

What changed:

- The external dossier now requires V99 weights admission.
- The completion audit points at that stricter dossier and the refreshed
  external collection kit.
- The one-command return path now refreshes completion with V99 present in the
  child artifact chain.

User interpretation:

- Fake or stale external packets have one fewer place to hide.
- The status is still not complete; it is a cleaner waiting state.

## V111/V112/V113 Receipt-Aware Return Path

Latest collection kit:

`docs/runs/v111_external_evidence_collection_kit_receipt_text_20260630/external_evidence_collection_kit_audit.md`

Latest completion:

`docs/runs/v112_learning_factory_completion_audit_receipt_text_20260630.md`

Latest return pipeline:

`docs/runs/v113_external_return_pipeline_receipt_text_20260630/external_return_pipeline.md`

Latest returned-evidence receipt:

`docs/runs/v113_external_return_pipeline_receipt_text_20260630/inbox_run/external_evidence_receipt.md`

What changed:

- The inbox now writes a returned-evidence receipt before intake runs.
- The receipt classifies review evidence and real-user evidence as not supplied,
  partial, or complete candidates.
- The top-level return pipeline surfaces the receipt path.

User interpretation:

- A nontechnical domain owner can now see exactly what came back and what is
  still missing.
- The current receipt is clean but incomplete: no reviewer rows and no
  real-user pack/proof artifacts have been supplied.

## V114/V115/V117/V118/V119 Hardened Review Chain

Latest hardened blind-review consensus:

`docs/runs/v114_blind_review_consensus_hardened_20260630.md`

Latest dossier:

`docs/runs/v115_external_proof_dossier_hardened_review_20260630.md`

Latest collection kit:

`docs/runs/v117_external_evidence_collection_kit_hardened_review_20260630/external_evidence_collection_kit_audit.md`

Latest completion:

`docs/runs/v118_learning_factory_completion_audit_hardened_review_20260630.md`

Latest return pipeline:

`docs/runs/v119_external_return_pipeline_hardened_review_20260630/external_return_pipeline.md`

What changed:

- The blind-review gate now rejects duplicate reviewer IDs in the manifest.
- It also rejects reviewers whose decisive choices are overwhelmingly tied to
  response side A or B, even if that side happens to map to the factory.
- The external dossier, completion audit, collection kit, intake defaults, and
  return pipeline now point at this stricter gate.

User interpretation:

- The current proof did not become "more complete"; it became harder to fool.
- The honest status is unchanged: core synthetic proof is complete, but no
  external human/domain review or real-user material has been admitted.

## V132/V138/V143/V148/V153/V158/V163/V168/V173/V178/V183/V188/V193/V198/V203/V209/V210/V211/V214/V215/V216/V219/V220 Matrix, Metric, GDP-Style, Active-Gap, Weights-Routing, Weights-Provenance, Specialist-Interview, Interview-Context, User-Perspective Loop, Selection-Policy, Playbook-Induction, Activation, Persistence, Unified Learning-Surface, Answer-Guard, and User-Loop Review Chain

Latest selector integrity audit:

`docs/runs/v120_selection_integrity_audit_20260630.md`

Latest selector policy audit:

`docs/runs/v163_selection_policy_audit_20260630.md`

Latest playbook induction audit:

`docs/runs/v168_playbook_induction_audit_20260630.md`

Latest playbook activation audit:

`docs/runs/v173_playbook_activation_audit_20260630.md`

Latest playbook persistence audit:

`docs/runs/v178_playbook_persistence_audit_20260630.md`

Latest unified learning-surface audit:

`docs/runs/v183_unified_learning_surface_audit_20260630.md`

Latest active-gap answer-guard audit:

`docs/runs/v188_active_gap_answer_guard_audit_20260630.md`

Latest weights selection-provenance audit:

`docs/runs/v193_weights_selection_provenance_audit_20260630.md`

Latest specialist-interview audit:

`docs/runs/v198_specialist_interview_audit_20260630.md`

Latest interview-context learning audit:

`docs/runs/v203_interview_context_learning_audit_20260630.md`

Latest user-perspective learning-loop audit:

`docs/runs/v209_user_perspective_learning_loop_audit_20260701.md`

Latest user-perspective review packet:

`docs/runs/v214_user_perspective_review_packet_20260701/review_packet.md`

Latest user-perspective review readiness:

`docs/runs/v215_user_perspective_review_readiness_audit_20260701.md`

Latest user-perspective reviewer form:

`docs/runs/v216_user_perspective_reviewer_form_20260701/external_reviewer_form_audit.md`

Latest layer metric-integrity audit:

`docs/runs/v126_layer_metric_integrity_audit_20260630.md`

Latest proof matrix-integrity audit:

`docs/runs/v132_proof_matrix_integrity_audit_20260630.md`

Latest evidence ledger:

`docs/runs/v133_learning_factory_evidence_ledger_matrix_integrity_20260630.md`

Latest dossier:

`docs/runs/v210_external_proof_dossier_user_perspective_loop_20260701.md`

Latest completion:

`docs/runs/v211_learning_factory_completion_audit_user_perspective_loop_20260701.md`

Latest collection kit:

`docs/runs/v219_external_evidence_collection_kit_interaction_review_gate_20260701/external_evidence_collection_kit_audit.md`

Latest return pipeline:

`docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/external_return_pipeline.md`

Latest return false-positive audit:

`docs/runs/v221_external_return_false_positive_audit_20260701/external_return_false_positive_audit.md`

Latest hardened real-user intake:

`docs/runs/v208_real_user_pack_intake_hardened_template_audit_20260630.md`

What changed:

- The selected-route proof now checks 96/96 selected records.
- Each selected wrapper must resolve to a generated candidate leaf in the same
  record.
- Selection aliases must point to approved candidate lanes.
- Wrapper score/pass/artifact fields must match the referenced lane.
- The layer-attribution proof now recomputes recorded V70 metrics from raw
  records and verifies zero aggregate diffs, zero per-run diffs, and complete
  96/96 paired denominators for source/RAG, tools, adapter, repair, selected,
  and repair/selection comparisons.
- The top-level proof matrix now regenerates from the raw run records and
  verifies zero aggregate diffs, zero per-run diffs, no missing inputs, and no
  proof-critical weak-base/material-lift/production-clean issues.
- The completion audit now directly requires V69 eval-surface coverage before
  weak-base or material-lift requirements can pass: 96/96 selected outputs pass
  validator coverage, 96/96 base outputs have substantive failures, the minimum
  selected-check count is 11, and the mean selected-check count is 17.667.
- The real-user pack path now adds a pre-proof GDP-style task-quality gate:
  held-out tasks must have action-oriented prompts, supported requested
  artifacts, and at least two rubric items.
- The layer-contribution decision audit now admits source/RAG, tools/execution,
  repair, final selection, and conditional LoRA/weights evidence as separate
  measured layers over 96 cases, while blocking global LoRA promotion. Repair
  is measured against unrepaired full/source-tool baselines: 96/96 paired cases,
  +0.184 mean delta, 45 positive cases, and 1 negative case. Selection is tied
  to V120 integrity and V163 bounded policy rather than a score-only claim.
  Its weights layer now requires V158/V193 routing and provenance: 3 production
  adapter selections, 96 shadow adapter measurements, 3 same-surface wins, 9
  adapter artifact identities, and no global promotion.
- The GDP-style layer-coverage audit separates the 24 GDP-style non-tool cases
  from the 72 tool-contract seed cases. The GDP-style slice supports
  source/RAG at +0.241, repair at +0.123 against unrepaired baselines, selected
  tool execution on 16/24 executable workflow cases, and bounded selection at
  +0.645 selected-vs-base lift; the stronger adapter-only signal is reported
  separately on the tool-contract slice.
- The active-gap audit proves the system can use learned specialist question
  policies to ask for missing context before answering underspecified tasks,
  while avoiding unnecessary questions on sufficient-context controls. This is
  a policy/playbook learning claim, not a weights-only claim.
- The weights-routing audit verifies that adapter-backed leaves are not globally
  promoted: on the GDP-style non-tool slice, the factory selects 3 adapter
  leaves, and all 3 beat their same-surface non-adapter counterpart. The
  stronger tool-contract adapter-only signal stays separated from the GDP-style
  claim.
- The selection-policy audit verifies that materialized selected wrappers are
  chosen by a fixed strict-pass, clean, then score ranking and that top-level
  user selection follows a fixed lane order. This answers the sharper critique
  that the selected win could be cherry-picked after seeing scores.
- The playbook-induction audit verifies that the active-gap layer can derive
  question playbooks from training examples only. Across six domains and 12
  probes, learned playbooks score 1.000 versus a 0.367 base, ask correctly when
  underspecified, do not over-ask when learned slots are present, and are scored
  against held-out requirement types without using held-out tasks for induction.
- The playbook-activation audit verifies that those induced playbooks are
  registered and used by the ordinary engine/API knowledge-gap path. Across six
  learned domains, 6/6 underspecified probes ask learned specialist questions
  and 6/6 sufficient-context controls do not over-ask.
- The playbook-persistence audit verifies that learned playbooks are stored in
  SQLite, loaded into a fresh engine after restart, and still drive the
  ordinary diagnosis path. Across six learned domains, 6/6 underspecified
  probes ask learned specialist questions and 6/6 sufficient-context controls
  do not over-ask after restart.
- The unified learning-surface audit verifies that the same active-gap learning
  is reachable through normal `learn-content` / `Engine.learn` payloads. Across
  six learned domains, 6/6 domain-example payloads route to
  `knowledge_gap_playbook`, 6/6 underspecified probes ask learned specialist
  questions, and 6/6 sufficient-context controls do not over-ask.
- The active-gap answer-guard audit verifies that learned gap behavior controls
  the answer path instead of staying in a diagnostic side channel. Across six
  learned domains, 6/6 learn-content payloads route both playbook and source/RAG
  content, 6/6 underspecified requests ask before answering, 6/6 sufficient-
  context requests proceed to an answer, and 6/6 answers are source-grounded.
- The weights selection-provenance audit verifies that adapter use in the
  production-selected path is not confused with the adapter shadow measurement:
  3 production adapter selections, 96 shadow adapter-selected records, 3/3
  same-surface wins, zero count mismatches, zero replayable-artifact issues, and
  size-gated adapter artifacts.
- The specialist-interview audit verifies that learned active-gap behavior is a
  reusable intake loop, not just a one-shot diagnostic: across 7 domains, 7/7
  normal learn-content payloads route interview playbooks plus source/RAG
  context, 7/7 underspecified requests ask first, 7/7 generic retrieval/list
  baselines are rejected, 7/7 sufficient-context requests answer from source,
  and 7/7 paraphrased future requests reuse the learned interview. The computer
  recommendation case hits 6 expected specialist terms.
- The interview-context learning audit verifies that user answers become future
  behavior: 7/7 first underspecified requests ask before answering, 7/7
  interview contexts are learned, 7/7 later underspecified requests answer from
  the learned context, and 7/7 restart checks still use that context.
- The user-perspective learning-loop audit verifies the nontechnical product
  loop: 7/7 first learning plans require missing user/specialist context, 7/7
  first answer attempts ask before answering, 7/7 interview answers become
  learned context, 7/7 later plans are answerable from that context, 7/7 later
  answers are grounded in learned context, 3/3 executable domains mark tools as
  required, source/RAG alone is not treated as self-learning, and LoRA/weights
  remain gated.
- The user-perspective review packet adds a key-free blind A/B packet, readiness
  audit, and reviewer form for the V209 interaction behavior itself: generic
  shortcut answers versus the factory plan/ask/learn-context/reuse loop.
- The template remains rejected by design, with `GDP-style ready held-out tasks:
  0`; V211 keeps 33/33 core synthetic requirements satisfied and 0/3 external
  gates satisfied.
- V222 calibrates the evaluator on the same 96-case matrix: 288/288 benign
  controls still pass, 328/328 harmful controls are rejected, and V211 now
  requires that result before core completion can pass.
- V223 screens GDP-style case diversity: 24 cases across six families, zero
  duplicate prompt/rubric groups, zero high-similarity pairs, and three artifact
  signatures. V211 now requires this before the held-out-case claim can pass.
- V225 screens GDP-style semantic coverage: the 24 non-tool cases map to 24
  specific work intents, 4 per family, 7 workflow intents, 11 reasoning modes,
  7 artifact roles, 0 unclassified cases, and 0 duplicate semantic signatures.
  V211 now requires this before the held-out-case claim can pass.
- V226 screens domain balance: all 6 non-tool GDP-style domains independently
  pass, 24/24 non-tool selected cases beat and pass over base, the minimum
  domain delta is +0.515, the minimum case delta is +0.440, source/RAG and
  selected/repair lift appear in all 6 non-tool domains, and the 72 tool-
  contract seed cases are kept separate.
- V231 adds the contribution-budget guard: source/RAG, tools, repair, and
  selection are overlapping measured contrasts, not additive shares, and
  LoRA/weights remain sparse conditional evidence.
- V232 adds the per-domain contribution guard: all six GDP-style non-tool
  domains show positive source/RAG and finishing lift, tools are route-specific,
  and LoRA/weights remain sparse rather than broad domain drivers.
- V233 adds the verified flywheel-asset guard: verified synthetic/local
  outcomes must connect to reusable eval, verifier-control, playbook,
  learned-context, product-routing, and gated adapter assets while external
  proof remains open.
- V234 adds the external admission-contract guard: all three required return
  groups are explicit and false-positive guarded, but the empty/current inbox
  is still not external proof.
- V224 adds a critique-readiness ledger: weak-base/lift, GDP-style diversity,
  aggregate masking, evaluator false-positive/false-negative, layer
  attribution, self-learning, artifact visibility, and return-path contamination
  critiques are answered by evidence; the LoRA critique is bounded as
  "measured but not globally promoted"; real-user material, blind human/domain
  review, and user-loop interaction review remain explicitly open.
- V220 is the current one-command return path and is waiting for returned blind
  review rows, supplemental user-loop interaction review rows, and an admitted
  real/anonymized same-pack proof. V219/V220 now tell collectors to return the
  supplemental user-loop review with `interaction_reviewer_manifest.json` and
  reviewer IDs distinct from the standard review track.
- V221 replays partial-return scenarios and verifies that standard review only,
  interaction review only, real-user proof only, standard+real without
  interaction, and standard+interaction without real-user proof are all received
  but not admitted. It also rejects swapped standard/user-loop reviewer rows and
  answer-key leakage, and it fails closed when the standard and user-loop review
  tracks reuse the same reviewer IDs. It also rejects review rows that contain
  only bare choices without 30+ character rationale notes, and it rejects a
  global review win that hides any held-out item where reviewers prefer the base
  response. The all-three case is a synthetic fixture-only positive control and
  is forbidden as real external evidence. V211 now requires these V221
  return-path checks inside its false-positive/leakage control, so the formal
  completion audit cannot pass if the return path admits partial, swapped,
  leaked, non-independent, rationale-free, or item-base-favored external
  returns.
- V227 verifies that the external gates are actionable but still open: V219's
  collection kit is key-free and separated, V220's return path is waiting with
  refreshed child artifacts, and V221's false-positive replay blocks partial or
  contaminated returns. It forbids counting the kit, scaffold, or all-three
  fixture as real external evidence.
- V208 hardens the real/anonymized pack intake so a returned pack must have a
  specific non-demo identity, accepted source origin, substantive non-duplicate
  sources, no obvious raw US/Brazil identifier patterns, and no exact or
  near-duplicate training/held-out leakage. Text sources must meet at least
  40 words per file and 100 total words across the pack.

User interpretation:

- The selected-route win is less vulnerable to the critique that selection was
  a hidden post-hoc shortcut.
- The "which layer helped?" explanation is less vulnerable to stale summaries
  or partial-denominator score inflation.
- The headline "weak base became materially stronger" claim is less vulnerable
  to stale matrix summaries or manually edited aggregate totals.
- The "can a normal user teach it what to ask?" claim is less vulnerable to the
  critique that playbook learning only worked through a technical side channel.
- The "does it use that knowledge before answering?" claim is less vulnerable to
  the critique that active-gap learning was only an eval-time diagnostic.
- The "how much came from weights?" claim is less vulnerable to the critique
  that shadow adapter measurements were being mistaken for production-selected
  user-visible behavior.
- The "were these real LoRA artifacts?" claim is less vulnerable to the critique
  that hash-recorded adapter paths might still point at tiny placeholder files.
- The "does it self-learn how to ask?" claim is less vulnerable to the critique
  that the system merely RAGs generic lists or asks one static question before
  giving an answer.
- The status still does not become external proof; it is stronger core proof.

## V32 User-Visible Attribution

Latest formal matrix:

`docs/runs/v32_domain_learning_proof_matrix_20260630.md`

Latest formal audit:

`docs/runs/v32_learning_factory_goal_proof_audit_20260630.md`

In the expanded tool-contract slice, the layers behave like this:

| lane | mean | clean cases | user reading |
|---|---:|---:|---|
| `base_tool` | 0.338 | 0/72 | model-only cannot reliably map opaque domain words to tool fields |
| `source_tool` | 0.795 | 41/72 | glossary/source context teaches much of the contract |
| `source_tool_repaired` | 0.956 | 58/72 | schema repair fixes malformed field IDs |
| `adapter_tool` | 0.489 | 5/72 | weights alone are not enough |
| `adapter_source_tool` | 0.976 | 63/72 | weights help when paired with source context and tool execution |
| `source_tool_induced_guard` | 1.000 | 72/72 | selected final route: source plus induced guard plus tool |
| `adapter_source_tool_induced_guard` | 1.000 | 72/72 | adapter is no longer additive after the guard saturates |

Product interpretation:

- The learning system did not simply "make the model smarter."
- It discovered that the best user-visible route for this task class is a
  structured runtime layer: domain source context, induced numeric/schema guard,
  and deterministic tool execution.
- LoRA produced real signal before the guard, especially in
  `adapter_source_tool`, but the gate correctly refuses to promote weights when
  the simpler source+guard route already reaches 100%.
- From the user's point of view, this is still learning: the factory learned
  which capability layer should own the domain behavior, and induced part of
  that layer from examples rather than relying only on a hand-written parser.

## V33 Provenance Check

Latest extraction-provenance audit:

`docs/runs/v33_extraction_provenance_audit_20260630.md`

What it proves for the user-facing story:

- The benefits and field-ops extracted decision rows are not produced by
  reading held-out `decision_tool` or `decision_validation` fields.
- The audit strips hidden answer fields, injects poisoned fake answers, then
  validates only after extraction.
- The current result is 8/8 tasks clean across member benefits and adversarial
  scanned/OCR field ops.

What it does not prove:

- The extractor is still domain-specific.
- It is not a human/expert review.
- It is not real user material.

## V34 Layer-Isolation Readout

Latest layer-isolation audit:

`docs/runs/v34_layer_isolation_audit_20260630.md`

What changed for the product/user view:

- We can now show a per-case contribution stack instead of only aggregate
  scores.
- Source/RAG is the largest consistent contributor: +0.415 mean delta, 84/92
  positive cases.
- Structured tools/execution are also central: +0.526 mean delta, 80/92
  positive cases.
- Repair/selection is the finishing layer: +0.094 mean delta over the full
  lane, 34/92 positive cases, 0 negative cases.
- Weights were exercised, not ignored: adapter-only improved 45 cases and hurt
  13, but adapter+tools versus tools averaged -0.003 and production selection
  did not improve with adapters. The right user-facing claim remains system
  learning, not global LoRA promotion.

## V228 Current Claim Boundary

Latest current claim-boundary audit:

`docs/runs/v228_current_claim_boundary_audit_20260701.md`

Current allowed product claim:

- V211 verifies the core synthetic/local proof: 9 runs, 96 cases, base mean
  0.342, selected mean 1.000, +0.658 selected lift, 96/96 selected wins,
  96/96 production-clean cases, and 33/33 core requirements while 0/3 external
  gates are satisfied.
- V226 verifies that the result is not aggregate-masked: all 6 non-tool
  GDP-style domains independently pass and the 72 tool-contract seed cases stay
  separate from GDP-style domain balance.
- V227 verifies that the three external gates are actionable and
  false-positive guarded, but still open.
- LoRA/weights are exercised, hash-recorded, size-gated, and selectively routed;
  they are not globally promoted.
- V231 verifies that the contribution story is non-additive: source/RAG and
  tools are large measured levers, repair/selection finish outputs, and
  LoRA/weights are sparse conditional evidence.
- V232 verifies that contribution story per domain: six GDP-style non-tool
  domains independently carry the source/RAG and finishing signals, while tools
  and LoRA remain route-specific.
- V233 verifies that the factory produces reusable learning assets from
  verified synthetic/local outcomes instead of only a one-time selected-answer
  win.
- V234 verifies that the returned-evidence contract is explicit for all three
  external gates, without counting the contract itself as external evidence.

Current forbidden product claim:

- The current proof is an official GDPval leaderboard result.
- The full learning-factory goal is complete.
- External admission is complete.
- Real/anonymized user material has been admitted.
- Blind human/domain or user-loop review has been completed and admitted.
- LoRA/weights are globally promoted.
- The model weights alone reliably learned all domains.

## V35 Historical Claim Boundary

Historical claim-boundary audit:

`docs/runs/v35_claim_boundary_audit_20260630.md`

Allowed product claim:

- The factory has a synthetic system-level learning proof: the weak local base
  model becomes materially stronger through the selected factory route.
- The proof isolates source/RAG, structured tools/execution, repair, selection,
  and LoRA/weights.
- Weights are optional and experimental in the current product proof; the user
  should receive the best verified route, not a forced adapter route.

Forbidden product claim:

- The current proof is not real/anonymized user material.
- The current proof is not blind human/expert-reviewed.
- LoRA is not globally promoted.
- The model weights alone did not reliably learn all domains.

## V36 Current Status

Latest integrated goal-status audit:

`docs/runs/v36_goal_status_audit_20260630.md`

Current product-proof state:

- 10 of 12 requirements are satisfied.
- Synthetic system-level learning is verified.
- Layer attribution is verified.
- Weights are measured, gated, and optional/experimental.
- The goal is not complete.

Remaining blockers:

- Real/anonymized user-domain material.
- Blind human/expert review.

## V81 Blind Review Readiness

Latest blind-review readiness audit:

`docs/runs/v81_blind_review_readiness_audit_20260630.md`

Public reviewer bundle:

`docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`

What is ready:

- 24 blinded items across all six current non-tool proof domains.
- 35 neutral copied artifact files across the 24 items.
- 35 readable neutral artifact previews.
- Response order includes both positions.
- Public files exclude `answer_key.json`.
- Reviewer instructions and a blank scoreable template are included.

What remains:

- Collect completed rows from at least two human/expert reviewers.
- Score them with `scripts/domain_learning_blind_review_score.py` and gate them
  with `scripts/domain_learning_blind_review_consensus_audit.py`.

## V114 Blind Review Consensus Gate

Latest blind-review consensus audit:

`docs/runs/v114_blind_review_consensus_hardened_20260630.md`

Current result:

- Status: `waiting_for_reviews`.
- Goal requirement satisfied: `False`.
- Reviewers received: 0.
- Expected items: 24 across the six current non-tool proof domains.

What the gate will require before we can claim human/expert review:

- At least two independent reviewers.
- A filled reviewer manifest for every reviewer.
- No duplicate reviewer IDs in the manifest.
- Reviewers must be human/domain experts, not machine or LLM judges.
- Reviewers must attest independence, answer-key blindness, and no conflict of
  interest.
- Reviewer attestation fields cannot be placeholders.
- Every reviewer covers every blinded item.
- No duplicate reviewer/item rows.
- No unknown item IDs.
- Choices are one of `A`, `B`, `tie`, or `neither`.
- Confidence is numeric from 1 to 5.
- No reviewer can satisfy the gate by picking mostly one visible response side
  across decisive rows.
- Factory decisive win rate is at least 0.60.
- No domain-specific human preference for the base response.

## V39 Real User Pack Intake Gate

Latest real-user pack intake audit:

`docs/runs/v39_real_user_pack_template_intake_audit_20260630.md`

Template:

`docs/domain_packs/_templates/real_user_pack`

Current result:

- Status: `real_user_pack_not_ready`.
- Goal requirement satisfied: `False`.
- The template fails because it has no anonymization attestation, no eval
  consent, too few sources, too few training examples, too few held-out tasks,
  and visible placeholders.
- The current synthetic architect pack also fails because it lacks a
  real/anonymized user manifest.

What the gate will require before we can claim real/anonymized user material:

- Real/anonymized or authorized material status.
- Anonymization attestation.
- Consent for evaluation use.
- Declared frozen train/held-out split.
- At least two supported source files.
- At least 40 words per text source and at least 100 total text-source words.
- No near-duplicate source files used to inflate the source count.
- At least eight training examples.
- At least sixteen held-out tasks.
- Complete schemas for examples and tasks.
- No split ID overlap or exact prompt/title overlap.
- No obvious raw PII patterns.
- No template placeholders.

## V40 External Validity Status

Latest external-validity status audit:

`docs/runs/v40_external_validity_status_audit_20260630.md`

Current result:

- Status: `external_validity_open`.
- Goal complete: `False`.
- Requirements satisfied: 1/3 in the external-validity overlay.
- Synthetic core proof remains satisfied.
- Blind human/expert review remains open.
- Real/anonymized user-domain material remains open.

Completion rule:

- V36 synthetic core proof remains satisfied.
- V38 blind-review consensus passes.
- V39 real/anonymized user pack intake passes.
- V42 same-pack real-user proof admission passes.

## V42 Real User Proof Admission

Latest real-user proof admission audit:

`docs/runs/v42_real_user_proof_admission_audit_20260630.md`

Current result:

- Status: `real_user_proof_not_ready`.
- Goal requirement satisfied: `False`.
- The current template fails intake and has no proof matrix or proof audit.

What the admission gate will require:

- V39 intake passes for the pack.
- Proof matrix and proof audit exist.
- Proof audit passes.
- Every proof run has `manifest_snapshot.json`.
- Every run manifest points to the same pack that passed intake.
- At least 16 held-out cases.
- Base mean is at most 0.60.
- Factory selected route improves by at least +0.20 and wins all cases.
- Production-selected cases are clean.
- Layer lanes include base, source/RAG, tools, adapter-only, adapter+tools, and full.

## V73 Real User External Pipeline

Latest pipeline artifact:

`docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.md`

Historical result:

- Status: `real_user_pipeline_not_ready`.
- Goal complete: `False`.
- Child gates: current template intake is not ready, proof admission is not
  ready, and external validity remains open.
- The current template fails for missing anonymization attestation, missing eval
  consent, too few sources, too few training examples, too few held-out tasks,
  and visible placeholders.
- This path is now superseded by V138, which adds a stricter GDP-style
  held-out task-quality gate before real-user evidence can count.

What changed:

- Added a wrapper that runs pack intake, same-pack proof admission, and external
  validity status together.
- Wrote child artifacts for intake, admission, and external validity into one
  run directory.
- Emitted the exact next commands for manifest creation, trial execution, proof
  matrix, proof audit, and rerunning the pipeline with artifacts.

Why it matters:

- It does not prove new model capability.
- It makes the future real-user proof path harder to fake, because the same-pack
  linkage and external status are checked together.
- It is user-facing infrastructure: a nontechnical domain owner can eventually
  see whether their pack is blocked at intake, proof execution, proof admission,
  or final external validity.

## V44 Weights Contribution Audit

Latest audit:

`docs/runs/v44_weights_contribution_audit_20260630.md`

Current result:

- Status: `weights_contribution_audited_not_promoted`.
- Passed: `True`.
- Promotion decision: `do_not_globally_promote_lora`.

Contribution split:

| layer | mean delta | current interpretation |
|---|---:|---|
| source/RAG vs base | +0.415 | major contributor |
| tools/structured execution vs base | +0.526 | major contributor |
| repair/selection vs full | +0.094 | production-cleaning contributor |
| adapter-only vs base | +0.116 | real but unstable signal |
| adapter+tools vs tools | -0.003 | not promotion-safe |
| adapter-selected vs selected | -0.001 | not production-required |
| adapter+source+tool vs source+tool | +0.181 | narrow conditional signal before guard |
| adapter guard vs no-adapter guard | +0.000 | guard saturates both routes |

User-facing interpretation:

- The factory did learn through weights in a limited sense, but the strongest
  reliable gains came from source/RAG, tools, validators, repair, and selection.
- LoRA remains an experimental layer that the system can test and reject or
  accept per domain, not something the product should globally enable.

## V45 Evaluator Falsification Audit

Latest audit:

`docs/runs/v45_evaluator_falsification_audit_20260630.md`

Current result:

- Status: `evaluator_falsification_passed`.
- Mutations caught: 308/308.
- False-positive mutated passes: 0.
- Original selected validation failures: 0.

Mutation classes:

- Dropped requested artifacts.
- Removed required tokens.
- Injected forbidden tokens.
- Injected placeholder/meta language.
- Corrupted SQL or decision JSON blocks.
- Corrupted strict tool-call JSON, tool names, and numeric/schema inputs.

User-facing interpretation:

- The current validator stack is not merely accepting the existing outputs by
  accident; it rejects targeted corruptions over the selected production routes.
- This strengthens the synthetic proof, but it still does not replace blind
  human/domain-expert review for subjective quality and real-world ambiguity.

## V46 Evidence Ledger Audit

Latest audit:

`docs/runs/v46_learning_factory_evidence_ledger_audit_20260630.md`

Current result:

- Status: `evidence_ledger_verified_external_validity_open`.
- Passed: `True`.
- Goal complete: `False`.
- Core synthetic proof complete: `True`.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

What it checks:

- Latest proof artifacts are present and hash-recorded.
- Weak-base and material-lift counts agree across artifacts.
- Layer attribution counts match the proof matrix.
- Weights accounting matches the matrix and keeps LoRA unpromoted.
- Evaluator falsification matches the same 8-run, 92-case matrix.
- Claim boundary and goal status still forbid real-user, human-review, and
  global weights-promotion claims.

User-facing interpretation:

- The synthetic/local proof chain is now coherent enough to show as a single
  proof ledger.
- The remaining gap is not hidden engineering work; it is external validity:
  real/anonymized user material and completed blind human/domain-expert review.

## V47 Split Contamination Audit

Latest audit:

`docs/runs/v47_split_contamination_audit_20260630.md`

Current result:

- Status: `split_contamination_audit_passed`.
- Training examples inspected: 90.
- Held-out tasks inspected: 92.
- Record tasks inspected: 92.
- Exact leaks: 0.
- Near duplicates: 0.
- Answer leaks: 0.
- Tool input overlaps: 0.

User-facing interpretation:

- The current synthetic proof is less likely to be a memorization artifact:
  training examples do not share exact held-out IDs, prompts, titles, hidden
  answer rows, high-similarity near-duplicates, or tool input tuples with the
  held-out proof cases.
- This is still a lexical/exact-answer contamination audit, not a complete
  semantic independence proof and not a substitute for real/anonymized user
  material.

## V48 External Proof Dossier

Latest dossier:

`docs/runs/v48_external_proof_dossier_20260630.md`

Current result:

- Status: `core_proof_ready_external_admission_open`.
- Passed: `True`.
- Goal complete: `False`.
- Artifacts hash-recorded: 12.
- Failed checks: 0.
- External open requirements:
  - `blind_human_or_expert_review`
  - `real_or_anonymized_user_domain_material`

User-facing interpretation:

- The current proof can be shown as a coherent admission packet: weak base,
  material selected lift, layer attribution, weights accounting, evaluator
  falsification, split hygiene, real-user admission state, blind-review state,
  and forbidden claims all agree.
- This is the clearest current product view, but it is still not final external
  proof until real/anonymized user material and completed blind human/domain
  expert review are present.

## V82 External Evidence Collection Kit

Latest kit audit:

`docs/runs/v82_external_evidence_collection_kit_previewed_20260630/external_evidence_collection_kit_audit.md`

Field guide:

`docs/runs/v82_external_evidence_collection_kit_previewed_20260630/FIELD_GUIDE.md`

Current result:

- Status: `external_evidence_collection_ready`.
- Passed: `True`.
- Goal complete: `False`.
- Reviewer items ready: 24.
- Public reviewer bundle checksum-clean: yes.
- Answer key excluded from public bundle: yes.
- Real-user pack scaffold present: yes.
- Current dossier: V79 GDP-gated external proof dossier.
- Artifact previews missing/unreadable: 0.

User-facing interpretation:

- The user now has a concrete external-evidence handoff: one key-free,
  previewed artifact-backed reviewer bundle for independent reviewers and one
  real-user pack scaffold for a domain owner.
- This is collection readiness, not completed evidence. The goal still needs
  returned reviewer rows plus an admitted real/anonymized same-pack proof run.

## V50 External Evidence Intake

Latest intake:

`docs/runs/v50_external_evidence_intake_20260630/external_evidence_intake.md`

Current result:

- Status: `waiting_for_external_evidence`.
- Passed: `True`.
- Goal complete: `False`.
- External evidence supplied: `False`.
- Failed checks: 0.
- Recomputed external status: `external_validity_open`.
- Recomputed dossier: `core_proof_ready_external_admission_open`.

User-facing interpretation:

- When reviewer rows or real-user proof artifacts come back, there is now one
  intake path that scores blind reviews, runs consensus, runs same-pack real-user
  proof admission, recomputes external validity, and regenerates the proof
  dossier.
- In the current live run no external evidence was supplied, so the system
  correctly waits and forbids external-complete claims.

## V51 External Evidence Inbox

Latest inbox audit:

`docs/runs/v51_external_evidence_inbox_20260630/external_evidence_inbox_audit.md`

Inbox README:

`docs/runs/v51_external_evidence_inbox_20260630/inbox/README.md`

Current result:

- Status: `external_evidence_inbox_waiting`.
- Passed: `True`.
- Goal complete: `False`.
- Evidence supplied: `False`.
- Failed checks: 0.
- Underlying V50 intake status: `waiting_for_external_evidence`.

User-facing interpretation:

- A nontechnical user now has a concrete place to drop returned reviewer rows,
  reviewer manifest, real-user pack, and real-user proof artifacts.
- The inbox rejects ambiguous returned files and forbids placing the private
  answer key in the return inbox. It is still waiting because no external
  evidence has been dropped in yet.

## V52 External Reviewer Form

Latest form audit:

`docs/runs/v52_external_reviewer_form_20260630/external_reviewer_form_audit.md`

Reviewer form:

`docs/runs/v52_external_reviewer_form_20260630/review_form.html`

Current result:

- Status: `external_reviewer_form_ready`.
- Passed: `True`.
- Goal complete: `False`.
- Review items covered: 8.
- Failed checks: 0.
- Forbidden answer-key/lane/score markers: 0.

User-facing interpretation:

- External reviewers no longer need to edit JSONL by hand. They can open the
  form, choose A/B/tie/neither for each item, fill the attestation fields, and
  download the exact return files that V51/V50 expect.
- This is not completed review. It is a safer, lower-friction way to collect
  completed review rows from real reviewers.

## V53 Real-User Pack Builder

Latest builder audit:

`docs/runs/v53_real_user_pack_builder_20260630/real_user_pack_builder_audit.md`

Domain-owner inbox:

`docs/runs/v53_real_user_pack_builder_20260630/inbox/README.md`

Current result:

- Status: `real_user_pack_builder_waiting_for_material`.
- Passed: `True`.
- Goal complete: `False`.
- Pack goal requirement satisfied: `False`.
- Assembled pack:
  `docs/runs/v53_real_user_pack_builder_20260630/assembled_pack`.
- Intake failures are expected for the scaffold: missing anonymization
  attestation, missing eval consent, too few sources, too few examples, too few
  held-out tasks, and placeholders.

User-facing interpretation:

- A domain owner now has an inbox with the exact files the factory needs:
  manifest, source files, training examples, and frozen held-out tasks.
- The builder assembles the canonical pack, skips scaffold-only source notes,
  runs the real-user intake audit, and reports what is missing.
- This is still not evidence. It is the safer on-ramp for getting real or
  anonymized material into the proof pipeline without confusing templates with
  admitted proof.

## V54 Cross-Domain Negative Control

Latest audit:

`docs/runs/v54_cross_domain_negative_control_audit_20260630.md`

Current result:

- Status: `cross_domain_negative_control_passed`.
- Passed: `True`.
- Goal complete: `False`.
- Domain-pack runs: 5.
- Clean selected source cases: 20/20.
- Wrong-domain validations: 320.
- Wrong-domain passes: 0.
- Max wrong-domain score: 0.341.
- Mean wrong-domain score: 0.209.

User-facing interpretation:

- The factory's selected outputs do not pass other domains' validators just
  because they are polished or artifact-shaped.
- This strengthens the claim that the current synthetic proof is domain-specific
  system learning, not a loose evaluator accepting almost anything.
- It is still a validator-specificity negative control. It does not replace
  wrong-source generation experiments, real/anonymized user material, or blind
  human/domain-expert review.

## V55 Wrong-Source Dependency

Latest audit:

`docs/runs/v55_wrong_source_dependency_audit_20260630.md`

Current result:

- Status: `wrong_source_dependency_passed`.
- Passed: `True`.
- Goal complete: `False`.
- Decision tasks: 8.
- Correct-source passes: 8/8.
- Wrong-source controls: 16.
- Empty-source passes: 0/8.
- Cross-pack wrong-source passes: 0/8.

User-facing interpretation:

- For the machine-checkable benefits and field-ops decision domains, the
  extracted decision rows depend on the right source material.
- If the source pack is empty or swapped with the other domain, the extraction
  path cannot satisfy the held-out decision validators.
- This strengthens source/RAG attribution for extracted-rule tasks. It still
  does not cover every open-ended artifact domain, and it is not real-user or
  human-review evidence.

## V57 Open-Ended Source Mutation

Latest audit:

`docs/runs/v57_open_ended_source_mutation_audit_20260630.md`

Current result:

- Status: `open_ended_source_mutation_passed`.
- Passed: `True`.
- Goal complete: `False`.
- Domains: architect, analytics SQL, founder-comms.
- Clean textual selected cases: 12.
- Mutated outputs passing validation: 0.
- Source/fact/citation failures: 12/12.

User-facing interpretation:

- For open-ended textual selected routes, source-backed facts and citations are
  not optional decoration.
- When source labels and source facts are swapped to wrong-source decoys, every
  mutated output fails validation.
- This broadens V55 beyond extracted-decision tasks, while still staying honest:
  it is mutation-based, not a fresh wrong-source generation run.

## V58 Refreshed Proof Packet

Latest ledger:

`docs/runs/v58_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v58_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 14.
- Dossier artifacts: 15.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

User-facing interpretation:

- The current proof packet now includes the split-contamination audit,
  evaluator falsification, layer/weights accounting, V54 negative controls, and
  V55/V57 source-dependency controls in one hash-recorded dossier.
- This makes the proof easier to show and harder to accidentally overclaim.
- It still says external admission is open, not complete.

## V59 Wrong-Source Generation Probe

Latest probe:

`docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.md`

Current result:

- Status: `wrong_source_generation_passed`.
- Passed: `True`.
- Goal complete: `False`.
- Model: `google/gemma-4-E4B-it`.
- Cases: 3 across architect, analytics SQL, and founder-comms.
- Requested artifacts created: 3/3.
- Wrong-source generations strictly passing: 0/3.
- Source/fact/citation or executable-source failures: 3/3.
- Mean domain score: 0.553.
- Max domain score: 0.735.

User-facing interpretation:

- This is the first small control where the model actually generates with the
  wrong domain sources, instead of only validating or mutating existing outputs.
- The system can still make the files, so the failure is not a missing-artifact
  artifact.
- The wrong-source outputs do not satisfy strict domain validation, which
  strengthens the claim that source grounding is operationally important.
- It is still a small synthetic/local probe, not real-user evidence and not a
  full-domain wrong-source generation benchmark.

## V60 Refreshed Proof Packet

Latest ledger:

`docs/runs/v60_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v60_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 15.
- Dossier artifacts: 16.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

User-facing interpretation:

- The current proof packet now includes actual wrong-source generation probing
  alongside split screening, evaluator falsification, layer/weights accounting,
  V54 negative controls, and V55/V57 source-dependency controls.
- This is a stronger presentation packet than V58 because one critique has
  moved from "you only mutated existing outputs" to "fresh wrong-source
  generations were tried and rejected."
- It still says external admission is open, not complete.

## V61 Expanded Wrong-Source Generation

Latest probe:

`docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.md`

Current result:

- Status: `wrong_source_generation_passed`.
- Passed: `True`.
- Goal complete: `False`.
- Model: `google/gemma-4-E4B-it`.
- Cases: 12 across architect, analytics SQL, and founder-comms.
- Requested artifacts created: 12/12.
- Wrong-source generations strictly passing: 0/12.
- Source/fact/citation or executable-source failures: 12/12.
- Mean domain score: 0.544.
- Max domain score: 0.735.

User-facing interpretation:

- This expands V59 from a 3-case probe to the full V57 open-ended task set.
- The wrong-source generations still create the requested DOCX, PDF, and XLSX
  files, so the rejection is not just a file-generation failure.
- The system behaves like a source-aware learning factory: it can produce an
  artifact, but it refuses to count that artifact as learned/domain-correct when
  the supporting domain material is wrong.
- It is still local/synthetic evidence, not external user proof.

## V62 Refreshed Proof Packet

Latest ledger:

`docs/runs/v62_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v62_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 16.
- Dossier artifacts: 17.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

User-facing interpretation:

- The current proof packet now includes the expanded wrong-source generation
  control alongside split screening, evaluator falsification, layer/weights
  accounting, V54 negative controls, and V55/V57/V59 source-dependency controls.
- It is the strongest local/synthetic packet so far.
- It still says external admission is open, not complete.

## V63 User Contribution Audit

Latest audit:

`docs/runs/v63_user_contribution_audit_20260630.md`

Current result:

- Status: `user_contribution_view_verified`.
- Passed: `True`.
- Goal complete: `False`.
- Runs: 8.
- Cases: 92.
- Base mean: 0.344.
- Selected mean: 1.0.
- Source/RAG mean delta: +0.415.
- Tools/execution mean delta: +0.526.
- Repair/selection mean delta: +0.094.
- Adapter-only mean delta: +0.116.
- Adapter+tools mean delta: -0.003.
- Adapter-selected mean delta: -0.001.
- Tool-selected cases: 84/92.
- Repair/selection-selected cases: 92/92.
- Adapter-selected cases: 3/92.

User-facing interpretation:

- The user-visible factory lift is not a vague "we trained it and it got
  better" story.
- Source/RAG gives the model the domain facts, tools/execution make the answer
  operational, and repair/selection choose a strict route for every user case.
- LoRA/weights are real and measured, but currently behave like optional,
  local/conditional signal rather than the lead production mechanism.
- This is the current clean answer to "how much was weights vs RAG vs tools?"

## V64 Refreshed Proof Packet

Latest ledger:

`docs/runs/v64_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v64_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 17.
- Dossier artifacts: 18.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

User-facing interpretation:

- The current proof packet now requires a user-facing contribution audit in
  addition to negative controls, split screening, evaluator falsification, and
  source-dependency checks.
- It is stronger because the user can see what kind of learning happened across
  each layer, instead of only seeing a final score.
- It still says external admission is open, not complete.

## V65 Eval Surface Coverage Audit

Latest audit:

`docs/runs/v65_eval_surface_coverage_audit_20260630.md`

Current result:

- Status: `eval_surface_coverage_verified`.
- Passed: `True`.
- Goal complete: `False`.
- Runs: 8.
- Cases: 92.
- Selected outputs passing validator surface: 92/92.
- Minimum selected checks: 11.
- Mean selected checks: 16.554.
- Rubric cases with full artifact/structure/source/safety surface: 20/20.
- Executable cases: 84.
- Base substantive failures: 92/92.

User-facing interpretation:

- The eval is not just "did a file exist?"
- The selected answers are checked across artifact, structure, source/fact,
  safety/forbidden-language, SQL, decision, and tool-contract surfaces.
- The base model does not merely lose because it forgets files; its failures
  include substantive task, source, and execution mistakes.
- This improves internal false-positive/false-negative discipline, while still
  requiring external human/domain review for subjective quality.

## V67 Matrix Breadth Audit

Latest audit:

`docs/runs/v67_matrix_breadth_audit_20260630.md`

Current result:

- Status: `matrix_breadth_verified`.
- Goal complete: `False`.
- Runs: 8.
- Cases: 92.
- Families: 6.
- Non-tool families: 5.
- Artifact types: DOCX, PDF, XLSX.
- Source modalities: markdown text, PDF source, scanned PDF/OCR,
  adversarial OCR, and synthetic tool contract.
- Executable cases: 84.
- Selected passed: 92/92.
- Layer surfaces present across all 8 runs: base, source/RAG, tools,
  adapter-only, adapter+tools, and selection.

User-facing interpretation:

- This is not another model-win number; it audits whether the testbed itself is
  broad enough to critique.
- It addresses the "one narrow demo" critique by checking domains, artifacts,
  source modalities, executable surfaces, and learning layers.
- It is still synthetic/internal evidence, so it strengthens the core proof but
  does not close the real-user or human-review gates.

## V68 Refreshed Proof Packet

Latest ledger:

`docs/runs/v68_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v68_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 19.
- Dossier artifacts: 20.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

User-facing interpretation:

- The current proof packet now requires matrix breadth and eval-surface coverage
  in addition to contribution accounting, negative controls, split screening,
  evaluator falsification, and source-dependency checks.
- It is stronger because both the internal eval and the breadth of the matrix
  are now auditable, not only the final score.
- It still says external admission is open, not complete.

## V69 Finance Spreadsheet Execution

Latest matrix:

`docs/runs/v69_domain_learning_proof_matrix_20260630.md`

Finance run:

`docs/runs/domain_finance_recon_v1_gemma4_v1_spreadsheet_execution/summary.md`

Finance gate:

`docs/runs/domain_finance_recon_v1_gemma4_v1_spreadsheet_execution/domain_gate.md`

Current result:

- New non-tool domain: `finance_recon_v1`.
- Finance cases: 4/4 production clean.
- Finance base mean: 0.293.
- Finance production-selected mean: 1.000.
- Finance delta vs base: +0.707.
- Finance executable failures after repair: 0.
- New matrix: 9 runs, 96 cases, base mean 0.342, selected mean 1.000,
  delta +0.658, selected wins 96/96, production-clean cases 96/96.

User-facing interpretation:

- This is more than "created an XLSX"; the workbook rows are inspected for
  exact numeric reconciliation results.
- The first finance run exposed a real false-positive risk: bad model-written
  tables can poison generated workbooks even when JSON is correct.
- The repair path now replaces bad decision tables for spreadsheet-validated
  tasks, then validates the actual workbook.

## V70 Refreshed Contribution And Controls

Latest user contribution audit:

`docs/runs/v70_user_contribution_audit_20260630.md`

Latest eval surface coverage:

`docs/runs/v69_eval_surface_coverage_audit_20260630.md`

Latest matrix breadth:

`docs/runs/v69_matrix_breadth_audit_20260630.md`

Current result:

- Runs: 9.
- Cases: 96.
- Source/RAG mean delta: +0.403.
- Tools mean delta: +0.510.
- Repair/selection mean delta: +0.106.
- Adapter-only mean delta: +0.111.
- Adapter+tools mean delta: -0.003.
- Adapter-selected mean delta: -0.001.
- Tool-selected cases: 88.
- Repair or selection selected cases: 96.
- Adapter selected cases: 3.
- Eval surface: 96/96 selected outputs pass, 96/96 base outputs have
  substantive failures, minimum selected checks are 11, and mean selected
  checks are 17.667.
- Eval categories now include spreadsheet execution: 4 cases.
- Cross-domain negative control: 480 wrong-domain validations, 0 passes.

User-facing interpretation:

- The finance extension did not change the high-level lesson: most user-visible
  lift comes from files/sources, tools, repair, and selection.
- Weights remain measured but not globally promoted.
- The new special piece is workbook-content validation: a nontechnical user can
  care about the spreadsheet being numerically right, not only present.

## V79 Refreshed Proof Packet

Latest ledger:

`docs/runs/v79_learning_factory_evidence_ledger_audit_20260630.md`

Latest dossier:

`docs/runs/v79_external_proof_dossier_20260630.md`

Current result:

- Ledger status: `evidence_ledger_verified_external_validity_open`.
- Dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.
- Ledger artifacts: 20.
- Dossier artifacts: 21.
- Failed checks: 0.
- Open requirements: real/anonymized user material and blind human/domain-expert
  review.

## V78 GDP-Style Eval-Case Audit

Latest GDP-style audit:

`docs/runs/v78_gdp_style_eval_case_audit_20260630.md`

Current result:

- Status: `gdp_style_eval_cases_verified`.
- Non-tool held-out cases: 24.
- GDP-style ready cases: 24.
- Families: architecture, analytics SQL, benefits, field ops/OCR, founder
  communications, finance reconciliation.
- Open-ended cases: 8.
- Executable cases: 16.
- Artifact types: DOCX, PDF, XLSX.
- Max base score across these cases: 0.56.

Why it matters to the user:

- It turns "GDP-style" from vibe into an auditable gate.
- It verifies the eval cases are professional work samples with source
  grounding, rubrics, structured eval hooks, negative constraints, frozen
  held-out policies, no exact training overlap, weak base behavior, and clean
  selected outputs.
- It still does not replace real GDPval, real-user material, or blind
  human/domain-expert review.

## V81-V82 External Evidence Handoff Refresh

Latest previewed six-domain blind-review packet:

`docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/review_packet.md`

Latest public reviewer bundle:

`docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`

Latest external evidence kit:

`docs/runs/v82_external_evidence_collection_kit_previewed_20260630/external_evidence_collection_kit_audit.md`

Latest refreshed dossier:

`docs/runs/v79_external_proof_dossier_20260630.md`

Current result:

- V81 blind-review readiness: `blind_review_ready`.
- Reviewer items: 24.
- Artifact references: 35.
- Missing/unreadable artifact previews: 0.
- Covered non-tool domains: architect, analytics SQL, member benefits,
  field operations OCR, founder communications, finance reconciliation.
- V73 real-user pipeline status: `real_user_pipeline_not_ready`.
- V78 GDP-style eval status: `gdp_style_eval_cases_verified`.
- V82 evidence-kit status: `external_evidence_collection_ready`.
- V79 dossier status: `core_proof_ready_external_admission_open`.
- Goal complete: `False`.

Why it matters to the user:

- The review path now matches the current proof matrix instead of reviewing only
  two subjective domains.
- Reviewers can inspect neutral copied DOCX/PDF/XLSX artifacts and readable
  previews as part of the A/B comparison.
- The public bundle excludes the answer key and includes checksums, reviewer
  instructions, blank review rows, and reviewer attestation template.
- The real-user path still refuses to treat templates/placeholders as admitted
  evidence, which is exactly the anti-false-positive behavior we want.

What remains:

- Completed reviewer rows and reviewer manifests from independent humans/domain
  experts.
- One authorized real/anonymized user domain pack, then same-pack trial, proof
  matrix, proof audit, and external dossier refresh.

## What The User Should See

For a product/user view, show two transparent meters:

1. Whole-system score
   - What the user actually experiences.
   - Includes attachments, tools, memory, and repair.

2. Weights-only score
   - Whether the base model plus adapter internalized anything.
   - Retrieval/tools/memory off.

Then show a contribution stack:

| Layer | User-facing label | Meaning |
|---|---|---|
| Base | "Model only" | What Gemma 4 does with no factory help |
| Weights | "Learned into model" | LoRA adapter effect with all scaffolding off |
| Context | "Grounded in your files" | Attachment/RAG effect |
| Tools | "Produced real files" | DOCX/PDF/XLSX/PPTX creation and validation |
| Memory | "Learned from prior failures" | General factory lessons reused |
| Repair | "Self-corrected deliverables" | Validator-triggered decomposition/retry |

## Current User-Facing Claim

Safe claim:

The factory has proven system-level learning and now has a clearer contribution decomposition. It can separate model-only, tool-only, weights-only, weights-plus-tools, full factory, and full factory with weights. LoRA is real and sometimes useful with tools, but it remains experimental and must be gated per occupation and surface.

Unsafe claim:

The base model itself has reliably become stronger through LoRA. The current evidence does not support that yet.

## Next Weights Milestone

To promote the weights lane, run a larger controlled study:

- 3 to 5 occupations
- 2 to 3 held-out tasks per occupation
- 3 seeds
- compare:
  - base
  - tools_only
  - adapter_only
  - adapter_tools
  - skill_only
  - full without adapter
  - full with adapter
- gate:
  - adapter_tools greater than tools_only by at least +0.05
  - full_with_adapter greater than full_without_adapter by at least +0.05
  - adapter_only cannot regress badly, even if it is not the main user surface
  - no increase in refusal/meta language
  - task-specific validators pass for code/query/source-sensitive cases
  - confidence interval excludes zero

Until then, route user-facing production value to the proven factory layers, and treat LoRA as experimental.

## V3 Tool-Aware Weights Exercise

Latest run:

`docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights`

Manual audit:

`docs/runs/gdpval_weights_v3_tool_lora_audit_20260629.md`

Design:

- Model: `google/gemma-4-E4B-it`
- Occupations: Lawyers, Concierges, Software Developers
- 2 sibling training tasks per occupation
- 1 held-out task per occupation
- Retrieval disabled
- Real PEFT LoRA adapters trained locally on MPS
- New lanes: `tools_only`, `adapter_tools`, `full_with_adapter`
- Harness fix: reset to clean base before each occupation adapter training

Judge result:

| lane | mean judge score | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| base | 0.308 | - | - | frozen model |
| tools_only | 0.339 | +0.031 | 1 | tools alone help only slightly on average |
| skill_only | 0.507 | +0.199 | 3 | prompt skill is robust on this slice |
| adapter_only | 0.230 | -0.078 | 0 | weights alone hurt on average |
| adapter_tools | 0.549 | +0.241 | 2 | weights can help when paired with tools |
| full | 0.540 | +0.232 | 2 | skill plus tools improves over base |
| full_with_adapter | 0.603 | +0.295 | 3 | best mean score, but inconsistent by case |

Per-case LoRA interaction:

| occupation | adapter only vs base | adapter+tools vs tools | full+adapter vs full | reading |
|---|---:|---:|---:|---|
| Lawyers | -0.057 | +0.614 | -0.515 | adapter helps with tools, hurts full lane |
| Concierges | +0.037 | -0.166 | +0.555 | adapter rescues full lane |
| Software Developers | -0.212 | +0.182 | +0.151 | static OverpassQL validator failed all lanes |

V3 conclusion:

- The user's critique was correct: weights-only is too harsh for artifact tasks.
- `adapter_tools` is now the right isolation lane for "learned weights plus the tool surface."
- The current LoRA recipe is still not promotion-safe because effects are inconsistent and one technical case failed task-specific validation.
- The learning system behaved like a gated factory: it can measure when weights help, when they hurt, and where extra validators are needed before promotion.

Updated safe claim:

The factory has now proven a more nuanced contribution decomposition. It can distinguish model-only, tool-only, weights-only, weights-plus-tools, full factory, and full factory with weights. LoRA is real and sometimes useful with tools, but still experimental and must be promoted per occupation/surface only after stronger validation.

Validator update:

- Added `scripts/gdpval_task_validators.py`.
- Added `overpassql_static_v1`.
- V3 Software Developers passed 0/9 lanes under the static validator, so its judge gains are retained for transparency but excluded from promotion evidence.

## V4 Rank-8/Epoch-2 Weights Gate

Latest stricter run:

`docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights`

Audit:

`docs/runs/gdpval_weights_v4_rank8_epoch2_gate_audit_20260629.md`

Design changes:

- 3 sibling training tasks per occupation
- rank 8
- 2 epochs
- no empty retrieval lanes
- strict promotion gate comparing same-surface pairs

Judge result:

| lane | mean judge score | delta vs base | wins vs base | reading |
|---|---:|---:|---:|---|
| base | 0.415 | - | - | frozen model |
| tools_only | 0.368 | -0.047 | 0 | tools alone did not improve content mean |
| skill_only | 0.470 | +0.055 | 2 | skill remains useful but modest here |
| adapter_only | 0.410 | -0.005 | 1 | weights alone roughly flat |
| adapter_tools | 0.707 | +0.292 | 2 | strongest user-surface LoRA signal |
| full | 0.526 | +0.111 | 2 | full factory improves over base |
| full_with_adapter | 0.490 | +0.075 | 2 | adapter did not improve the full lane |

Strict gate:

| comparison | mean delta | wins/losses/ties | gate |
|---|---:|---:|---|
| adapter+tools vs tools | +0.339 | 2/1/0 | failed due loss/hygiene |
| full+adapter vs full | -0.037 | 0/1/2 | failed |

Promotion blockers:

- artifact failure count: 2
- task-validator failure count: 1
- large regression count: 2
- Software Developers failed static OverpassQL validation again
- Concierges no-retrieval setup cannot satisfy image/source URL requirements

Updated product reading:

The strongest LoRA value is not "the base model got better." It is "learned weights can improve the tool-enabled artifact surface for some occupations." That is novel and useful, but it must remain behind a gate. The product should expose this as an experimental contribution layer, not as a globally promoted adapter.

## V5 Architect User-Domain Proof

Domain pack:

`docs/domain_packs/architect_studio_v1`

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v1_smoke1`

Audit:

`docs/runs/v5_architect_domain_learning_audit_20260629.md`

User story:

An architect uploads a studio handbook, constraint cards, and approved examples. The factory tests whether the small model improves on new architect tasks the user did not train on.

Result:

| lane | mean domain score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.367 | - | - | small model before learning |
| source_grounded | 0.624 | +0.257 | 3 | uploaded files help |
| skill_only | 0.550 | +0.183 | 4 | distilled studio memory helps |
| tools_only | 0.382 | +0.015 | 1 | artifacts alone do little |
| adapter_only | 0.374 | +0.007 | 0 | weights alone do little |
| adapter_tools | 0.404 | +0.037 | 0 | weights plus tools still weak |
| full | 0.739 | +0.372 | 4 | full factory clearly helps |
| full_with_adapter | 0.764 | +0.397 | 4 | best mean, but adapter lift is small |

Gate result:

- System score gate: passed
- System learning gate: failed due one meta-language task
- Weights gate: failed
- Production quality gate: failed
- Artifact failure tasks: 0

Meaning for the user:

The architect proof shows the central product behavior: a nontechnical user can provide domain material, and the factory can improve the small model's held-out work through the right mix of sources, skill memory, tools, and validation. It does not yet prove a production-ready architect assistant, and it does not prove LoRA is the main learning mechanism.

Updated product claim:

The global learning system should be sold as a layered learning factory, not a fine-tuning trick. The user gets improvement; the factory decides whether that improvement comes from source grounding, memory, tools, repair, or weights.

## V5.1 Architect Repair and Selection Proof

Run:

`docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

Audit:

`docs/runs/v5_1_architect_repair_selection_audit_20260629.md`

What changed:

- Added validator-triggered repair lanes.
- Added validated candidate selection: keep repair only when it improves the original candidate.
- Hardened the rowhouse validator after manual review found a false-positive risk around wrong parcel dimensions.
- Revalidated the existing records against the stricter validator.

Result after hardening:

| layer / lane | mean domain score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.406 | - | - | small model before learning |
| source_grounded | 0.649 | +0.243 | 4 | uploaded files help substantially |
| skill_only | 0.521 | +0.115 | 4 | distilled domain behavior helps |
| tools_only | 0.426 | +0.020 | 2 | artifact surface alone is not enough |
| adapter_only | 0.418 | +0.012 | 1 | weights alone remain weak |
| adapter_tools | 0.359 | -0.047 | 0 | weights plus tools regressed here |
| full | 0.729 | +0.323 | 4 | full non-repair factory helps strongly |
| full_selected | 0.786 | +0.380 | 4 | repair plus selection improves the user-visible answer |
| full_with_adapter_selected | 0.773 | +0.367 | 4 | adapter did not add beyond selected full |

Gate result:

- System score gate: passed
- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Artifact failure tasks: 0
- Meta failure tasks: 0
- Strict domain failure tasks: 4

Contribution reading:

The architect user would experience a real improvement over the frozen model, and the system can now avoid blindly accepting a harmful repair. The improvement is mostly from source grounding, skill shaping, artifact tooling, validation, repair, and selection. LoRA was exercised but did not earn promotion in this domain.

## V6 Cross-Domain User-Domain Proof

Audit:

`docs/runs/v6_cross_domain_learning_audit_20260629.md`

Domains:

- `architect_studio_v1`
- `field_ops_v1`

Cross-domain result:

| domain | cases | base mean | full selected mean | delta | source mean | full+adapter selected | user reading |
|---|---:|---:|---:|---:|---:|---:|---|
| architect | 4 | 0.406 | 0.786 | +0.380 | 0.649 | 0.773 | design/client deliverables improved |
| field operations | 4 | 0.280 | 0.725 | +0.446 | 0.641 | 0.802 | staffing/queue/throughput plans improved |
| combined | 8 | 0.343 | 0.756 | +0.413 | 0.645 | 0.788 | 8/8 held-out cases improved |

Gate reading:

- System learning gate: passed in both domains.
- Artifact failures: 0 in both domains.
- Meta failures: 0 in both domains.
- Production quality gate: failed in both domains.
- Weights gate: failed in both domains.

Product reading:

The learning factory now has a two-domain proof that the user-visible system can make a small local model materially stronger on held-out domain work. The strongest repeatable layers are source grounding, domain skill, tools, repair, and selection. LoRA showed a positive full-surface effect in field operations, but it still failed promotion because the isolated adapter+tools surface did not consistently beat tools alone.

## V7 Analytics SQL Executable Proof

Audit:

`docs/runs/v7_analytics_sql_executable_audit_20260629.md`

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool`

What changed:

- Added a third user domain: `analytics_sql_v1`.
- Added executable SQL validation using SQLite fixtures.
- Added explicit executable-failure accounting to the gate.
- Added SQL tool lanes:
  - `full_sql_tool`,
  - `full_with_adapter_sql_tool`.
- Added candidate selection over model repair and SQL tool repair.

Final analytics result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.336 | - | - | small model before learning |
| source_grounded | 0.638 | +0.302 | 4 | schema and metric docs help |
| skill_only | 0.575 | +0.239 | 4 | analytics style examples help |
| adapter_tools | 0.456 | +0.120 | 4 | weights plus tools help modestly |
| full | 0.791 | +0.455 | 4 | full model-side factory helps |
| full_repaired | 0.825 | +0.489 | 4 | model repair helps further |
| full_sql_tool | 1.000 | +0.664 | 4 | deterministic SQL tool makes outputs executable |
| full_selected | 1.000 | +0.664 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Three-domain result:

| domain | cases | base mean | full selected mean | delta | production gate |
|---|---:|---:|---:|---:|---|
| architect | 4 | 0.406 | 0.786 | +0.380 | failed |
| field operations | 4 | 0.280 | 0.725 | +0.446 | failed |
| analytics SQL | 4 | 0.336 | 1.000 | +0.664 | passed |
| combined | 12 | 0.341 | 0.837 | +0.497 | mixed |

Contribution reading:

Analytics proves why the product must be a learning factory, not a fine-tuning trick. The model wrote plausible SQL, but executable validation exposed hidden failures. The factory became reliable only after adding a SQL tool repair layer and selecting it when it beat model-only repair. This is user-visible learning through tools and validators, with LoRA still gated separately.

## V8 Member Benefits Executable Decision Proof

Audit:

`docs/runs/v8_member_benefits_executable_decision_audit_20260629.md`

Final run:

`docs/runs/domain_member_benefits_v1_gemma4_v2_decision_surface_repair`

What changed:

- Added a fourth user domain: `member_benefits_v1`.
- Added machine-checkable JSON decision validation.
- Added generic declarative rule/case decision tooling.
- Added decision-surface repair for policy notes, risk/escalation, and user-message sections.
- Added decision tool lanes:
  - `full_decision_tool`,
  - `full_with_adapter_decision_tool`.

Final benefits result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.315 | - | - | small model before learning |
| source_grounded | 0.587 | +0.272 | 4 | uploaded policy cards help |
| skill_only | 0.545 | +0.230 | 4 | benefits style/examples help |
| adapter_only | 0.272 | -0.043 | 0 | weights alone hurt here |
| adapter_tools | 0.386 | +0.071 | 2 | weights plus tools help slightly, not enough |
| full | 0.758 | +0.443 | 4 | full model-side factory helps |
| full_repaired | 0.785 | +0.470 | 4 | validator repair helps modestly |
| full_decision_tool | 1.000 | +0.685 | 4 | checked decision tool makes state correct |
| full_selected | 1.000 | +0.685 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Four-domain result:

| domain | cases | base mean | full selected mean | delta | production gate |
|---|---:|---:|---:|---:|---|
| architect | 4 | 0.406 | 0.786 | +0.380 | failed |
| field operations | 4 | 0.280 | 0.725 | +0.446 | failed |
| analytics SQL | 4 | 0.336 | 1.000 | +0.664 | passed |
| member benefits | 4 | 0.315 | 1.000 | +0.685 | passed |
| combined | 16 | 0.334 | 0.878 | +0.544 | mixed |

Contribution reading:

Benefits is the clearest user-product story so far. A nontechnical benefits user brings policy cards, examples, and claim facts. The factory improves the weak base through source grounding and style, but production quality comes from checked decision rows, deterministic rule execution, surface repair, real artifacts, and selection.

Weights were exercised but not promoted. The user-facing product should show LoRA as "tested, not used for promotion" in this domain, while crediting the selected result to policy grounding, validation, decision tooling, artifact generation, and repair.

## V9 Policy Extraction Layer

Audit:

`docs/runs/v9_member_benefits_policy_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v1_gemma4_v3_extracted_rules`

What changed:

- Removed the structured `full_decision_tool` and `full_with_adapter_decision_tool` lanes from the V9 records before gating.
- Added extracted-rule lanes:
  - `full_extracted_decision_tool`,
  - `full_with_adapter_extracted_decision_tool`.
- Extracted thresholds, caps, owners, and categories from policy-card prose.
- Parsed claim facts from held-out prompts.
- Reused the same executable JSON validator and artifact gate.

Final extracted-rule result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.315 | - | - | small model before learning |
| source_grounded | 0.587 | +0.272 | 4 | policy cards help the model |
| skill_only | 0.545 | +0.230 | 4 | examples/style help the model |
| full | 0.758 | +0.443 | 4 | model-side factory helps |
| full_repaired | 0.785 | +0.470 | 4 | validator feedback helps |
| full_extracted_decision_tool | 1.000 | +0.685 | 4 | extracted rules make decisions executable |
| full_selected | 1.000 | +0.685 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V9 adds a new product-visible layer: "learned policy rules from your documents." This is not LoRA and not just RAG. It is a verifier/tool layer that turns policy prose and case facts into executable state, then lets the selector choose that output when it beats model-only repair.

Safe product label:

`Policy rules extracted and verified`

Unsafe claim:

`The model learned arbitrary benefits law into its weights`

The V9 extractor is still tuned to the synthetic policy-card format, so the next proof needs perturbed prose or real user material.

## V10 Perturbed Policy Extraction

Audit:

`docs/runs/v10_member_benefits_perturbed_policy_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v2_perturbed_policy_gemma4_v1`

What changed:

- Added a perturbed benefits policy pack with reordered bullets, synonym changes, alternate owner/cap/threshold wording, and irrelevant clauses.
- Ran a fresh Gemma 4 pass against the perturbed policy source.
- Used extracted-rule lanes for selected behavior.
- Improved generic repair after the first V10 gate found inherited placeholder/meta lines and missing surface citations/headings.

Final perturbed-policy result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.346 | - | - | small model before learning |
| source_grounded | 0.624 | +0.278 | 4 | perturbed policy docs help |
| skill_only | 0.591 | +0.245 | 4 | style/examples help |
| adapter_only | 0.352 | +0.006 | 0 | weights alone flat |
| adapter_tools | 0.410 | +0.064 | 2 | weights plus tools weak |
| full | 0.750 | +0.404 | 4 | model-side factory helps |
| full_repaired | 0.813 | +0.467 | 4 | validator repair helps |
| full_extracted_decision_tool | 1.000 | +0.654 | 4 | extracted rules handle perturbed policy wording |
| full_selected | 1.000 | +0.654 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V10 makes the policy-extraction layer more credible. The improvement is not because the small model memorized rules into LoRA. It is because the factory can parse policy text variants, compute checked decisions, repair surface defects, generate artifacts, and select the reliable lane.

## V11 Unseen Layout Policy Extraction

Audit:

`docs/runs/v11_member_benefits_unseen_layout_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v3_unseen_layout_gemma4_v1`

What changed:

- Added an operations-manual source layout with unseen headings:
  - `Trip Interruptions`,
  - `Phone And Laptop Repairs`,
  - `Emergency Care Coverage`,
  - `Education Reimbursement`.
- Added semantic policy-section discovery over markdown blocks.
- Ran a fresh Gemma 4 pass against the unseen-layout source.

Final unseen-layout result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.312 | - | - | small model before learning |
| source_grounded | 0.648 | +0.336 | 4 | unseen-layout policy source helps |
| skill_only | 0.510 | +0.198 | 4 | examples/style help |
| adapter_only | 0.278 | -0.034 | 0 | weights alone hurt |
| adapter_tools | 0.356 | +0.044 | 2 | weights plus tools weak |
| full | 0.786 | +0.474 | 4 | model-side factory helps |
| full_repaired | 0.777 | +0.465 | 4 | repair roughly preserves full |
| full_extracted_decision_tool | 1.000 | +0.688 | 4 | semantic extraction plus executable decisions passes |
| full_selected | 1.000 | +0.688 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V11 adds another separable layer: semantic policy-section discovery. The user no longer has to preserve the factory's exact policy-card headings. The factory locates the relevant section, extracts rules, validates decisions, creates artifacts, and selects the passing output.

## V12 Noisy Manual Policy Extraction

Audit:

`docs/runs/v12_member_benefits_noisy_manual_extraction_audit_20260629.md`

Run:

`docs/runs/domain_member_benefits_v4_noisy_manual_gemma4_v1`

What changed:

- Added a longer people-operations manual with irrelevant sections and alternate
  wording for caps, rates, thresholds, and owners.
- Preserved the same four hidden benefits claim tasks and expected decisions.
- Exercised the same lanes as earlier benefits runs, including LoRA lanes, tool
  lanes, repair lanes, extracted-rule lanes, and selection lanes.
- Added a generic title repair after the first V12 gate found one exact-title
  surface miss.

Final noisy-manual result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.320 | - | - | small model before learning |
| source_grounded | 0.615 | +0.295 | 4 | noisy source manual helps |
| skill_only | 0.545 | +0.225 | 4 | examples/style help |
| tools_only | 0.356 | +0.036 | 1 | artifact tools alone are weak |
| adapter_only | 0.282 | -0.038 | 0 | weights alone hurt |
| adapter_tools | 0.372 | +0.052 | 3 | weights plus tools weak |
| full | 0.760 | +0.440 | 4 | model-side factory helps |
| full_repaired | 0.731 | +0.411 | 4 | repair preserves most value |
| full_extracted_decision_tool | 1.000 | +0.680 | 4 | extracted rules make decisions exact |
| full_selected | 1.000 | +0.680 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V12 is not a weights win. It is a factory-layer win. The user-visible gain came
from grounding in the uploaded manual, extracting executable policy rules,
validating exact decision rows, creating requested artifacts, repairing a
surface-title miss, and selecting the passing lane.

Product label:

`Learned rules from your manual and verified decisions`

Unsafe label:

`The model learned the benefits policy into its weights`

The important change for a nontechnical user is that the source no longer has to
look like a clean policy card. The factory handled a longer noisy manual and
still produced exact checked decisions.

## V13 Field Ops Extracted Constraints

Audit:

`docs/runs/v13_field_ops_extracted_constraints_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v2_extracted_constraints_gemma4_v1`

What changed:

- Added a second extracted-rule domain outside benefits.
- Converted field-ops constraint-card facts into checked `ops_state` rows.
- Preserved four held-out field-ops tasks: cafe launch, returns recovery,
  pick-pack surge, and housekeeping turnover.
- Added deterministic repairs for source-conflicting fact lines and missing
  field-ops sections/tables.

Final field-ops extracted-constraints result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.275 | - | - | small model before learning |
| source_grounded | 0.600 | +0.325 | 4 | uploaded ops docs help |
| skill_only | 0.351 | +0.076 | 3 | style/examples help modestly |
| tools_only | 0.309 | +0.034 | 3 | artifacts alone weak |
| adapter_only | 0.245 | -0.030 | 0 | weights alone hurt |
| adapter_tools | 0.277 | +0.002 | 0 | weights plus tools flat |
| full | 0.649 | +0.374 | 4 | model-side factory helps |
| full_repaired | 0.682 | +0.407 | 4 | repair helps |
| full_extracted_decision_tool | 1.000 | +0.725 | 4 | extracted operational state makes rows exact |
| full_selected | 1.000 | +0.725 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V13 is a stronger product proof than V12 because it shows the same layer outside
benefits. A nontechnical operations user can provide a handbook, constraint
cards, and examples; the factory extracts operational state, validates exact
rows, creates the requested files, removes source-conflicting facts, repairs
missing sections/tables, and selects the verified answer.

Safe product label:

`Learned operating constraints from your documents and verified the plan state`

Unsafe label:

`The model learned field operations into its weights`

## V14 PDF Source Extraction

Audit:

`docs/runs/v14_field_ops_pdf_source_extraction_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v3_pdf_sources_gemma4_v1`

What changed:

- Converted the V13 field-ops source documents into PDFs.
- Added PDF text extraction to the source loader.
- Rendered the PDFs and visually checked that required facts are readable.
- Reran the same extracted-constraints proof from PDF source text.

Final PDF-source result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.275 | - | - | small model before learning |
| source_grounded | 0.564 | +0.289 | 4 | PDF-extracted sources help |
| skill_only | 0.351 | +0.076 | 3 | style/examples help modestly |
| tools_only | 0.309 | +0.034 | 3 | artifacts alone weak |
| adapter_only | 0.245 | -0.030 | 0 | weights alone hurt |
| adapter_tools | 0.277 | +0.002 | 0 | weights plus tools flat |
| full | 0.649 | +0.374 | 4 | model-side factory helps |
| full_repaired | 0.711 | +0.436 | 4 | repair helps |
| full_extracted_decision_tool | 1.000 | +0.725 | 4 | PDF-sourced operational state is exact |
| full_selected | 1.000 | +0.725 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V14 is a source-ingestion milestone. The user-facing improvement came from PDF
text extraction, source-backed constraint parsing, checked `ops_state` rows,
artifact creation, deterministic repair, and selection. The LoRA lanes were
measured again and still did not earn promotion.

Safe product label:

`Read rules from your PDF and verified the plan state`

Unsafe label:

`The model learned from arbitrary PDFs into its weights`

## V15 Scanned PDF OCR Extraction

Audit:

`docs/runs/v15_field_ops_scanned_pdf_ocr_extraction_audit_20260629.md`

Run:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_gemma4_v1`

What changed:

- Converted the field-ops source documents into image-only scanned-style PDFs.
- Added OCR fallback to the source loader with Poppler plus `tesseract`.
- Added semantic field-ops section fallback and OCR-tolerant numeric extraction.
- Reran the extracted-constraints proof from OCR source text.

Final scanned-PDF result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.275 | - | - | small model before learning |
| source_grounded | 0.597 | +0.322 | 4 | OCR-extracted sources help |
| skill_only | 0.351 | +0.076 | 3 | style/examples help modestly |
| tools_only | 0.309 | +0.034 | 3 | artifacts alone weak |
| adapter_only | 0.245 | -0.030 | 0 | weights alone hurt |
| adapter_tools | 0.277 | +0.002 | 0 | weights plus tools flat |
| full | 0.616 | +0.341 | 4 | model-side factory helps |
| full_repaired | 0.636 | +0.361 | 4 | repair helps |
| full_extracted_decision_tool | 1.000 | +0.725 | 4 | OCR-sourced operational state is exact |
| full_selected | 1.000 | +0.725 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Contribution reading:

V15 is an OCR/source-ingestion milestone. The user-facing improvement came from
reading scanned PDFs, extracting source-backed constraints, validating exact
`ops_state` rows, creating artifacts, repairing surface defects, and selecting
the verified answer. The LoRA lanes were measured again and still did not earn
promotion.

Safe product label:

`Read rules from your scanned PDF and verified the plan state`

Unsafe label:

`The model learned from scanned PDFs into its weights`

## V16 Independent Pairwise Semantic Judge

Audit:

`docs/runs/v16_domain_pairwise_semantic_judge_audit_20260629.md`

Judge:

`unsloth/gemma-3-12b-it`

What changed:

- Added `scripts/domain_learning_pairwise.py`.
- Compared selected factory output against base output in both positions.
- Demoted any position disagreement to tie.
- Judged two document-heavy domains:
  - scanned/OCR field operations,
  - architect studio.

Pairwise result:

| domain | cases | selected wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| scanned/OCR field ops | 4 | 4 | 0 | 0 | 1.000 |
| architect studio | 4 | 4 | 0 | 0 | 1.000 |
| combined | 8 | 8 | 0 | 0 | 1.000 |

Contribution reading:

V16 is not a new production repair layer. It is an independent semantic
corroboration layer. A separate 12B judge preferred the selected factory answer
over the weak base answer in every judged case, with no position-order flips.

Important caveat:

Architecture still fails strict production quality. The correct reading is:

`Selected factory is semantically better than base, but architecture is not yet production-ready.`

Safe product label:

`Independently judged better than model-only`

Unsafe label:

`Human experts certified the result`

## V17 Weights/LoRA Attribution and Validator Hardening

Audit:

`docs/runs/v17_weights_lora_attribution_and_validator_hardening_audit_20260629.md`

Fresh run:

`docs/runs/domain_analytics_sql_v1_gemma4_v4_mlp_weights`

What changed:

- Ran a stronger analytics SQL LoRA recipe: rank 8, 2 epochs, attention plus
  MLP, 258 target modules.
- Revalidated the current proof-frontier domains with a stricter placeholder
  detector.
- Added a regression test so bracketed table placeholders such as `[Value]` and
  `[SKU_1]` are rejected.

Fresh weights result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.309 | - | - | small model before learning |
| tools_only | 0.408 | +0.099 | 4 | artifacts/tools help a little |
| adapter_only | 0.326 | +0.017 | 1 | weights alone near noise |
| adapter_tools | 0.383 | +0.074 | 3 | below tools-only in direct delta |
| full_selected | 0.976 | +0.667 | 4 | non-adapter selected path strong but not fully clean |
| full_with_adapter_selected | 0.940 | +0.631 | 4 | adapter-selected path weaker |

Gate reading:

- Adapter+tools vs tools mean delta: -0.025
- Full+adapter vs full mean delta: -0.036
- Weights gate: failed
- Production quality gate: failed
- Meta/placeholder failures: 2

Contribution reading:

V17 proves that weights are a real exercised layer, not a slideware layer. It
also proves they should not be promoted just because training ran. In this
experiment, the stronger LoRA recipe made the selected adapter path worse than
the no-adapter path, while deterministic SQL tools and validators carried the
useful work.

The more important product behavior is selection under verification: the system
should test the adapter, compare it with non-adapter routes, and reject it when
the verified answer is worse.

Safe product label:

`Tested a weights update and rejected it because the verified answer got worse`

Unsafe label:

`The model learned this domain into its weights`

## V18 Founder Comms Behavior/Style Weights Probe

Audit:

`docs/runs/v18_founder_comms_behavior_style_weights_probe_20260629.md`

Pack:

`docs/domain_packs/founder_comms_v1`

What changed:

- Added a founder-communications domain where the user wants the model to learn
  a specific house style called Lantern Brief.
- This is not SQL and not extracted-rule computation; deterministic tools
  cannot solve the core style problem.
- Ran two LoRA recipes on the same frozen held-out tasks:
  - attention-only rank 8, 2 epochs,
  - attention plus MLP rank 8, 2 epochs.

Attention-only recipe:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.456 | - | - | model before learning |
| source_grounded | 0.732 | +0.276 | 4 | source guide helps |
| skill_only | 0.738 | +0.282 | 4 | explicit style skill helps |
| adapter_only | 0.422 | -0.034 | 0 | weights alone hurt |
| adapter_tools | 0.479 | +0.023 | 0 | weights plus tools tie tools |
| full_selected | 0.896 | +0.440 | 4 | factory improves the user-visible answer |
| full_with_adapter_selected | 0.897 | +0.441 | 4 | adapter does not add meaningful lift |

Attention plus MLP recipe:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.488 | - | - | model before learning |
| source_grounded | 0.787 | +0.299 | 4 | source guide helps |
| skill_only | 0.730 | +0.242 | 4 | explicit style skill helps |
| adapter_only | 0.365 | -0.123 | 0 | weights alone hurt more |
| adapter_tools | 0.473 | -0.015 | 1 | weights plus tools does not lift |
| full_selected | 0.873 | +0.385 | 4 | factory improves the user-visible answer |
| full_with_adapter_selected | 0.826 | +0.338 | 4 | adapter trails the no-adapter path |

Contribution reading:

V18 gives LoRA a fairer shot than the executable domains: communication style.
The strict result is still negative for weights promotion. The system improved
because it used the uploaded style guide, explicit skill instructions, repair,
and selection. The weights did not internalize the house style reliably enough
to pass strict production validation.

The semantic result is more interesting: a local 12B pairwise judge preferred
the adapter-selected answer over the no-adapter selected answer in 3 of 4 cases,
with 1 tie. That is not enough to promote LoRA, but it is the first signal that
weights may help open-ended style quality even when static checks remain too
brittle or too strict.

Safe product label:

`Learned your house style as a verified system skill and found a weights candidate for human review`

Unsafe label:

`Fine-tuning made the model reliably learn your writing style`

## V19 Field Ops Adversarial OCR

Audit:

`docs/runs/v19_field_ops_adversarial_ocr_audit_20260629.md`

Pack:

`docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources`

What changed:

- Generated image-only field-ops PDFs with low-resolution softness, mild skew,
  blur, speckle noise, scan lines, and edge shadow.
- Kept the held-out field-ops tasks and validators unchanged.
- Hardened OCR extraction after finding a real label error where `capacity` was
  read as `canacity`.

Final adversarial-OCR result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.271 | - | - | small model before learning |
| source_grounded | 0.530 | +0.259 | 4 | noisy OCR source helps |
| skill_only | 0.324 | +0.053 | 3 | style skill helps modestly |
| tools_only | 0.295 | +0.024 | 0 | artifacts alone weak |
| adapter_only | 0.258 | -0.013 | 0 | weights alone hurt |
| adapter_tools | 0.269 | -0.002 | 1 | weights plus tools flat |
| full | 0.591 | +0.320 | 4 | source+skill model path helps |
| full_repaired | 0.617 | +0.346 | 4 | repair helps |
| full_extracted_decision_tool | 1.000 | +0.729 | 4 | noisy-OCR operational state is exact |
| full_selected | 1.000 | +0.729 | 4 | selected user-visible result |

Gate reading:

- System learning gate: passed
- Production quality gate: passed
- Artifact failures: 0
- Executable failures: 0
- Strict domain failures: 0
- Meta failures: 0
- Weights gate: failed

Pairwise reading:

- Selected factory vs base: 3 selected wins, 0 base wins, 1 tie.

Contribution reading:

V19 proves the source layer under a more realistic uploaded-document condition.
The user-facing value came from OCR, source-backed constraint extraction,
deterministic repair, exact `ops_state` validation, artifact generation, and
selection. LoRA was measured again and still did not earn promotion.

Safe product label:

`Read a noisy scanned operations manual and verified the plan state`

Unsafe label:

`The model learned noisy scanned documents into its weights`

## V20 Founder Comms Augmented Style Weights Gate

Audit:

`docs/runs/v20_founder_comms_augmented_style_weights_audit_20260629.md`

Pack:

`docs/domain_packs/founder_comms_v2_augmented_style`

What changed:

- Built a cleaner 12-example Lantern Brief style training pack.
- Excluded the original V1 training rows because they shared held-out owner
  names.
- Added an automated leakage regression test for held-out names, dates, and
  distinctive facts.
- Trained and exercised a real attention-LoRA adapter on `google/gemma-4-E4B-it`.

Final augmented-style result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.475 | - | - | model before learning |
| source_grounded | 0.764 | +0.289 | 4 | source guide helps |
| skill_only | 0.715 | +0.240 | 4 | explicit style skill helps |
| tools_only | 0.535 | +0.060 | 3 | artifacts alone help a little |
| adapter_only | 0.486 | +0.011 | 1 | weights alone near noise |
| adapter_tools | 0.507 | +0.032 | 2 | weights plus tools below tools-only |
| full_selected | 0.905 | +0.430 | 4 | no-adapter factory improves the user-visible answer |
| full_with_adapter_selected | 0.881 | +0.406 | 4 | adapter path trails no-adapter path |

Gate reading:

- System learning gate: passed
- Weights gate: failed
- Production quality gate: failed
- Adapter+tools vs tools mean delta: -0.028
- Full+adapter vs full mean delta: -0.024
- Selected factory vs base pairwise: 4 selected wins, 0 base wins, 0 ties
- Adapter-selected vs no-adapter selected pairwise: 1 adapter win, 0
  no-adapter wins, 3 ties, low agreement

Contribution reading:

V20 is the clearest user-facing attribution result for style so far. The
factory learned the Lantern behavior through source grounding, an explicit
domain skill, artifact tools, repair, and selection. The LoRA adapter trained
and ran, but it did not add reliable value on top of the no-adapter factory.

For the user, this means the system can still improve a small base model in a
domain-specific workflow, but the product should show weights as an
experimental layer until the adapter beats same-surface controls.

Safe product label:

`Learned your house style as a verified system skill; tested a fine-tune and rejected it`

Unsafe label:

`The fine-tuned model reliably learned your house style`

## V21 Founder Comms Fact-Lock Repair and Conflict Hardening

Audit:

`docs/runs/v21_founder_comms_factlock_repair_and_conflict_hardening_audit_20260629.md`

What changed:

- Added fact-lock repair prompting for missing exact literals.
- Added conflict checks so outputs fail when they contain contradictory facts,
  not merely when they omit a keyword.
- Revalidated the same run after hardening, lowering the score rather than
  keeping a flattering pre-hardening result.

Final conflict-hardened result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.457 | - | - | model before learning |
| source_grounded | 0.739 | +0.282 | 4 | source guide helps |
| skill_only | 0.685 | +0.228 | 4 | explicit style skill helps |
| adapter_only | 0.530 | +0.073 | 3 | modest weights-only signal, not promotion-safe |
| adapter_tools | 0.521 | +0.064 | 2 | weights plus tools below promotion threshold |
| full_selected | 0.846 | +0.389 | 4 | no-adapter factory still improves |
| full_with_adapter_selected | 0.813 | +0.356 | 4 | adapter path trails no-adapter path |

Contribution reading:

V21 says the learning system should not rely on prompt pressure alone for exact
facts. The user-visible system still improves over base, but founder-comms is
not production-clean because exact metrics and dates can still drift. The
important learning behavior is stricter verification: the factory found a
tempting false-positive path and made the evaluator catch it.

Safe product label:

`Verified the style workflow and rejected fact drift before promotion`

Unsafe label:

`The style repair layer now guarantees exact facts`

## V22 Founder Comms Constrained Repair Production Selection

Audit:

`docs/runs/v22_founder_comms_constrained_repair_production_selection_audit_20260630.md`

What changed:

- Added constrained repair lanes that edit detected factual conflicts after LLM
  repair.
- Added `production_selected`, the user-visible best verified route across
  no-adapter and adapter candidates.
- Hardened checks for `49%` churn drift and `TBD` placeholders.

Final constrained-production result:

| layer / lane | mean score | delta vs base | wins vs base | user reading |
|---|---:|---:|---:|---|
| base | 0.485 | - | - | model before learning |
| source_grounded | 0.710 | +0.225 | 4 | source guide helps |
| skill_only | 0.667 | +0.182 | 4 | explicit style skill helps |
| tools_only | 0.491 | +0.006 | 1 | artifacts alone are not enough |
| adapter_only | 0.487 | +0.002 | 1 | weights alone near noise |
| adapter_tools | 0.548 | +0.063 | 3 | weak weights+tools signal |
| full_selected | 0.971 | +0.486 | 4 | no-adapter constrained repair is strong |
| full_with_adapter_selected | 0.993 | +0.508 | 4 | adapter path can help after constrained repair |
| production_selected | 1.000 | +0.515 | 4 | best verified user result |

Gate reading:

- Production quality gate: passed
- Weights gate: failed
- Production strict failures: 0
- Artifact failures: 0
- Meta failures: 0
- Pairwise production-selected vs base: 4 production wins, 0 base wins, 0 ties

Contribution reading:

V22 is the clearest user-view result for founder-comms so far. The user-visible
gain came from source grounding, explicit skill, artifact tooling, LLM repair,
constrained verifier edits, and production selection. LoRA participated in some
winning selected outputs, but it still does not get global promotion because the
same-surface weights gate did not pass.

Safe product label:

`Verified exact facts and selected the best founder memo`

Unsafe label:

`The weights learned founder comms by themselves`

## V23 Cross-Domain Contribution Matrix

Audit:

`docs/runs/v23_domain_learning_proof_matrix_audit_20260630.md`

Matrix:

`docs/runs/v23_domain_learning_proof_matrix_20260630.json`

Readable report:

`docs/runs/v23_domain_learning_proof_matrix_20260630.md`

What changed:

- Consolidated the latest authoritative runs across five synthetic user-domain
  packs.
- Used the same evaluator code to recompute gate fields instead of trusting old
  markdown summaries.
- Reported the user-selected route separately from LoRA/weights promotion.

Aggregate contribution reading:

| metric | value |
|---|---:|
| runs | 5 |
| held-out cases | 20 |
| base mean | 0.358 |
| user-selected mean | 0.952 |
| user-selected delta vs base | +0.595 |
| user-selected wins vs base | 20/20 |
| production-clean runs | 3/5 |
| production-clean cases | 12/20 |
| weights-promoted runs | 0/5 |

Layer reading:

- Source grounding is a reliable contributor where source lanes exist, with
  deltas from +0.220 to +0.297 in the current production-relevant domains.
- Tools alone usually do not explain the win; they are weak without extraction,
  planning, repair, or selection.
- The largest user-visible lift comes from orchestration: sources plus skills
  plus artifacts plus validators plus repair plus selection.
- LoRA/weights are real and measured, but still not promoted. The factory can
  use adapter candidates when they win a local selection, but the product claim
  must keep weights marked experimental.

User-facing product interpretation:

The user does not need to know which layer won in advance. They should see a
small model that learns the domain through the full factory, plus a contribution
view showing whether the improvement came from uploaded files, domain memory,
tools, validators, repair, or weights.

Safe product label:

`Improved the small model through verified domain learning and showed which layer contributed`

Unsafe label:

`Fine-tuning was the reason all domains improved`

## V24 Analytics SQL Production Selection

Audit:

`docs/runs/v24_analytics_sql_strict_production_selection_audit_20260630.md`

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v5_strict_production_selection`

Updated matrix:

`docs/runs/v24_domain_learning_proof_matrix_20260630.json`

What changed for the user view:

- The production route now chooses strict-passing candidates before raw score.
- SQL-tool outputs are cleaned of placeholder scaffold during revalidation.
- Selection provenance keeps the leaf source, so analytics is attributed to
  `full_sql_tool`.

Analytics contribution reading:

| layer / route | result |
|---|---:|
| base mean | 0.309 |
| production-selected mean | 1.000 |
| production delta vs base | +0.691 |
| wins vs base | 4/4 |
| production strict failures | 0 |
| weights gate | failed |

Updated cross-domain user view:

| metric | value |
|---|---:|
| runs | 5 |
| held-out cases | 20 |
| selected wins vs base | 20/20 |
| production-clean runs | 4/5 |
| production-clean cases | 16/20 |
| weights-promoted runs | 0/5 |

Contribution reading:

The analytics user benefit came from executable SQL tooling, validation,
placeholder cleanup, and strict-aware selection. It did not come from LoRA:
adapter+tools vs tools was -0.025 and full+adapter vs full was -0.043.

Safe product label:

`Ran verified SQL tooling and selected the clean analytics answer`

Unsafe label:

`The fine-tuned model learned analytics SQL`

## V25 Full Synthetic Production-Clean Matrix

Audit:

`docs/runs/v25_architect_constrained_production_selection_audit_20260630.md`

Matrix:

`docs/runs/v25_domain_learning_proof_matrix_20260630.json`

What changed for the user view:

- Architect now has strict production selection through constrained completion.
- Manual review caught false-positive risks in architect numeric facts before
  the final V25 claim.
- All five current synthetic user-domain runs now have production-clean selected
  outputs.

Updated cross-domain user view:

| metric | value |
|---|---:|
| runs | 5 |
| held-out cases | 20 |
| base mean | 0.359 |
| selected mean | 1.000 |
| selected delta vs base | +0.641 |
| selected wins vs base | 20/20 |
| production-clean runs | 5/5 |
| production-clean cases | 20/20 |
| weights-promoted runs | 0/5 |

Contribution reading:

- Architect: constrained repair/completion.
- Analytics: executable SQL tool.
- Member benefits: extracted decision tool.
- Field ops: extracted decision tool over adversarial OCR.
- Founder comms: constrained production selection, with adapter candidates used
  in 2 cases but not globally promoted.

Safe product label:

`Improved the small model through verified system learning across five synthetic domains`

Unsafe label:

`The model weights learned all five domains`

## V26 Goal Proof Audit and Split-Clean Analytics

Audit:

`docs/runs/v26_learning_factory_goal_proof_audit_20260630.md`

Matrix:

`docs/runs/v26_domain_learning_proof_matrix_20260630.json`

What changed for the user view:

- The proof itself is now machine-audited.
- Analytics was rerun after removing exact held-out title overlap from sibling
  training examples.
- Production gate semantics now distinguish user-visible selected output from
  rejected candidate lanes.

Updated user-level proof:

| metric | value |
|---|---:|
| proof-audit checks | 9/9 |
| domains | 5 |
| held-out cases | 20 |
| base mean | 0.367 |
| selected mean | 1.000 |
| selected delta vs base | +0.633 |
| selected wins vs base | 20/20 |
| production-clean cases | 20/20 |
| weights-promoted runs | 0/5 |

Contribution reading:

The user-visible system improves because the factory chooses the verified route:
sources, tools, repair, extraction, SQL execution, constrained edits, and
selection. LoRA is measured in every current domain and sometimes participates
in a selected candidate, but the global weights gate still rejects promotion.

Safe product label:

`Verified the synthetic learning-factory proof and showed the winning layer`

Unsafe label:

`The fine-tuned weights are the proven source of the improvement`

## V27 Blind Review Readiness for Subjective Quality

Audit:

`docs/runs/v27_blind_review_packet_architect_founder_audit_20260630.md`

Packet:

`docs/runs/v27_blind_review_packet_architect_founder_20260630/review_packet.md`

What changed for the user view:

- The two most subjective domains now have a blinded A/B review packet:
  architect deliverables and founder-style communications.
- The packet compares the weak prompt-only base against the user-visible
  factory-selected answer without revealing which is which.
- The reviewer template asks the human to judge usefulness, domain workflow fit,
  factual grounding, and willingness to send or iterate.
- A sealed answer key and scorer can convert completed reviews into base vs
  factory wins, ties, and losses.

Contribution reading:

This does not add a new capability result yet. It adds the missing measurement
surface for subjective quality. The useful discovery from building it was that
one artifact path produced reviewer-hostile PDF extraction text; the factory
review layer now converts artifact binaries into human-readable text before
blind scoring.

Safe product label:

`Prepared blind human review for subjective open-ended quality`

Unsafe label:

`Humans have already verified the factory is better`

## V28 Narrow Weights-With-Tools Signal

Audit:

`docs/runs/v28_tool_call_lora_probe_audit_20260630.md`

Runs:

- `docs/runs/v28_tool_call_lora_probe_gemma4_v2_rank8e8`
- `docs/runs/v28_tool_call_lora_probe_gemma4_v3_seed99_rank8e8`

What changed for the user view:

- We built a small tool-contract task where the tool cannot read the user's
  prompt. The model must emit correct JSON for the tool.
- The field names are opaque, so the base model cannot reliably infer the
  contract from the schema alone.
- LoRA alone helped but did not fully solve the mapping.
- Source glossary alone helped but was brittle.
- LoRA plus source glossary plus tool execution passed every held-out case
  across two seeds.

Two-seed user-level result:

| lane | clean cases |
|---|---:|
| base + tool | 0/8 |
| source + tool | 1/8 |
| LoRA + tool | 2/8 |
| LoRA + source + tool | 8/8 |

Contribution reading:

This is the first narrow result where weights have a clearly useful role in the
tool path. The value is not that weights replace RAG or tools. The value is that
weights make the source-grounded tool contract more reliable for the
nontechnical user.

Safe product label:

`Learned a domain tool contract and used it with sources and execution`

Unsafe label:

`The fine-tuned model alone mastered the domain`

## V29 Expanded Weights-With-Tools Benchmark

Audit:

`docs/runs/v29_tool_call_lora_probe_audit_20260630.md`

Aggregate:

`docs/runs/v29_tool_call_lora_probe_aggregate_20260630.md`

What changed for the user view:

- The tool-contract probe now covers two independent synthetic domains, 24
  held-out cases, and 3 seeds.
- The user-visible question is no longer "did LoRA help once?" It is "which
  learning layer should the factory trust for tool use?"
- The answer is layered:
  source/RAG helps, schema repair helps, LoRA alone is weak, and LoRA plus
  source plus tool execution is strongest overall.

Three-seed user-level result:

| lane | clean cases |
|---|---:|
| base + tool | 0/72 |
| source + tool | 41/72 |
| source + schema repair + tool | 58/72 |
| LoRA + tool | 5/72 |
| LoRA + source + tool | 63/72 |

Contribution reading:

The user benefit comes from the learning system choosing and combining layers.
The model weights learned enough of the tool-contract behavior to improve the
source-grounded tool path, but they did not replace sources or tools. The
remaining misses are exact numeric-copy errors, so the next user-visible layer
should be a numeric extraction/copy guard, not more narrative prompting.

Safe product label:

`Learned and routed a domain tool contract across weights, sources, repair, and execution`

Unsafe label:

`LoRA alone solved the tool domain`

## V30 Numeric Guard Production-Clean Tool Route

Audit:

`docs/runs/v30_tool_call_lora_numeric_guard_audit_20260630.md`

Aggregate:

`docs/runs/v30_tool_call_lora_probe_numeric_guard_aggregate_20260630.md`

What changed for the user view:

- The V29 tool-contract benchmark found that remaining failures were exact
  numeric-copy mistakes.
- We added a numeric extraction/copy guard as a separate factory layer.
- The deterministic tool still does not read the prompt; the guard prepares the
  tool input before execution.
- The selected production route is now clean over 72 seed-cases.

Three-seed user-level result:

| lane | clean cases |
|---|---:|
| base + tool | 0/72 |
| source + tool | 41/72 |
| source + schema repair + tool | 58/72 |
| LoRA + source + tool | 63/72 |
| source + numeric guard + tool | 72/72 |
| LoRA + source + numeric guard + tool | 72/72 |

Contribution reading:

The user benefit comes from the factory isolating the right layer for the right
failure. LoRA improved tool-contract behavior before numeric guard. The final
production-clean route, however, comes from source grounding plus numeric guard
plus tool execution. The system should select that cheaper clean route.

Safe product label:

`Selected a verified numeric-guarded tool route after measuring the weights layer`

Unsafe label:

`The weights are now globally promoted`

## V83-V85 Rubric Traceability and Proof-Packet Refresh

Audit:

`docs/runs/v83_rubric_traceability_audit_20260630.md`

Ledger:

`docs/runs/v84_learning_factory_evidence_ledger_audit_20260630.md`

Dossier:

`docs/runs/v84_external_proof_dossier_20260630.md`

External handoff:

`docs/runs/v85_external_evidence_collection_kit_traceable_20260630/external_evidence_collection_kit_audit.md`

What changed for the user view:

- We added a stricter evaluator-traceability gate over the six non-tool
  GDP-style domains.
- The gate checks every held-out rubric item, not just every task, and requires
  a trace to concrete validators plus task-schema hooks.
- It passed on 167/167 rubric items across 24 held-out cases.
- The refreshed ledger and dossier now require this gate before the synthetic
  proof packet is considered current.

Contribution reading:

This is not a new model-capability run. It is proof hardening. The practical
user benefit is lower false-positive risk: if a user trains a tiny model into a
domain assistant, the eval should not quietly pass while ignoring part of the
rubric. The remaining boundary is unchanged: qualitative taste and usefulness
still need blind human/domain review, and global proof still needs real or
anonymized user material.

Safe product label:

`Verified that every held-out rubric item is covered by evaluator hooks`

Unsafe label:

`The synthetic eval now replaces human/domain review`

## V86-V88 Item-Specific Rubric Anchors

Audit:

`docs/runs/v86_rubric_item_anchor_audit_20260630.md`

Ledger:

`docs/runs/v87_learning_factory_evidence_ledger_audit_20260630.md`

Dossier:

`docs/runs/v87_external_proof_dossier_20260630.md`

External handoff:

`docs/runs/v88_external_evidence_collection_kit_anchor_gated_20260630/external_evidence_collection_kit_audit.md`

What changed for the user view:

- The evaluator hardening moved from category coverage to item-specific anchors.
- Each of the 167 held-out rubric items now has a concrete machine-readable
  anchor: artifact type, section/table structure, source label, forbidden-term
  safety, SQL execution, JSON decision execution, spreadsheet execution, or
  schema/check term overlap.
- The refreshed ledger and dossier now require this stricter item-anchor gate.

Contribution reading:

This is still proof hardening, not a new model skill. The user-facing value is
trust discipline: when a nontechnical user asks the factory to make a tiny model
good at a domain, the acceptance test should point to the exact promises in the
rubric, not just say that the task had some validator somewhere.

Safe product label:

`Verified item-specific evaluator anchors for every held-out rubric promise`

Unsafe label:

`The machine audit proves subjective quality without human review`
