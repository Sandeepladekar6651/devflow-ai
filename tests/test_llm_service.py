import pytest

from unittest.mock import MagicMock, patch

from app.services.llm_service import (
    LLMService,
    LLMServiceError
)


def test_llm_response():
    llm_service = LLMService()

    response = llm_service.generate_response(
        "Explain what Python is in two short sentences."
    )

    assert isinstance(response, str)
    assert len(response) > 0

    print("\nModel response:", response)


def test_empty_prompt():
    llm_service = LLMService()

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        llm_service.generate_response("")


def test_whitespace_prompt():
    llm_service = LLMService()

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        llm_service.generate_response("   ")


def test_ollama_connection_error():
    with patch("app.services.llm_service.ChatOllama") as mock_chat:
        mock_llm = MagicMock()
        mock_llm.invoke.side_effect = ConnectionError(
            "Ollama is unavailable"
        )
        mock_chat.return_value = mock_llm

        llm_service = LLMService()

        with pytest.raises(
            LLMServiceError,
            match="Failed to generate response"
        ):
            llm_service.generate_response("Hello")


def test_empty_model_response():
    with patch("app.services.llm_service.ChatOllama") as mock_chat:
        mock_llm = MagicMock()

        mock_response = MagicMock()
        mock_response.content = "   "

        mock_llm.invoke.return_value = mock_response
        mock_chat.return_value = mock_llm

        llm_service = LLMService()

        with pytest.raises(
            LLMServiceError,
            match="empty response"
        ):
            llm_service.generate_response("Hello")
