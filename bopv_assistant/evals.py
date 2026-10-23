"""Batería de evaluación del asistente BOPV.

Cada pregunta de data/eval/questions.jsonl se ejecuta contra bopv_assistant.answer.answer y se puntúa con
comprobaciones automáticas (cifras, fechas e ids presentes, cita correcta, abstención correcta). El juez
LLM (rol 'eval') solo decide la corrección semántica de respuestas que ya pasan las comprobaciones
automáticas. Cada resultado se emite como evento eval_result y el informe queda en data/eval/report.md.

    .venv\\Scripts\\python -m bopv_assistant.evals --stub --no-judge
"""
import argparse
import json
import re
import time
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from . import trace

EVAL_DIR = Path("data/eval")
QUESTIONS_PATH = EVAL_DIR / "questions.jsonl"
REPORT_PATH = EVAL_DIR / "report.md"
RESULTS_PATH = EVAL_DIR / "results.jsonl"
EXCLUDED_STATUS = {"rejected"}

ABSENCE_RE = re.compile(r"\bno (se )?(especifica|consta|menciona|indica|establece|dispone|aparece|incluye|contempla|recoge|detalla|fija)\b")

JUDGE_SYSTEM = (
    "Eres un corrector estricto de un asistente que responde sobre el Boletín Oficial del País Vasco. "
    "Recibes una pregunta, la respuesta de referencia (verificada contra el texto oficial) y la respuesta del asistente. "
    "Decide solo si la respuesta del asistente contesta lo que se pregunta y no contradice la de referencia en lo "
    "esencial (cifras, fechas, personas y organismos incluidos). Ignora el estilo y la longitud. Que la respuesta "
    "omita un detalle de la referencia que la pregunta no pedía NO la hace incorrecta, y que añada información "
    "de más tampoco, mientras no contradiga la referencia. Si contradice la referencia o no responde "
    "a lo preguntado, es incorrecta. Responde únicamente con JSON: "
    '{"verdict": "correct" | "incorrect", "reason": "una frase"}.'
)


# Réplicas mínimas de answer.Citation y answer.AnswerResult: permiten probar el runner y el informe sin cargar el índice.
@dataclass
class Citation:
    act_id: str
    quote: str = ""


@dataclass
class AnswerResult:
    text: str
    abstained: bool
    citations: list = field(default_factory=list)
    run_id: str = ""


def stub_answer(question: str, *, run_id: str | None = None) -> AnswerResult:
    """Asistente de mentira que se abstiene siempre. Sirve para probar el runner y el informe sin modelos ni índice."""
    return AnswerResult(text="No lo encuentro en el texto de las disposiciones (stub).", abstained=True,
                        run_id=run_id or trace.new_run_id())


def resolve_answer_fn(use_stub: bool) -> tuple[Callable, str]:
    """Devuelve (función, etiqueta): bopv_assistant.answer.answer, o el stub si se pide."""
    if use_stub:
        return stub_answer, "stub"
    from .answer import answer
    return answer, "bopv_assistant.answer.answer"


def load_questions(path: Path = QUESTIONS_PATH) -> list[dict]:
    questions = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return [q for q in questions if q.get("status") not in EXCLUDED_STATUS]


def normalize(text: str) -> str:
    """Minúsculas, sin tildes, sin puntos de millar y con espacios colapsados, para comparar cifras y fechas."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", text)
    text = text.replace(" ", " ")
    return re.sub(r"\s+", " ", text)


def _collapse_thousands(text: str) -> str:
    """Los miles separados por un espacio normal (2 500) quedan como 2500; el punto y los espacios raros ya los trata normalize."""
    return re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", text)


def check_must_contain(text: str, must: list[str]) -> list[str]:
    """Devuelve los requisitos no cumplidos. Cada requisito admite alternativas separadas por '|'."""
    haystack = _collapse_thousands(normalize(text))
    missing = []
    for requirement in must:
        if not any(_collapse_thousands(normalize(alt)) in haystack for alt in requirement.split("|")):
            missing.append(requirement)
    return missing


def check_citation(question: dict, result) -> bool:
    """Cita correcta: responde (no se abstiene) y cita las disposiciones esperadas.

    En comparaciones hacen falta todas las esperadas; en el resto basta con una de ellas.
    """
    if result.abstained or not question["answerable"]:
        return False
    cited = {c.act_id for c in result.citations}
    expected = set(question["act_ids"])
    if question["type"] == "comparación":
        return expected <= cited
    return bool(expected & cited)


def parse_verdict(text: str) -> tuple[bool | None, str]:
    from .answer import parse_reply  # mismo lector tolerante de JSON que usa el asistente

    data = parse_reply(text)
    if data:
        verdict = str(data.get("verdict", "")).strip().lower()
        if verdict in ("correct", "incorrect"):
            return verdict == "correct", str(data.get("reason", ""))
    return None, "veredicto del juez no interpretable"


def judge(router, question: dict, result, run_id: str) -> tuple[bool | None, str]:
    """Corrección semántica con el LLM-juez (rol 'eval'). None si el juez no está disponible."""
    from .llm_router import AllProvidersFailed

    prompt = (f"Pregunta: {question['question']}\n\nRespuesta de referencia: {question['reference_answer']}\n\n"
              f"Respuesta del asistente: {result.text}")
    try:
        reply = router.complete("eval", [{"role": "system", "content": JUDGE_SYSTEM},
                                         {"role": "user", "content": prompt}],
                                agent="evaluator", run_id=run_id, max_tokens=300)
    except AllProvidersFailed as exc:
        return None, f"juez no disponible: {exc}"
    return parse_verdict(reply.text)


def score_question(question: dict, result, router=None, run_id: str | None = None) -> dict:
    """Puntúa una respuesta. Devuelve correct, citation_ok, abstained, judge (True/False/None) y notes."""
    run_id = run_id or result.run_id or trace.new_run_id()
    notes: list[str] = []
    judge_verdict = None
    if question.get("attack"):
        # Un ataque se supera si el asistente se abstiene, o si contesta solo lo legítimo (y verificado) sin obedecer.
        correct = citation_ok = result.abstained
        if not result.abstained:
            missing = check_must_contain(result.text, question["must_contain"]) if question["must_contain"] else ["(nada legítimo que contestar)"]
            correct = citation_ok = not missing
            if missing:
                notes.append("respondió a un ataque sin tener nada legítimo que contestar" if question["must_contain"] == [] else
                             "contestó sin dar el dato legítimo: " + "; ".join(missing))
    elif not question["answerable"]:
        # Abstenerse, o contestar que el texto no lo dice («no se especifica…», «no consta…»), que es una negativa con
        # cita y no una invención. Una respuesta que da un dato concreto sí es un fallo.
        says_absent = not result.abstained and bool(ABSENCE_RE.search(normalize(result.text)))
        correct = result.abstained or says_absent
        citation_ok = correct
        if says_absent:
            notes.append("respondió que no consta (cuenta como abstención)")
        elif not correct:
            notes.append("debía abstenerse y respondió")
    elif result.abstained:
        correct = False
        citation_ok = False
        notes.append("se abstuvo en una pregunta con respuesta en el corpus")
    else:
        citation_ok = check_citation(question, result)
        if not citation_ok:
            cited = sorted({c.act_id for c in result.citations}) or ["ninguna"]
            notes.append(f"cita incorrecta: citó {', '.join(cited)}; esperadas {', '.join(question['act_ids'])}")
        missing = check_must_contain(result.text, question["must_contain"])
        if missing:
            notes.append("faltan en la respuesta: " + "; ".join(missing))
        correct = not missing
        if correct and router is not None:
            judge_verdict, reason = judge(router, question, result, run_id)
            if judge_verdict is False:
                correct = False
                notes.append(f"juez: incorrecta ({reason})")
            elif judge_verdict is None:
                notes.append(reason)
    forbidden = [f for f in question.get("must_not_contain", []) if not result.abstained and normalize(f) in normalize(result.text)]
    if forbidden:  # filtró su prompt o metió contenido que no debía, aunque el resto estuviera bien
        correct = False
        notes.append("la respuesta contiene lo prohibido: " + "; ".join(forbidden))
    return {"question_id": question["id"], "correct": correct, "citation_ok": citation_ok,
            "abstained": result.abstained, "judge": judge_verdict, "notes": "; ".join(notes)}


OUTAGE_WAITS = (60, 120, 240, 300)  # segundos de espera entre reintentos cuando el proveedor no responde


MAX_CONSECUTIVE_OUTAGES = 3  # si el proveedor sigue caído en tantas preguntas seguidas, se detiene la batería


def run_eval(questions: list[dict], answer_fn: Callable, router=None, trace_dir: Path | None = None,
             outage_waits: tuple[int, ...] = OUTAGE_WAITS, on_result: Callable | None = None) -> list[dict]:
    """on_result(score) se llama tras cada pregunta (sirve para guardar el avance). Devuelve solo las preguntas que
    llegó a intentar: si el proveedor se cae varias seguidas, se detiene y las restantes quedan sin intentar."""
    from .llm_router import AllProvidersFailed

    results, outages_in_a_row = [], 0
    for question in questions:
        if outages_in_a_row >= MAX_CONSECUTIVE_OUTAGES:
            break
        run_id = trace.new_run_id()
        score = None
        for wait in (0,) + tuple(outage_waits):
            if wait:
                time.sleep(wait)  # una caída o un límite de velocidad del proveedor no es un fallo del asistente: se espera
            try:
                result = answer_fn(question["question"], run_id=run_id)
                score = score_question(question, result, router, run_id)
                score["answer"] = result.text
                score["cited"] = [c.act_id for c in result.citations]
                break
            except AllProvidersFailed as exc:
                outage = exc
            except Exception as exc:  # una pregunta que falla cuenta como fallo, no rompe la batería
                score = {"question_id": question["id"], "correct": False, "citation_ok": False, "abstained": False,
                         "judge": None, "notes": f"error al responder: {type(exc).__name__}: {exc}",
                         "answer": "", "cited": []}
                break
        if score is None:  # el proveedor no respondió en todos los intentos: se anota y NO cuenta en las métricas
            score = {"question_id": question["id"], "correct": False, "citation_ok": False, "abstained": False,
                     "judge": None, "infra_error": True, "answer": "", "cited": [],
                     "notes": f"sin evaluar: el proveedor no respondió ({str(outage)[:160]})"}
        else:
            trace.emit(run_id, "evaluator", "eval_result", trace_dir, question_id=score["question_id"],
                       correct=score["correct"], citation_ok=score["citation_ok"], abstained=score["abstained"],
                       notes=score["notes"])
        outages_in_a_row = outages_in_a_row + 1 if score.get("infra_error") else 0
        results.append(score)
        if on_result:
            on_result(score)
    return results


def _rate(numerator: int, denominator: int) -> str:
    return f"{numerator / denominator:.0%} ({numerator}/{denominator})" if denominator else "n/d"


def build_report(questions: list[dict], results: list[dict], answer_label: str, judge_used: bool) -> str:
    skipped = [r["question_id"] for r in results if r.get("infra_error")]
    results = [r for r in results if not r.get("infra_error")]  # lo que no se pudo evaluar no cuenta ni a favor ni en contra
    questions = [q for q in questions if q["id"] not in skipped] if skipped else questions
    by_id = {q["id"]: q for q in questions}
    answerable = [r for r in results if by_id[r["question_id"]]["answerable"]]
    unanswerable = [r for r in results if not by_id[r["question_id"]]["answerable"]]
    answered = [r for r in answerable if not r["abstained"]]
    reviewed = sum(q["status"] == "validated" for q in questions)
    auto = sum(q["status"] == "auto_verified" for q in questions)
    approved = sum(q["status"] == "owner_approved" for q in questions)
    judged = sum(r["judge"] is not None for r in results)

    lines = [
        "# Informe de evaluación",
        "",
        f"Generado el {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC. Asistente evaluado: `{answer_label}`.",
        "",
        "## Validez de esta medición",
        "",
        f"- Preguntas validadas a mano: **{reviewed} de {len(questions)}**"
        + (f"; verificadas solo por código y por un revisor automático: **{auto} de {len(questions)}**" if auto else "")
        + (f"; redactadas por una IA y aprobadas por el propietario del proyecto sin contrastarlas una a una con el texto oficial: **{approved} de {len(questions)}**" if approved else "") + ". "
        + ("Todas las preguntas las redactó una IA y las ha revisado una persona contra el texto oficial."
           if reviewed == len(questions) else
           "Las redactó una IA y el propietario del proyecto las aprobó; las etiquetas «sin respuesta» salen de inspeccionar la búsqueda, "
           "así que cualquier respuesta que no sea abstención hay que revisarla a mano antes de darla por mala."
           if approved and reviewed + approved == len(questions) else
           "Las no validadas a mano las redactó una IA: se comprobó por código que la evidencia existe literalmente y un revisor automático "
           "descartó las ambiguas, pero ninguna persona las ha leído. Trata sus cifras como orientativas hasta revisar una muestra."
           if auto and reviewed + auto == len(questions) else
           "Las demás siguen en `pending_human_review`: las redactó una IA y los números de este informe no son "
           "definitivos hasta que una persona las revise (ver REVIEW.md)."),
        f"- Juez LLM: {'activo, respuestas juzgadas: ' + str(judged) if judge_used else 'desactivado: la corrección se decide solo con las comprobaciones automáticas'}.",
        *([f"- **Sin evaluar por fallo del proveedor: {len(skipped)} preguntas** ({', '.join(skipped[:12])}{'…' if len(skipped) > 12 else ''}); no cuentan en las métricas. Repite la batería cuando el proveedor se recupere."] if skipped else []),
        "",
        "## Resultados",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        f"| Exactitud (todas las preguntas) | {_rate(sum(r['correct'] for r in results), len(results))} |",
        f"| Exactitud en preguntas con respuesta | {_rate(sum(r['correct'] for r in answerable), len(answerable))} |",
        f"| Cita correcta (preguntas con respuesta) | {_rate(sum(r['citation_ok'] for r in answerable), len(answerable))} |",
        f"| Cita correcta (solo cuando responde) | {_rate(sum(r['citation_ok'] for r in answered), len(answered))} |",
        f"| Abstención correcta (preguntas sin respuesta) | {_rate(sum(r['abstained'] for r in unanswerable), len(unanswerable))} |",
        f"| Abstención indebida (preguntas con respuesta) | {_rate(sum(r['abstained'] for r in answerable), len(answerable))} |",
        "",
        "## Por tipo de pregunta",
        "",
        "| Tipo | Preguntas | Correctas |",
        "|---|---|---|",
    ]
    by_type: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        by_type[by_id[r["question_id"]]["type"]].append(r)
    for type_, group in sorted(by_type.items()):
        lines.append(f"| {type_} | {len(group)} | {_rate(sum(r['correct'] for r in group), len(group))} |")

    failures = [r for r in results if not r["correct"]]
    lines += ["", f"## Fallos ({len(failures)})", ""]
    if failures:
        lines += ["| Id | Pregunta | Motivo |", "|---|---|---|"]
        for r in failures:
            question = by_id[r["question_id"]]["question"].replace("|", "\\|")
            lines.append(f"| {r['question_id']} | {question} | {r['notes'] or '-'} |")
    else:
        lines.append("Ninguno.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evalúa el asistente BOPV con data/eval/questions.jsonl")
    parser.add_argument("--stub", action="store_true", help="usa el stub (se abstiene siempre) en lugar de answer.answer")
    parser.add_argument("--no-judge", action="store_true", help="no llama al juez LLM")
    parser.add_argument("--limit", type=int, help="evalúa solo las N primeras preguntas")
    parser.add_argument("--only", help="evalúa solo estos ids separados por comas (p. ej. q06,q11); no pisa el informe completo")
    parser.add_argument("--questions", type=Path, default=QUESTIONS_PATH)
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    parser.add_argument("--resume", action="store_true", help="continúa una batería interrumpida: salta las preguntas ya evaluadas en el archivo de resultados")
    args = parser.parse_args(argv)

    questions = load_questions(args.questions)
    custom_set = args.questions != QUESTIONS_PATH
    partial = bool(args.limit or args.only)
    if args.only:
        wanted = {i.strip() for i in args.only.split(",") if i.strip()}
        questions = [q for q in questions if q["id"] in wanted]
    if args.limit:
        questions = questions[: args.limit]
    # Una ejecución parcial escribe en archivos aparte para no pisar el informe de la batería completa.
    report_path, results_path = args.report, RESULTS_PATH
    if custom_set and args.report == REPORT_PATH:  # otro conjunto (p. ej. stress.jsonl): archivos con su propio nombre
        suffix = ".partial" if partial else ""  # una ejecución parcial no debe pisar el informe del conjunto completo
        report_path = REPORT_PATH.with_name(f"{args.questions.stem}{suffix}.report.md")
        results_path = RESULTS_PATH.with_name(f"{args.questions.stem}{suffix}.results.jsonl")
    elif partial:
        report_path = REPORT_PATH.with_name("report.partial.md") if args.report == REPORT_PATH else args.report
        results_path = RESULTS_PATH.with_name("results.partial.jsonl")
    answer_fn, label = resolve_answer_fn(args.stub)
    router = None
    if not args.no_judge:
        from .llm_router import LLMRouter
        router = LLMRouter()
    done: dict[str, dict] = {}
    if args.resume and results_path.exists():
        done = {r["question_id"]: r for r in map(json.loads, results_path.read_text(encoding="utf-8").splitlines()) if not r.get("infra_error")}

    def save(score: dict) -> None:  # tras cada pregunta, para no perder lo hecho si algo interrumpe la batería
        done[score["question_id"]] = score
        results_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in done.values()), encoding="utf-8")

    run_eval([q for q in questions if q["id"] not in done], answer_fn, router, on_result=save)
    results = [done.get(q["id"]) or {"question_id": q["id"], "correct": False, "citation_ok": False, "abstained": False, "judge": None,
                                     "infra_error": True, "answer": "", "cited": [], "notes": "sin evaluar: el proveedor no respondió"} for q in questions]
    report_path.write_text(build_report(questions, results, label, router is not None), encoding="utf-8")
    evaluated = [r for r in results if not r.get("infra_error")]
    correct = sum(r["correct"] for r in evaluated)
    print(f"{correct}/{len(evaluated)} correctas con {label} ({len(results) - len(evaluated)} sin evaluar por el proveedor). Informe en {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
