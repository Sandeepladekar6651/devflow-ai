import os
from urllib.parse import urlparse
from dotenv import load_dotenv


load_dotenv()


class Settings:
    def __init__(self):
        self.app_name = os.getenv(
            "APP_NAME",
            "DevFlow AI"
        )

        self.app_env = os.getenv(
            "APP_ENV",
            "development"
        )

        self.ollama_base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        )

        self.ollama_model = os.getenv(
            "OLLAMA_MODEL",
            "llama3.2:3b"
        )

        self.llm_provider = os.getenv(
            "LLM_PROVIDER",
            "ollama"
        ).strip().lower()

        self.validate()

    def validate(self):
        if not self.app_name.strip():
            raise ValueError("APP_NAME cannot be empty.")

        if not self.app_env.strip():
            raise ValueError("APP_ENV cannot be empty.")

        if self.llm_provider != "ollama":
            raise ValueError(
                "Currently, only the Ollama provider is supported."
            )

        if not self.ollama_model.strip():
            raise ValueError("OLLAMA_MODEL cannot be empty.")

        parsed_url = urlparse(self.ollama_base_url)

        if parsed_url.scheme not in ("http", "https"):
            raise ValueError(
                "OLLAMA_BASE_URL must use HTTP or HTTPS."
            )

        if not parsed_url.netloc:
            raise ValueError(
                "OLLAMA_BASE_URL must contain a valid hostname."
            )


settings = Settings()
