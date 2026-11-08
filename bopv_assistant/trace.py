"""Trazas de ejecución en JSONL: un evento por línea. El formato está en docs/trace-schema.md."""
import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

TRACE_DIR = Path("data/traces")
_lock = threading.Lock()


def new_run_id() -> str:
    return uuid.uuid4().hex[:12]


def emit(run_id: str, agent: str, kind: str, trace_dir: Path | None = None, **fields) -> dict:
    event = {
        "run_id": run_id,
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "agent": agent,
        "kind": kind,
        **fields,
    }
    directory = trace_dir or TRACE_DIR
    try:  # un fallo al escribir la traza (disco lleno, objeto no serializable) no debe romper la respuesta al usuario
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{event['ts'][:10]}.jsonl"
        with _lock, path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False, default=str) + "\n")
    except OSError:
        pass
    return event
