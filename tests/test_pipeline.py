import pytest

from docqa.evaluate import evaluate_retrieval, load_eval_set
from docqa.pipeline import DocAssistant, is_not_found, parse_citations
from docqa.prompts import NOT_FOUND

from conftest import SAMPLE_DIR, FakeLLM, HashEmbedder

EVAL_FILE = SAMPLE_DIR.parents[1] / "eval" / "questions.jsonl"


@pytest.fixture
def assistant(settings):
    a = DocAssistant(settings, llm=FakeLLM(), embedder=HashEmbedder())
    a.build_index([SAMPLE_DIR])
    return a


def test_ask_returns_cited_answer(assistant):
    ans = assistant.ask("Yedi yıllık çalışanın yıllık izni kaç gün?")
    assert ans.found
    assert ans.sources and ans.sources[0].number == 1
    assert ans.sources[0].source == "calisan_el_kitabi.md"
    # retrieved context is what the LLM saw
    assert "KAYNAKLAR" in assistant.llm.last_prompt
    assert "21 iş günü" in assistant.llm.last_prompt


def test_not_found_answer_has_no_sources(settings):
    a = DocAssistant(settings, llm=FakeLLM(NOT_FOUND), embedder=HashEmbedder())
    a.build_index([SAMPLE_DIR])
    ans = a.ask("Şirket araç veriyor mu?")
    assert not ans.found and ans.sources == []


def test_parse_citations_ignores_out_of_range_numbers(assistant):
    hits = assistant.retrieve("izin", k=2)
    sources = parse_citations("A [2] B [1] C [2] D [9]", hits)
    assert [s.number for s in sources] == [2, 1]


def test_is_not_found_is_case_insensitive():
    assert is_not_found("BU SORUNUN CEVABI VERİLEN DOKÜMANLARDA YER ALMIYOR.")
    assert not is_not_found("İzniniz 16 iş günüdür [1].")


def test_index_is_reloaded_and_embedder_mismatch_is_detected(assistant, settings):
    fresh = DocAssistant(settings, llm=FakeLLM(), embedder=HashEmbedder())
    assert len(fresh.load_index()) == len(assistant.index)

    class OtherEmbedder(HashEmbedder):
        name = "test:other"

    with pytest.raises(RuntimeError, match="Rebuild"):
        DocAssistant(settings, embedder=OtherEmbedder()).load_index()


def test_eval_set_is_well_formed_and_evidence_exists(assistant):
    items = load_eval_set(EVAL_FILE)
    assert len({i.id for i in items}) == len(items)
    corpus = " ".join(c.text for c in assistant.index.chunks).lower()
    for it in items:
        if it.answerable:
            assert it.evidence.lower() in corpus, it.id


def test_bm25_retrieval_baseline(assistant):
    """Regression guard: lexical retrieval alone should already find most answers."""
    result = evaluate_retrieval(assistant, load_eval_set(EVAL_FILE), ["bm25"], k=4)
    hit = result["bm25"]["hit_at_k"]
    assert hit["mean"] >= 0.7 and hit["n"] == 21
    lo, hi = hit["ci"]
    assert lo <= hit["mean"] <= hi
