from datetime import date, datetime
from typing import List
from schemas import ConsolidatedReport, SingleMeetingReport


def build_consolidated_report(
    meeting_reports: List[SingleMeetingReport],
    reference_date: date,
) -> ConsolidatedReport:
    """Component 7a: Build the consolidated JSON report model across all processed meetings."""
    total_tasks = sum(len(m.action_items) for m in meeting_reports)
    return ConsolidatedReport(
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        reference_date=reference_date.strftime("%d %B %Y"),
        total_meetings_processed=len(meeting_reports),
        total_action_items=total_tasks,
        meetings=meeting_reports,
    )


def generate_markdown_report(report: ConsolidatedReport) -> str:
    """Component 7b: Render a human-readable consolidated Markdown report with full traceability."""
    lines = [
        "# Consolidated Meeting Intelligence Report",
        "",
        f"- **Generated At:** {report.generated_at}",
        f"- **Reference Date:** {report.reference_date}",
        f"- **Meetings Processed:** {report.total_meetings_processed}",
        f"- **Total Action Items:** {report.total_action_items}",
        "",
        "---",
        "",
    ]

    for idx, meeting in enumerate(report.meetings, start=1):
        s = meeting.summary
        intel = meeting.intelligence

        lines.extend([
            f"## {idx}. {s.meeting_name} (`{meeting.source_file}`)",
            "",
            f"**Participants:** {', '.join(s.participants) if s.participants else 'None identified'}",
            "",
            "### Meeting Summary",
            s.summary,
            "",
            "### Main Topics Discussed",
        ])
        for topic in s.main_topics:
            lines.append(f"- {topic}")

        lines.extend(["", "### Important Discussion Points"])
        for point in s.important_discussion_points:
            lines.append(f"- {point}")

        lines.extend(["", "### Action Items"])
        if not meeting.action_items:
            lines.append("_No action items extracted for this meeting._")
        else:
            lines.extend([
                "| ID | Task | Owner | Role & Email | Status | Original Deadline | Resolved Deadline | Priority | Urgency | Timestamp |",
                "|---|---|---|---|---|---|---|---|---|---|",
            ])
            for item in meeting.action_items:
                role_email = (
                    f"{item.employee_role} ({item.employee_email})"
                    if item.employee_lookup_status == "Matched"
                    else f"{item.employee_lookup_status}: {item.employee_lookup_note}"
                )
                lines.append(
                    f"| {item.task_id} | {item.task_description} | {item.employee_full_name} | "
                    f"{role_email} | {item.assignment_status} | {item.original_deadline} | "
                    f"{item.resolved_deadline} | {item.priority} | {item.urgency} | {item.timestamp} |"
                )

            lines.extend(["", "#### Classification Rationale & Transcript Evidence"])
            for item in meeting.action_items:
                lines.append(
                    f"- **{item.task_id} — {item.task_description}** "
                    f"(*{item.priority} Priority / {item.urgency} Urgency*): {item.classification_reason}  \n"
                    f"  - **Evidence (`{item.timestamp}`):** \"{item.supporting_evidence}\""
                )

        categories = [
            ("Important Decisions", intel.decisions),
            ("Identified Risks", intel.risks),
            ("Dependencies", intel.dependencies),
            ("Open Questions", intel.open_questions),
        ]
        for heading, records in categories:
            lines.extend(["", f"### {heading}"])
            if not records:
                lines.append(f"_No {heading.lower()} recorded._")
            else:
                for rec in records:
                    lines.append(
                        f"- **[{rec.timestamp}]** {rec.description}  \n"
                        f"  - *Evidence:* \"{rec.supporting_evidence}\""
                    )

        lines.extend(["", "---", ""])

    return "\n".join(lines)