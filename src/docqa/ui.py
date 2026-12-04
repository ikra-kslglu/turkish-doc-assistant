"""Gradio chat UI, shared by the local app (app/gradio_app.py) and the Hugging Face Space.

Needs the `ui` extra (gradio); imported only by the apps, never by the core package.
"""

from __future__ import annotations

from .pipeline import DocAssistant
from .providers import QuotaExceeded

# Example questions per known document; shown when that document is indexed.
EXAMPLES = {
    "4857_is_kanunu.pdf": [
        "Patronum maaşımı geç öderse işi bırakabilir miyim?",
        "Fazla mesai yaparsam ücretim nasıl hesaplanır?",
    ],
    "6698_kvkk.pdf": [
        "Şirket sağlık bilgilerimi iznim olmadan işleyebilir mi?",
        "Hakkımda hangi verilerin tutulduğunu nasıl öğrenebilirim?",
    ],
    "calisan_el_kitabi.md": [
        "Yıllık izin hakkım kaç gün?",
        "Uzaktan çalışma için kimden onay almalıyım?",
    ],
}
GENERIC_EXAMPLES = ["Bu dokümanlar hangi konuları kapsıyor?"]
MAX_QUESTION_CHARS = 500


def indexed_files(assistant: DocAssistant) -> list[str]:
    return assistant.index.meta.get("files", []) if assistant.index else []


def status_text(assistant: DocAssistant) -> str:
    if not assistant.index:
        return "Henüz indeks yok. Soldan doküman yükleyip **İndeksle**'ye basın."
    files = ", ".join(f"`{f}`" for f in indexed_files(assistant))
    return f"✅ {len(assistant.index)} parça indeksli: {files}"


def examples_for(assistant: DocAssistant) -> list[str]:
    found = [q for f in indexed_files(assistant) for q in EXAMPLES.get(f, [])]
    return found[:4] or GENERIC_EXAMPLES


def format_answer(assistant: DocAssistant, question: str) -> str:
    """Answer one question as chat-ready markdown; errors become readable messages."""
    question = (question or "").strip()
    if assistant.index is None:
        return "Önce doküman yükleyip indeksleyin."
    if not question:
        return "Lütfen bir soru yazın."
    if len(question) > MAX_QUESTION_CHARS:
        return f"Soru çok uzun (en fazla {MAX_QUESTION_CHARS} karakter)."
    try:
        ans = assistant.ask(question)
    except QuotaExceeded:
        return "⚠️ Günlük API kotası doldu. Lütfen yarın tekrar deneyin."
    except Exception as err:  # noqa: BLE001 - show provider errors in the UI
        return f"⚠️ Hata: {err}"
    if not ans.sources:
        return ans.text
    refs = "\n".join(f"- **[{s.number}]** {s.source} — {s.location}" for s in ans.sources)
    return f"{ans.text}\n\n**Kaynaklar**\n{refs}"


def build_demo(assistant: DocAssistant, allow_uploads: bool = True, notice: str = ""):
    """Build the Blocks app. ``allow_uploads=False`` hides indexing (public demo)."""
    import gradio as gr

    def index_files(files) -> str:
        if not files:
            return "Önce dosya seçin."
        paths = [f if isinstance(f, str) else f.name for f in files]
        # In-memory only: an upload must not overwrite the index that the CLI and evals use.
        assistant.build_index(paths, save=False)
        return status_text(assistant) + "  \n_(Yüklenen dosyalar yalnızca bu oturum için; diske kaydedilmedi.)_"

    s = assistant.settings
    rewriting = "off"
    if s.query_rewrite:
        rewriting = f"adaptive ({s.rewrite_threshold:g})" if s.rewrite_threshold > 0 else "always"

    with gr.Blocks(title="Türkçe Doküman Asistanı") as demo:
        gr.Markdown(
            "# 📄 Türkçe Doküman Asistanı\n"
            + ("PDF, Markdown veya TXT yükleyin, sorularınızı sorun. " if allow_uploads else "Sorularınızı sorun. ")
            + "Cevaplar kaynak gösterir; dokümanlarda olmayan bir şey sorulursa bunu söyler.  \n"
            f"`LLM: {s.llm_provider}:{s.llm_model}` · `retrieval: {s.retrieval_mode}` · "
            f"`query rewriting: {rewriting}`"
            + (f"\n\n{notice}" if notice else "")
        )
        with gr.Row():
            with gr.Column(scale=1):
                status = gr.Markdown(status_text(assistant))
                if allow_uploads:
                    files = gr.File(file_count="multiple", file_types=[".pdf", ".md", ".txt"], label="Dokümanlar")
                    gr.Button("İndeksle", variant="primary").click(index_files, files, status)
            with gr.Column(scale=2):
                gr.ChatInterface(lambda q, history: format_answer(assistant, q), examples=examples_for(assistant))
    return demo
