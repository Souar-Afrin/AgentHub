from app.llm.provider import LLMProvider
import httpx
from app.llm.provider import LLMProvider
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
        response = httpx.post(f"{self.base_url}/api/chat",json=payload,timeout=120)
        response.raise_for_status()

        data = response.json()
        return data["message"]["content"]
