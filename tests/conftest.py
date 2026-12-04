"""Offline test doubles: no network, no API keys, no model downloads."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from docqa.config import Settings  # noqa: E402
from docqa.text import tokenize  # noqa: E402

SAMPLE_DIR = Path(__file__).resolve().parents[1] / "data" / "sample"


class HashEmbedder:
    """Deterministic bag-of-stems embedding via feature hashing."""

    name = "test:hash"

    def __init__(self, dim: int = 512):
        self.dim = dim

    def _vec(self, text: str) -> np.ndarray:
        v = np.zeros(self.dim, dtype=np.float32)
        for tok in tokenize(text):
            v[int(hashlib.md5(tok.encode()).hexdigest(), 16) % self.dim] += 1
        return v

    def embed_documents(self, texts):
        return np.stack([self._vec(t) for t in texts])

    def embed_query(self, text):
        return self._vec(text)


class FakeLLM:
    """Returns a canned answer and records the prompt it received."""

    name = "test:fake"

    def __init__(self, reply: str = "Yıllık izniniz 21 iş günüdür [1]."):
        self.reply = reply
        self.last_prompt = ""

    def generate(self, system: str, prompt: str) -> str:
        self.last_prompt = prompt
        return self.reply


@pytest.fixture
def settings(tmp_path):
    return Settings(llm_provider="ollama", embed_provider="ollama", index_dir=tmp_path / "index", query_rewrite=False)
