from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from schemas import MeetingIntelligence


def extract_meeting_intelligence(model, transcript_text: str) -> MeetingIntelligence:
    """Component 6: Extract Decisions, Risks, Dependencies, and Open Questions separately."""
    parser = PydanticOutputParser(pydantic_object=MeetingIntelligence)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a senior technical program analyst. Extract non-task meeting intelligence into "
            "four strictly separated categories:\n\n"
            "1. decisions: Concrete agreements, policy/architecture decisions, or explicit scope choices made.\n"
            "2. risks: Potential failures, bottlenecks, missing tests, security gaps, rate limits, or schedule risks.\n"
            "3. dependencies: Explicit chains where one task, team, or deliverable waits on another deliverable, "
            "approval, or schema definition.\n"
            "4. open_questions: Questions raised or ownership/design unknowns that were NOT definitively resolved "
            "during the meeting.\n\n"
            "Rules:\n"
            "- Keep these separate from action items.\n"
            "- Every item must include its exact transcript timestamp (e.g., '07:30') and a concise verbatim supporting_evidence quote.\n"
            "- Do not fabricate items not supported by the transcript.\n\n"
            "{format_instructions}",
        ),
        (
            "human",
            "Meeting Transcript:\n{transcript}",
        ),
    ])

    chain = prompt | model | parser
    return chain.invoke({
        "format_instructions": parser.get_format_instructions(),
        "transcript": transcript_text})