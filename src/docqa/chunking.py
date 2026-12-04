"""Sentence-aware chunking with overlap.

Chunks never cut a sentence in half, and neighbouring chunks share their last
sentences (up to ``overlap`` characters) so an answer that straddles a boundary
is still retrievable from one chunk.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path

from .loaders import Section
from .text import split_sentences


@dataclass
class Chunk:
    id: int
    source: str
    location: str
    text: str

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def citation(self) -> str:
        return f"{self.source}, {self.location}"


def chunk_sections(sections: list[Section], chunk_size: int = 800, overlap: int = 150) -> list[Chunk]:
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[Chunk] = []
    for section in sections:
        sentences = split_sentences(section.text)
        current: list[str] = []
        length = 0
        for sentence in sentences:
            if current and length + len(sentence) + 1 > chunk_size:
                chunks.append(Chunk(len(chunks), section.source, section.location, " ".join(current)))
                # carry trailing sentences forward as overlap
                carried: list[str] = []
                carried_len = 0
                for prev in reversed(current):
                    if carried_len + len(prev) + 1 > overlap:
                        break
                    carried.insert(0, prev)
                    carried_len += len(prev) + 1
                current, length = carried, carried_len
            current.append(sentence)
            length += len(sentence) + 1
        if current:
            text = " ".join(current)
            # skip a trailing chunk that is pure overlap of the previous one
            if not (chunks and chunks[-1].source == section.source
                    and chunks[-1].location == section.location
                    and text in chunks[-1].text):
                chunks.append(Chunk(len(chunks), section.source, section.location, text))
    return chunks


def document_title(source: str) -> str:
    """A readable name from a file name: "4857_is_kanunu.pdf" -> "4857 is kanunu"."""
    return Path(source).stem.replace("_", " ").replace("-", " ")


def add_chunk_headers(chunks: list[Chunk]) -> list[Chunk]:
    """Prefix every chunk with where it comes from ("4857 is kanunu — Madde 41 — Fazla çalışma ücreti").

    The second and later chunks of a long article otherwise lose its number and title,
    which are often the best match for a question ("fazla mesai ücreti")."""
    return [replace(c, text=f"{document_title(c.source)} — {c.location}\n{c.text}") for c in chunks]
