"""Browser demo: upload documents, then chat with them.

    python app/gradio_app.py      # http://localhost:7860

Uses the index in $INDEX_DIR (default ./index). For the legislation corpus:
    set INDEX_DIR=index_mevzuat   (Windows)   /   export INDEX_DIR=index_mevzuat
"""

from __future__ import annotations

import gradio as gr

from docqa.pipeline import DocAssistant

# Example questions per known document; shown when that document is indexed.
EXAMPLES = {
    "4857_is_kanunu.pdf": [
        "Patronum maaşımı geç öderse işi bırakabilir miyim?",
        "Beş yıldır çalışıyorum, yılda kaç gün izin hakkım var?",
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

assistant = DocAssistant()
try:
    assistant.load_index()
except FileNotFoundError:
    pass


def indexed_files() -> list[str]:
    return assistant.index.meta.get("files", []) if assistant.index else []


def status_text() -> str:
    if not assistant.index:
        return "Henüz indeks yok. Soldan doküman yükleyip **İndeksle**'ye basın."
    return f"✅ {len(assistant.index)} parça indeksli: " + ", ".join(f"`{f}`" for f in indexed_files())


def examples_for_index() -> list[str]:
    found = [q for f in indexed_files() for q in EXAMPLES.get(f, [])]
    return found[:4] or GENERIC_EXAMPLES


def index_files(files) -> str:
    if not files:
        return "Önce dosya seçin."
    paths = [f if isinstance(f, str) else f.name for f in files]
    # In-memory only: uploading in the UI must not overwrite the index the CLI and evals use.
    assistant.build_index(paths, save=False)
    return status_text() + "  \n_(Yüklenen dosyalar yalnızca bu oturum için; diske kaydedilmedi.)_"


def answer(question: str, history):
    if assistant.index is None:
        return "Önce soldan doküman yükleyip indeksleyin."
    try:
        ans = assistant.ask(question)
    except Exception as err:  # noqa: BLE001 - show provider errors in the UI
        return f"⚠️ Hata: {err}"
    if not ans.sources:
        return ans.text
    refs = "\n".join(f"- **[{s.number}]** {s.source} — {s.location}" for s in ans.sources)
    return f"{ans.text}\n\n**Kaynaklar**\n{refs}"


with gr.Blocks(title="Türkçe Doküman Asistanı") as demo:
    s = assistant.settings
    gr.Markdown(
        "# 📄 Türkçe Doküman Asistanı\n"
        "PDF, Markdown veya TXT yükleyin, sorularınızı sorun. Cevaplar kaynak gösterir.  \n"
        f"`LLM: {s.llm_provider}:{s.llm_model}` · `retrieval: {s.retrieval_mode}` · "
        f"`query rewriting: {'on' if s.query_rewrite else 'off'}`"
    )
    with gr.Row():
        with gr.Column(scale=1):
            files = gr.File(file_count="multiple", file_types=[".pdf", ".md", ".txt"], label="Dokümanlar")
            status = gr.Markdown(status_text())
            gr.Button("İndeksle", variant="primary").click(index_files, files, status)
        with gr.Column(scale=2):
            gr.ChatInterface(answer, examples=examples_for_index())

if __name__ == "__main__":
    demo.launch()
