import json

import pytest

from docqa.config import Settings
from docqa.evaluate import EvalItem, Judge, evaluate_answers
from docqa.generate import is_metadata_question
from docqa.pipeline import DocAssistant
from docqa.prompts import NOT_FOUND, SYSTEM_PROMPT_V1, SYSTEM_PROMPT_V2

from conftest import SAMPLE_DIR, HashEmbedder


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
    settings = Settings(llm_provider="ollama", embed_provider="ollama", index_dir=tmp_path / "idx", **overrides)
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
