"""Generate an evaluation set from the indexed documents with an LLM.

Hand-writing hundreds of questions doesn't scale, but LLM-written questions can't
be trusted blindly. So every generated question is **checked automatically**
and the rest is left to a quick human review (``docqa review``):

- ``evidence`` must be a verbatim span of the source chunk, otherwise the item is dropped.
- every keyword (the expected fact) must also appear verbatim in the chunk.
- "paraphrase" questions must actually avoid the passage's wording: if most of
  their word stems also occur in the evidence, they are relabelled "direct".
- near-duplicate questions are removed.
- unanswerable questions can't be verified automatically, so they are flagged for review.

Question types: direct, paraphrase, numeric, unanswerable.
"""

from __future__ import annotations

import json
import math
import random
import re
import time
from collections import defaultdict
from pathlib import Path

from .chunking import Chunk
from .evaluate import contains
from .jsonutil import extract_json  # noqa: F401 - re-exported for callers/tests
from .providers import LLM
from .text import tokenize

GEN_SYSTEM = (
    "Sen, bir doküman soru-cevap sistemini test etmek için değerlendirme verisi hazırlayan bir uzmansın. "
    "Yalnızca geçerli JSON döndür; açıklama, markdown veya kod bloğu ekleme."
)

GEN_PROMPT = """Aşağıdaki pasaja dayanarak 3 soru üret. Sorular bu pasajı okumamış, sıradan bir çalışanın ya da vatandaşın soracağı gibi doğal Türkçe olsun.

Soru tipleri (her birinden tam olarak bir tane):
- "direct": cevabı pasajda açıkça geçen bir soru.
- "paraphrase": aynı türden bir soru, ama pasajdaki kelimeleri KULLANMADAN, günlük dille sorulmuş olsun (eş anlamlı kelimeler, farklı ifade).
- "numeric": cevabı bir sayı, süre, oran, tutar veya tarih olan bir soru. Pasajda sayı yoksa bunun yerine ikinci bir "direct" soru yaz.

Her soru için:
- "question": soru metni.
- "evidence": pasajdan KELİMESİ KELİMESİNE kopyalanmış, cevabı içeren 4-20 kelimelik kesintisiz bir parça.
- "keywords": cevabın özü olan 1-2 kısa ifade (en fazla 4 kelime), pasajdan kelimesi kelimesine kopyalanmış. Örneğin ["on dört gün"] ya da ["yazılı olarak"].
- "type": "direct" | "paraphrase" | "numeric"

Pasajın atıf yaptığı başka maddeleri bilmeyi gerektiren soru üretme. Cevabı tek başına bu pasajdan çıkarılabilmeli.
Sorular pasajı görmeyen biri için de anlaşılır olmalı: "belirtilen", "söz konusu", "bu madde", "bu kanun" gibi ifadeler kullanma; gerekiyorsa kanunun adını yaz (ör. "İş Kanunu'na göre", "KVKK'ya göre").
Madde/fıkra numarasını ya da kanunların kabul, yayım veya yürürlük tarihlerini soran sorular üretme; içerikle ilgili sor.

PASAJ ({location}):
\"\"\"
{text}
\"\"\"

Çıktı biçimi: [{{"question": "...", "evidence": "...", "keywords": ["..."], "type": "direct"}}, ...]"""

UNANSWERABLE_PROMPT = """Aşağıda bir doküman setindeki bölüm başlıklarından bir örnek var. Bu konulara yakın, kullanıcıların gerçekten sorabileceği ama bu dokümanların CEVAPLAMADIĞI {n} soru üret.

İyi örnekler: güncel rakamlar (ör. bu yılın asgari ücreti), başka kanunların konuları, belirli bir şirketin uygulaması, kişisel durum yorumu gerektiren sorular.
Kötü örnekler: dokümanda cevabı büyük olasılıkla bulunan sorular.

BAŞLIKLAR:
{titles}

Çıktı biçimi: [{{"question": "..."}}, ...]"""


def stem_overlap(a: str, b: str) -> float:
    """Share of a's word stems that also occur in b."""
    ta, tb = set(tokenize(a)), set(tokenize(b))
    return len(ta & tb) / len(ta) if ta else 0.0


def _jaccard(a: str, b: str) -> float:
    ta, tb = set(tokenize(a)), set(tokenize(b))
    return len(ta & tb) / len(ta | tb) if ta | tb else 0.0


# Phrases that only make sense if you can see the passage ("the mentioned sectors", "this article").
_CONTEXT_DEPENDENT_RE = re.compile(
    r"\b(belirtilen|yukarıda|aşağıda|bahsi geçen|bu madde|bu fıkra|bu pasaj|pasaj|metinde|metne göre)",
    re.IGNORECASE,
)


# Trivia about the document itself (article numbers, enactment dates) rather than its content.
_METADATA_RE = re.compile(
    r"(kaçıncı|hangi)\s+(madde|fıkra|bent)|madde(si|sinin)?\s+numara|hangi\s+(kanun\s+)?madde(ler|si|leri)?n?de"
    r"|kabul\s+edildiği\s+tarih|yürürlüğe\s+girdiği|hangi\s+tarihte\s+(yürürlüğe|kabul|yayım|eklen|çıkar)"
    r"|resmi\s*gazete|hangi\s+gün\s+resmileş",
    re.IGNORECASE,
)


def is_context_dependent(question: str) -> bool:
    return bool(_CONTEXT_DEPENDENT_RE.search(question))


def is_metadata_question(question: str) -> bool:
    return bool(_METADATA_RE.search(question))


def validate_item(raw: dict, chunk: Chunk, paraphrase_max_overlap: float = 0.5) -> dict | None:
    """Return a clean eval item, or None if it fails the checks."""
    question = str(raw.get("question", "")).strip()
    evidence = str(raw.get("evidence", "")).strip().strip('"“”')
    qtype = str(raw.get("type", "direct")).strip().lower()
    keywords = [str(k).strip() for k in raw.get("keywords", []) if str(k).strip()]

    if len(question) < 10 or not evidence or not contains(chunk.text, evidence):
        return None
    if is_context_dependent(question) or is_metadata_question(question):
        return None
    keywords = [k for k in keywords if contains(chunk.text, k)]
    if not keywords:
        return None
    if qtype not in {"direct", "paraphrase", "numeric"}:
        qtype = "direct"
    if qtype == "paraphrase" and stem_overlap(question, chunk.text) > paraphrase_max_overlap:
        qtype = "direct"  # the model copied the passage's wording after all
    return {
        "question": question,
        "evidence": evidence,
        "keywords": keywords,
        "type": qtype,
        "source": chunk.citation,
        "generated": True,
    }


def deduplicate(items: list[dict], threshold: float = 0.8) -> list[dict]:
    kept: list[dict] = []
    for it in items:
        if all(_jaccard(it["question"], k["question"]) < threshold for k in kept):
            kept.append(it)
    return kept


def sample_chunks(chunks: list[Chunk], n: int, seed: int, min_chars: int = 120) -> list[Chunk]:
    """Sample chunks spread evenly across source files; skip tiny ones (e.g. repealed articles)."""
    rng = random.Random(seed)
    by_source: dict[str, list[Chunk]] = defaultdict(list)
    for c in chunks:
        if len(c.text) >= min_chars and "mülga" not in c.text[:120].lower():
            by_source[c.source].append(c)
    for group in by_source.values():
        rng.shuffle(group)
    picked: list[Chunk] = []
    groups = [g for g in by_source.values() if g]
    while len(picked) < n and any(groups):
        for g in groups:
            if g and len(picked) < n:
                picked.append(g.pop())
    return picked


def _call_json(llm: LLM, prompt: str, retries: int = 2):
    for attempt in range(retries + 1):
        try:
            return extract_json(llm.generate(GEN_SYSTEM, prompt))
        except ValueError:
            if attempt == retries:
                raise


def generate_eval_set(
    llm: LLM,
    chunks: list[Chunk],
    n_chunks: int = 60,
    unanswerable_ratio: float = 0.2,
    seed: int = 13,
    delay_s: float = 0.0,
    log=print,
) -> tuple[list[dict], dict]:
    stats = {"chunks": 0, "proposed": 0, "rejected": 0, "duplicates": 0, "errors": 0}
    items: list[dict] = []

    picked = sample_chunks(chunks, n_chunks, seed)
    for i, chunk in enumerate(picked, 1):
        log(f"[{i}/{len(picked)}] {chunk.citation}")
        try:
            raw = _call_json(llm, GEN_PROMPT.format(location=chunk.citation, text=chunk.text))
        except Exception as err:  # noqa: BLE001 - keep going on a bad reply
            stats["errors"] += 1
            log(f"  ! skipped: {err}")
            continue
        stats["chunks"] += 1
        for r in raw if isinstance(raw, list) else []:
            stats["proposed"] += 1
            item = validate_item(r, chunk) if isinstance(r, dict) else None
            if item:
                items.append(item)
            else:
                stats["rejected"] += 1
        if delay_s:
            time.sleep(delay_s)

    before = len(items)
    items = deduplicate(items)
    stats["duplicates"] = before - len(items)

    # unanswerable questions: ~ratio of the final set
    n_unans = math.ceil(len(items) * unanswerable_ratio / (1 - unanswerable_ratio)) if items else 0
    rng = random.Random(seed)
    titles = sorted({c.location for c in chunks})
    unans: list[dict] = []
    while len(unans) < n_unans and stats["errors"] < 10:
        sample = rng.sample(titles, min(25, len(titles)))
        try:
            raw = _call_json(llm, UNANSWERABLE_PROMPT.format(n=min(10, n_unans - len(unans)), titles="\n".join(sample)))
        except Exception as err:  # noqa: BLE001
            stats["errors"] += 1
            log(f"  ! skipped: {err}")
            continue
        for r in raw if isinstance(raw, list) else []:
            q = str(r.get("question", "")).strip() if isinstance(r, dict) else ""
            if len(q) >= 10:
                unans.append({"question": q, "evidence": None, "keywords": [], "type": "unanswerable",
                              "generated": True, "needs_review": True})
        if delay_s:
            time.sleep(delay_s)
    items += deduplicate(unans)[:n_unans]

    for n, it in enumerate(items, 1):
        it["id"] = f"g{n:03d}"
    stats["final"] = len(items)
    stats["by_type"] = {t: sum(it["type"] == t for it in items) for t in ("direct", "paraphrase", "numeric", "unanswerable")}
    return items, stats


def save_jsonl(items: list[dict], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for it in items:
            ordered = {"id": it["id"], **{k: v for k, v in it.items() if k != "id"}}
            f.write(json.dumps(ordered, ensure_ascii=False) + "\n")


def load_jsonl(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
