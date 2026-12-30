import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama


load_dotenv()

class LLMService:
    def __init__(self):
        self.model_name = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        self.base_url = os.getenv(
            "oLLAMA_BASE_URL",
            "http://localhost:11434"
        )

        self.llm = ChatOllama(
            model=self.model_name,
            base_url=self.base_url,
            temperature=0
        )

    def generate_response(self, prompt:str) -> str:
        response = self.llm.invoke(prompt)
        return response.content


