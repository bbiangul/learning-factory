"""Active knowledge-gap detection for underspecified professional tasks.

The production core is domain-neutral: without a user-learned playbook it asks
generic questions, and domain-specific questions appear only after induction
from supplied examples.  The legacy profiles below are retained as explicit
historical audit fixtures; they are never defaults and are not loaded by the
Engine.  This separation matters scientifically: a built-in architecture or
finance interview must not be counted as evidence that the core learned that
domain.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
from typing import Any, Iterable


@dataclass(frozen=True)
class SlotRequirement:
    key: str
    question: str
    cues: tuple[str, ...]
    critical: bool = True


@dataclass(frozen=True)
class DomainPlaybook:
    domain: str
    label: str
    keywords: tuple[str, ...]
    slots: tuple[SlotRequirement, ...]
    tools: tuple[str, ...] = ()


def domain_playbook_to_dict(playbook: DomainPlaybook) -> dict[str, Any]:
    return {
        "domain": playbook.domain,
        "label": playbook.label,
        "keywords": list(playbook.keywords),
        "tools": list(playbook.tools),
        "slots": [
            {
                "key": slot.key,
                "question": slot.question,
                "cues": list(slot.cues),
                "critical": slot.critical,
            }
            for slot in playbook.slots
        ],
    }


def domain_playbook_from_dict(payload: dict[str, Any]) -> DomainPlaybook:
    return DomainPlaybook(
        domain=str(payload["domain"]),
        label=str(payload.get("label") or payload["domain"]),
        keywords=tuple(str(item) for item in payload.get("keywords", [])),
        slots=tuple(
            SlotRequirement(
                key=str(slot["key"]),
                question=str(slot["question"]),
                cues=tuple(str(cue) for cue in slot.get("cues", [])),
                critical=bool(slot.get("critical", True)),
            )
            for slot in payload.get("slots", [])
        ),
        tools=tuple(str(item) for item in payload.get("tools", [])),
    )


GENERIC_SLOTS = (
    SlotRequirement(
        "user_goal",
        "What outcome are you trying to optimize for?",
        ("goal", "outcome", "optimize", "trying to"),
    ),
    SlotRequirement(
        "constraints",
        "What constraints should I respect, such as budget, timing, policy, or format?",
        ("budget", "timeline", "deadline", "constraint", "format"),
    ),
    SlotRequirement(
        "inputs",
        "What source material, examples, or data should I treat as authoritative?",
        ("source", "example", "data", "attached", "authoritative"),
    ),
    SlotRequirement(
        "success_criteria",
        "How will you judge whether the answer is good enough?",
        ("rubric", "success", "judge", "criteria", "good enough"),
    ),
)


# Historical fixtures for the original active-gap audit.  Callers must opt in
# explicitly; production and the default assessment path deliberately do not.
SPECIALIST_PLAYBOOKS = (
    DomainPlaybook(
        domain="computer_recommendation",
        label="Computer Recommendation",
        keywords=("computer", "laptop", "desktop", "workstation", "pc", "macbook", "gpu"),
        slots=(
            SlotRequirement(
                "workload",
                "What will you do with the computer most often?",
                ("gaming", "coding", "architecture", "video", "ai", "office", "cad", "render"),
            ),
            SlotRequirement(
                "budget",
                "What budget range and country or store region should I optimize for?",
                ("budget", "$", "usd", "brl", "cheap", "under", "price"),
            ),
            SlotRequirement(
                "portability",
                "Do you need portability and battery life, or is maximum performance more important?",
                ("portable", "portability", "battery", "travel", "desktop", "performance"),
            ),
            SlotRequirement(
                "ecosystem",
                "Do you prefer macOS, Windows, Linux, or any specific software ecosystem?",
                ("mac", "windows", "linux", "os", "ecosystem"),
            ),
            SlotRequirement(
                "hardware_constraints",
                "Do you need specific GPU, RAM, storage, screen size, ports, or upgradeability?",
                ("gpu", "ram", "storage", "screen", "ports", "upgrade"),
            ),
        ),
    ),
    DomainPlaybook(
        domain="architecture_design",
        label="Architecture Design",
        keywords=("architect", "studio", "building", "floor plan", "facade", "residential"),
        slots=(
            SlotRequirement(
                "project_type",
                "What type of project is this, and who will use the space?",
                ("residential", "commercial", "studio", "users", "occupants"),
            ),
            SlotRequirement(
                "site_context",
                "What site, climate, orientation, and neighborhood constraints matter?",
                ("site", "climate", "orientation", "neighborhood", "setback"),
            ),
            SlotRequirement(
                "program",
                "What rooms, adjacencies, capacity, and workflow are required?",
                ("rooms", "program", "adjacency", "capacity", "workflow"),
            ),
            SlotRequirement(
                "budget_schedule",
                "What budget, schedule, and construction constraints should guide tradeoffs?",
                ("budget", "schedule", "construction", "tradeoff"),
            ),
            SlotRequirement(
                "codes_deliverables",
                "Which codes, accessibility requirements, and deliverable format apply?",
                ("code", "accessibility", "permit", "deliverable", "format"),
            ),
        ),
    ),
    DomainPlaybook(
        domain="analytics_sql",
        label="Analytics SQL",
        keywords=("sql", "metric", "dashboard", "cohort", "activation", "retention"),
        slots=(
            SlotRequirement(
                "metric_definition",
                "What exact metric definition should I use?",
                ("metric", "definition", "activated", "retention", "conversion"),
            ),
            SlotRequirement(
                "grain_window",
                "What date window, entity grain, and grouping dimensions are required?",
                ("date", "window", "grain", "group", "cohort"),
            ),
            SlotRequirement(
                "schema_sources",
                "Which tables, joins, and source-of-truth fields are authoritative?",
                ("table", "schema", "join", "field", "source"),
            ),
            SlotRequirement(
                "filters",
                "What filters, exclusions, or edge cases should be applied?",
                ("filter", "exclude", "edge", "null", "test user"),
            ),
            SlotRequirement(
                "decision_use",
                "Who will use the result, and what decision will it support?",
                ("decision", "stakeholder", "use", "action"),
            ),
        ),
    ),
    DomainPlaybook(
        domain="finance_reconciliation",
        label="Finance Reconciliation",
        keywords=("reconcile", "invoice", "ledger", "bank", "finance", "accounting"),
        slots=(
            SlotRequirement(
                "entities_accounts",
                "Which entities, accounts, vendors, or ledgers are in scope?",
                ("entity", "account", "vendor", "ledger", "bank"),
            ),
            SlotRequirement(
                "period",
                "What accounting period and cutoff rules apply?",
                ("period", "month", "quarter", "cutoff", "date"),
            ),
            SlotRequirement(
                "materiality",
                "What materiality threshold and escalation rule should I use?",
                ("materiality", "threshold", "escalate", "variance"),
            ),
            SlotRequirement(
                "source_files",
                "Which files or systems are authoritative for each side of the match?",
                ("file", "system", "source", "export", "statement"),
            ),
            SlotRequirement(
                "output",
                "What output format and review trail does the finance team need?",
                ("xlsx", "memo", "review", "trail", "format"),
            ),
        ),
    ),
    DomainPlaybook(
        domain="benefits_policy",
        label="Benefits Policy",
        keywords=("benefit", "coverage", "policy", "member", "eligibility", "claim"),
        slots=(
            SlotRequirement(
                "member_context",
                "What member type, plan, location, and effective date apply?",
                ("member", "plan", "location", "effective", "date"),
            ),
            SlotRequirement(
                "benefit_or_claim",
                "Which benefit, claim, procedure, or eligibility question is in scope?",
                ("benefit", "claim", "procedure", "eligibility", "coverage"),
            ),
            SlotRequirement(
                "policy_sources",
                "Which policy documents, plan summaries, or notices are authoritative?",
                ("policy", "summary", "notice", "source", "document"),
            ),
            SlotRequirement(
                "exception_rules",
                "Are there exclusions, prior authorization rules, or exception paths?",
                ("exclude", "exception", "authorization", "prior", "appeal"),
            ),
            SlotRequirement(
                "response_format",
                "Should the answer be a member-facing note, internal memo, or decision table?",
                ("member-facing", "memo", "table", "format", "internal"),
            ),
        ),
    ),
    DomainPlaybook(
        domain="field_ops_ocr",
        label="Field Ops OCR",
        keywords=("inspection", "field", "ocr", "scanned", "asset", "site", "maintenance"),
        slots=(
            SlotRequirement(
                "asset_scope",
                "Which asset, site, route, or work order is in scope?",
                ("asset", "site", "route", "work order", "location"),
            ),
            SlotRequirement(
                "inspection_goal",
                "What inspection goal or operational decision should the extraction support?",
                ("inspection", "decision", "risk", "maintenance", "priority"),
            ),
            SlotRequirement(
                "evidence_quality",
                "How should I handle unreadable, conflicting, or low-confidence scanned evidence?",
                ("unreadable", "conflict", "confidence", "scanned", "ocr"),
            ),
            SlotRequirement(
                "safety_rules",
                "What safety, compliance, or escalation rules override normal ranking?",
                ("safety", "compliance", "escalation", "override"),
            ),
            SlotRequirement(
                "handoff_format",
                "What handoff format does the field team need?",
                ("handoff", "xlsx", "checklist", "ticket", "format"),
            ),
        ),
    ),
)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().lower()


STOPWORDS = {
    "about",
    "after",
    "again",
    "against",
    "also",
    "before",
    "clear",
    "could",
    "create",
    "draft",
    "from",
    "have",
    "include",
    "into",
    "make",
    "need",
    "needs",
    "prepare",
    "produce",
    "right",
    "should",
    "that",
    "their",
    "there",
    "these",
    "this",
    "through",
    "using",
    "what",
    "when",
    "where",
    "which",
    "with",
    "write",
}


def _tokens(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z][a-z0-9_-]{2,}", normalize_text(text))
        if token not in STOPWORDS
    ]


def _slot_key(prefix: str, label: str) -> str:
    tokens = _tokens(label)[:5]
    return f"{prefix}_{'_'.join(tokens) or 'slot'}"


def _extract_second_level_headings(markdown: str) -> list[str]:
    headings = []
    for line in (markdown or "").splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line.strip())
        if match:
            headings.append(match.group(1).strip())
    return headings


def _extract_table_columns(markdown: str) -> list[str]:
    columns: list[str] = []
    lines = (markdown or "").splitlines()
    for idx, line in enumerate(lines[:-1]):
        if "|" not in line or "|" not in lines[idx + 1]:
            continue
        separator = lines[idx + 1].replace("|", "").replace(":", "").replace("-", "").strip()
        if separator:
            continue
        for cell in line.strip().strip("|").split("|"):
            value = cell.strip()
            if value:
                columns.append(value)
    return columns


def _extract_structured_output_labels(markdown: str) -> list[str]:
    labels: list[str] = []
    if "```sql" in normalize_text(markdown):
        labels.extend(["sql result schema", "result fields columns"])
        labels.extend(re.findall(r"\bas\s+([a-z_][a-z0-9_]*)", normalize_text(markdown)))
    if "```json" in normalize_text(markdown):
        labels.extend(["json schema fields", "structured decision fields"])
    return labels


def _format_question(kind: str, label: str) -> str:
    if kind == "section":
        return f"What should the {label} section include for this domain?"
    if kind == "structure":
        return "Which required sections, template, or outline should this deliverable follow?"
    if kind == "table":
        return f"Which {label} values or columns are required?"
    if kind == "source":
        return "Which source documents, policies, examples, or citations are authoritative?"
    if kind == "artifact":
        return "What artifact format, table, file, or structured output should I produce?"
    return f"What domain-specific requirement should guide {label}?"


def _slot_from_label(kind: str, label: str) -> SlotRequirement:
    tokens = tuple(dict.fromkeys(_tokens(label)))
    cue_seed = (normalize_text(label), *tokens)
    return SlotRequirement(
        key=_slot_key(kind, label),
        question=_format_question(kind, label),
        cues=tuple(cue for cue in cue_seed if cue),
    )


def induce_playbook_from_examples(
    *,
    domain: str,
    label: str | None = None,
    examples: Iterable[dict[str, Any]],
    keywords: Iterable[str] = (),
    min_support: int = 2,
    max_slots: int = 10,
) -> DomainPlaybook:
    """Induce an auditable gap-question playbook from training examples.

    This is deliberately simple: it extracts recurring output sections, table
    columns, source-citation behavior, and artifact/structured-output cues from
    examples the user/domain owner supplied. Held-out tasks are not needed.
    """
    example_list = list(examples)
    heading_counts: Counter[str] = Counter()
    table_counts: Counter[str] = Counter()
    keyword_counts: Counter[str] = Counter()
    citation_examples = 0
    artifact_examples = 0
    capability_text_parts: list[str] = [*map(str, keywords)]
    for example in example_list:
        text = f"{example.get('input', '')}\n{example.get('ideal_output', '')}"
        capability_text_parts.append(text)
        output = str(example.get("ideal_output", ""))
        heading_counts.update(_extract_second_level_headings(output))
        table_counts.update(_extract_table_columns(output))
        table_counts.update(_extract_structured_output_labels(output))
        keyword_counts.update(_tokens(text))
        if re.search(r"\[[A-Z][^\]]+\]", output):
            citation_examples += 1
        if re.search(r"\b(docx|pdf|xlsx|spreadsheet|table|json|memo|brief|artifact)\b", normalize_text(text)):
            artifact_examples += 1

    slots: list[SlotRequirement] = []
    if citation_examples >= max(1, min_support):
        slots.append(_slot_from_label("source", "authoritative sources and citations"))
    if artifact_examples >= max(1, min_support):
        slots.append(_slot_from_label("artifact", "artifact format and structured output"))
    if heading_counts:
        slots.append(_slot_from_label("structure", "required sections template outline"))
    if table_counts:
        slots.append(_slot_from_label("table", "table schema fields columns"))

    for heading, count in heading_counts.most_common():
        if count >= min_support:
            slots.append(_slot_from_label("section", heading))
        if len(slots) >= max_slots:
            break
    for column, count in table_counts.most_common():
        if len(slots) >= max_slots:
            break
        if count >= min_support and not any(normalize_text(column) in slot.cues for slot in slots):
            slots.append(_slot_from_label("table", column))

    if not slots:
        slots = list(GENERIC_SLOTS)

    learned_keywords = tuple(
        dict.fromkeys(
            [
                *[normalize_text(item) for item in keywords if normalize_text(item)],
                *_tokens(domain.replace("_", " ")),
                *[token for token, _ in keyword_counts.most_common(12)],
            ]
        )
    )
    # Learn executable capability needs from the supplied material rather than
    # granting tools to privileged domain names. These are tool *interfaces*,
    # not domain answers: any new domain that demonstrates the same surface gets
    # the same plan.
    capability_text = normalize_text("\n".join(capability_text_parts))
    tools: list[str] = []
    if "```sql" in capability_text or re.search(r"\bsql\b|\bselect\s+.+\bfrom\b", capability_text):
        tools.extend(["sql_execution", "schema_check", "result_validation"])
    if re.search(r"\b(xlsx|spreadsheet|workbook)\b", capability_text):
        tools.extend(["spreadsheet_execution", "formula_check", "review_trail"])
    if re.search(r"\b(ocr|scanned?|image extraction)\b", capability_text):
        tools.extend(["ocr_extraction", "evidence_quality_check"])
    return DomainPlaybook(
        domain=domain,
        label=label or domain.replace("_", " ").title(),
        keywords=learned_keywords,
        slots=tuple(slots[:max_slots]),
        tools=tuple(dict.fromkeys(tools)),
    )


def detect_domain(task: str, playbooks: Iterable[DomainPlaybook] = ()) -> DomainPlaybook | None:
    text = normalize_text(task)
    best: tuple[int, DomainPlaybook] | None = None
    for playbook in playbooks:
        score = sum(1 for keyword in playbook.keywords if keyword in text)
        if score and (best is None or score > best[0]):
            best = (score, playbook)
    return best[1] if best else None


def known_slots(task: str, slots: Iterable[SlotRequirement]) -> list[str]:
    text = normalize_text(task)
    known = []
    for slot in slots:
        if any(_cue_present(text, cue) for cue in slot.cues):
            known.append(slot.key)
    return known


def _cue_present(text: str, cue: str) -> bool:
    normalized = normalize_text(cue)
    if not normalized:
        return False
    if " " in normalized:
        return normalized in text
    return bool(re.search(rf"\b{re.escape(normalized)}\b", text))


def assess_knowledge_gap(
    task: str,
    *,
    playbooks: Iterable[DomainPlaybook] = (),
    max_questions: int = 5,
) -> dict:
    """Return the questions the system should ask before solving an underspecified task."""
    playbook = detect_domain(task, playbooks)
    if playbook:
        domain = playbook.domain
        label = playbook.label
        slots = playbook.slots
        profile_source = "specialist_playbook"
    else:
        domain = "generic"
        label = "Generic Professional Task"
        slots = GENERIC_SLOTS
        profile_source = "generic_fallback"

    known = set(known_slots(task, slots))
    missing = [slot for slot in slots if slot.key not in known]
    critical_missing = [slot for slot in missing if slot.critical]
    questions = [slot.question for slot in critical_missing[:max_questions]]
    should_answer = not critical_missing

    return {
        "domain": domain,
        "label": label,
        "profile_source": profile_source,
        "decision": "answer" if should_answer else "ask_clarifying_questions",
        "needs_clarification": not should_answer,
        "known_slots": sorted(known),
        "missing_slots": [slot.key for slot in missing],
        "critical_missing_slots": [slot.key for slot in critical_missing],
        "questions": questions,
        "question_count": len(questions),
        "message": (
            "I need a few details before I can give a high-quality answer."
            if questions else
            "I have enough context to draft an answer."
        ),
    }


def format_gap_response(assessment: dict) -> str:
    """Render a user-facing response that defers the answer when context is missing."""
    if assessment.get("decision") == "answer":
        return "I have enough context to answer. I will proceed with the requested deliverable."
    questions = assessment.get("questions") or []
    lines = [
        assessment.get("message", "I need a few details before I can answer well."),
        "",
    ]
    lines.extend(f"{idx}. {question}" for idx, question in enumerate(questions, start=1))
    lines.append("")
    lines.append("After that, I can recommend or produce the deliverable with the right tradeoffs.")
    return "\n".join(lines)
