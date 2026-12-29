from app.llm.provider import LLMProvider
from app.llm.ollama_provider import OllamaProvider


def get_llm_provider() -> LLMProvider:
    return OllamaProvider()