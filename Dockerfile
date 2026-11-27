# API de la demo en vivo (Hugging Face Spaces con Docker, Render, Fly.io…).
# Las claves NO van en la imagen: se pasan como secretos/variables de entorno (NVIDIA_API_KEYS, NVIDIA_MODELS, ALLOWED_ORIGINS…).
FROM python:3.11-slim

# Usuario sin privilegios con UID 1000: es el que usa Hugging Face Spaces y evita correr como root.
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app bopv_assistant ./bopv_assistant
RUN mkdir -p /app/data && chown app:app /app/data
USER app
ENV HOME=/home/app FASTEMBED_CACHE_PATH=/home/app/.fastembed_cache

# Los embeddings van por API (decisión 29), así que la imagen no lleva ningún modelo. Con BOPV_EMBEDDINGS=local o
# BOPV_RERANK=local el modelo se descarga en la primera pregunta.

ENV PORT=7860
EXPOSE 7860

# En el arranque se descarga el mes actual del BOPV (sin clave); si aún no hay nada publicado o el BOPV no responde, se prueba
# el mes anterior, y la API arranca igualmente. El índice se construye en la primera pregunta.
CMD ["sh", "-c", "python -m bopv_assistant.ingest --year $(date +%Y) --month $(date +%-m) || python -m bopv_assistant.ingest --year $(date -d \"$(date +%Y-%m-01) -1 month\" +%Y) --month $(date -d \"$(date +%Y-%m-01) -1 month\" +%-m) || echo 'sin ingesta: la API responderá que no hay datos'; exec uvicorn bopv_assistant.api:app --host 0.0.0.0 --port ${PORT}"]
