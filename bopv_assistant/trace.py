"""Trazas de ejecución en JSONL: un evento por línea. El formato está en docs/contracts.md (§1)."""
import json
import logging
import re
import threading
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from pathlib import Path

logger = logging.getLogger(__name__)
TRACE_DIR = Path("data/traces")
# Campos que contienen, o pueden repetir, lo que escribió el visitante («reason» y «notes» los redacta un modelo que ha leído la pregunta).
PRIVATE_FIELDS = ("question", "query", "original", "rewritten", "reason", "notes")
_DAY_FILE = re.compile(r"\d{4}-\d{2}-\d{2}\.jsonl")
_lock = threading.Lock()
_listeners: list[Callable[[dict], None]] = []
_private_dir: ContextVar[Path | None] = ContextVar("private_trace_dir", default=None)


def new_run_id() -> str:
    return uuid.uuid4().hex[:12]


def add_listener(listener: Callable[[dict], None]) -> None:
    """Registra una función que recibe cada evento (así se alimentan las métricas). Registrarla dos veces no la duplica."""
    if listener not in _listeners:
        _listeners.append(listener)


@contextmanager
def private(directory: Path) -> Iterator[None]:
    """Dentro de este bloque las trazas van a `directory` y sin el texto del visitante (solo su longitud): es lo que usa la
    API pública. Vale para el hilo que lo abre, que es donde se ejecuta toda la respuesta."""
    token = _private_dir.set(directory)
    try:
        yield
    finally:
        _private_dir.reset(token)


def _redact(fields: dict) -> dict:
    return {k: f"[oculto: {len(v)} caracteres]" if k in PRIVATE_FIELDS and isinstance(v, str) else v for k, v in fields.items()}


def emit(run_id: str, agent: str, kind: str, trace_dir: Path | None = None, **fields) -> dict:
    private_dir = _private_dir.get()
    event = {
        "run_id": run_id,
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "agent": agent,
        "kind": kind,
        **(_redact(fields) if private_dir else fields),
    }
    directory = trace_dir or private_dir or TRACE_DIR
    try:  # un fallo al escribir la traza (disco lleno, carácter o valor no serializable) no debe romper la respuesta al usuario
        line = json.dumps(event, ensure_ascii=False, default=str).encode("utf-8", "replace")
        directory.mkdir(parents=True, exist_ok=True)
        with _lock, (directory / f"{event['ts'][:10]}.jsonl").open("ab") as f:
            f.write(line + b"\n")
    except (OSError, ValueError) as error:
        logger.warning("no se pudo escribir la traza: %s", type(error).__name__)
    for listener in _listeners:
        try:
            listener(event)
        except Exception:
            logger.exception("fallo en un receptor de trazas")
    return event


def purge(directory: Path, keep_days: int) -> int:
    """Borra los ficheros diarios (AAAA-MM-DD.jsonl) con más de `keep_days` días. No toca ningún otro fichero."""
    oldest = (datetime.now(timezone.utc) - timedelta(days=keep_days)).strftime("%Y-%m-%d")
    removed = 0
    for path in directory.glob("*.jsonl"):
        if _DAY_FILE.fullmatch(path.name) and path.stem < oldest:
            path.unlink(missing_ok=True)
            removed += 1
    return removed
