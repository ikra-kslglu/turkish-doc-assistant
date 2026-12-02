"""REST API.

    uvicorn app.api:app --reload
    curl -X POST localhost:8000/ask -H "Content-Type: application/json" \
         -d '{"question": "Yıllık izin kaç gün?"}'
"""

from __future__ import annotations

import shutil
import tempfile
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from docqa.loaders import SUPPORTED_SUFFIXES
from docqa.pipeline import DocAssistant

app = FastAPI(title="Turkish Doc Assistant", version="0.1.0")


@lru_cache(maxsize=1)
def get_assistant() -> DocAssistant:
    assistant = DocAssistant()
    try:
        assistant.load_index()
    except FileNotFoundError:
        pass  # no index yet; POST /index first
    return assistant


class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)


class SourceOut(BaseModel):
    number: int
    source: str
    location: str
    text: str


class AskResponse(BaseModel):
    question: str
    answer: str
    found: bool
    sources: list[SourceOut]
    latency_s: float


@app.get("/health")
def health() -> dict:
    a = get_assistant()
    return {
        "status": "ok",
        "indexed_chunks": len(a.index) if a.index else 0,
        "llm": f"{a.settings.llm_provider}:{a.settings.llm_model}",
        "retrieval_mode": a.settings.retrieval_mode,
    }


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> dict:
    a = get_assistant()
    if a.index is None:
        raise HTTPException(409, "No documents indexed yet. POST files to /index first.")
    try:
        return a.ask(req.question).to_dict()
    except RuntimeError as err:
        raise HTTPException(502, str(err)) from err


@app.post("/index")
def index(files: list[UploadFile] = File(...)) -> dict:
    a = get_assistant()
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            name = Path(f.filename or "").name
            if Path(name).suffix.lower() not in SUPPORTED_SUFFIXES:
                raise HTTPException(415, f"Unsupported file: {name}")
            with open(Path(tmp) / name, "wb") as out:
                shutil.copyfileobj(f.file, out)
        idx = a.build_index([tmp])
    return {"files": idx.meta["files"], "chunks": len(idx)}
