import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.llm.provider import LLMProvider
from app.api.dependencies import get_llm_provider
from app.llm.exceptions import (
    LLMProviderError,
    LLMConnectionError,
    LLMTimeoutError
)


# A fake implementation of the LLMProvider contract.
# Returns a predictable response without communicating with Ollama.
class FakeLLMProvider(LLMProvider):
    def generate(self, prompt: str) -> str:
        return "This is a test response."


# Allows us to send HTTP requests to FastAPI
# without running an actual Uvicorn web server.
client = TestClient(app)


# POSITIVE TESTING
# Verify that the chat endpoint successfully handles a valid request.
def test_chat_success(monkeypatch):

    # Arrange: Replace the real LLM provider with a fake provider.
    # Monkeypatch automatically removes this override after the test.
    monkeypatch.setitem(
        app.dependency_overrides,
        get_llm_provider,
        FakeLLMProvider
    )

    # Act: Send a valid HTTP POST request to the original chat endpoint.
    response = client.post(
        "/chat",
        json={"prompt": "Hello"}
    )

    # Assert: Verify the HTTP status code and response body.
    assert response.status_code == 200
    assert response.json() == {
        "response": "This is a test response."
    }


# NEGATIVE TESTING - REQUEST VALIDATION
# Parametrization executes the same test with four different inputs.
@pytest.mark.parametrize("payload", [
    {"prompt": ""},       # Empty string
    {"prompt": "   "},    # Whitespace-only string
    {"prompt": 123},      # Incorrect data type
    {}                    # Missing required field
])
def test_chat_invalid_prompt(payload, monkeypatch):

    # Arrange: Replace the real provider to isolate the test from Ollama.
    # The original ChatRequest validation remains unchanged.
    monkeypatch.setitem(
        app.dependency_overrides,
        get_llm_provider,
        FakeLLMProvider
    )

    # Act: Send an invalid request to the chat endpoint.
    response = client.post("/chat", json=payload)

    # Assert: Verify that request validation rejects the input.
    assert response.status_code == 422


# NEGATIVE TESTING - ERROR HANDLING
# Each exception is paired with its expected HTTP status code.
@pytest.mark.parametrize("error_type, expected_status", [
    (LLMConnectionError, 503),
    (LLMTimeoutError, 504),
    (LLMProviderError, 502)
])
def test_chat_provider_error(error_type, expected_status, monkeypatch):

    # Arrange: Create a fake provider that deliberately raises
    # the exception supplied by the parametrized test.
    class FailingLLMProvider(LLMProvider):
        def generate(self, prompt: str) -> str:
            raise error_type("Simulated LLM failure.")

    # Inject the failing provider instead of the real Ollama provider.
    monkeypatch.setitem(
        app.dependency_overrides,
        get_llm_provider,
        FailingLLMProvider
    )

    # Act: Send a valid request that triggers the simulated failure.
    response = client.post(
        "/chat",
        json={"prompt": "Hello"}
    )

    # Assert: Verify that the endpoint catches the exception
    # and returns the appropriate HTTP status code and error message.
    assert response.status_code == expected_status
    assert response.json()["detail"] == "Simulated LLM failure."


# NEGATIVE TESTING - RESPONSE VALIDATION
# Verify that empty and whitespace-only LLM responses are rejected.
@pytest.mark.parametrize("value", ["", "   "])
def test_chat_invalid_response(value, monkeypatch):

    # Arrange: Create a fake provider that returns an invalid response.
    class EmptyLLMProvider(LLMProvider):
        def generate(self, prompt: str) -> str:
            return value

    # Inject the fake provider to simulate an invalid LLM response.
    monkeypatch.setitem(
        app.dependency_overrides,
        get_llm_provider,
        EmptyLLMProvider
    )

    # Act: Send a valid request to the original chat endpoint.
    response = client.post(
        "/chat",
        json={"prompt": "Hello"}
    )

    # Assert: Verify that response validation detects the invalid
    # response and returns the appropriate HTTP error.
    assert response.status_code == 502
    assert response.json()["detail"] == "LLM returned an invalid response."