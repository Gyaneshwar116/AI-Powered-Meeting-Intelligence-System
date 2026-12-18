import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()


def get_groq_llm(temperature: float = 0.0):
    """Initialize the Groq LLM configured in MODEL1."""
    model_name = os.getenv("MODEL1")
    return init_chat_model(
        model=model_name,
        model_provider="groq",
        temperature=temperature,
    )


def get_gemini_llm(temperature: float = 0.0):
    """Initialize the Gemini LLM configured in MODEL2."""
    model_name = os.getenv("MODEL2")
    return init_chat_model(
        model=model_name,
        model_provider="google_genai",
        temperature=temperature,
    )