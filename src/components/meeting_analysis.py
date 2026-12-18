from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from schemas import MeetingSummary


def analyze_meeting(model, transcript_text: str, filename: str) -> MeetingSummary:
    """Component 1: Understand the meeting transcript and generate a structured summary."""
    parser = PydanticOutputParser(pydantic_object=MeetingSummary)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a senior technical business analyst. Read the timestamped meeting transcript "
            "and produce an accurate, executive-ready summary.\n\n"
            "Rules:\n"
            "- Infer a clear, concise meeting_name from the discussion (e.g., 'Payment Incident Review').\n"
            "- List every participant who spoke or was explicitly assigned/mentioned as involved.\n"
            "- Capture the main topics discussed and key factual discussion points.\n"
            "- Write a 2–4 sentence summary explaining what happened, the root issues/goals, and the outcome.\n"
            "- Ground every detail strictly in the transcript. Do not invent facts or names.\n\n"
            "{format_instructions}",
        ),
        (
            "human",
            "Source Filename: {filename}\n\n"
            "Meeting Transcript:\n{transcript}",
        ),
    ])

    chain = prompt | model | parser
    return chain.invoke({
        "format_instructions": parser.get_format_instructions(),
        "filename": filename,
        "transcript": transcript_text})