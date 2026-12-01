"""One place that decides which model the workflow uses."""
import os

from dotenv import load_dotenv

load_dotenv()  # reads GOOGLE_API_KEY, GEMINI_MODEL, USE_FAKE_LLM from the .env file


def get_llm():
    """Return the fake model (no key needed) or the real Gemini model."""
    if os.getenv("USE_FAKE_LLM") == "1":
        from fake_llm import FakeLLM
        return FakeLLM()

    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=0,
    )
