from langchain_core.language_models.chat_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.core.config import Settings


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create(self) -> BaseChatModel:
        local = ChatOllama(
            model=self.settings.ollama_local_model,
            base_url=self.settings.ollama_local_base_url,
            temperature=0.1,
            num_ctx=8192,
        )
        if not self.settings.ollama_api_key:
            return local
        cloud = ChatOllama(
            model=self.settings.ollama_model,
            base_url=self.settings.ollama_base_url,
            client_kwargs={
                "headers": {"Authorization": f"Bearer {self.settings.ollama_api_key}"}
            },
            temperature=0.1,
        )
        return cloud.with_fallbacks([local])
