import json

from docqa.chunking import Chunk
from docqa.evaluate import bootstrap_ci, load_eval_set
from docqa.generate import deduplicate, extract_json, generate_eval_set, save_jsonl, validate_item
from docqa.loaders import split_legal_articles
from docqa.review import drop_ids, review

PAGE_1 = """KİŞİSEL VERİLERİN KORUNMASI KANUNU
Kanun No. 6698
BİRİNCİ BÖLÜM
Amaç
MADDE 1- (1) Bu Kanunun amacı, kişisel verilerin işlenmesinde temel hak ve özgürlükleri korumaktır.
Kapsam
MADDE 2- (1) Bu Kanun hükümleri, kişisel verileri işleyen gerçek ve tüzel kişiler hakkında uygulanır.
3"""

PAGE_2 = """Tanımlar
MADDE 3- (1) Bu Kanunun uygulanmasında; açık rıza, belirli bir konuya ilişkin rızadır.
Genel ilkeler
Madde 4 – (1) Kişisel veriler, ancak bu Kanunda öngörülen usul ve esaslara uygun olarak işlenebilir.
Kişisel verilerin işlenme şartları
MADDE 5. - (1) Kişisel veriler ilgili kişinin açık rızası olmaksızın işlenemez.
GEÇİCİ MADDE 1- (1) Bu Kanunun yayımı tarihinden önce işlenen veriler iki yıl içinde uyumlu hâle getirilir."""


def test_split_legal_articles_finds_titles_and_pages():
    sections = split_legal_articles("6698.pdf", [PAGE_1, PAGE_2])
    locs = [s.location for s in sections]
    assert locs[0].startswith("giriş")
    assert "Madde 1 — Amaç (s. 1)" in locs
    assert "Madde 4 — Genel ilkeler (s. 2)" in locs
    assert "Madde 5 — Kişisel verilerin işlenme şartları (s. 2)" in locs
    assert any(loc.startswith("Geçici Madde 1") for loc in locs)
    art2 = next(s for s in sections if s.location.startswith("Madde 2"))
    assert art2.text.startswith("Kapsam")  # title kept with its article
    assert "\n3" not in art2.text  # page-number line removed


def test_non_legal_pdf_falls_back():
    assert split_legal_articles("x.pdf", ["Sadece düz bir metin.", "İkinci sayfa."]) == []


def test_extract_json_tolerates_fences_and_prose():
    assert extract_json('Elbette!\n```json\n[{"a": 1}]\n```') == [{"a": 1}]
    assert extract_json('{"b": 2}') == {"b": 2}


CHUNK = Chunk(0, "kanun.pdf", "Madde 53 — Yıllık izin (s. 21)",
              "Yıllık ücretli izin süresi, hizmet süresi bir yıldan beş yıla kadar olanlara on dört günden az olamaz. "
              "Bu süre, hizmet süresi beş yıldan fazla on beş yıldan az olanlara yirmi günden az olamaz.")


def test_validate_item_requires_verbatim_evidence_and_keywords():
    good = {"question": "Yeni başlayan biri kaç gün tatil yapabilir?", "evidence": "on dört günden az olamaz",
            "keywords": ["on dört gün"], "type": "paraphrase"}
    item = validate_item(good, CHUNK)
    assert item and item["type"] == "paraphrase" and item["source"].startswith("kanun.pdf")

    assert validate_item({**good, "evidence": "otuz günden az olamaz"}, CHUNK) is None  # invented evidence
    assert validate_item({**good, "keywords": ["otuz gün"]}, CHUNK) is None  # invented answer


def test_copied_wording_is_relabelled_direct():
    copied = {"question": "Yıllık ücretli izin süresi on dört günden az olabilir mi?",
              "evidence": "Yıllık ücretli izin süresi", "keywords": ["on dört"], "type": "paraphrase"}
    assert validate_item(copied, CHUNK)["type"] == "direct"


def test_deduplicate():
    items = [{"question": "Yıllık izin kaç gündür?"}, {"question": "Yıllık izin kaç gündür ?"},
             {"question": "Gece çalışması kaç saat sürebilir?"}]
    assert len(deduplicate(items)) == 2


class ScriptedLLM:
    name = "test:scripted"

    def generate(self, system, prompt):
        if "CEVAPLAMADIĞI" in prompt:
            return json.dumps([{"question": "Bu yılın asgari ücreti ne kadar?"}])
        return json.dumps([
            {"question": "Beş yıldan az çalışan kaç gün izin alır?", "evidence": "on dört günden az olamaz",
             "keywords": ["on dört"], "type": "numeric"},
            {"question": "Uydurma bir soru burada?", "evidence": "metinde olmayan kanıt", "keywords": ["x"],
             "type": "direct"},
        ])


def test_generate_eval_set_end_to_end(tmp_path):
    items, stats = generate_eval_set(ScriptedLLM(), [CHUNK], n_chunks=5, log=lambda *_: None)
    assert stats["rejected"] == 1
    assert [it["type"] for it in items] == ["numeric", "unanswerable"]
    assert items[1]["needs_review"] and items[1]["evidence"] is None

    path = tmp_path / "gen.jsonl"
    save_jsonl(items, path)
    loaded = load_eval_set(path)
    assert [i.type for i in loaded] == ["numeric", "unanswerable"]

    # review: drop the unanswerable one (shown first), keep the other
    answers = iter(["d", ""])
    stats = review(path, input_fn=lambda _: next(answers), print_fn=lambda *_: None)
    assert stats == {"kept": 1, "dropped": 1, "edited": 0, "remaining": 0}
    assert [i.type for i in load_eval_set(path)] == ["numeric"]


def test_bootstrap_ci_brackets_the_mean():
    lo, hi = bootstrap_ci([1] * 18 + [0] * 2)
    assert lo < 0.9 < hi and 0.7 < lo and hi <= 1.0


def test_context_dependent_questions_are_rejected():
    q = {"question": "Belirtilen iş kollarında hangi kurallar geçerlidir?", "evidence": "on dört günden az olamaz",
         "keywords": ["on dört"], "type": "direct"}
    assert validate_item(q, CHUNK) is None


def test_drop_ids(tmp_path):
    path = tmp_path / "e.jsonl"
    save_jsonl([{"id": "g001", "question": "a?", "evidence": None, "keywords": [], "type": "unanswerable"},
                {"id": "g002", "question": "b?", "evidence": None, "keywords": [], "type": "unanswerable"}], path)
    stats = drop_ids(path, ["g001", "g999"])
    assert stats == {"dropped": 1, "remaining_questions": 1, "unknown_ids": ["g999"]}
