import numpy as np

from docqa.bm25 import BM25
from docqa.chunking import Chunk
from docqa.store import VectorIndex
from docqa.text import tokenize

from conftest import HashEmbedder


def _chunks():
    texts = [
        "Yıllık izin süresi kıdeme göre 16 ile 27 iş günü arasındadır.",
        "Uzaktan çalışan personele aylık internet ödeneği verilir.",
        "Parolalar en az 14 karakter olmalıdır.",
    ]
    return [Chunk(i, "doc.md", f"bölüm {i}", t) for i, t in enumerate(texts)]


def test_bm25_ranks_relevant_doc_first():
    chunks = _chunks()
    bm25 = BM25([tokenize(c.text) for c in chunks])
    scores = bm25.scores(tokenize("izinlerim kaç gün?"))
    assert int(np.argmax(scores)) == 0
    assert bm25.scores(tokenize("tamamen alakasız kelimeler")).sum() == 0


def test_all_modes_find_the_answer_and_index_roundtrips(tmp_path):
    chunks = _chunks()
    emb = HashEmbedder()
    index = VectorIndex(chunks, emb.embed_documents([c.text for c in chunks]), {"embedder": emb.name})
    q = "parola kaç karakter olmalı"
    for mode in ("bm25", "dense", "hybrid"):
        assert index.search(q, emb.embed_query(q), k=1, mode=mode)[0].chunk.id == 2

    index.save(tmp_path)
    loaded = VectorIndex.load(tmp_path)
    assert [c.text for c in loaded.chunks] == [c.text for c in chunks]
    assert loaded.meta["embedder"] == "test:hash"
    np.testing.assert_allclose(loaded.embeddings, index.embeddings)


def test_k_larger_than_index_is_safe():
    chunks = _chunks()
    index = VectorIndex(chunks, None)
    assert len(index.search("izin", None, k=10, mode="bm25")) == 3
