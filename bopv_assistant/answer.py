"""Respuesta con citas: recuperación híbrida, generación vía LLMRouter y verificación de las citas literales."""
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import trace
from .llm_router import LLMRouter
from .retrieval import FastEmbedder, HybridIndex, strip_accents

ABSTAIN_TEXT = "No lo encuentro en las disposiciones del BOPV de las que dispongo."
MIN_QUOTE_WORDS = 4
TOP_K = 6
DATA_GLOB = "data/raw/*.es.jsonl"

SYSTEM_PROMPT = """Eres un asistente que responde preguntas sobre el Boletín Oficial del País Vasco (BOPV).
Responde SIEMPRE en castellano y SOLO con la información de los fragmentos que se te dan. No uses conocimiento externo.
Devuelve únicamente un objeto JSON con esta forma:
{"abstain": false, "answer": "respuesta breve y precisa", "citations": [{"act_id": "2026/09/1234", "quote": "texto copiado literalmente del fragmento"}]}
Reglas:
- Cada cita lleva el act_id del fragmento y un extracto copiado LITERALMENTE (carácter por carácter, sin resumir ni modificar) que respalde la respuesta; entre 4 y 40 palabras.
- Si los fragmentos no contienen la respuesta, devuelve {"abstain": true, "answer": "", "citations": []}.
- No inventes datos, cifras, fechas ni nombres."""


@dataclass
class Citation:
    act_id: str
    quote: str


@dataclass
class AnswerResult:
    text: str
    abstained: bool
    citations: list[Citation] = field(default_factory=list)
    run_id: str = ""


def normalize(text: str) -> str:
    """Compara sin importar mayúsculas, acentos, puntuación ni espacios."""
    return " ".join(re.findall(r"[a-z0-9]+", strip_accents(text.lower())))


def verify_citations(citations: list[Citation], acts: dict[str, dict]) -> tuple[list[Citation], int]:
    """Devuelve las citas cuyo extracto existe en el texto original de su disposición."""
    supported = []
    for c in citations:
        act = acts.get(c.act_id)
        quote = normalize(c.quote)
        if act and len(quote.split()) >= MIN_QUOTE_WORDS and quote in normalize(f"{act['title']}\n{act['text']}"):
            supported.append(c)
    return supported, len(citations)


def build_context(hits) -> str:
    return "\n\n".join(
        f"[act_id: {c.act_id}] {c.title}" + (f" — {c.heading}" if c.heading else "") + f"\n{c.text}" for c, _ in hits
    )


def parse_reply(text: str) -> dict | None:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


_default_index: HybridIndex | None = None
_default_router: LLMRouter | None = None


def default_index() -> HybridIndex:
    global _default_index
    if _default_index is None:
        paths = sorted(Path(".").glob(DATA_GLOB))
        if not paths:
            raise FileNotFoundError("No hay datos en data/raw; ejecuta primero bopv_assistant.ingest")
        _default_index = HybridIndex.build(paths, FastEmbedder())
    return _default_index


def answer(question: str, *, run_id: str | None = None, index: HybridIndex | None = None,
           router: LLMRouter | None = None, trace_dir: Path | None = None, top_k: int = TOP_K) -> AnswerResult:
    global _default_router
    run_id = run_id or trace.new_run_id()
    started = time.monotonic()
    index = index or default_index()
    if router is None:
        router = _default_router = _default_router or LLMRouter()

    def finish(result: AnswerResult) -> AnswerResult:
        trace.emit(run_id, "answerer", "answer", trace_dir, question=question, abstained=result.abstained,
                   citations=[c.act_id for c in result.citations], latency_ms=int((time.monotonic() - started) * 1000))
        return result

    abstention = AnswerResult(ABSTAIN_TEXT, True, [], run_id)
    hits = index.search(question, top_k, run_id=run_id, trace_dir=trace_dir)
    if not hits:
        return finish(abstention)

    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Fragmentos:\n\n{build_context(hits)}\n\nPregunta: {question}"}]
    reply = router.complete("answer", messages, agent="answerer", run_id=run_id, max_tokens=1024)
    data = parse_reply(reply.text)
    if not data or data.get("abstain") or not str(data.get("answer", "")).strip():
        return finish(abstention)

    claimed = [Citation(str(c.get("act_id", "")).strip(), str(c.get("quote", "")))
               for c in data.get("citations") or [] if isinstance(c, dict)]
    verify_started = time.monotonic()
    supported, total = verify_citations(claimed, index.acts)
    passed = total > 0 and len(supported) == total
    trace.emit(run_id, "verifier", "verification", trace_dir, claims_total=total, claims_supported=len(supported),
               passed=passed, latency_ms=int((time.monotonic() - verify_started) * 1000))
    if not passed:
        return finish(abstention)
    return finish(AnswerResult(str(data["answer"]).strip(), False, supported, run_id))
