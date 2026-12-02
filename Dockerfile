# Lightweight image for cloud providers (Gemini / OpenAI) or an Ollama server.
# The local sentence-transformers embedder is left out to keep the image small
# (it pulls in PyTorch); set EMBED_PROVIDER=gemini|openai|ollama when running.
FROM python:3.11-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[gemini,openai,api]"

COPY app ./app
COPY data ./data

EXPOSE 8000
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
