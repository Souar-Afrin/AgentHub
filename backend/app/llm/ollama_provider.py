from app.llm.provider import LLMProvider
import httpx
from app.llm.provider import LLMProvider
from app.llm.exceptions import (
    LLMProviderError,
    LLMConnectionError,
    LLMTimeoutError
)
class OllamaProvider(LLMProvider):

    def __init__(self, base_url:str = "http://localhost:11434", model:str = "qwen3:4b"):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        }
        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=120
            )

            response.raise_for_status()

            return response.json()["message"]["content"]

        except httpx.TimeoutException as e:
            raise LLMTimeoutError("LLM request timed out.") from e

        except httpx.ConnectError as e:
            raise LLMConnectionError("Cannot connect to Ollama.") from e

        except httpx.HTTPError as e:
            raise LLMProviderError("LLM request failed.") from e
    