
from langchain_ollama import ChatOllama

from app.config import settings


class LLMServiceError(Exception):
    """Raised when the LLM service fails."""


class LLMService:
    def __init__(self):
        self.model_name = settings.ollama_model
        self.base_url = settings.ollama_base_url

        if not self.model_name.strip():
            raise ValueError("OLLAMA_MODEL cannot be empty.")

        if not self.base_url.strip():
            raise ValueError("OLLAMA_BASE_URL cannot be empty.")

        self.llm = ChatOllama(
            model=self.model_name,
            base_url=self.base_url,
            temperature=0
        )

    def generate_response(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.llm.invoke(prompt)

            if not isinstance(response.content, str):
                raise LLMServiceError(
                    "The model returned an unexpected response format."
                )

            if not response.content.strip():
                raise LLMServiceError(
                    "The model returned an empty response."
                )

            return response.content

        except LLMServiceError:
            raise

        except Exception as error:
            raise LLMServiceError(
                f"Failed to generate response using "
                f"{self.model_name}. Check whether Ollama "
                f"is running and the model is available. "
                f"Details: {error}"
            ) from error
