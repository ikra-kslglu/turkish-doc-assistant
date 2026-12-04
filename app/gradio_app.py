"""Browser demo: upload documents, then chat with them.

    python app/gradio_app.py      # http://localhost:7860

Uses the index in $INDEX_DIR (default ./index). For the legislation corpus:
    set INDEX_DIR=index_mevzuat   (Windows)   /   export INDEX_DIR=index_mevzuat
"""

from __future__ import annotations

from docqa.pipeline import DocAssistant
from docqa.ui import build_demo

assistant = DocAssistant()
try:
    assistant.load_index()
except FileNotFoundError:
    pass

demo = build_demo(assistant)

if __name__ == "__main__":
    demo.launch()
