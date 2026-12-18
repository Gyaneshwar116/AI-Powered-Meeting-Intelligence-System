from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from schemas import ActionItemsList


def extract_action_items(model, transcript_text: str) -> ActionItemsList:
    """Component 2: Extract confirmed, tentative, and unassigned action items with evidence."""
    parser = PydanticOutputParser(pydantic_object=ActionItemsList)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a precision meeting action-item extractor. Extract ONLY concrete tasks that "
            "someone agreed to do, was assigned to do, or the team agreed must be done.\n\n"
            "Strict Rules:\n"
            "1. Do NOT turn general opinions, brainstorming, or past events into action items.\n"
            "2. assignment_status:\n"
            "   - 'Confirmed': The owner clearly accepts or takes responsibility.\n"
            "   - 'Tentative': Ownership or execution is conditional, hedged, or waiting on confirmation "
            "(e.g., 'I can, but need confirmation from support').\n"
            "   - 'Unassigned': A task/backlog item is agreed upon, but NO owner is named (set owner_name to null).\n"
            "3. owner_name: Extract ONLY the name spoken in the transcript (e.g., 'Sophia', not a guessed last name).\n"
            "4. original_deadline: Copy the exact deadline phrase from the transcript (e.g., 'tomorrow EOD', "
            "'by Monday', 'by the 15th', 'next week'). If no deadline is stated, set null.\n"
            "5. timestamp: Copy the exact timestamp (e.g., '04:10').\n"
            "6. supporting_evidence: Copy a concise, verbatim quote from the transcript.\n\n"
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