"""Turkish-aware text normalisation and tokenisation.

Two details matter for Turkish that generic NLP code gets wrong:

1. Case folding. Python's ``str.lower()`` maps "I" to "i" and "İ" to "i̇"
   (i + combining dot). In Turkish, "I" lowers to "ı" and "İ" to "i".
2. Morphology. Turkish is agglutinative ("izin", "izinler", "iznini",
   "izinlerinizi"...), so exact-token matching misses most variants. A simple,
   well-studied trick for Turkish retrieval is prefix stemming: keep the first
   five characters of each word ("F5 stemming", Can et al., 2008). It is crude,
   language-agnostic in code, and surprisingly competitive with real stemmers.
"""

from __future__ import annotations

import re
import unicodedata

_WORD_RE = re.compile(r"\w+", re.UNICODE)

# Very frequent words that carry no retrieval signal.
TURKISH_STOPWORDS = frozenset(
    """
    acaba ama ancak bazı belki ben bile bir biri birkaç biz bu buna bunda bundan
    bunu bunun da daha de defa diye en gibi göre hem hep her hiç için ile ise
    kadar ki kim mi mı mu mü nasıl ne neden nerede nereye niye o olan olarak
    olduğu oldu olur onlar ona ondan onu onun sen siz şey şu şuna şunu tüm ve
    veya ya yani çok çünkü
    """.split()
)


def turkish_lower(text: str) -> str:
    """Lower-case text using Turkish casing rules."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def normalize_whitespace(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    # Join words hyphenated across PDF line breaks: "yönet-\nmelik" -> "yönetmelik"
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = re.sub(r"[ \t ]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str, prefix_len: int = 5, remove_stopwords: bool = True) -> list[str]:
    """Tokenise for lexical (BM25) retrieval: Turkish lower-case, stopwords, F5 stems."""
    tokens = _WORD_RE.findall(turkish_lower(text))
    if remove_stopwords:
        tokens = [t for t in tokens if t not in TURKISH_STOPWORDS]
    if prefix_len:
        tokens = [t[:prefix_len] for t in tokens]
    return tokens


_ABBREVIATIONS = ("vb", "vs", "örn", "bkz", "sn", "dr", "prof", "doç", "a.ş", "ltd", "md", "s")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?…])\s+(?=[A-ZÇĞİÖŞÜ0-9\"'(\-•])")


def split_sentences(text: str) -> list[str]:
    """Split text into sentences, avoiding splits after common Turkish abbreviations
    and keeping list items / short lines as their own units."""
    sentences: list[str] = []
    for block in re.split(r"\n+", text):
        block = block.strip()
        if not block:
            continue
        parts = _SENT_SPLIT_RE.split(block)
        merged: list[str] = []
        for part in parts:
            if merged:
                prev_word = merged[-1].rsplit(" ", 1)[-1].rstrip(".").lower()
                if prev_word in _ABBREVIATIONS or re.fullmatch(r"\d+", prev_word):
                    merged[-1] = f"{merged[-1]} {part}"
                    continue
            merged.append(part)
        sentences.extend(merged)
    return sentences


def stem_coverage(query: str, text: str) -> float:
    """Share of the query's word stems that occur in ``text`` (0..1).

    A question phrased in the document's own words covers most of its best match
    (median ≈ 0.75 on the legislation set); an everyday paraphrase covers far
    less (≈ 0.40). Adaptive query rewriting uses this to decide when to rewrite."""
    q = set(tokenize(query))
    return len(q & set(tokenize(text))) / len(q) if q else 0.0
