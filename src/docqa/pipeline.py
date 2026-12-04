"""End-to-end RAG pipeline: index documents, then retrieve + generate cited answers."""

from __future__ import annotations

import json
import re
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .chunking import Chunk, add_chunk_headers, chunk_sections
from .config import Settings
from .jsonutil import extract_json
from .loaders import collect_files, load_document
from .prompts import NOT_FOUND, REWRITE_PROMPT, REWRITE_SYSTEM, build_prompt, get_system_prompt
from .providers import LLM, Embedder, get_embedder, get_llm
from .store import RRF_K, Hit, VectorIndex
from .text import stem_coverage, turkish_lower

_CITATION_RE = re.compile(r"\[(\d+)\]")


@dataclass
class Source:
    number: int
    source: str
    location: str
    text: str


@dataclass
class Answer:
    question: str
    text: str
    sources: list[Source]  # sources the answer actually cited
    retrieved: list[Hit] = field(repr=False)
    found: bool = True
    latency_s: float = 0.0

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "answer": self.text,
            "found": self.found,
            "sources": [s.__dict__ for s in self.sources],
            "latency_s": round(self.latency_s, 2),
        }


_FOREIGN_SCRIPT_RE = re.compile(r"[^\u0000-\u024F\u2000-\u206F]")  # anything beyond Latin + punctuation


def is_plausible_rewrite(text: str) -> bool:
    """Drop rewrites with stray characters from other scripts (e.g. "Kişisel Verileri 保護 Kurulu")."""
    return 3 <= len(text) <= 300 and not _FOREIGN_SCRIPT_RE.search(text)


def parse_citations(answer: str, hits: list[Hit]) -> list[Source]:
    """Map [n] markers in the answer back to retrieved chunks; ignore invalid numbers."""
    seen: list[int] = []
    for m in _CITATION_RE.finditer(answer):
        n = int(m.group(1))
        if 1 <= n <= len(hits) and n not in seen:
            seen.append(n)
    return [Source(n, hits[n - 1].chunk.source, hits[n - 1].chunk.location, hits[n - 1].chunk.text) for n in seen]


def is_not_found(answer: str) -> bool:
    a = turkish_lower(answer)
    return turkish_lower(NOT_FOUND.rstrip(".")) in a or "dokümanlarda yer almıyor" in a


class DocAssistant:
    def __init__(
        self,
        settings: Settings | None = None,
        llm: LLM | None = None,
        embedder: Embedder | None = None,
        index: VectorIndex | None = None,
    ):
        self.settings = settings or Settings.from_env()
        self._llm = llm
        self._embedder = embedder
        self.index = index
        self._rewrite_cache: dict[str, list[str]] = {}
        self._rewrite_cache_loaded = False

    # Providers are created lazily, so e.g. BM25-only evaluation needs no API key.
    @property
    def llm(self) -> LLM:
        if self._llm is None:
            self._llm = get_llm(self.settings)
        return self._llm

    @property
    def embedder(self) -> Embedder:
        if self._embedder is None:
            self._embedder = get_embedder(self.settings)
        return self._embedder

    @property
    def needs_embeddings(self) -> bool:
        return self.settings.retrieval_mode in {"dense", "hybrid"}

    # ------------------------------------------------------------- indexing
    def build_index(self, paths: list[str | Path], save: bool = True) -> VectorIndex:
        sections = []
        for f in collect_files(paths):
            sections.extend(load_document(f))
        chunks: list[Chunk] = chunk_sections(sections, self.settings.chunk_size, self.settings.chunk_overlap)
        if self.settings.chunk_headers:
            chunks = add_chunk_headers(chunks)

        embeddings = None
        meta = {"files": sorted({c.source for c in chunks}), "num_chunks": len(chunks),
                "chunk_size": self.settings.chunk_size, "chunk_overlap": self.settings.chunk_overlap,
                "chunk_headers": self.settings.chunk_headers}
        if self.needs_embeddings:
            embeddings = self.embedder.embed_documents([c.text for c in chunks])
            meta["embedder"] = self.embedder.name
        self.index = VectorIndex(chunks, embeddings, meta)
        if save:
            self.index.save(self.settings.index_dir)
        return self.index

    def load_index(self) -> VectorIndex:
        self.index = VectorIndex.load(self.settings.index_dir)
        if bool(self.index.meta.get("chunk_headers")) != self.settings.chunk_headers:
            raise RuntimeError(
                f"Index in {self.settings.index_dir} was built with chunk_headers="
                f"{bool(self.index.meta.get('chunk_headers'))}; rebuild it (--rebuild) or use another --index-dir."
            )
        built_with = self.index.meta.get("embedder")
        if self.needs_embeddings:
            if built_with is None:
                raise RuntimeError("Index was built without embeddings; rebuild it or use RETRIEVAL_MODE=bm25.")
            if built_with != self.embedder.name:
                raise RuntimeError(
                    f"Index was built with {built_with} but the current embedder is {self.embedder.name}. "
                    "Rebuild the index with `docqa index`."
                )
        return self.index

    # ------------------------------------------------------------ answering
    @property
    def _rewrite_cache_path(self) -> Path:
        return Path(self.settings.index_dir) / "rewrites.json"

    def _load_rewrite_cache(self) -> None:
        """Rewrites are stored per LLM next to the index, so repeated or resumed
        evaluations reuse them instead of spending API calls (and stay reproducible)."""
        if self._rewrite_cache_loaded:
            return
        self._rewrite_cache_loaded = True
        try:
            data = json.loads(self._rewrite_cache_path.read_text(encoding="utf-8"))
            self._rewrite_cache = data.get(self.llm.name, {})
        except (FileNotFoundError, ValueError):
            pass

    def _save_rewrite_cache(self) -> None:
        path = self._rewrite_cache_path
        if not path.parent.exists():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            data = {}
        data[self.llm.name] = self._rewrite_cache
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(path)

    def rewrite_query(self, question: str, n: int = 2) -> list[str]:
        """Ask the LLM for formal re-phrasings of a colloquial question (cached).

        A reply that isn't valid JSON falls back to no rewrites. API errors (e.g. an
        exhausted quota) are raised: silently searching without rewrites would make
        an evaluation of query rewriting measure something else."""
        self._load_rewrite_cache()
        if question not in self._rewrite_cache:
            reply = self.llm.generate(REWRITE_SYSTEM, REWRITE_PROMPT.format(n=n, question=question))
            try:
                raw = extract_json(reply)
                rewrites = [str(r).strip() for r in raw if str(r).strip()] if isinstance(raw, list) else []
                rewrites = [r for r in rewrites if is_plausible_rewrite(r)]
            except ValueError:
                rewrites = []
            self._rewrite_cache[question] = rewrites[:n]
            self._save_rewrite_cache()
        return self._rewrite_cache[question]

    def _search(self, query: str, k: int, mode: str) -> list[Hit]:
        query_vec = self.embedder.embed_query(query) if mode in {"dense", "hybrid"} else None
        return self.index.search(query, query_vec, k, mode)

    def retrieve(self, question: str, k: int | None = None, mode: str | None = None) -> list[Hit]:
        if self.index is None:
            self.load_index()
        mode = mode or self.settings.retrieval_mode
        k = k or self.settings.top_k
        if not self.settings.query_rewrite:
            return self._search(question, k, mode)
        if self.settings.rewrite_threshold > 0:
            # Adaptive: keep the plain search when its best passage already shares most of
            # the question's words; rewrite only questions phrased unlike the documents.
            plain = self._search(question, k, mode)
            if plain and stem_coverage(question, plain[0].chunk.text) >= self.settings.rewrite_threshold:
                return plain
        rewrites = self.rewrite_query(question)
        if not rewrites:
            return self._search(question, k, mode)

        # Multi-query retrieval: search with the original and each rewrite, fuse ranks (RRF).
        # The original can be weighted up so that vague rewrites of an already precise
        # question cannot outvote it.
        scores: dict[int, float] = defaultdict(float)
        chunks = {}
        weighted = [(question, self.settings.original_weight)] + [(r, 1.0) for r in rewrites]
        for query, weight in weighted:
            for rank, hit in enumerate(self._search(query, max(3 * k, 10), mode)):
                scores[hit.chunk.id] += weight / (RRF_K + rank + 1)
                chunks[hit.chunk.id] = hit.chunk
        top = sorted(scores, key=scores.get, reverse=True)[:k]
        return [Hit(chunks[i], scores[i]) for i in top]

    def ask(self, question: str) -> Answer:
        start = time.perf_counter()
        question = question.strip()
        if not question:
            raise ValueError("Question is empty.")
        hits = self.retrieve(question)
        version = self.settings.prompt_version
        text = self.llm.generate(get_system_prompt(version), build_prompt(question, hits))
        cited = parse_citations(text, hits)
        if version >= 2:
            # An answer with valid citations is an answer, even if the model also hedged.
            found = bool(cited) or not is_not_found(text)
        else:
            found = not is_not_found(text)
        sources = cited if found else []
        return Answer(question, text, sources, hits, found, time.perf_counter() - start)
