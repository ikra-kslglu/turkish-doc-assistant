from docqa.chunking import chunk_sections
from docqa.loaders import Section, load_document
from docqa.text import split_sentences, tokenize, turkish_lower

from conftest import SAMPLE_DIR


def test_turkish_lower_handles_dotted_and_dotless_i():
    assert turkish_lower("IŞIK İZMİR") == "ışık izmir"
    assert turkish_lower("İzin") == "izin"


def test_prefix_stemming_matches_inflected_forms():
    assert tokenize("izinlerinizi")[0] == tokenize("izinler")[0] == "izinl"
    assert "ve" not in tokenize("izin ve rapor", prefix_len=0)


def test_sentence_split_keeps_abbreviations_and_decimals():
    sents = split_sentences("Örn. bu bir cümle. Fiyat 1.250 TL'dir. Yeni cümle!")
    assert sents == ["Örn. bu bir cümle.", "Fiyat 1.250 TL'dir.", "Yeni cümle!"]


def test_markdown_loader_uses_headings_as_locations():
    sections = load_document(SAMPLE_DIR / "calisan_el_kitabi.md")
    locations = [s.location for s in sections]
    assert "Yıllık İzin" in locations
    assert all(s.text for s in sections)


def test_chunks_respect_size_and_overlap():
    text = " ".join(f"Bu {i}. örnek cümledir." for i in range(200))
    chunks = chunk_sections([Section("a.txt", "tamamı", text)], chunk_size=300, overlap=60)
    assert len(chunks) > 5
    assert all(len(c.text) <= 300 for c in chunks)
    # consecutive chunks share text (overlap)
    last_sentence = chunks[0].text.split(". ")[-1]
    assert last_sentence.rstrip(".") in chunks[1].text
    assert [c.id for c in chunks] == list(range(len(chunks)))
