"""Métricas en memoria con el formato de texto de Prometheus, sin dependencias.

Se alimentan de los mismos eventos que las trazas (trace.add_listener), así que medir algo nuevo no obliga a tocar el
núcleo. Son del proceso: se ponen a cero al reiniciar, como en cualquier exportador de Prometheus.
"""
import threading
from collections import defaultdict

BUCKETS = (0.1, 0.5, 1, 2.5, 5, 10, 20, 30, 60, 120, 300)  # segundos: una respuesta normal tarda unos 6 y las difíciles más de 50

HELP = {
    "bopv_http_requests_total": ("counter", "Peticiones a /ask por resultado"),
    "bopv_http_request_seconds": ("histogram", "Duración de las peticiones a /ask"),
    "bopv_http_in_flight": ("gauge", "Preguntas que se están respondiendo ahora"),
    "bopv_index_ready": ("gauge", "1 si el índice del idioma está cargado"),
    "bopv_index_vectors": ("gauge", "1 si el índice tiene embeddings; 0 si funciona solo con BM25"),
    "bopv_answers_total": ("counter", "Respuestas del asistente: con cita o abstención"),
    "bopv_llm_calls_total": ("counter", "Llamadas al modelo por papel y estado (ok, fallback, error)"),
    "bopv_llm_errors_total": ("counter", "Llamadas fallidas por motivo"),
    "bopv_llm_tokens_total": ("counter", "Tokens consumidos"),
    "bopv_llm_call_seconds": ("histogram", "Duración de las llamadas al modelo que respondieron"),
    "bopv_retrieval_seconds": ("histogram", "Duración de la búsqueda"),
    "bopv_retrieval_degraded_total": ("counter", "Búsquedas en las que falló una pieza opcional"),
    "bopv_citation_checks_total": ("counter", "Comprobaciones de citas literales"),
    "bopv_support_checks_total": ("counter", "Veredictos del revisor"),
    "bopv_rewrites_total": ("counter", "Preguntas reformuladas tras una abstención"),
}


def _escape(value) -> str:
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _labels(labels: tuple) -> str:
    return "{" + ",".join(f'{k}="{_escape(v)}"' for k, v in labels) + "}" if labels else ""


class Metrics:
    def __init__(self):
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._values: dict[str, dict[tuple, float]] = defaultdict(lambda: defaultdict(float))
            self._histograms: dict[str, dict[tuple, list]] = defaultdict(dict)  # [cuentas por tramo…, total, suma]

    def inc(self, name: str, amount: float = 1, **labels) -> None:
        with self._lock:
            self._values[name][tuple(sorted(labels.items()))] += amount

    def set(self, name: str, value: float, **labels) -> None:
        with self._lock:
            self._values[name][tuple(sorted(labels.items()))] = value

    def observe(self, name: str, seconds: float, **labels) -> None:
        with self._lock:
            series = self._histograms[name].setdefault(tuple(sorted(labels.items())), [0] * len(BUCKETS) + [0, 0.0])
            for i, limit in enumerate(BUCKETS):
                series[i] += seconds <= limit
            series[-2] += 1
            series[-1] += seconds

    def value(self, name: str, **labels) -> float:
        with self._lock:
            return self._values[name].get(tuple(sorted(labels.items())), 0)

    def on_event(self, event: dict) -> None:
        """Traduce un evento de traza (docs/contracts.md §1) a métricas. No usa ningún texto del visitante."""
        kind, seconds = event["kind"], (event.get("latency_ms") or 0) / 1000
        if kind == "llm_call":
            model, role, status = event.get("model"), event.get("role"), event.get("status")
            self.inc("bopv_llm_calls_total", model=model, role=role, status=status)
            if status == "error":
                self.inc("bopv_llm_errors_total", model=model, error=event.get("error"))
            else:
                self.observe("bopv_llm_call_seconds", seconds, model=model)
                self.inc("bopv_llm_tokens_total", event.get("prompt_tokens") or 0, model=model, type="prompt")
                self.inc("bopv_llm_tokens_total", event.get("completion_tokens") or 0, model=model, type="completion")
        elif kind == "retrieval":
            self.observe("bopv_retrieval_seconds", seconds)
            for piece in event.get("degraded") or []:
                self.inc("bopv_retrieval_degraded_total", piece=piece)
        elif kind == "verification":
            self.inc("bopv_citation_checks_total", passed=str(bool(event.get("passed"))).lower())
        elif kind == "support_check":
            self.inc("bopv_support_checks_total", passed=str(bool(event.get("passed"))).lower())
        elif kind == "rewrite":
            self.inc("bopv_rewrites_total")
        elif kind == "answer":
            self.inc("bopv_answers_total", result="abstained" if event.get("abstained") else "answered")

    def render(self) -> str:
        lines = []
        with self._lock:
            for name, (kind, text) in HELP.items():
                series, histograms = self._values.get(name), self._histograms.get(name)
                if not series and not histograms:
                    continue
                lines += [f"# HELP {name} {text}", f"# TYPE {name} {kind}"]
                for labels, value in sorted((series or {}).items(), key=str):
                    lines.append(f"{name}{_labels(labels)} {value:g}" if value < 1e6 else f"{name}{_labels(labels)} {value:.0f}")
                for labels, data in sorted((histograms or {}).items(), key=str):
                    for limit, count in zip(BUCKETS, data, strict=False):
                        lines.append(f"{name}_bucket{_labels((*labels, ('le', f'{limit:g}')))} {count}")
                    lines += [f"{name}_bucket{_labels((*labels, ('le', '+Inf')))} {data[-2]}",
                              f"{name}_sum{_labels(labels)} {data[-1]:.3f}", f"{name}_count{_labels(labels)} {data[-2]}"]
        return "\n".join(lines) + "\n"


METRICS = Metrics()
