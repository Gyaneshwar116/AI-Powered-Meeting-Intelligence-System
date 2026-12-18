from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from schemas import PriorityClassification, RawActionItem, ResolvedDeadline


def classify_action_item(
    model,
    action_item: RawActionItem,
    resolved_deadline: ResolvedDeadline,
    meeting_context: str,
) -> PriorityClassification:
    """Component 5: Classify Priority (importance) and Urgency (time sensitivity) separately."""
    parser = PydanticOutputParser(pydantic_object=PriorityClassification)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are an engineering program manager classifying an action item on two independent axes:\n\n"
            "1. priority ('High', 'Medium', 'Low', or 'Needs Review'):\n"
            "   Measures business, customer, operational, security, or dependency impact.\n"
            "2. urgency ('Critical', 'High', 'Medium', 'Low', or 'Needs Review'):\n"
            "   Measures immediate time sensitivity based on deadlines, active outages, and downstream blockers.\n\n"
            "Guidelines:\n"
            "- Priority and Urgency are DIFFERENT (a security review can be High Priority but Medium Urgency).\n"
            "- Production outage fixes or active incident alerts are typically High Priority and Critical/High Urgency.\n"
            "- If there is genuinely not enough context to judge, use 'Needs Review' and explain why.\n"
            "- Keep classification_reason to 1–2 concise, specific sentences referencing the task impact and deadline.\n\n"
            "{format_instructions}",
        ),
        (
            "human",
            "Meeting Summary Context:\n{meeting_context}\n\n"
            "Action Item:\n"
            "- Task: {task_description}\n"
            "- Owner: {owner_name}\n"
            "- Assignment Status: {assignment_status}\n"
            "- Original Deadline: {original_deadline}\n"
            "- Resolved Deadline: {resolved_deadline}\n"
            "- Transcript Evidence ({timestamp}): {supporting_evidence}",
        ),
    ])

    chain = prompt | model | parser
    return chain.invoke({
        "format_instructions": parser.get_format_instructions(),
        "meeting_context": meeting_context,
        "task_description": action_item.task_description,
        "owner_name": action_item.owner_name or "Unassigned",
        "assignment_status": action_item.assignment_status,
        "original_deadline": resolved_deadline.original_expression,
        "resolved_deadline": resolved_deadline.resolved_date,
        "timestamp": action_item.timestamp,
        "supporting_evidence": action_item.supporting_evidence})