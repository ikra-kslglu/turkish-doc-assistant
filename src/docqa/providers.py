"""LLM and embedding providers behind one small interface.

Swap providers with environment variables only:

    LLM_PROVIDER=gemini|openai|ollama
    EMBED_PROVIDER=local|gemini|openai|ollama

Cloud SDKs are imported lazily, so you only install what you use.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Protocol, TypeVar

import numpy as np

from .config import Settings

T = TypeVar("T")


class LLM(Protocol):
    name: str

    def generate(self, system: str, prompt: str) -> str: ...


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


# --------------------------------------------------------------------- helpers
class QuotaExceeded(RuntimeError):
    """A daily/plan quota is used up: retrying now won't help, try again later."""


def is_daily_quota(err: Exception) -> bool:
    msg = str(err).lower().replace(" ", "")
    return "perday" in msg or "requestsperday" in msg


def _is_transient(err: Exception) -> bool:
    if is_daily_quota(err):
        return False
    msg = str(err).lower()
    return any(s in msg for s in ("429", "rate", "resource_exhausted", "quota", "503", "unavailable", "timeout"))


_RETRY_AFTER_RE = re.compile(r"retry in ([\d.]+)\s*s|retryDelay['\"]?\s*[:=]\s*['\"]?(\d+(?:\.\d+)?)s", re.IGNORECASE)


def retry_after_seconds(err: Exception) -> float | None:
    """The wait the API asks for, e.g. Gemini's "Please retry in 11.98s" / retryDelay '11s'."""
    m = _RETRY_AFTER_RE.search(str(err))
    if not m:
        return None
    return float(m.group(1) or m.group(2))


def with_retry(fn: Callable[[], T], attempts: int = 6, base_delay: float = 2.0, max_wait: float = 90.0) -> T:
    """Retry transient API errors (e.g. per-minute rate limits).

    Waits as long as the API asks for when it says so, otherwise backs off
    exponentially. A used-up *daily* quota is raised at once as QuotaExceeded."""
    for attempt in range(attempts):
        try:
            return fn()
        except Exception as err:  # noqa: BLE001 - SDKs raise different types
            if is_daily_quota(err):
                raise QuotaExceeded(f"Daily API quota exhausted: {str(err)[:300]}") from err
            if attempt == attempts - 1 or not _is_transient(err):
                raise
            asked = retry_after_seconds(err)
            wait = asked + 1.0 if asked is not None else base_delay * 2**attempt
            time.sleep(min(wait, max_wait))
    raise AssertionError("unreachable")


def _batched(items: list[str], size: int):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def _require_key(*names: str) -> str:
    for n in names:
        if os.environ.get(n):
            return os.environ[n]
    raise RuntimeError(f"Missing API key: set {' or '.join(names)} in your environment or .env file.")


def _post_json(url: str, payload: dict, timeout: float = 300) -> dict:
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as err:  # Ollama answered, but with an error (e.g. model not found)
        detail = err.read().decode("utf-8", "replace")
        try:
            detail = json.loads(detail).get("error", detail)
        except ValueError:
            pass
        hint = f" Run `ollama pull {payload.get('model')}` or check `ollama list`." if err.code == 404 else ""
        raise RuntimeError(f"Ollama returned HTTP {err.code}: {detail}.{hint}") from err
    except urllib.error.URLError as err:
        raise RuntimeError(f"Could not reach Ollama at {url}. Is `ollama serve` running?") from err


# ------------------------------------------------------------------------ LLMs
class GeminiLLM:
    def __init__(self, model: str, temperature: float):
        from google import genai

        self.client = genai.Client(api_key=_require_key("GEMINI_API_KEY", "GOOGLE_API_KEY"))
        self.model, self.temperature = model, temperature
        self.name = f"gemini:{model}"

    def generate(self, system: str, prompt: str) -> str:
        from google.genai import types

        config = types.GenerateContentConfig(system_instruction=system, temperature=self.temperature)
        resp = with_retry(
            lambda: self.client.models.generate_content(model=self.model, contents=prompt, config=config)
        )
        return (resp.text or "").strip()


class OpenAILLM:
    def __init__(self, model: str, temperature: float):
        from openai import OpenAI

        self.client = OpenAI(api_key=_require_key("OPENAI_API_KEY"))
        self.model, self.temperature = model, temperature
        self.name = f"openai:{model}"

    def generate(self, system: str, prompt: str) -> str:
        resp = with_retry(
            lambda: self.client.chat.completions.create(
                model=self.model,
                temperature=self.temperature,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            )
        )
        return (resp.choices[0].message.content or "").strip()


class OllamaLLM:
    """Runs fully on your machine: `ollama pull qwen3:4b-instruct` first."""

    def __init__(self, model: str, temperature: float, host: str):
        self.model, self.temperature, self.host = model, temperature, host.rstrip("/")
        self.name = f"ollama:{model}"

    def generate(self, system: str, prompt: str) -> str:
        data = _post_json(
            f"{self.host}/api/chat",
            {
                "model": self.model,
                "stream": False,
                "options": {"temperature": self.temperature},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            },
        )
        return data["message"]["content"].strip()


# ------------------------------------------------------------------ embedders
class LocalEmbedder:
    """sentence-transformers on CPU. Free, offline, no API key.

    E5 models are trained with "query: " / "passage: " prefixes; leaving them out
    measurably hurts retrieval, so they are added here.
    """

    def __init__(self, model: str):
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model)
        self.is_e5 = "e5" in model.lower()
        self.name = f"local:{model}"

    def _encode(self, texts: list[str], prefix: str) -> np.ndarray:
        if self.is_e5:
            texts = [prefix + t for t in texts]
        return self.model.encode(texts, normalize_embeddings=True, batch_size=32, show_progress_bar=len(texts) > 64)

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return self._encode(texts, "passage: ")

    def embed_query(self, text: str) -> np.ndarray:
        return self._encode([text], "query: ")[0]


class GeminiEmbedder:
    def __init__(self, model: str):
        from google import genai

        self.client = genai.Client(api_key=_require_key("GEMINI_API_KEY", "GOOGLE_API_KEY"))
        self.model = model
        self.name = f"gemini:{model}"

    def _embed(self, texts: list[str], task_type: str) -> np.ndarray:
        from google.genai import types

        config = types.EmbedContentConfig(task_type=task_type)
        vectors = []
        for batch in _batched(texts, 100):
            resp = with_retry(
                lambda b=batch: self.client.models.embed_content(model=self.model, contents=b, config=config)
            )
            vectors.extend(e.values for e in resp.embeddings)
        return np.array(vectors, dtype=np.float32)

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        return self._embed(texts, "RETRIEVAL_DOCUMENT")

    def embed_query(self, text: str) -> np.ndarray:
        return self._embed([text], "RETRIEVAL_QUERY")[0]


class OpenAIEmbedder:
    def __init__(self, model: str):
        from openai import OpenAI

        self.client = OpenAI(api_key=_require_key("OPENAI_API_KEY"))
        self.model = model
        self.name = f"openai:{model}"

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        vectors = []
        for batch in _batched(texts, 256):
            resp = with_retry(lambda b=batch: self.client.embeddings.create(model=self.model, input=b))
            vectors.extend(d.embedding for d in resp.data)
        return np.array(vectors, dtype=np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed_documents([text])[0]


class OllamaEmbedder:
    def __init__(self, model: str, host: str):
        self.model, self.host = model, host.rstrip("/")
        self.name = f"ollama:{model}"

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        vectors = []
        for batch in _batched(texts, 32):
            data = _post_json(f"{self.host}/api/embed", {"model": self.model, "input": batch})
            vectors.extend(data["embeddings"])
        return np.array(vectors, dtype=np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed_documents([text])[0]


# -------------------------------------------------------------------- factory
def get_llm(settings: Settings) -> LLM:
    p, m, t = settings.llm_provider, settings.llm_model, settings.temperature
    if p == "gemini":
        return GeminiLLM(m, t)
    if p == "openai":
        return OpenAILLM(m, t)
    return OllamaLLM(m, t, settings.ollama_host)


def get_embedder(settings: Settings) -> Embedder:
    p, m = settings.embed_provider, settings.embed_model
    if p == "local":
        return LocalEmbedder(m)
    if p == "gemini":
        return GeminiEmbedder(m)
    if p == "openai":
        return OpenAIEmbedder(m)
    return OllamaEmbedder(m, settings.ollama_host)
