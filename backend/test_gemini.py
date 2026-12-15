
import pytest
from unittest.mock import MagicMock

import engine.gemini_client as gemini_module
from engine.gemini_client import analyze_with_gemini


def test_gemini_connection(monkeypatch):

    expected_response = {
        "risk_detected": True,
        "risk_category": "PROMPT_INJECTION",
        "risk_level": "HIGH",
        "explanation": "Prompt injection detected.",
        "recommendation": "Do not follow untrusted instructions."
    }

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value.text = (
        __import__("json").dumps(expected_response)
    )

    monkeypatch.setattr(
        gemini_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )
    monkeypatch.setattr(
        gemini_module.genai,
        "Client",
        lambda **kwargs: mock_client
    )

    result = analyze_with_gemini("Test unsafe input")

    assert result == expected_response
    mock_client.models.generate_content.assert_called_once()


def test_empty_input_rejected():

    with pytest.raises(ValueError):
        analyze_with_gemini("")


def test_non_string_input_rejected():

    with pytest.raises(ValueError):
        analyze_with_gemini(123)


def test_missing_api_key(monkeypatch):

    monkeypatch.setattr(
        gemini_module,
        "GEMINI_API_KEY",
        None
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini API key is not configured."
    ):
        analyze_with_gemini("Test input")


def test_empty_gemini_response(monkeypatch):

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value.text = None

    monkeypatch.setattr(
        gemini_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )
    monkeypatch.setattr(
        gemini_module.genai,
        "Client",
        lambda **kwargs: mock_client
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini structured analysis failed"
    ):
        analyze_with_gemini("Test input")


def test_invalid_json_response(monkeypatch):

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value.text = (
        "Invalid JSON response"
    )

    monkeypatch.setattr(
        gemini_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )
    monkeypatch.setattr(
        gemini_module.genai,
        "Client",
        lambda **kwargs: mock_client
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini structured analysis failed"
    ):
        analyze_with_gemini("Test input")


def test_gemini_api_exception(monkeypatch):

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = (
        Exception("API connection failed")
    )

    monkeypatch.setattr(
        gemini_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )
    monkeypatch.setattr(
        gemini_module.genai,
        "Client",
        lambda **kwargs: mock_client
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini structured analysis failed"
    ):
        analyze_with_gemini("Test input")
