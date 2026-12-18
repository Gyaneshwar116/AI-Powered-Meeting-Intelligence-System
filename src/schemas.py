from typing import Literal

from pydantic import BaseModel, Field


# Component 1: Meeting Analysis
class MeetingSummary(BaseModel):
    meeting_name: str = Field(
        description="Clear, descriptive title of the meeting inferred from the transcript or filename.")
    participants: list[str] = Field(
        description="Names of all participants who spoke or were referenced in the meeting.")
    main_topics: list[str] = Field(
        description="Main topics discussed during the meeting.")
    important_discussion_points: list[str] = Field(
        description="Key findings, arguments, and discussion points raised.")
    summary: str = Field(
        description="Clear, concise summary explaining what happened in the meeting.")


# Component 2: Action Item Extraction
class RawActionItem(BaseModel):
    task_description: str = Field(
        description="Specific, actionable task to be completed.")
    owner_name: str | None = Field(
        default=None,
        description="Name of the person assigned or agreeing to the task, or null if unassigned.",)
    original_deadline: str | None = Field(
        default=None,
        description="Exact deadline phrase from the transcript (e.g., 'tomorrow EOD', 'by Monday'), or null if none.",)
    timestamp: str = Field(
        description="Transcript timestamp where the action item was discussed or assigned.")
    supporting_evidence: str = Field(
        description="Direct quote or close excerpt from the transcript proving this action item.")
    assignment_status: Literal["Confirmed", "Tentative", "Unassigned"] = Field(
        description=(
            "'Confirmed' when an owner explicitly accepts or is firmly assigned; "
            "'Tentative' when conditional, hedged, or pending confirmation; "
            "'Unassigned' when no owner is identified.")
    )


class ActionItemsList(BaseModel):
    action_items: list[RawActionItem] = Field(
        default_factory=list,
        description="Extracted action items only. Exclude general discussion or observations.")


# Component 3: Employee Mapping (Deterministic)
class EmployeeDetails(BaseModel):
    full_name: str
    email: str
    role: str
    lookup_status: Literal["Matched", "Unassigned", "Needs Review"]
    lookup_note: str


# Component 4: Deadline Resolution (Deterministic)
class ResolvedDeadline(BaseModel):
    original_expression: str
    resolved_date: str
    resolution_status: Literal["Resolved", "Unspecified", "Requires Review"]


# Component 5: Priority & Urgency Classification
class PriorityClassification(BaseModel):
    priority: Literal["High", "Medium", "Low", "Needs Review"] = Field(
        description="Importance based on business, customer, operational, security, and dependency impact.")
    
    urgency: Literal["Critical", "High", "Medium", "Low", "Needs Review"] = Field(
        description="Time sensitivity based on deadlines, blockers, and immediate operational risk.")
    
    classification_reason: str = Field(
        description="Short explanation justifying both Priority and Urgency ratings.")


# Component 6: Decisions, Risks, Dependencies & Open Questions
class IntelligenceRecord(BaseModel):
    description: str = Field(
        description="Clear statement of the decision, risk, dependency, or open question.")
    timestamp: str = Field(
        description="Transcript timestamp where this item appeared.")
    supporting_evidence: str = Field(
        description="Direct transcript quote or snippet supporting this record.")


class MeetingIntelligence(BaseModel):
    decisions: list[IntelligenceRecord] = Field(
        default_factory=list,
        description="Concrete decisions made during the meeting.")
    
    risks: list[IntelligenceRecord] = Field(
        default_factory=list,
        description="Potential problems, bottlenecks, or security/operational risks identified.")
    
    dependencies: list[IntelligenceRecord] = Field(
        default_factory=list,
        description="Tasks or deliverables that depend on another task or approval.")
    open_questions: list[IntelligenceRecord] = Field(
        default_factory=list,
        description="Questions or issues left unresolved at the end of the meeting.")


# Component 7: Consolidated Report Models
class EnrichedActionItem(BaseModel):
    task_id: str
    meeting_name: str
    task_description: str
    assignment_status: Literal["Confirmed", "Tentative", "Unassigned"]
    extracted_owner_name: str | None
    employee_full_name: str
    employee_email: str
    employee_role: str
    employee_lookup_status: Literal["Matched", "Unassigned", "Needs Review"]
    employee_lookup_note: str
    original_deadline: str
    resolved_deadline: str
    deadline_status: Literal["Resolved", "Unspecified", "Requires Review"]
    priority: Literal["High", "Medium", "Low", "Needs Review"]
    urgency: Literal["Critical", "High", "Medium", "Low", "Needs Review"]
    classification_reason: str
    timestamp: str
    supporting_evidence: str


class SingleMeetingReport(BaseModel):
    source_file: str
    summary: MeetingSummary
    action_items: list[EnrichedActionItem]
    intelligence: MeetingIntelligence


class ConsolidatedReport(BaseModel):
    generated_at: str
    reference_date: str
    total_meetings_processed: int
    total_action_items: int
    meetings: list[SingleMeetingReport]