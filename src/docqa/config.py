"""Runtime settings, read from environment variables (or a .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# Sensible defaults per provider. Override with LLM_MODEL / EMBED_MODEL.
DEFAULT_LLM_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "openai": "gpt-4.1-mini",
    "ollama": "qwen3:4b-instruct",
}

DEFAULT_EMBED_MODELS = {
    "local": "intfloat/multilingual-e5-small",
    "gemini": "gemini-embedding-001",
    "openai": "text-embedding-3-small",
    "ollama": "bge-m3",
}


@dataclass
class Settings:
    llm_provider: str = "gemini"
    llm_model: str = ""
    embed_provider: str = "local"
    embed_model: str = ""
    ollama_host: str = "http://127.0.0.1:11434"
    temperature: float = 0.1

    chunk_size: int = 800  # characters
    chunk_overlap: int = 150  # characters
    chunk_headers: bool = False  # prefix each chunk with its document and location
    top_k: int = 4
    retrieval_mode: str = "hybrid"  # dense | bm25 | hybrid
    query_rewrite: bool = True  # LLM rewrites the question into formal terms before searching
    original_weight: float = 1.0  # weight of the user's own question vs. each rewrite in rank fusion
    rewrite_threshold: float = 0.6  # >0: rewrite only when the plain search covers less than this share of the question
    prompt_version: int = 2

    index_dir: Path = field(default_factory=lambda: Path("index"))

    def __post_init__(self) -> None:
        self.llm_provider = self.llm_provider.lower()
        self.embed_provider = self.embed_provider.lower()
        if self.llm_provider not in DEFAULT_LLM_MODELS:
            raise ValueError(f"Unknown LLM_PROVIDER: {self.llm_provider!r}")
        if self.embed_provider not in DEFAULT_EMBED_MODELS:
            raise ValueError(f"Unknown EMBED_PROVIDER: {self.embed_provider!r}")
        if self.retrieval_mode not in {"dense", "bm25", "hybrid"}:
            raise ValueError(f"Unknown RETRIEVAL_MODE: {self.retrieval_mode!r}")
        self.llm_model = self.llm_model or DEFAULT_LLM_MODELS[self.llm_provider]
        self.embed_model = self.embed_model or DEFAULT_EMBED_MODELS[self.embed_provider]
        self.index_dir = Path(self.index_dir)

    @classmethod
    def from_env(cls, **overrides) -> Settings:
        load_dotenv()
        env = os.environ.get
        values = dict(
            llm_provider=env("LLM_PROVIDER", "gemini"),
            llm_model=env("LLM_MODEL", ""),
            embed_provider=env("EMBED_PROVIDER", "local"),
            embed_model=env("EMBED_MODEL", ""),
            ollama_host=env("OLLAMA_HOST", "http://127.0.0.1:11434"),
            temperature=float(env("TEMPERATURE", "0.1")),
            chunk_size=int(env("CHUNK_SIZE", "800")),
            chunk_overlap=int(env("CHUNK_OVERLAP", "150")),
            chunk_headers=env("CHUNK_HEADERS", "0").strip().lower() in {"1", "true", "yes", "on"},
            top_k=int(env("TOP_K", "4")),
            retrieval_mode=env("RETRIEVAL_MODE", "hybrid"),
            query_rewrite=env("QUERY_REWRITE", "1").strip().lower() in {"1", "true", "yes", "on"},
            prompt_version=int(env("PROMPT_VERSION", "2")),
            original_weight=float(env("ORIGINAL_WEIGHT", "1.0")),
            rewrite_threshold=float(env("REWRITE_THRESHOLD", "0.6")),
            index_dir=Path(env("INDEX_DIR", "index")),
        )
        values.update({k: v for k, v in overrides.items() if v is not None})
        return cls(**values)
