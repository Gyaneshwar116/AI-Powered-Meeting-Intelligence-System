from collections.abc import Callable
from datetime import date
from typing import Any

from components.action_extraction import extract_action_items
from components.deadline_resolution import resolve_deadline
from components.employee_mapping import build_employee_indexes, map_employee
from components.intelligence_extraction import extract_meeting_intelligence
from components.meeting_analysis import analyze_meeting
from components.priority_classification import classify_action_item
from components.report_generation import build_consolidated_report, generate_markdown_report
from llm_client import get_gemini_llm, get_groq_llm
from schemas import ConsolidatedReport, EnrichedActionItem, SingleMeetingReport


def process_single_meeting(
    gemini_model,
    groq_model,
    filename: str,
    transcript_text: str,
    employee_indexes: dict[str, list[dict[str, str]]],
    reference_date: date,
    meeting_index: int,
    progress_callback: Callable[[str], None] | None = None)-> SingleMeetingReport:
    """Process one meeting transcript sequentially through Components 1–6."""

    # Component 1: Summary & Topics (Gemini)
    if progress_callback:
        progress_callback(f"[{filename}] Step 1/6: Summarizing meeting (Gemini)...")
    summary = analyze_meeting(gemini_model, transcript_text, filename)

    # Component 2: Action Item Extraction (Groq)
    if progress_callback:
        progress_callback(f"[{filename}] Step 2/6: Extracting action items (Groq)...")
    raw_actions = extract_action_items(groq_model, transcript_text)

    enriched_items: list[EnrichedActionItem] = []
    for idx, raw_item in enumerate(raw_actions.action_items, start=1):
        task_id = f"M{meeting_index}-T{idx}"

        if progress_callback:
            progress_callback(f"[{filename}] Steps 3–5/6: Mapping owner, deadline & priority for {task_id}...")

        # Component 3: Deterministic employee lookup
        emp_details = map_employee(raw_item.owner_name, employee_indexes)

        # Component 4: Deterministic relative date resolution
        deadline_info = resolve_deadline(raw_item.original_deadline, reference_date)

        # Component 5: Priority & Urgency Classification (Groq)
        classification = classify_action_item(
            model=groq_model,
            action_item=raw_item,
            resolved_deadline=deadline_info,
            meeting_context=summary.summary)

        enriched_items.append(
            EnrichedActionItem(
                task_id=task_id,
                meeting_name=summary.meeting_name,
                task_description=raw_item.task_description,
                assignment_status=raw_item.assignment_status,
                extracted_owner_name=raw_item.owner_name,
                employee_full_name=emp_details.full_name,
                employee_email=emp_details.email,
                employee_role=emp_details.role,
                employee_lookup_status=emp_details.lookup_status,
                employee_lookup_note=emp_details.lookup_note,
                original_deadline=deadline_info.original_expression,
                resolved_deadline=deadline_info.resolved_date,
                deadline_status=deadline_info.resolution_status,
                priority=classification.priority,
                urgency=classification.urgency,
                classification_reason=classification.classification_reason,
                timestamp=raw_item.timestamp,
                supporting_evidence=raw_item.supporting_evidence)
        )

    # Component 6: Decisions, Risks, Dependencies & Open Questions (Gemini)
    if progress_callback:
        progress_callback(f"[{filename}] Step 6/6: Extracting decisions, risks, dependencies & open questions (Gemini)...")
    intelligence = extract_meeting_intelligence(gemini_model, transcript_text)

    return SingleMeetingReport(
        source_file=filename,
        summary=summary,
        action_items=enriched_items,
        intelligence=intelligence)


def run_meeting_intelligence_pipeline(
    transcripts: list[tuple[str, str]],
    people_data: Any,
    reference_date: date,
    progress_callback: Callable[[str], None] | None = None,
) -> tuple[ConsolidatedReport, str]:
    """Run all 7 components across all uploaded transcripts."""
    gemini_model = get_gemini_llm(temperature=0.7)
    groq_model = get_groq_llm(temperature=0.7)
    employee_indexes = build_employee_indexes(people_data)

    meeting_reports: list[SingleMeetingReport] = []
    for idx, (filename, text) in enumerate(transcripts, start=1):
        report = process_single_meeting(
            gemini_model=gemini_model,
            groq_model=groq_model,
            filename=filename,
            transcript_text=text,
            employee_indexes=employee_indexes,
            reference_date=reference_date,
            meeting_index=idx,
            progress_callback=progress_callback)
        meeting_reports.append(report)

    # Component 7: Consolidated JSON & Markdown report
    if progress_callback:
        progress_callback("Step 7: Generating consolidated JSON and Markdown reports...")

    consolidated = build_consolidated_report(meeting_reports, reference_date)
    markdown_report = generate_markdown_report(consolidated)

    return consolidated, markdown_report