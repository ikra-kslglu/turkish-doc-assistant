"""Browser demo: upload documents, then chat with them.

    python app/gradio_app.py      # http://localhost:7860
"""

from __future__ import annotations

import gradio as gr

from docqa.pipeline import DocAssistant

assistant = DocAssistant()
try:
    assistant.load_index()
except FileNotFoundError:
    pass


def index_files(files) -> str:
    if not files:
        return "Önce dosya seçin."
    paths = [f if isinstance(f, str) else f.name for f in files]
    idx = assistant.build_index(paths)
    return f"✅ {len(idx.meta['files'])} dosya, {len(idx)} parça indekslendi: {', '.join(idx.meta['files'])}"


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
    gr.Markdown(
        "# 📄 Türkçe Doküman Asistanı\n"
        f"PDF, Markdown veya TXT yükleyin, sorularınızı sorun. Cevaplar kaynak gösterir.  \n"
        f"`LLM: {assistant.settings.llm_provider}:{assistant.settings.llm_model}` · "
        f"`retrieval: {assistant.settings.retrieval_mode}`"
    )
    with gr.Row():
        with gr.Column(scale=1):
            files = gr.File(file_count="multiple", file_types=[".pdf", ".md", ".txt"], label="Dokümanlar")
            status = gr.Markdown(
                f"Hazır: {len(assistant.index)} parça indeksli." if assistant.index else "Henüz indeks yok."
            )
            gr.Button("İndeksle", variant="primary").click(index_files, files, status)
        with gr.Column(scale=2):
            gr.ChatInterface(
                answer,
                examples=["Yıllık izin hakkım kaç gün?", "Uzaktan çalışma için kimden onay almalıyım?"],
            )

if __name__ == "__main__":
    demo.launch()
