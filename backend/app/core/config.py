from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ResearchLens"
    ollama_api_key: str = ""
    ollama_base_url: str = "https://ollama.com"
    ollama_local_base_url: str = "http://localhost:11434"
    ollama_model: str = "gpt-oss:120b"
    ollama_local_model: str = "llama3.1:8b"
    ollama_embed_model: str = "qwen3-embedding:0.6b"
    semantic_scholar_api_key: str = ""
    database_url: str = "sqlite:///./researchlens.db"
    storage_dir: Path = Path("./storage")
    frontend_origin: str = "http://localhost:5173"
    max_upload_mb: int = 50


@lru_cache
def get_settings() -> Settings:
    return Settings()
