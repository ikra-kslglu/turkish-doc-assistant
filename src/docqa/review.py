"""Interactive review of a generated eval set.

    docqa review eval/mevzuat_generated.jsonl

For each item: [Enter]/k keep · d drop · e edit the question · q save and quit.
Progress is saved after every decision, so you can stop and resume any time.
By default only unreviewed items are shown, unanswerable ones first.
"""

from __future__ import annotations

from pathlib import Path

from .generate import load_jsonl, save_jsonl


def drop_ids(path: str | Path, ids: list[str]) -> dict:
    """Remove the given question ids in one go (e.g. after reading through the file)."""
    path = Path(path)
    items = load_jsonl(path)
    wanted = {i.strip() for i in ids if i.strip()}
    kept = [it for it in items if it["id"] not in wanted]
    missing = sorted(wanted - {it["id"] for it in items})
    save_jsonl(kept, path)
    return {"dropped": len(items) - len(kept), "remaining_questions": len(kept), "unknown_ids": missing}


def review(path: str | Path, only_flagged: bool = False, input_fn=input, print_fn=print) -> dict:
    path = Path(path)
    items = load_jsonl(path)
    todo = [it for it in items if not it.get("reviewed") and (not only_flagged or it.get("needs_review"))]
    todo.sort(key=lambda it: it["type"] != "unanswerable")
    stats = {"kept": 0, "dropped": 0, "edited": 0}

    for n, it in enumerate(todo, 1):
        print_fn(f"\n[{n}/{len(todo)}] {it['id']} · {it['type']}" + (f" · {it['source']}" if it.get("source") else ""))
        print_fn(f"  Soru     : {it['question']}")
        if it.get("evidence"):
            print_fn(f"  Kanıt    : {it['evidence']}")
            print_fn(f"  Beklenen : {', '.join(it['keywords'])}")
        else:
            print_fn("  (Cevabı dokümanlarda OLMAMALI. Varsa 'd' ile sil.)")
        choice = input_fn("  [Enter]=tut  d=sil  e=düzenle  q=çık > ").strip().lower()

        if choice == "q":
            break
        if choice == "d":
            items.remove(it)
            stats["dropped"] += 1
        else:
            if choice == "e":
                new_q = input_fn("  Yeni soru: ").strip()
                if new_q:
                    it["question"] = new_q
                    stats["edited"] += 1
            it["reviewed"] = True
            it.pop("needs_review", None)
            stats["kept"] += 1
        save_jsonl(items, path)

    stats["remaining"] = sum(not it.get("reviewed") for it in items)
    return stats
