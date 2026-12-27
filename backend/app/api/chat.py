from fastapi import APIRouter
from pydantic import BaseModel
from app.llm.ollama_provider import OllamaProvider

router = APIRouter()


class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    provider = OllamaProvider()

    response = provider.generate(request.prompt)

    return ChatResponse(response=response)