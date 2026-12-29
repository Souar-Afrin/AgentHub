from fastapi import APIRouter
from pydantic import BaseModel
from app.llm.ollama_provider import OllamaProvider
from fastapi import APIRouter, Depends
from app.llm.provider import LLMProvider
from app.api.dependencies import get_llm_provider
from pydantic import BaseModel, field_validator,ValidationError
from app.llm.exceptions import (
    LLMProviderError,
    LLMConnectionError,
    LLMTimeoutError
)
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator, ValidationError
router = APIRouter()


class ChatRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Prompt must not be empty.")

        return value

class ChatResponse(BaseModel):
    response: str
    @field_validator("response")
    @classmethod
    def validate_response(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Response must not be empty.")

        return value


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    provider: LLMProvider = Depends(get_llm_provider)
) -> ChatResponse:

    try:
        response = provider.generate(request.prompt)
        return ChatResponse(response=response)

    except LLMConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e

    except LLMTimeoutError as e:
        raise HTTPException(status_code=504, detail=str(e)) from e

    except LLMProviderError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    except ValidationError as e:
        raise HTTPException(
            status_code=502,
            detail="LLM returned an invalid response."
        ) from e