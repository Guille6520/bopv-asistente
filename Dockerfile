# API de la demo en vivo (Hugging Face Spaces con Docker, Render, Fly.io…).
# Las claves NO van en la imagen: se pasan como secretos/variables de entorno (NVIDIA_API_KEYS, NVIDIA_MODELS, ALLOWED_ORIGINS…).
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bopv_assistant ./bopv_assistant

ENV FASTEMBED_CACHE_PATH=/app/.fastembed_cache

# Precalienta el modelo de embeddings en la imagen para no descargarlo en cada arranque.
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')"

ENV PORT=7860
EXPOSE 7860

# En el arranque se descarga el mes actual del BOPV (sin clave) y después se sirve la API; el índice se construye en la primera pregunta.
CMD ["sh", "-c", "python -m bopv_assistant.ingest --year $(date +%Y) --month $(date +%-m) && uvicorn bopv_assistant.api:app --host 0.0.0.0 --port ${PORT}"]
