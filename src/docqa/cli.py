"""Command-line interface.

    docqa index data/sample            # build the index
    docqa ask "Yıllık izin kaç gün?"   # ask a question
    docqa chat                         # interactive session
    docqa eval eval/questions.jsonl    # measure quality
    docqa generate-eval --docs data/mevzuat --out eval/mevzuat.jsonl
    docqa review eval/mevzuat.jsonl
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys
from pathlib import Path

from .config import Settings
from .pipeline import Answer, DocAssistant


def _print_answer(ans: Answer) -> None:
    print(f"\n{ans.text}\n")
    if ans.sources:
        print("Kaynaklar:")
        for s in ans.sources:
            print(f"  [{s.number}] {s.source} — {s.location}")
    print(f"\n({ans.latency_s:.1f} s)")


def cmd_index(args, settings: Settings) -> None:
    assistant = DocAssistant(settings)
    index = assistant.build_index(args.paths)
    print(f"Indexed {len(index.meta['files'])} file(s) into {len(index)} chunks -> {settings.index_dir}/")
    if "embedder" in index.meta:
        print(f"Embedder: {index.meta['embedder']}")


def cmd_ask(args, settings: Settings) -> None:
    ans = DocAssistant(settings).ask(args.question)
    if args.json:
        print(json.dumps(ans.to_dict(), ensure_ascii=False, indent=2))
    else:
        _print_answer(ans)


def cmd_chat(args, settings: Settings) -> None:
    assistant = DocAssistant(settings)
    assistant.load_index()
    print("Sorunuzu yazın (çıkmak için boş satır veya Ctrl+C).")
    try:
        while question := input("\n> ").strip():
            _print_answer(assistant.ask(question))
    except (KeyboardInterrupt, EOFError):
        pass


def _assistant_with_index(settings: Settings, docs: list[str], rebuild: bool) -> DocAssistant:
    assistant = DocAssistant(settings)
    if rebuild or not (settings.index_dir / "chunks.jsonl").exists():
        index = assistant.build_index(docs)
        print(f"Indexed {len(index.meta['files'])} file(s) into {len(index)} chunks -> {settings.index_dir}/")
    else:
        assistant.load_index()
    return assistant


def cmd_eval(args, settings: Settings) -> None:
    from .evaluate import evaluate_answers, evaluate_retrieval, load_eval_set, run_config, to_json, to_markdown

    items = load_eval_set(args.eval_file)
    assistant = _assistant_with_index(settings, args.docs, args.rebuild)
    out = Path(args.out)
    config = run_config(assistant)

    done_rows = None
    if args.resume and out.with_suffix(".json").exists():
        previous = json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))
        if previous.get("config") != config:
            raise ValueError(
                f"Cannot resume: {out.with_suffix('.json')} was made with different settings "
                f"({previous.get('config')} vs {config}). Use the same flags or another --out."
            )
        done_rows = (previous.get("answers") or {}).get("rows") or []
        print(f"Resuming: {len(done_rows)} answers already done.")

    modes = ["bm25"] if settings.retrieval_mode == "bm25" else ["bm25", "dense", "hybrid"]
    retrieval = evaluate_retrieval(assistant, items, modes, settings.top_k)
    answers = None
    if not args.retrieval_only:
        judge = None
        if args.judge:
            from .evaluate import Judge
            from .providers import get_llm

            judge_settings = dataclasses.replace(
                settings, llm_provider=args.judge, llm_model=os.environ.get("JUDGE_MODEL", ""), temperature=0.0
            )
            judge = Judge(get_llm(judge_settings))
        answers = evaluate_answers(
            assistant, items, args.delay, log=lambda m: print(m, end="\r", flush=True), judge=judge,
            done_rows=done_rows,
        )

    report = to_markdown(retrieval, answers, assistant, settings.top_k, items)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    out.with_suffix(".json").write_text(to_json(retrieval, answers, config), encoding="utf-8")
    print(report)
    print(f"Saved to {out}")
    if answers and answers.get("stopped"):
        print(f"\n⚠️  Stopped early: {answers['stopped'][:200]}")
        print("    Run the same command again with --resume once the quota resets.")


def cmd_generate_eval(args, settings: Settings) -> None:
    from .generate import generate_eval_set, save_jsonl

    assistant = _assistant_with_index(settings, args.docs, args.rebuild)
    items, stats = generate_eval_set(
        assistant.llm, assistant.index.chunks, n_chunks=args.n_chunks,
        unanswerable_ratio=args.unanswerable, seed=args.seed, delay_s=args.delay,
    )
    save_jsonl(items, args.out)
    print(f"\nGenerated with {assistant.llm.name}: {json.dumps(stats, ensure_ascii=False)}")
    print(f"Saved {len(items)} questions to {args.out}")
    print(f"Next: review them with `docqa review {args.out}`")


def cmd_rejudge(args, settings: Settings) -> None:
    from .evaluate import Judge, load_eval_set, rejudge, rejudge_markdown
    from .providers import get_llm

    data = json.loads(Path(args.results).read_text(encoding="utf-8"))
    rows = (data.get("answers") or {}).get("rows")
    if not rows:
        raise ValueError(f"{args.results} has no answer rows to re-judge.")
    judge_settings = dataclasses.replace(
        settings, llm_provider=args.judge, llm_model=os.environ.get("JUDGE_MODEL", ""), temperature=0.0
    )
    judge = Judge(get_llm(judge_settings))
    result = rejudge(rows, load_eval_set(args.eval_file), judge, log=lambda m: print(m, end="\r", flush=True))
    out = Path(args.out or Path(args.results).with_name(
        f"{Path(args.results).stem}_judge-{args.judge}.md"))
    report = rejudge_markdown(args.results, (data.get("answers") or {}).get("judge"), result,
                              {r["id"]: r for r in rows})
    out.write_text(report, encoding="utf-8")
    out.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=list),
                                        encoding="utf-8")
    print(report)
    print(f"Saved to {out}")


def cmd_review(args, settings: Settings) -> None:
    from .review import drop_ids, review

    if args.drop:
        stats = drop_ids(args.eval_file, args.drop.split(","))
    else:
        stats = review(args.eval_file, only_flagged=args.only_flagged)
    print(f"\n{stats}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="docqa", description="Turkish document Q&A (RAG)")
    parser.add_argument("--index-dir", help="index directory (default: $INDEX_DIR or ./index)")
    parser.add_argument("--mode", choices=["dense", "bm25", "hybrid"], help="retrieval mode")
    parser.add_argument("--top-k", type=int)
    parser.add_argument("--rewrite", action=argparse.BooleanOptionalAction, default=None,
                        help="LLM query rewriting before search (default: $QUERY_REWRITE or off)")
    parser.add_argument("--prompt-version", type=int, choices=[1, 2], help="answer prompt (default: 2)")
    parser.add_argument("--chunk-headers", action=argparse.BooleanOptionalAction, default=None,
                        help="prefix each chunk with its document and article (needs its own --index-dir)")
    parser.add_argument("--rewrite-threshold", type=float,
                        help="with --rewrite: rewrite only when the plain search covers less than this share "
                             "of the question's words (e.g. 0.6); 0 = always rewrite")
    parser.add_argument("--original-weight", type=float,
                        help="with --rewrite: weight of the original question in rank fusion (default: 1)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("index", help="index files or folders")
    p.add_argument("paths", nargs="+")
    p.set_defaults(func=cmd_index)

    p = sub.add_parser("ask", help="ask one question")
    p.add_argument("question")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("chat", help="interactive questions")
    p.set_defaults(func=cmd_chat)

    p = sub.add_parser("eval", help="evaluate retrieval and answers")
    p.add_argument("eval_file")
    p.add_argument("--docs", nargs="+", default=["data/sample"])
    p.add_argument("--rebuild", action="store_true", help="rebuild the index first")
    p.add_argument("--retrieval-only", action="store_true", help="skip the LLM (no API calls for answers)")
    p.add_argument("--delay", type=float, default=0.0, help="seconds between LLM calls (free-tier limits)")
    p.add_argument("--resume", action="store_true",
                   help="continue an interrupted run, reusing answers saved in the --out .json")
    p.add_argument("--judge", choices=["gemini", "openai", "ollama"],
                   help="also score answers with an LLM judge from this provider (model: $JUDGE_MODEL or default)")
    p.add_argument("--out", default="results/eval.md")
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("generate-eval", help="generate an eval set from the documents with the LLM")
    p.add_argument("--docs", nargs="+", default=["data/sample"])
    p.add_argument("--rebuild", action="store_true", help="rebuild the index first")
    p.add_argument("--n-chunks", type=int, default=60, help="passages to sample (3 questions each)")
    p.add_argument("--unanswerable", type=float, default=0.2, help="share of unanswerable questions")
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--delay", type=float, default=0.0, help="seconds between LLM calls")
    p.add_argument("--out", default="eval/generated.jsonl")
    p.set_defaults(func=cmd_generate_eval)

    p = sub.add_parser("rejudge", help="score saved answers again with another judge (no new answers)")
    p.add_argument("results", help="an eval .json, e.g. results/mevzuat_D.json")
    p.add_argument("--eval-file", default="eval/mevzuat.jsonl", help="the question set those answers belong to")
    p.add_argument("--judge", choices=["gemini", "openai", "ollama"], default="ollama")
    p.add_argument("--out", help="report path (default: <results>_judge-<provider>.md)")
    p.set_defaults(func=cmd_rejudge)

    p = sub.add_parser("review", help="review a generated eval set interactively")
    p.add_argument("eval_file")
    p.add_argument("--only-flagged", action="store_true", help="only items marked needs_review")
    p.add_argument("--drop", help="comma-separated ids to remove without the interactive loop, e.g. g018,g127")
    p.set_defaults(func=cmd_review)

    args = parser.parse_args(argv)
    settings = Settings.from_env(
        index_dir=Path(args.index_dir) if args.index_dir else None,
        retrieval_mode=args.mode,
        top_k=args.top_k,
        query_rewrite=args.rewrite,
        prompt_version=args.prompt_version,
        original_weight=args.original_weight,
        chunk_headers=args.chunk_headers,
        rewrite_threshold=args.rewrite_threshold,
    )
    try:
        args.func(args, settings)
    except (RuntimeError, FileNotFoundError, ValueError) as err:
        sys.exit(f"Error: {err}")


if __name__ == "__main__":
    main()
