"""On-disk index: chunks + normalised embeddings + BM25, with hybrid search.

Hybrid search combines dense (semantic) and BM25 (lexical) rankings with
Reciprocal Rank Fusion. RRF only uses ranks, so the two very differently scaled
scores never need to be calibrated against each other.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .bm25 import BM25
from .chunking import Chunk
from .text import tokenize

RRF_K = 60


@dataclass
class Hit:
    chunk: Chunk
    score: float


def _normalize(vectors: np.ndarray) -> np.ndarray:
    vectors = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.clip(norms, 1e-12, None)


class VectorIndex:
    def __init__(self, chunks: list[Chunk], embeddings: np.ndarray | None, meta: dict | None = None):
        self.chunks = chunks
        self.embeddings = _normalize(embeddings) if embeddings is not None and len(chunks) else None
        self.meta = meta or {}
        self.bm25 = BM25([tokenize(c.text) for c in chunks])

    def __len__(self) -> int:
        return len(self.chunks)

    # ---------- search ----------
    def dense_scores(self, query_vec: np.ndarray) -> np.ndarray:
        if self.embeddings is None:
            raise RuntimeError("This index has no embeddings; use retrieval_mode='bm25'.")
        return self.embeddings @ _normalize(query_vec).reshape(-1)

    def search(self, query: str, query_vec: np.ndarray | None, k: int = 4, mode: str = "hybrid") -> list[Hit]:
        if not self.chunks:
            return []
        k = min(k, len(self.chunks))

        if mode == "bm25":
            scores = self.bm25.scores(tokenize(query))
        elif mode == "dense":
            scores = self.dense_scores(query_vec)
        elif mode == "hybrid":
            dense = self.dense_scores(query_vec)
            lexical = self.bm25.scores(tokenize(query))
            scores = np.zeros(len(self.chunks), dtype=np.float32)
            for ranking in (np.argsort(-dense), np.argsort(-lexical)):
                ranks = np.empty_like(ranking)
                ranks[ranking] = np.arange(len(ranking))
                scores += 1.0 / (RRF_K + ranks + 1)
        else:
            raise ValueError(f"Unknown mode {mode!r}")

        top = np.argsort(-scores)[:k]
        return [Hit(self.chunks[i], float(scores[i])) for i in top]

    # ---------- persistence ----------
    def save(self, directory: str | Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        with open(directory / "chunks.jsonl", "w", encoding="utf-8") as f:
            for c in self.chunks:
                f.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")
        if self.embeddings is not None:
            np.save(directory / "embeddings.npy", self.embeddings)
        (directory / "meta.json").write_text(json.dumps(self.meta, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, directory: str | Path) -> "VectorIndex":
        directory = Path(directory)
        if not (directory / "chunks.jsonl").exists():
            raise FileNotFoundError(f"No index in {directory}. Run `docqa index <files>` first.")
        with open(directory / "chunks.jsonl", encoding="utf-8") as f:
            chunks = [Chunk(**json.loads(line)) for line in f if line.strip()]
        emb_path = directory / "embeddings.npy"
        embeddings = np.load(emb_path) if emb_path.exists() else None
        meta = json.loads((directory / "meta.json").read_text(encoding="utf-8"))
        return cls(chunks, embeddings, meta)
