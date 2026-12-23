"""Resumen de las trazas: latencias, errores por modelo, tokens, abstenciones y piezas degradadas.

    python -m bopv_assistant.stats                        # todas las trazas de data/traces
    python -m bopv_assistant.stats --days 7 --dir data/traces_api
    python -m bopv_assistant.stats --run 3f2a9c1b7d10     # línea de tiempo de una respuesta
"""
import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .trace import TRACE_DIR


def load_events(directory: Path, days: int | None = None) -> list[dict]:
    """Eventos de los ficheros diarios. Las líneas ilegibles (una escritura cortada) se saltan."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d") if days else ""
    events = []
    for path in sorted(directory.glob("*.jsonl")):
        if path.stem < since:
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict) and {"run_id", "kind", "ts"} <= event.keys():
                events.append(event)
    return events


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)] if ordered else 0.0


def _seconds(ms: float) -> str:
    return f"{ms / 1000:.1f} s"


def summary(events: list[dict]) -> str:
    answers = [e for e in events if e["kind"] == "answer"]
    searches = [e for e in events if e["kind"] == "retrieval"]
    calls: dict[str, list[dict]] = defaultdict(list)
    for e in events:
        if e["kind"] == "llm_call":
            calls[str(e.get("model"))].append(e)
    lines = [f"Eventos: {len(events)} · respuestas: {len(answers)} · búsquedas: {len(searches)}"]
    if answers:
        latency = [e.get("latency_ms") or 0 for e in answers]
        abstained = sum(bool(e.get("abstained")) for e in answers)
        lines += [f"Latencia de la respuesta: p50 {_seconds(percentile(latency, .5))} · p95 {_seconds(percentile(latency, .95))} · máx. {_seconds(max(latency))}",
                  f"Abstenciones: {abstained}/{len(answers)} ({abstained / len(answers):.0%})"]
    pieces = Counter(p for e in searches for p in e.get("degraded") or [])
    if pieces:
        lines.append("Búsquedas degradadas: " + ", ".join(f"{p} {n}" for p, n in pieces.most_common()))
    for kind, label in (("verification", "Citas literales aprobadas"), ("support_check", "Respaldo aprobado por el revisor")):
        checks = [e for e in events if e["kind"] == kind]
        if checks:
            passed = sum(bool(e.get("passed")) for e in checks)
            lines.append(f"{label}: {passed}/{len(checks)} ({passed / len(checks):.0%})")
    if calls:
        lines += ["", f"{'Modelo':<44}{'llamadas':>9}{'errores':>9}{'p50':>9}{'p95':>9}{'tokens':>12}"]
        for model, group in sorted(calls.items(), key=lambda item: -len(item[1])):
            ok = [e.get("latency_ms") or 0 for e in group if e.get("status") != "error"]
            tokens = sum((e.get("prompt_tokens") or 0) + (e.get("completion_tokens") or 0) for e in group)
            lines.append(f"{model[:43]:<44}{len(group):>9}{(len(group) - len(ok)) / len(group):>9.0%}"
                         f"{_seconds(percentile(ok, .5)):>9}{_seconds(percentile(ok, .95)):>9}{tokens:>12}")
        errors = Counter(str(e.get("error")) for group in calls.values() for e in group if e.get("status") == "error")
        if errors:
            lines += ["", "Errores del proveedor: " + ", ".join(f"{name} {n}" for name, n in errors.most_common(8))]
    if answers:
        slowest = sorted(answers, key=lambda e: -(e.get("latency_ms") or 0))[:3]
        lines += ["", "Las más lentas (--run ID para verlas): " + ", ".join(f"{e['run_id']} {_seconds(e.get('latency_ms') or 0)}" for e in slowest)]
    return "\n".join(lines)


def timeline(events: list[dict], run_id: str) -> str:
    """Qué hizo cada pieza en una respuesta, en orden y con su duración."""
    own = sorted((e for e in events if e["run_id"] == run_id), key=lambda e: e["ts"])
    if not own:
        return f"No hay ninguna traza con run_id {run_id}."
    skip = {"run_id", "ts", "agent", "kind", "latency_ms", "hits"}
    lines = []
    for e in own:
        detail = " · ".join(f"{k}={str(v)[:90]}" for k, v in e.items() if k not in skip and v not in (None, [], ""))
        lines.append(f"{e['ts'][11:23]}  {_seconds(e.get('latency_ms') or 0):>8}  {e.get('agent', '?')}/{e['kind']}  {detail}")
    return "\n".join(lines)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Resume las trazas del asistente")
    parser.add_argument("--dir", type=Path, default=TRACE_DIR)
    parser.add_argument("--days", type=int, help="solo los últimos N días")
    parser.add_argument("--run", help="muestra la línea de tiempo de una respuesta")
    args = parser.parse_args()
    events = load_events(args.dir, args.days)
    if not events:
        print(f"No hay trazas en {args.dir}.")
        return 1
    print(timeline(events, args.run) if args.run else summary(events))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
