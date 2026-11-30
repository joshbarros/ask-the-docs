from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str | None
    openrouter_base: str
    openrouter_model: str
    cors_origins: tuple[str, ...]
    hf_token: str | None
    embeddings_enabled: bool
    embedding_model: str
    chunking: str
    chunk_size: int
    overlap: int
    rerank_enabled: bool
    rerank_model: str
    rerank_pool: int

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openrouter_api_key)


def get_settings() -> Settings:
    origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,https://ai.josuebarros.com")
    return Settings(
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
        openrouter_base=os.getenv("OPENROUTER_BASE", "https://openrouter.ai/api/v1"),
        openrouter_model=os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat"),
        cors_origins=tuple(o.strip() for o in origins.split(",") if o.strip()),
        hf_token=os.getenv("HF_TOKEN"),
        embeddings_enabled=os.getenv("EMBEDDINGS_ENABLED", "1") == "1",
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        chunking=os.getenv("CHUNKING", "fixed"),
        chunk_size=int(os.getenv("CHUNK_SIZE", "600")),
        overlap=int(os.getenv("OVERLAP", "100")),
        rerank_enabled=os.getenv("RERANK_ENABLED", "0") == "1",
        rerank_model=os.getenv("RERANK_MODEL", "Xenova/ms-marco-MiniLM-L-6-v2"),
        rerank_pool=int(os.getenv("RERANK_POOL", "12")),
    )


settings = get_settings()
