"""Ejecución diaria (cron): descarga el mes actual del BOPV y responde las preguntas de demostración.

Genera trazas reales en data/traces/ (ingest, retrieval, llm_call, verification, answer) que la web
convierte en ejecuciones animadas. Uso:  python -m bopv_assistant.daily [--questions N] [--skip-ingest]
"""
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import httpx

from . import trace
from .ingest import LANGS, MADRID, fetch_month

DEMO_QUESTIONS = Path(__file__).with_name("demo_questions.txt")


def ingest_current_month(out: Path) -> None:
    now = datetime.now(MADRID)
    out.mkdir(parents=True, exist_ok=True)
    run_id = trace.new_run_id()
    with httpx.Client(timeout=60, follow_redirects=True) as client:
        for lang in ("es",):  # solo castellano: el euskera queda fuera del proyecto
            started = time.monotonic()
            records = fetch_month(client, now.year, now.month, lang)
            path = out / f"{now.year}-{now.month:02d}.{lang}.jsonl"
            with path.open("w", encoding="utf-8") as f:
                for record in records:
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
            trace.emit(run_id, "ingestor", "ingest", lang=lang, period=f"{now.year}-{now.month:02d}",
                       acts=len(records), latency_ms=int((time.monotonic() - started) * 1000))
            print(f"{path}: {len(records)} disposiciones")


def load_questions(limit: int) -> list[str]:
    lines = [line.strip() for line in DEMO_QUESTIONS.read_text(encoding="utf-8").splitlines()]
    return [line for line in lines if line and not line.startswith("#")][:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=int, default=5, help="cuántas preguntas de demostración responder")
    parser.add_argument("--skip-ingest", action="store_true")
    parser.add_argument("--raw", type=Path, default=Path("data/raw"))
    args = parser.parse_args()

    if not args.skip_ingest:
        ingest_current_month(args.raw)
    from .answer import answer  # import diferido: carga el índice y el modelo de embeddings

    failures = 0
    for question in load_questions(args.questions):
        try:
            result = answer(question)
            estado = "abstención" if result.abstained else f"{len(result.citations)} citas"
            print(f"[{result.run_id}] {question[:70]} -> {estado}")
        except Exception as exc:  # un fallo de proveedores no debe tumbar el resto del cron
            failures += 1
            print(f"FALLO {question[:70]}: {type(exc).__name__}: {exc}")
    return 1 if failures and failures == args.questions else 0


if __name__ == "__main__":
    raise SystemExit(main())
