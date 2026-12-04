"""Hugging Face Space entry point: a public demo over İş Kanunu + KVKK.

The package is installed from GitHub (requirements.txt). On first start the two
law PDFs are downloaded from the same repo and indexed on CPU (~1 minute); the
index is kept on the Space's disk until the Space restarts.

Space secret needed: GEMINI_API_KEY (Settings -> Variables and secrets).
"""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

os.environ.setdefault("LLM_PROVIDER", "gemini")
os.environ.setdefault("EMBED_PROVIDER", "local")
os.environ.setdefault("INDEX_DIR", "index_mevzuat")

from docqa.pipeline import DocAssistant  # noqa: E402 - env must be set first
from docqa.ui import build_demo  # noqa: E402

REPO_RAW = "https://raw.githubusercontent.com/ikra-kslglu/turkish-doc-assistant/main/data/mevzuat/"
DOCS = ["4857_is_kanunu.pdf", "6698_kvkk.pdf"]
DOCS_DIR = Path("data/mevzuat")


def ensure_documents() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    for name in DOCS:
        target = DOCS_DIR / name
        if not target.exists():
            print(f"Downloading {name} ...")
            urllib.request.urlretrieve(REPO_RAW + name, target)


assistant = DocAssistant()
try:
    assistant.load_index()
except FileNotFoundError:
    ensure_documents()
    print("Building the index (first start only) ...")
    assistant.build_index([str(DOCS_DIR)])

NOTICE = (
    "Bu bir demodur: 4857 sayılı İş Kanunu ve 6698 sayılı KVKK üzerinde çalışır. **Hukuki tavsiye değildir.** "
    "Ücretsiz Gemini katmanı kullanıldığı için kişisel bilgi girmeyin; günlük kota dolarsa ertesi gün tekrar deneyin. "
    "Kod ve ölçümler: [github.com/ikra-kslglu/turkish-doc-assistant](https://github.com/ikra-kslglu/turkish-doc-assistant)"
)

demo = build_demo(assistant, allow_uploads=False, notice=NOTICE)
demo.queue(default_concurrency_limit=2).launch()
