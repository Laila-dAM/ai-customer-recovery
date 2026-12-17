
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pydantic import SecretStr

from app.services.gemini_client import generate_with_gemini


def test_generate_with_gemini_success():
    mock_response = SimpleNamespace(output_text="Olá! Como posso ajudar?")

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.interactions.create.return_value = mock_response

    with (
        patch("app.services.gemini_client.settings") as mock_settings,
        patch("app.services.gemini_client.genai.Client", return_value=mock_client),
    ):
        mock_settings.gemini_api_key = SecretStr("fake-api-key")
        mock_settings.gemini_model = "test-model"

        result = generate_with_gemini("Crie uma mensagem de acompanhamento.")

    assert result == "Olá! Como posso ajudar?"

    mock_client.interactions.create.assert_called_once_with(
        model="test-model",
        input="Crie uma mensagem de acompanhamento.",
        store=False,
    )


def test_generate_with_gemini_rejects_empty_prompt():
    with pytest.raises(ValueError, match="prompt cannot be empty"):
        generate_with_gemini("")


def test_generate_with_gemini_requires_api_key():
    with patch("app.services.gemini_client.settings") as mock_settings:
        mock_settings.gemini_api_key = None

        with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
            generate_with_gemini("Generate a message.")


def test_generate_with_gemini_rejects_empty_response():
    mock_response = SimpleNamespace(output_text="   ")

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.interactions.create.return_value = mock_response

    with (
        patch("app.services.gemini_client.settings") as mock_settings,
        patch("app.services.gemini_client.genai.Client", return_value=mock_client),
    ):
        mock_settings.gemini_api_key = SecretStr("fake-api-key")
        mock_settings.gemini_model = "test-model"

        with pytest.raises(RuntimeError, match="empty response"):
            generate_with_gemini("Generate a message.")
