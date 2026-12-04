"""Evaluation: is the right passage retrieved, and is the answer correct and grounded?

Eval set format (JSONL, one question per line):

    {"id": "q01", "question": "...", "evidence": "phrase found in the right passage",
     "keywords": ["14 iş günü"], "type": "paraphrase"}

Unanswerable questions have ``"evidence": null`` and test that the assistant
says "I don't know" instead of hallucinating.

Metrics
- Hit@k / MRR: is a passage containing ``evidence`` among the top-k retrieved?
- Answer accuracy (strict): does the answer contain every expected keyword verbatim?
- Answer accuracy (LLM judge, optional): does the answer state the expected fact,
  in any wording? The strict check undercounts correct paraphrased answers, the
  judge can be fooled; reporting both brackets the truth. Strict passes are
  accepted without a judge call, refusals are always wrong.
- Citation accuracy: does at least one cited source contain ``evidence``?
- Refusals: are unanswerable questions refused (and answerable ones not)?

Every rate is reported with a 95% bootstrap confidence interval, because on a
few dozen questions a single question moves the score by several points.
Results are also broken down by question type.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .jsonutil import extract_json
from .text import turkish_lower

TYPES = ("manual", "direct", "paraphrase", "numeric", "unanswerable")


@dataclass
class EvalItem:
    id: str
    question: str
    evidence: str | None
    keywords: list[str]
    type: str = "manual"

    @property
    def answerable(self) -> bool:
        return self.evidence is not None


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", turkish_lower(text)).strip()


def contains(haystack: str, needle: str) -> bool:
    return _norm(needle) in _norm(haystack)


def load_eval_set(path: str | Path) -> list[EvalItem]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                qtype = d.get("type") or ("manual" if d.get("evidence") is not None else "unanswerable")
                items.append(EvalItem(d["id"], d["question"], d.get("evidence"), d.get("keywords", []), qtype))
    return items


# ------------------------------------------------------------------ statistics
def bootstrap_ci(values, n_boot: int = 2000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile bootstrap confidence interval for the mean."""
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1)
    return float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2))


def summarize(values) -> dict:
    v = [float(x) for x in values]
    if not v:
        return {"mean": float("nan"), "ci": (float("nan"), float("nan")), "n": 0}
    return {"mean": sum(v) / len(v), "ci": bootstrap_ci(v), "n": len(v)}


def fmt(s: dict) -> str:
    if not s["n"]:
        return "—"
    lo, hi = s["ci"]
    return f"{s['mean']:.2f} [{lo:.2f}–{hi:.2f}]"


# ------------------------------------------------------------------ retrieval
def evaluate_retrieval(assistant, items: list[EvalItem], modes: list[str], k: int) -> dict:
    results = {}
    answerable = [it for it in items if it.answerable]
    for mode in modes:
        rows = []
        for it in answerable:
            hits = assistant.retrieve(it.question, k=k, mode=mode)
            rank = next((i for i, h in enumerate(hits, 1) if contains(h.chunk.text, it.evidence)), None)
            rows.append({"id": it.id, "type": it.type, "hit": rank is not None, "rr": 1 / rank if rank else 0.0})
        by_type = {
            t: summarize(r["hit"] for r in rows if r["type"] == t)
            for t in TYPES if any(r["type"] == t for r in rows)
        }
        results[mode] = {
            "hit_at_k": summarize(r["hit"] for r in rows),
            "mrr": summarize(r["rr"] for r in rows),
            "hit_by_type": by_type,
            "misses": [r["id"] for r in rows if not r["hit"]],
        }
    return results


# -------------------------------------------------------------------- answers
JUDGE_SYSTEM = "Sen tarafsız ve titiz bir değerlendiricisin. Yalnızca geçerli JSON döndür."

JUDGE_PROMPT = """Bir doküman soru-cevap sisteminin cevabını değerlendir.

SORU: {question}
KAYNAK METİNDEKİ DOĞRU CEVAP PARÇASI: "{evidence}"
BEKLENEN ANAHTAR BİLGİ: {keywords}
SİSTEMİN CEVABI: "{answer}"

Sistemin cevabı, beklenen bilgiyi doğru ve kaynakla çelişmeden veriyor mu?
- Farklı kelimelerle ifade edilmesi sorun değil (ör. "14 gün" = "on dört gün").
- Asıl soruyu doğru yanıtlıyorsa ek ayrıntılar sorun değil.
- Yanlış, kaynakla çelişen, soruyu yanıtlamayan veya "bilgi yok" diyen cevaplar yanlıştır.

Çıktı biçimi: {{"correct": true, "reason": "kısa gerekçe"}}"""


class Judge:
    """LLM-as-judge for answerable questions."""

    def __init__(self, llm):
        self.llm = llm
        self.name = llm.name

    def __call__(self, question: str, evidence: str, keywords: list[str], answer: str) -> bool | None:
        prompt = JUDGE_PROMPT.format(question=question, evidence=evidence, keywords=", ".join(keywords), answer=answer)
        for _ in range(2):
            try:
                verdict = extract_json(self.llm.generate(JUDGE_SYSTEM, prompt))
                if isinstance(verdict, dict) and isinstance(verdict.get("correct"), bool):
                    return verdict["correct"]
            except ValueError:  # unparseable verdict: ask once more (API errors propagate)
                continue
        return None  # undecided: falls back to the strict result


def evaluate_answers(
    assistant,
    items: list[EvalItem],
    delay_s: float = 0.0,
    log=None,
    judge: Judge | None = None,
    done_rows: list[dict] | None = None,
) -> dict:
    """Answer and score every item. ``done_rows`` (from an earlier, interrupted run) are
    reused instead of asked again. If the API quota runs out, the run stops early and
    the result is marked incomplete so it can be resumed later."""
    from .providers import QuotaExceeded

    previous = {r["id"]: r for r in (done_rows or [])}
    rows = []
    stopped = None
    for n, it in enumerate(items, 1):
        if it.id in previous:
            rows.append(previous[it.id])
            continue
        if log:
            log(f"[{n}/{len(items)}] {it.id}")
        try:
            row = _answer_and_score(assistant, it, delay_s, judge)
        except QuotaExceeded as err:
            stopped = str(err)
            break
        rows.append(row)
        if delay_s:
            time.sleep(delay_s)  # stay under free-tier rate limits
    return _summarize_rows(rows, judge, total=len(items), stopped=stopped)


def _answer_and_score(assistant, it: EvalItem, delay_s: float, judge: Judge | None) -> dict:
    ans = assistant.ask(it.question)
    judged = None
    if it.answerable:
        correct = ans.found and all(contains(ans.text, kw) for kw in it.keywords)
        cited_ok = any(contains(s.text, it.evidence) for s in ans.sources)
        false_refusal = not ans.found
        if judge is not None:
            if correct or not ans.found:
                judged = correct  # no call needed
            else:
                verdict = judge(it.question, it.evidence, it.keywords, ans.text)
                judged = correct if verdict is None else verdict
                if delay_s:
                    time.sleep(delay_s)
    else:
        correct = not ans.found
        cited_ok = None
        false_refusal = None
        judged = correct if judge is not None else None
    return {"id": it.id, "type": it.type, "question": it.question, "answer": ans.text,
            "correct": correct, "judge_correct": judged, "citation_ok": cited_ok,
            "false_refusal": false_refusal, "latency_s": round(ans.latency_s, 2)}


def _summarize_rows(rows: list[dict], judge: Judge | None, total: int, stopped: str | None) -> dict:
    ans_rows = [r for r in rows if r["citation_ok"] is not None]
    un_rows = [r for r in rows if r["citation_ok"] is None]
    types = [t for t in TYPES if any(r["type"] == t for r in rows)]
    result = {
        "answer_accuracy": summarize(r["correct"] for r in ans_rows),
        "citation_accuracy": summarize(r["citation_ok"] for r in ans_rows),
        "refusal_accuracy": summarize(r["correct"] for r in un_rows),
        "false_refusals": sum(bool(r["false_refusal"]) for r in ans_rows),
        "accuracy_by_type": {t: summarize(r["correct"] for r in rows if r["type"] == t) for t in types},
        "mean_latency_s": sum(r["latency_s"] for r in rows) / len(rows) if rows else 0,
        "completed": len(rows),
        "total": total,
        "stopped": stopped,
        "rows": rows,
    }
    if judge is not None or any(r.get("judge_correct") is not None for r in rows):
        result["judge"] = judge.name if judge is not None else "previous run"
        result["judge_accuracy"] = summarize(r["judge_correct"] for r in ans_rows)
        result["judge_accuracy_by_type"] = {
            t: summarize(r["judge_correct"] for r in rows if r["type"] == t) for t in types
        }
    return result


# --------------------------------------------------------------------- report
def to_markdown(retrieval: dict, answers: dict | None, assistant, k: int, items: list[EvalItem]) -> str:
    s = assistant.settings
    counts = {t: sum(it.type == t for it in items) for t in TYPES}
    lines = [
        "# Evaluation results",
        "",
        f"- Questions: {len(items)} (" + ", ".join(f"{t}: {n}" for t, n in counts.items() if n) + ")",
        f"- Documents: {', '.join(assistant.index.meta.get('files', []))}",
        f"- Chunks: {len(assistant.index)} (size {s.chunk_size}, overlap {s.chunk_overlap})",
        f"- Embedder: {assistant.index.meta.get('embedder', 'none (BM25 only)')}",
        f"- Prompt version: {s.prompt_version} · query rewriting: {'on' if s.query_rewrite else 'off'}"
        + (f" (original query weight ×{s.original_weight:g})" if s.query_rewrite and s.original_weight != 1.0 else "")
        + (f" (adaptive: only below {s.rewrite_threshold:g} stem coverage)"
           if s.query_rewrite and s.rewrite_threshold > 0 else ""),
        "- Values are means with 95% bootstrap confidence intervals.",
        "",
        f"## Retrieval (top-{k})",
        "",
        "| Mode | Hit@k | MRR | Missed |",
        "|---|---|---|---|",
    ]
    for mode, r in retrieval.items():
        misses = r["misses"]
        shown = ", ".join(misses[:15]) + (f" … (+{len(misses) - 15})" if len(misses) > 15 else "")
        lines.append(f"| {mode} | {fmt(r['hit_at_k'])} | {fmt(r['mrr'])} | {shown or '—'} |")

    types = [t for t in TYPES if t != "unanswerable" and counts[t]]
    if len(types) > 1:
        lines += ["", "### Hit@k by question type", "", "| Mode | " + " | ".join(types) + " |",
                  "|---|" + "---|" * len(types)]
        for mode, r in retrieval.items():
            lines.append(f"| {mode} | " + " | ".join(fmt(r["hit_by_type"].get(t, {"n": 0})) for t in types) + " |")

    if answers:
        if answers.get("stopped"):
            lines += [
                "",
                f"> ⚠️ **Incomplete:** {answers['completed']}/{answers['total']} questions answered before the run "
                "stopped (API quota). Run the same command again with `--resume` to finish.",
            ]
        lines += [
            "",
            f"## Answers ({assistant.llm.name}, retrieval: {s.retrieval_mode})",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Answer accuracy, strict keywords (answerable) | {fmt(answers['answer_accuracy'])} |",
        ]
        if "judge" in answers:
            judge_label = f"Answer accuracy, LLM judge `{answers['judge']}` (answerable)"
            lines.append(f"| {judge_label} | {fmt(answers['judge_accuracy'])} |")
        lines += [
            f"| Citation accuracy (answerable) | {fmt(answers['citation_accuracy'])} |",
            f"| Correct refusals (unanswerable) | {fmt(answers['refusal_accuracy'])} |",
            f"| False refusals | {answers['false_refusals']} / {answers['answer_accuracy']['n']} |",
            f"| Mean latency | {answers['mean_latency_s']:.1f} s |",
            "",
            "### Accuracy by question type",
            "",
        ]
        if "judge" in answers:
            lines += ["| Type | Strict | LLM judge | n |", "|---|---|---|---|"]
            for t, v in answers["accuracy_by_type"].items():
                lines.append(f"| {t} | {fmt(v)} | {fmt(answers['judge_accuracy_by_type'][t])} | {v['n']} |")
        else:
            lines += ["| Type | Accuracy | n |", "|---|---|---|"]
            for t, v in answers["accuracy_by_type"].items():
                lines.append(f"| {t} | {fmt(v)} | {v['n']} |")
        lines += ["", "### Failures", ""]
        def failed(r):
            ok = r["judge_correct"] if r.get("judge_correct") is not None else r["correct"]
            return not ok or r["citation_ok"] is False

        fails = [r for r in answers["rows"] if failed(r)]
        for r in fails:
            answer = r["answer"].replace("\n", " ")[:300]
            lines.append(f"- **{r['id']}** ({r['type']}) {r['question']}  \n  → {answer}")
        if not fails:
            lines.append("None.")
    return "\n".join(lines) + "\n"


def run_config(assistant) -> dict:
    """Settings that must match for an interrupted run to be resumed."""
    s = assistant.settings
    return {"llm": f"{s.llm_provider}:{s.llm_model}", "prompt_version": s.prompt_version,
            "query_rewrite": s.query_rewrite, "retrieval_mode": s.retrieval_mode, "top_k": s.top_k,
            "embedder": assistant.index.meta.get("embedder") if assistant.index else None,
            **({"original_weight": s.original_weight} if s.original_weight != 1.0 else {}),
            **({"chunk_headers": True} if s.chunk_headers else {}),
            **({"rewrite_threshold": s.rewrite_threshold} if s.query_rewrite and s.rewrite_threshold > 0 else {})}


def to_json(retrieval: dict, answers: dict | None, config: dict | None = None) -> str:
    data = {"config": config, "retrieval": retrieval, "answers": answers}
    return json.dumps(data, ensure_ascii=False, indent=2, default=list)


# -------------------------------------------------------------------- re-judging
def rejudge(rows: list[dict], items: list[EvalItem], judge: Judge, log=None) -> dict:
    """Score saved answers again with a different judge, without asking the questions again.

    Same policy as the original run: strict passes count as correct and refusals as
    wrong without a call; only the remaining answers go to the judge. Reports how
    often the new judge agrees with the old one on those answers."""
    by_id = {it.id: it for it in items}
    new_rows, compared = [], []
    for n, r in enumerate(rows, 1):
        it = by_id.get(r["id"])
        verdict = r["correct"]
        called = False
        if it is not None and it.answerable and not r["correct"] and not r.get("false_refusal"):
            if log:
                log(f"[{n}/{len(rows)}] {r['id']}")
            v = judge(it.question, it.evidence, it.keywords, r["answer"])
            verdict = r["correct"] if v is None else v
            called = True
        row = {**r, "judge_correct": verdict}
        new_rows.append(row)
        if called and r.get("judge_correct") is not None:
            compared.append((r["id"], r["judge_correct"], verdict))

    answerable = [r for r in new_rows if r["citation_ok"] is not None]
    types = [t for t in TYPES if any(r["type"] == t for r in new_rows)]
    agree = sum(a == b for _, a, b in compared)
    return {
        "judge": judge.name,
        "judge_accuracy": summarize(r["judge_correct"] for r in answerable),
        "judge_accuracy_by_type": {t: summarize(r["judge_correct"] for r in new_rows if r["type"] == t) for t in types},
        "judged_by_call": len(compared),
        "agreement": agree / len(compared) if compared else float("nan"),
        "disagreements": [{"id": i, "previous": a, "new": b} for i, a, b in compared if a != b],
        "rows": new_rows,
    }


def rejudge_markdown(source: str, previous_judge: str | None, result: dict, rows_by_id: dict) -> str:
    lines = [
        f"# Re-judged: {source}",
        "",
        f"- New judge: `{result['judge']}` · previous judge: `{previous_judge or 'unknown'}`",
        f"- Answers sent to the judge (strict check failed, not a refusal): {result['judged_by_call']}",
        f"- Agreement with the previous judge on those: {result['agreement']:.0%}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Answer accuracy, LLM judge `{result['judge']}` (answerable) | {fmt(result['judge_accuracy'])} |",
        "",
        "| Type | Accuracy | n |",
        "|---|---|---|",
    ]
    for t, v in result["judge_accuracy_by_type"].items():
        lines.append(f"| {t} | {fmt(v)} | {v['n']} |")
    lines += ["", "## Disagreements", ""]
    for d in result["disagreements"]:
        r = rows_by_id[d["id"]]
        lines.append(f"- **{d['id']}** previous: {'correct' if d['previous'] else 'wrong'} → new: "
                     f"{'correct' if d['new'] else 'wrong'} · {r['question']}  \n  → {r['answer'][:300]}")
    if not result["disagreements"]:
        lines.append("None.")
    return "\n".join(lines) + "\n"
