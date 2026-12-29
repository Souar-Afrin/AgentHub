import pytest
import httpx

from app.llm.ollama_provider import OllamaProvider
from app.llm.exceptions import (
    LLMProviderError,
    LLMConnectionError,
    LLMTimeoutError
)


# POSITIVE TESTING
# Verify that the provider sends the correct request
# and extracts the generated text from the response.
def test_generate_success(monkeypatch):

    # Arrange: Simulate a successful response from Ollama.
    def fake_post(url, json, timeout):

        # Verify that the outgoing request is correct.
        assert url == "http://localhost:11434/api/chat"
        assert json["model"] == "qwen3:4b"
        assert json["stream"] is False
        assert {"role": "user", "content": "Hello"} in json["messages"]

        return httpx.Response(
            status_code=200,
            json={
                "message": {
                    "role": "assistant",
                    "content": "Hello from Ollama!"
                }
            },
            request=httpx.Request("POST", url)
        )

    # Replace the real HTTPX request with our fake implementation.
    monkeypatch.setattr(httpx, "post", fake_post)

    provider = OllamaProvider()

    # Act: Execute the real generate method.
    response = provider.generate("Hello")

    # Assert: Verify that the generated text is extracted correctly.
    assert response == "Hello from Ollama!"


# NEGATIVE TESTING - COMMUNICATION ERRORS
# Verify that HTTPX exceptions are translated into
# our custom LLM provider exceptions.
@pytest.mark.parametrize("httpx_error, expected_error", [
    (httpx.ConnectError, LLMConnectionError),
    (httpx.ReadTimeout, LLMTimeoutError),
    (httpx.ReadError, LLMProviderError)
])
def test_generate_communication_error(
    httpx_error, expected_error, monkeypatch
):

    # Arrange: Simulate an HTTP communication failure.
    def fake_post(url, json, timeout):
        raise httpx_error("Simulated communication failure.")

    monkeypatch.setattr(httpx, "post", fake_post)

    provider = OllamaProvider()

    # Act and Assert: Verify that generate raises
    # the expected custom exception.
    with pytest.raises(expected_error) as error:
        provider.generate("Hello")

    assert type(error.value) is expected_error


# NEGATIVE TESTING - HTTP STATUS ERRORS
# Verify that unsuccessful HTTP responses are handled correctly.
@pytest.mark.parametrize("status_code", [404, 500])
def test_generate_http_error(status_code, monkeypatch):

    # Arrange: Simulate an unsuccessful response from Ollama.
    def fake_post(url, json, timeout):
        return httpx.Response(
            status_code=status_code,
            json={"error": "Simulated server error."},
            request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(httpx, "post", fake_post)

    provider = OllamaProvider()

    # Act and Assert: Verify that the HTTP error
    # is converted into our custom provider exception.
    with pytest.raises(LLMProviderError):
        provider.generate("Hello")