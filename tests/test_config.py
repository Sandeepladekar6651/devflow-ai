import pytest

from app.config import Settings


def test_valid_configuration(monkeypatch):
    monkeypatch.setenv("APP_NAME", "DevFlow AI")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.2:3b")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setenv("API_KEY", "test-secret-key")

    settings = Settings()

    assert settings.app_name == "DevFlow AI"
    assert settings.llm_provider == "ollama"
    assert settings.ollama_model == "llama3.2:3b"


def test_empty_app_name(monkeypatch):
    monkeypatch.setenv("APP_NAME", " ")

    with pytest.raises(ValueError, match="APP_NAME cannot be empty"):
        Settings()


def test_empty_model_name(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", " ")

    with pytest.raises(ValueError, match="OLLAMA_MODEL cannot be empty"):
        Settings()


def test_unsupported_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "unsupported")

    with pytest.raises(ValueError, match="only the Ollama provider"):
        Settings()


def test_invalid_ollama_url(monkeypatch):
    monkeypatch.setenv("OLLAMA_BASE_URL", "invalid-url")

    with pytest.raises(ValueError, match="must use HTTP or HTTPS"):
        Settings()


def test_provider_name_normalization(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", " OLLAMA ")

    settings = Settings()

    assert settings.llm_provider == "ollama"


def test_ollama_url_without_hostname(monkeypatch):
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://")

    with pytest.raises(ValueError, match="must contain a valid hostname"):
        Settings()


def test_unsupported_url_scheme(monkeypatch):
    monkeypatch.setenv("OLLAMA_BASE_URL", "ftp://localhost")

    with pytest.raises(ValueError, match="must use HTTP or HTTPS"):
        Settings()


def test_empty_api_key(monkeypatch):
    monkeypatch.setenv("API_KEY", " ")

    with pytest.raises(ValueError, match="API_KEY cannot be empty"):
        Settings()
