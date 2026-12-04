import dataclasses
import json

import pytest

from conftest import SAMPLE_DIR, HashEmbedder
from docqa.config import Settings
from docqa.evaluate import EvalItem, Judge, evaluate_answers
from docqa.generate import is_metadata_question
from docqa.pipeline import DocAssistant
from docqa.prompts import NOT_FOUND, SYSTEM_PROMPT_V1, SYSTEM_PROMPT_V2


class RoutingLLM:
    """Answers rewrite prompts with formal phrasings, everything else with a fixed reply."""

    name = "test:routing"

    def __init__(self, reply="Yıllık izin 21 iş günüdür [1].", rewrites=("yıllık ücretli izin süresi",)):
        self.reply, self.rewrites = reply, list(rewrites)
        self.calls = {"rewrite": 0, "answer": 0}
        self.systems = []

    def generate(self, system, prompt):
        if "yeniden yaz" in prompt:
            self.calls["rewrite"] += 1
            return json.dumps(self.rewrites, ensure_ascii=False)
        self.calls["answer"] += 1
        self.systems.append(system)
        return self.reply


def _assistant(tmp_path, llm, **overrides):
    # tests pin the retrieval behaviour they test; the library default (adaptive rewriting) is tested separately
    opts = {"query_rewrite": False, "rewrite_threshold": 0.0, **overrides}
    settings = Settings(llm_provider="ollama", embed_provider="ollama", index_dir=tmp_path / "idx", **opts)
    a = DocAssistant(settings, llm=llm, embedder=HashEmbedder())
    a.build_index([SAMPLE_DIR])
    return a


def test_query_rewrite_is_used_and_cached(tmp_path):
    llm = RoutingLLM(rewrites=["parola uzunluğu", "şifre en az kaç karakter"])
    a = _assistant(tmp_path, llm, query_rewrite=True)
    hits = a.retrieve("Şifrem ne kadar uzun olmalı?", k=3)
    assert len(hits) == 3 and len({h.chunk.id for h in hits}) == 3
    assert any("14 karakter" in h.chunk.text for h in hits)
    a.retrieve("Şifrem ne kadar uzun olmalı?", k=3)
    assert llm.calls["rewrite"] == 1  # cached


def test_rewrite_failure_falls_back_to_plain_search(tmp_path):
    class BrokenLLM(RoutingLLM):
        def generate(self, system, prompt):
            return "not json"

    a = _assistant(tmp_path, BrokenLLM(), query_rewrite=True)
    assert len(a.retrieve("izin", k=2)) == 2


def test_rewrite_off_makes_no_extra_calls(tmp_path):
    llm = RoutingLLM()
    a = _assistant(tmp_path, llm)
    a.ask("Yıllık izin kaç gün?")
    assert llm.calls == {"rewrite": 0, "answer": 1}


@pytest.mark.parametrize("version,expected_found", [(1, False), (2, True)])
def test_hedged_answer_with_citation(tmp_path, version, expected_found):
    """v1 treats 'answer [1] + refusal sentence' as a refusal; v2 keeps the cited answer."""
    llm = RoutingLLM(reply=f"Müşteri verileri aktarılamaz [1]. {NOT_FOUND}")
    a = _assistant(tmp_path, llm, prompt_version=version)
    ans = a.ask("Müşteri dosyalarını bir yapay zekâ aracına yükleyebilir miyim?")
    assert ans.found is expected_found
    assert llm.systems[-1] == (SYSTEM_PROMPT_V1 if version == 1 else SYSTEM_PROMPT_V2)


def test_plain_refusal_is_still_a_refusal_in_v2(tmp_path):
    a = _assistant(tmp_path, RoutingLLM(reply=NOT_FOUND), prompt_version=2)
    assert not a.ask("Şirket araç veriyor mu?").found


class JudgeLLM:
    name = "test:judge"

    def __init__(self, verdict):
        self.verdict, self.calls = verdict, 0

    def generate(self, system, prompt):
        self.calls += 1
        return json.dumps({"correct": self.verdict, "reason": "test"})


def test_judge_only_called_for_strict_failures(tmp_path):
    items = [
        EvalItem("a", "Yıllık izin kaç gün?", "yıllık izni 21 iş günüdür", ["21 iş günü"], "direct"),
        EvalItem("b", "Yıllık izin kaç gün?", "yıllık izni 21 iş günüdür", ["yirmi bir"], "paraphrase"),
        EvalItem("c", "Şirket araç veriyor mu?", None, [], "unanswerable"),
    ]
    a = _assistant(tmp_path, RoutingLLM(reply="Yıllık izin 21 iş günüdür [1]."))
    judge_llm = JudgeLLM(True)
    res = evaluate_answers(a, items, judge=Judge(judge_llm))
    rows = {r["id"]: r for r in res["rows"]}
    assert rows["a"]["correct"] and rows["a"]["judge_correct"]  # strict pass, no call
    assert not rows["b"]["correct"] and rows["b"]["judge_correct"]  # judge rescued it
    assert rows["c"]["judge_correct"] is False  # answered an unanswerable question
    assert judge_llm.calls == 1
    assert res["judge_accuracy"]["mean"] == 1.0 and res["answer_accuracy"]["mean"] == 0.5


def test_metadata_questions_are_detected():
    assert is_metadata_question("İşçi özlük dosyası hangi kanun maddesinde düzenlenmiştir?")
    assert is_metadata_question("Kurulun görevlerini düzenleyen madde numarası kaçtır?")
    assert is_metadata_question("6698 sayılı kanun Resmi Gazete'de ne zaman yayımlandı?")
    assert not is_metadata_question("Yıllık izin en az kaç günlük parçalara bölünebilir?")
    assert not is_metadata_question("Mahkeme tazminatı hesaplarken hangi tarihteki ücreti esas alır?")


# ------------------------------------------------------------- quota & resume
class QuotaLLM(RoutingLLM):
    """Works for `budget` calls, then fails like Gemini's daily free-tier limit."""

    def __init__(self, budget, **kw):
        super().__init__(**kw)
        self.budget = budget

    def generate(self, system, prompt):
        if self.budget <= 0:
            raise RuntimeError("429 RESOURCE_EXHAUSTED ... GenerateRequestsPerDayPerProjectPerModel-FreeTier")
        self.budget -= 1
        return super().generate(system, prompt)


def test_daily_quota_is_not_retried():
    from docqa.providers import QuotaExceeded, with_retry

    calls = []

    def fail():
        calls.append(1)
        raise RuntimeError("429 RESOURCE_EXHAUSTED: Generate content requests per day limit exceeded")

    with pytest.raises(QuotaExceeded):
        with_retry(fail, base_delay=0)
    assert len(calls) == 1


def test_quota_stops_eval_and_resume_finishes_it(tmp_path, monkeypatch):
    import docqa.providers as providers

    # the fake LLM raises a plain RuntimeError; route it through with_retry like real providers do
    def ask_through_retry(llm):
        original = llm.generate
        llm.generate = lambda system, prompt: providers.with_retry(lambda: original(system, prompt), base_delay=0)
        return llm

    items = [EvalItem(f"q{i}", "Yıllık izin kaç gün?", "yıllık izni 21 iş günüdür", ["21 iş günü"], "direct")
             for i in range(5)]
    a = _assistant(tmp_path, ask_through_retry(QuotaLLM(budget=3)))
    first = evaluate_answers(a, items)
    assert first["stopped"] and first["completed"] == 3 and first["total"] == 5

    b = _assistant(tmp_path, ask_through_retry(QuotaLLM(budget=10)))
    second = evaluate_answers(b, items, done_rows=first["rows"])
    assert not second["stopped"] and second["completed"] == 5
    assert b.llm.calls["answer"] == 2  # only the missing ones were asked


def test_rewrite_errors_propagate_and_rewrites_are_cached_on_disk(tmp_path):
    from docqa.providers import QuotaExceeded

    class QuotaOnRewrite(RoutingLLM):
        def generate(self, system, prompt):
            if "yeniden yaz" in prompt:
                raise QuotaExceeded("daily quota")
            return super().generate(system, prompt)

    a = _assistant(tmp_path, QuotaOnRewrite(), query_rewrite=True)
    with pytest.raises(QuotaExceeded):  # must not silently search without rewrites
        a.retrieve("Şifrem ne kadar uzun olmalı?")

    llm = RoutingLLM(rewrites=["parola uzunluğu"])
    _assistant(tmp_path, llm, query_rewrite=True).retrieve("Şifrem ne kadar uzun olmalı?")
    assert (tmp_path / "idx" / "rewrites.json").exists()

    llm2 = RoutingLLM()
    _assistant(tmp_path, llm2, query_rewrite=True).retrieve("Şifrem ne kadar uzun olmalı?")
    assert llm2.calls["rewrite"] == 0  # served from the on-disk cache


def test_per_minute_limit_waits_as_long_as_the_api_asks(monkeypatch):
    import docqa.providers as providers

    waits = []
    monkeypatch.setattr(providers.time, "sleep", waits.append)
    msg = ("429 RESOURCE_EXHAUSTED. Generate content requests per minute limit exceeded on Free Tier. "
           "Please retry in 11.983972563s. 'retryDelay': '11s'")
    calls = iter([RuntimeError(msg), RuntimeError(msg), "ok"])

    def flaky():
        x = next(calls)
        if isinstance(x, Exception):
            raise x
        return x

    assert providers.with_retry(flaky) == "ok"
    assert waits == [pytest.approx(12.984, abs=0.01)] * 2
    assert providers.retry_after_seconds(RuntimeError("no hint")) is None


def test_original_question_can_outweigh_vague_rewrites(tmp_path):
    q = "Parolalar en az kaç karakter olmalıdır?"  # already precise
    vague = ["şirket güvenlik politikası", "bilgi güvenliği kuralları genel"]
    plain = _assistant(tmp_path, RoutingLLM(), query_rewrite=False).retrieve(q, k=1)[0].chunk
    weighted = _assistant(tmp_path, RoutingLLM(rewrites=vague), query_rewrite=True, original_weight=3.0)
    assert weighted.retrieve(q, k=1)[0].chunk.id == plain.id


def test_rewrites_with_foreign_script_are_dropped(tmp_path):
    llm = RoutingLLM(rewrites=["Kişisel Verileri 保護 Kurulu", "veri aktarımının durdurulması"])
    a = _assistant(tmp_path, llm, query_rewrite=True)
    assert a.rewrite_query("Kurul aktarımı durdurabilir mi?") == ["veri aktarımının durdurulması"]


# ------------------------------------------------------- chunk headers & rejudge
def test_chunk_headers_prefix_document_and_location(tmp_path):
    a = _assistant(tmp_path, RoutingLLM(), chunk_headers=True)
    first = a.index.chunks[0]
    assert first.text.startswith("calisan el kitabi — ")
    assert a.index.meta["chunk_headers"] is True
    # an index built without headers cannot be loaded with headers on (and vice versa)
    plain = _assistant(tmp_path / "plain", RoutingLLM())
    with pytest.raises(RuntimeError, match="chunk_headers"):
        DocAssistant(dataclasses.replace(plain.settings, chunk_headers=True), embedder=HashEmbedder()).load_index()


def test_rejudge_only_calls_for_strict_failures_and_reports_agreement():
    from docqa.evaluate import rejudge

    items = [EvalItem("a", "q a", "ev a", ["x"], "direct"), EvalItem("b", "q b", "ev b", ["y"], "paraphrase"),
             EvalItem("c", "q c", "ev c", ["z"], "direct"), EvalItem("u", "q u", None, [], "unanswerable")]
    rows = [
        {"id": "a", "type": "direct", "correct": True, "judge_correct": True, "citation_ok": True,
         "false_refusal": False, "answer": "x"},
        {"id": "b", "type": "paraphrase", "correct": False, "judge_correct": True, "citation_ok": True,
         "false_refusal": False, "answer": "paraphrased y"},
        {"id": "c", "type": "direct", "correct": False, "judge_correct": False, "citation_ok": False,
         "false_refusal": True, "answer": "yok"},
        {"id": "u", "type": "unanswerable", "correct": True, "judge_correct": True, "citation_ok": None,
         "false_refusal": None, "answer": "yok"},
    ]
    judge_llm = JudgeLLM(False)
    res = rejudge(rows, items, Judge(judge_llm))
    assert judge_llm.calls == 1  # only "b"
    assert res["judged_by_call"] == 1 and res["agreement"] == 0.0
    assert res["disagreements"] == [{"id": "b", "previous": True, "new": False}]
    assert res["judge_accuracy"]["mean"] == pytest.approx(1 / 3)


def test_adaptive_rewrite_skips_questions_phrased_like_the_document(tmp_path):
    from docqa.text import stem_coverage

    assert stem_coverage("parola en az karakter", "Parolalar en az 14 karakter olmalıdır.") == 1.0
    assert stem_coverage("şifrem ne kadar uzun", "Parolalar en az 14 karakter olmalıdır.") == 0.0

    llm = RoutingLLM(rewrites=["parola uzunluğu"])
    a = _assistant(tmp_path, llm, query_rewrite=True, rewrite_threshold=0.6)
    a.retrieve("Parolalar en az kaç karakter olmalıdır?")  # document wording -> no rewrite
    assert llm.calls["rewrite"] == 0
    a.retrieve("Şifrem kaç harfli seçilmeli?")  # everyday wording -> rewrite
    assert llm.calls["rewrite"] == 1


def test_default_is_adaptive_rewriting():
    s = Settings()
    assert s.query_rewrite is True and s.rewrite_threshold == 0.6 and s.prompt_version == 2


# ------------------------------------------------------------------------- UI
def test_format_answer_handles_sources_limits_and_quota(tmp_path):
    from docqa.providers import QuotaExceeded
    from docqa.ui import MAX_QUESTION_CHARS, examples_for, format_answer

    a = _assistant(tmp_path, RoutingLLM(reply="Yıllık izin 21 iş günüdür [1]."))
    out = format_answer(a, "Yıllık izin kaç gün?")
    assert "21 iş günü" in out and "**Kaynaklar**" in out and "calisan_el_kitabi.md" in out
    assert format_answer(a, "   ") == "Lütfen bir soru yazın."
    assert "çok uzun" in format_answer(a, "x" * (MAX_QUESTION_CHARS + 1))
    assert examples_for(a)[0] == "Yıllık izin hakkım kaç gün?"

    class QuotaLLM(RoutingLLM):
        def generate(self, system, prompt):
            raise QuotaExceeded("daily")

    b = _assistant(tmp_path / "b", QuotaLLM())
    assert "kotası doldu" in format_answer(b, "Yıllık izin kaç gün?")
