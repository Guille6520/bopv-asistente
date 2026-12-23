"""API HTTP de la demo en vivo: POST /ask con límite diario por visitante, tope global, caché y degradación limpia.

Ejecutar en local:  uvicorn bopv_assistant.api:app --port 8000
Variables (todas opcionales): DAILY_LIMIT_PER_IP (5), DAILY_LIMIT_GLOBAL (300), CACHE_TTL_HOURS (24),
ALLOWED_ORIGINS (lista separada por comas; por defecto solo localhost), API_DB_PATH (data/api.sqlite),
MAX_CONCURRENT (8), PRELOAD_INDEX (1), METRICS_TOKEN (sin él /metrics no existe), LOG_LEVEL (INFO),
API_TRACE_DIR (data/traces_api), TRACE_RETENTION_DAYS (30). Qué se mide y cómo leerlo: docs/observabilidad.md.
"""
import hashlib
import hmac
import ipaddress
import json
import logging
import os
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field, ValidationError

from . import trace
from .llm_router import AllProvidersFailed
from .metrics import METRICS
from .retrieval import NoCorpus

MAX_QUESTION_CHARS = 300
MAX_BODY_BYTES = 8_000  # 300 caracteres caben de sobra aunque vayan escapados como \uXXXX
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


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _visitor_id(request: Request, salt: str) -> str:
    # X-Forwarded-For lo puede escribir cualquiera: solo se usa si se declara que hay un proxy de confianza delante
    # (TRUST_PROXY=1, p. ej. Hugging Face Spaces o Cloudflare). Se toma la última IP, la que añadió el proxy.
    ip = request.client.host if request.client else "desconocido"
    if os.environ.get("TRUST_PROXY") == "1":
        forwarded = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        ip = forwarded[-1] if forwarded else ip
    try:  # quien tiene una IPv6 tiene un /64 entero: contar por dirección le daría cupo infinito
        address = ipaddress.ip_address(ip)
        if address.version == 6:
            ip = str(ipaddress.ip_network((address, 64), strict=False)) if address.ipv4_mapped is None else str(address.ipv4_mapped)
    except ValueError:
        pass
    # Un hash sin sal de una IPv4 se revierte probando las 4.300 millones de direcciones (un par de horas en un núcleo). La sal
    # cambia cada día y se borra con los contadores: después no se puede relacionar el identificador con nadie.
    return hmac.new(salt.encode(), ip.encode(), hashlib.sha256).hexdigest()[:16]


class Store:
    """SQLite mínimo para los contadores diarios y la caché de respuestas."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock, self._db:
            self._db.execute("CREATE TABLE IF NOT EXISTS usage (day TEXT, visitor TEXT, n INTEGER, PRIMARY KEY(day, visitor))")
            self._db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, created TEXT, payload TEXT)")
            self._db.execute("CREATE TABLE IF NOT EXISTS salts (day TEXT PRIMARY KEY, salt TEXT)")

    def salt(self) -> str:
        """Sal del día. Al estrenar día se borran la sal y los contadores anteriores."""
        day = _today()
        with self._lock, self._db:
            row = self._db.execute("SELECT salt FROM salts WHERE day = ?", (day,)).fetchone()
            if row:
                return row[0]
            salt = secrets.token_hex(16)
            self._db.execute("DELETE FROM salts")
            self._db.execute("DELETE FROM usage WHERE day < ?", (day,))
            self._db.execute("INSERT INTO salts VALUES (?, ?)", (day, salt))
            return salt

    def take(self, visitor: str, per_visitor: int, global_cap: int) -> str | None:
        """Reserva una consulta. Devuelve None si cabe, o el motivo del rechazo."""
        day = _today()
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
        with self._lock, self._db:  # sin filtrar por día: el identificador ya es único de cada día, y así vale al cruzar la medianoche
            self._db.execute("UPDATE usage SET n = MAX(n - 1, 0) WHERE visitor = ?", (visitor,))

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
            # lo caducado se borra: la tabla no crece sin límite
            self._db.execute("DELETE FROM cache WHERE created < ?", ((now - timedelta(hours=ttl_hours)).isoformat(),))


class BodyLimit:
    """Corta con 413 los cuerpos demasiado grandes antes de leerlos enteros en memoria (una pregunta cabe en unos cientos de
    bytes). Cuenta los bytes que llegan, no solo Content-Length, que puede faltar o mentir."""

    def __init__(self, app, limit: int = MAX_BODY_BYTES):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        messages, size, more = [], 0, True
        while more:
            message = await receive()
            messages.append(message)
            size += len(message.get("body", b""))
            more = message["type"] == "http.request" and message.get("more_body", False)
            if size > self.limit:
                return await JSONResponse({"detail": "La petición es demasiado grande."}, 413)(scope, receive, send)

        async def replay():
            return messages.pop(0) if messages else await receive()
        return await self.app(scope, replay, send)


class JsonFormatter(logging.Formatter):
    """Una línea JSON por registro, que es lo que entienden los visores de logs de los alojamientos."""

    def format(self, record: logging.LogRecord) -> str:
        data = {"ts": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
                "level": record.levelname.lower(), "logger": record.name, "msg": record.getMessage(), **getattr(record, "fields", {})}
        if record.exc_info:
            data["error"] = self.formatException(record.exc_info)
        return json.dumps(data, default=str)  # solo ASCII: no depende de la codificación de la consola


def _setup_logging() -> None:
    root = logging.getLogger("bopv_assistant")
    if not any(isinstance(h.formatter, JsonFormatter) for h in root.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        root.addHandler(handler)
    root.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())


def create_app(answer_fn: Callable | None = None, store: Store | None = None) -> FastAPI:
    per_visitor = int(os.environ.get("DAILY_LIMIT_PER_IP", "5"))
    global_cap = int(os.environ.get("DAILY_LIMIT_GLOBAL", "300"))
    ttl_hours = float(os.environ.get("CACHE_TTL_HOURS", "24"))
    slots = threading.BoundedSemaphore(int(os.environ.get("MAX_CONCURRENT", "8")))
    metrics_token = os.environ.get("METRICS_TOKEN", "")
    trace_dir = Path(os.environ.get("API_TRACE_DIR", "data/traces_api"))  # aparte de data/traces, que se publica en la web
    retention_days = int(os.environ.get("TRACE_RETENTION_DAYS", "30"))
    store = store or Store(Path(os.environ.get("API_DB_PATH", "data/api.sqlite")))
    warm = {"state": "sin precarga"}  # el índice del asistente: sin precarga, cargando, listo o error

    def preload() -> None:
        from .answer import default_index
        warm["state"] = "cargando"
        started = time.monotonic()
        try:
            index = default_index("es")
            warm["state"] = "listo"
            logger.info("índice listo", extra={"fields": {"chunks": len(index.chunks), "acts": len(index.acts), "vectors": not index.lost_vectors,
                                                          "seconds": round(time.monotonic() - started, 1)}})
        except Exception:
            warm["state"] = "error"
            logger.exception("no se pudo cargar el índice")

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        _setup_logging()
        trace.purge(trace_dir, retention_days)
        if answer_fn is None and os.environ.get("PRELOAD_INDEX", "1") != "0":
            warm["state"] = "cargando"
            threading.Thread(target=preload, daemon=True, name="indice").start()
        yield

    app = FastAPI(title="BOPV Asistente", version="0.2", lifespan=lifespan)
    origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]
    app.add_middleware(BodyLimit)
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["POST", "GET"], allow_headers=["Content-Type"],
                       expose_headers=["X-Run-Id"])
    trace.add_listener(METRICS.on_event)

    def default_answer(question: str, run_id: str, lang: str = "es"):
        from .answer import answer  # import diferido: carga el índice solo cuando hace falta
        return answer(question, run_id=run_id, lang=lang)

    ask_fn = answer_fn or default_answer

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, __: RequestValidationError) -> JSONResponse:
        # La respuesta por defecto devuelve lo recibido, y con un carácter Unicode roto o un NaN eso revienta con un 500.
        METRICS.inc("bopv_http_requests_total", outcome="invalid")
        return JSONResponse({"detail": f"La pregunta no es válida: escribe entre 5 y {MAX_QUESTION_CHARS} caracteres y elige es o eu."}, 422)

    # /health, /ready y /metrics son async: no ocupan un hilo, así que responden aunque todos estén contestando preguntas.
    @app.get("/health")
    async def health() -> dict:
        """El proceso está vivo."""
        return {"status": "ok", "daily_limit_per_visitor": per_visitor}

    @app.get("/ready")
    async def ready(response: Response) -> dict:
        """El proceso puede responder preguntas ya: 503 mientras el índice se construye o si no se pudo cargar."""
        response.status_code = 503 if warm["state"] in ("cargando", "error") else 200
        return {"index": warm["state"]}

    @app.get("/metrics", include_in_schema=False)
    async def metrics(request: Request) -> PlainTextResponse:
        """Métricas en formato Prometheus. Sin METRICS_TOKEN no existen (404): dicen cuánto se usa y cuánto falla la demo."""
        if not metrics_token:
            raise HTTPException(404)
        given = request.headers.get("authorization", "").removeprefix("Bearer ")
        if not hmac.compare_digest(given.encode(), metrics_token.encode()):
            raise HTTPException(401)
        from .answer import loaded_indexes
        for lang, index in loaded_indexes().items():
            METRICS.set("bopv_index_ready", 1, lang=lang)
            METRICS.set("bopv_index_vectors", int(index.vectors is not None), lang=lang)
        return PlainTextResponse(METRICS.render(), media_type="text/plain; version=0.0.4; charset=utf-8")

    def handle(body: AskRequest, request: Request, run_id: str, seen: dict) -> AskResponse:
        """Responde o lanza HTTPException. Deja en `seen` lo que interesa para el registro."""
        question = body.question.strip()
        if len(question) < 5:  # el mínimo de AskRequest se evalúa antes del strip: cinco espacios llegarían como pregunta vacía
            seen["outcome"] = "invalid"
            raise HTTPException(422, "La pregunta es demasiado corta.")
        # La misma pregunta en otro idioma es otra entrada. Si al normalizar no queda nada (otro alfabeto, solo signos) se usa el
        # texto tal cual: si no, todas esas preguntas compartirían la misma respuesta.
        key = hashlib.sha256(f"{body.lang}:{_normalize(question) or question}".encode()).hexdigest()
        cached = store.get_cached(key, ttl_hours)
        if cached:
            # Una respuesta repetida no cuesta una llamada al modelo ni gasta el cupo del visitante.
            try:
                response = AskResponse.model_validate_json(cached).model_copy(update={"cached": True})
                seen.update(outcome="cached", abstained=response.abstained)
                return response
            except ValidationError:  # caché de un esquema antiguo o corrupta: se ignora y se responde de nuevo
                logger.warning("respuesta en caché no válida; se descarta")

        if warm["state"] == "cargando":
            seen["outcome"] = "starting"
            raise HTTPException(503, "El asistente está arrancando. Prueba en un par de minutos.")
        visitor = _visitor_id(request, store.salt())
        rejected = store.take(visitor, per_visitor, global_cap)
        if rejected:
            seen["outcome"] = f"limit_{rejected}"
            raise HTTPException(429, f"Has llegado al límite de {per_visitor} preguntas al día. Vuelve mañana o mira las ejecuciones guardadas."
                                if rejected == "visitor" else "La demo en vivo ha agotado su cupo diario. Las ejecuciones guardadas siguen disponibles.")
        if not slots.acquire(blocking=False):
            store.refund(visitor)
            seen["outcome"] = "busy"
            raise HTTPException(503, "Hay demasiadas preguntas a la vez. Prueba en un minuto.")

        METRICS.inc("bopv_http_in_flight")
        try:
            with trace.private(trace_dir):  # lo que escribe un visitante no se guarda
                result = ask_fn(question, run_id) if body.lang == "es" else ask_fn(question, run_id, lang=body.lang)
        except AllProvidersFailed:
            store.refund(visitor)
            seen["outcome"] = "providers_down"
            raise HTTPException(503, "Los modelos gratuitos están saturados ahora mismo. Prueba en unos minutos.") from None
        except NoCorpus:
            store.refund(visitor)
            seen["outcome"] = "no_corpus"
            raise HTTPException(503, "No hay boletines cargados en ese idioma ahora mismo.") from None
        except Exception:
            logger.exception("fallo al responder run_id=%s", run_id)  # sin el texto de la pregunta
            store.refund(visitor)
            seen["outcome"] = "error"
            raise HTTPException(500, "Error interno al responder.") from None
        finally:
            slots.release()
            METRICS.inc("bopv_http_in_flight", -1)

        response = AskResponse(text=result.text, abstained=result.abstained, run_id=result.run_id or run_id,
                               citations=[CitationOut(act_id=c.act_id, quote=c.quote) for c in result.citations])
        degraded = bool(getattr(result, "degraded", False))
        seen.update(outcome="abstained" if result.abstained else "answered", abstained=result.abstained, degraded=degraded)
        if not degraded:  # una respuesta en modo degradado no se sirve a otros durante un día
            store.put_cached(key, response.model_dump_json(), ttl_hours)
        return response

    @app.post("/ask", response_model=AskResponse)
    def ask(body: AskRequest, request: Request, response: Response) -> AskResponse:
        run_id, started, status = trace.new_run_id(), time.monotonic(), 200
        seen: dict = {"outcome": "error"}
        response.headers["X-Run-Id"] = run_id
        try:
            return handle(body, request, run_id, seen)
        except HTTPException as error:
            status = error.status_code
            error.headers = {"X-Run-Id": run_id}
            raise
        finally:
            seconds = time.monotonic() - started
            METRICS.inc("bopv_http_requests_total", outcome=seen["outcome"])
            METRICS.observe("bopv_http_request_seconds", seconds)
            # Sin la pregunta ni el visitante: con el run_id se llega a la traza (python -m bopv_assistant.stats --run ID).
            logger.info("ask", extra={"fields": {"run_id": run_id, "status": status, "lang": body.lang, "ms": int(seconds * 1000), **seen}})

    return app


app = create_app()
