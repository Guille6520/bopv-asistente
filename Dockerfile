# API de la demo en vivo (Hugging Face Spaces con Docker, Render, Fly.io…).
# Las claves NO van en la imagen: se pasan como secretos/variables de entorno (NVIDIA_API_KEYS, NVIDIA_MODELS, ALLOWED_ORIGINS…).
FROM python:3.11-slim

# Usuario sin privilegios con UID 1000: es el que usa Hugging Face Spaces y evita correr como root.
RUN useradd --create-home --uid 1000 app
WORKDIR /app
# Versiones exactas y con hash: la imagen de hoy y la de dentro de un año llevan lo mismo. Los embeddings van por API (decisión 29),
# así que no lleva ningún modelo; para usarlos en local hay que instalar requirements-local.txt.
COPY requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY --chown=app:app bopv_assistant ./bopv_assistant
RUN mkdir -p /app/data && chown app:app /app/data
USER app
ENV PORT=7860 BOPV_MONTHS=3 PYTHONUNBUFFERED=1
EXPOSE 7860

# Solo mira si el proceso responde. Si el índice está listo lo dice /ready. El margen inicial es para la descarga del corpus.
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s \
    CMD ["python", "-c", "import os, urllib.request as u; u.urlopen(f\"http://127.0.0.1:{os.environ['PORT']}/health\", timeout=4)"]

# Al arrancar se descargan los últimos BOPV_MONTHS meses del BOPV (sin clave): tres, el corpus con el que se midió. Con BOPV_EU=1 también
# en euskera. Si el BOPV no responde, la API arranca igualmente y contesta que no hay datos. El índice se construye en segundo plano.
CMD ["sh", "-c", "python -m bopv_assistant.ingest --last-months \"$BOPV_MONTHS\" || echo 'sin corpus: la API responderá que no hay datos'; if [ \"$BOPV_EU\" = 1 ]; then python -m bopv_assistant.ingest --last-months \"$BOPV_MONTHS\" --lang eu --out data/raw_eu || true; fi; exec uvicorn bopv_assistant.api:app --host 0.0.0.0 --port \"$PORT\" --no-access-log"]
