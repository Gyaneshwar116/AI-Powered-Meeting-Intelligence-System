import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# Groq Model
try:
    model1 = ChatGroq(
        model=os.getenv("MODEL"),
        api_key=os.getenv("API_KEY")
    )
    print("Groq model loaded successfully")

except Exception as e:
    model1 = None
    print(f"Groq model couldn't load: {e}")

# Gemini Model
try:
    model2 = ChatGoogleGenerativeAI(
        model=os.getenv("MODEL2"),
        google_api_key=os.getenv("GEMINI_KEY")
    )
    print("Gemini model loaded successfully")

except Exception as e:
    model2 = None
    print(f"Gemini model couldn't load: {e}")


response = model1.invoke("what is ml in one line")
print(response.content)
