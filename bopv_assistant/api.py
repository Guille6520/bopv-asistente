"""API HTTP de la demo en vivo: POST /ask con límite diario por visitante, tope global, caché y degradación limpia.

Ejecutar en local:  uvicorn bopv_assistant.api:app --port 8000
Variables (todas opcionales): DAILY_LIMIT_PER_IP (5), DAILY_LIMIT_GLOBAL (300), CACHE_TTL_HOURS (24),
ALLOWED_ORIGINS (lista separada por comas; por defecto solo localhost), API_DB_PATH (data/api.sqlite).
"""
import hashlib
import logging
import os
import re
import sqlite3
import threading
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

from . import trace
from .llm_router import AllProvidersFailed

MAX_QUESTION_CHARS = 300
logger = logging.getLogger(__name__)
DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=MAX_QUESTION_CHARS)
    lang: Literal["es", "eu"] = "es"  # idioma del corpus y de la respuesta


class CitationOut(BaseModel):
    act_id: str
    quote: str


class AskResponse(BaseModel):
    text: str
    abstained: bool
    citations: list[CitationOut]
    run_id: str
    cached: bool = False


def _normalize(question: str) -> str:
    text = unicodedata.normalize("NFKD", question.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _visitor_id(request: Request) -> str:
    # X-Forwarded-For lo puede escribir cualquiera: solo se usa si se declara que hay un proxy de confianza delante
    # (TRUST_PROXY=1, p. ej. Hugging Face Spaces o Cloudflare). Se toma la última IP, la que añadió el proxy.
    ip = request.client.host if request.client else "desconocido"
    if os.environ.get("TRUST_PROXY") == "1":
        forwarded = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        ip = forwarded[-1] if forwarded else ip
    # Solo se guarda un hash: no se conserva la IP.
    return hashlib.sha256(ip.encode()).hexdigest()[:16]


class Store:
    """SQLite mínimo para los contadores diarios y la caché de respuestas."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock, self._db:
            self._db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT, visitor TEXT, n INTEGER, PRIMARY KEY(day, visitor))")
            self._db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, created TEXT, payload TEXT)")

    def take(self, visitor: str, per_visitor: int, global_cap: int) -> str | None:
        """Reserva una consulta. Devuelve None si cabe, o el motivo del rechazo."""
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with self._lock, self._db:
            total = self._db.execute("SELECT COALESCE(SUM(n), 0) FROM usage WHERE day = ?", (day,)).fetchone()[0]
            mine = self._db.execute("SELECT COALESCE(n, 0) FROM usage WHERE day = ? AND visitor = ?",
                                    (day, visitor)).fetchone()
            if total >= global_cap:
                return "global"
            if mine and mine[0] >= per_visitor:
                return "visitor"
            self._db.execute("INSERT INTO usage VALUES (?, ?, 1) ON CONFLICT(day, visitor) DO UPDATE SET n = n + 1",
                             (day, visitor))
        return None

    def refund(self, visitor: str) -> None:
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with self._lock, self._db:
            self._db.execute("UPDATE usage SET n = MAX(n - 1, 0) WHERE day = ? AND visitor = ?", (day, visitor))

    def get_cached(self, key: str, ttl_hours: float) -> str | None:
        with self._lock:
            row = self._db.execute("SELECT created, payload FROM cache WHERE key = ?", (key,)).fetchone()
        if not row:
            return None
        if datetime.fromisoformat(row[0]) < datetime.now(timezone.utc) - timedelta(hours=ttl_hours):
            return None
        return row[1]

    def put_cached(self, key: str, payload: str, ttl_hours: float = 24) -> None:
        now = datetime.now(timezone.utc)
        with self._lock, self._db:
            self._db.execute("INSERT OR REPLACE INTO cache VALUES (?, ?, ?)", (key, now.isoformat(), payload))
            # lo caducado y los contadores de días pasados se borran: las tablas no crecen sin límite
            self._db.execute("DELETE FROM cache WHERE created < ?", ((now - timedelta(hours=ttl_hours)).isoformat(),))
            self._db.execute("DELETE FROM usage WHERE day < ?", (now.strftime("%Y-%m-%d"),))


def create_app(answer_fn: Callable | None = None, store: Store | None = None) -> FastAPI:
    app = FastAPI(title="BOPV Asistente", version="0.1")
    origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["POST", "GET"], allow_headers=["Content-Type"])
    per_visitor = int(os.environ.get("DAILY_LIMIT_PER_IP", "5"))
    global_cap = int(os.environ.get("DAILY_LIMIT_GLOBAL", "300"))
    ttl_hours = float(os.environ.get("CACHE_TTL_HOURS", "24"))
    store = store or Store(Path(os.environ.get("API_DB_PATH", "data/api.sqlite")))

    def default_answer(question: str, run_id: str, lang: str = "es"):
        from .answer import answer  # import diferido: carga el índice solo cuando hace falta
        return answer(question, run_id=run_id, lang=lang)

    ask_fn = answer_fn or default_answer

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "daily_limit_per_visitor": per_visitor}

    @app.post("/ask", response_model=AskResponse)
    def ask(body: AskRequest, request: Request) -> AskResponse:
        question = body.question.strip()
        if len(question) < 5:  # el mínimo de AskRequest se evalúa antes del strip: cinco espacios llegarían como pregunta vacía
            raise HTTPException(422, "La pregunta es demasiado corta.")
        key = hashlib.sha256((body.lang + ':' + _normalize(question)).encode()).hexdigest()  # la misma pregunta en otro idioma es otra entrada
        cached = store.get_cached(key, ttl_hours)
        if cached:
            # Una respuesta repetida no cuesta una llamada al modelo ni gasta el cupo del visitante.
            try:
                return AskResponse.model_validate_json(cached).model_copy(update={"cached": True})
            except ValidationError:  # caché de un esquema antiguo o corrupta: se ignora y se responde de nuevo
                logger.warning("respuesta en caché no válida; se descarta")

        visitor = _visitor_id(request)
        rejected = store.take(visitor, per_visitor, global_cap)
        if rejected == "visitor":
            raise HTTPException(429, f"Has llegado al límite de {per_visitor} preguntas al día. Vuelve mañana o mira las ejecuciones guardadas.")
        if rejected == "global":
            raise HTTPException(429, "La demo en vivo ha agotado su cupo diario. Las ejecuciones guardadas siguen disponibles.")

        run_id = trace.new_run_id()
        try:
            result = ask_fn(question, run_id) if body.lang == "es" else ask_fn(question, run_id, lang=body.lang)
        except AllProvidersFailed:
            store.refund(visitor)
            raise HTTPException(503, "Los modelos gratuitos están saturados ahora mismo. Prueba en unos minutos.") from None
        except Exception:
            logger.exception("fallo al responder run_id=%s", run_id)  # sin el texto de la pregunta
            store.refund(visitor)
            raise HTTPException(500, "Error interno al responder.") from None

        response = AskResponse(text=result.text, abstained=result.abstained, run_id=result.run_id or run_id,
                               citations=[CitationOut(act_id=c.act_id, quote=c.quote) for c in result.citations])
        if not getattr(result, "degraded", False):  # una respuesta en modo degradado no se sirve a otros durante un día
            store.put_cached(key, response.model_dump_json(), ttl_hours)
        return response

    return app


app = create_app()
