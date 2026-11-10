import json
import re
from pathlib import Path

import pytest

from bopv_assistant import evals
from bopv_assistant.evals import AnswerResult, Citation

RAW = Path("data/raw/2026-09.es.jsonl")
TYPES = {"cifra", "fecha", "organismo", "requisito", "comparación"}


@pytest.fixture(scope="module")
def questions():
    return evals.load_questions()


@pytest.fixture(scope="module")
def corpus():
    if not RAW.exists():
        pytest.skip("data/raw no está generado (python -m bopv_assistant.ingest)")
    rows = [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines()]
    return {r["id"]: r["text"] for r in rows}


def by_id(questions, qid):
    return next(q for q in questions if q["id"] == qid)


# --- el conjunto de preguntas -------------------------------------------------------------------

def test_question_set_shape(questions):
    assert 45 <= len(questions) <= 55
    assert len({q["id"] for q in questions}) == len(questions)
    assert sum(not q["answerable"] for q in questions) >= 8
    for q in questions:
        assert q["type"] in TYPES
        assert q["status"] in {"pending_human_review", "validated"}
        assert q["question"].strip() and q["reference_answer"].strip()
        if q["answerable"]:
            assert q["act_ids"] and q["evidence"] and q["must_contain"]
            assert all(re.fullmatch(r"\d{4}/\d{2}/\d+", a) for a in q["act_ids"])
        else:
            assert not q["act_ids"] and q["absence_check"]


def test_every_type_is_covered(questions):
    assert {q["type"] for q in questions} == TYPES


def test_evidence_quotes_exist_in_source(questions, corpus):
    for q in questions:
        for ev in q["evidence"]:
            assert ev["quote"] in corpus[ev["act_id"]], f"{q['id']}: cita no está en {ev['act_id']}"
        assert {e["act_id"] for e in q["evidence"]} == set(q["act_ids"]), q["id"]


def test_unanswerable_questions_are_absent_from_corpus(questions, corpus):
    for q in questions:
        for check in q["absence_check"]:
            texts = [corpus[check["act_id"]]] if "act_id" in check else corpus.values()
            assert not any(re.search(check["pattern"], t, re.I) for t in texts), f"{q['id']}: {check['pattern']}"


def test_reference_facts_are_in_the_evidence(questions):
    # Lo que exigen las comprobaciones automáticas debe poder leerse en la evidencia o en la respuesta de referencia.
    for q in questions:
        if q["answerable"]:
            assert not evals.check_must_contain(q["reference_answer"], q["must_contain"]), q["id"]


# --- comprobaciones automáticas ------------------------------------------------------------------

def test_normalize_handles_accents_and_thousands():
    assert evals.normalize("250.000 euros, Dirección") == "250000 euros, direccion"
    assert evals.normalize("20,68 €") == "20,68 €"


def test_must_contain_alternatives_and_missing():
    assert evals.check_must_contain("Es del 5 %.", ["5 por 100|5 %"]) == []
    assert evals.check_must_contain("Son 100.000 euros", ["100000", "2027"]) == ["2027"]


def result(text="", abstained=False, cited=()):
    return AnswerResult(text=text, abstained=abstained, citations=[Citation(a, "") for a in cited], run_id="r1")


def test_citation_any_vs_all(questions):
    single = by_id(questions, "q01")
    assert evals.check_citation(single, result("5 por 100", cited=["2026/09/3759", "2026/09/9999"]))
    assert not evals.check_citation(single, result("5 por 100", cited=["2026/09/9999"]))
    assert not evals.check_citation(single, result("", abstained=True))
    comparison = by_id(questions, "q03")
    assert not evals.check_citation(comparison, result("seis euros", cited=["2026/09/3757"]))
    assert evals.check_citation(comparison, result("seis euros", cited=["2026/09/3757", "2026/09/3758"]))


# --- puntuación ----------------------------------------------------------------------------------

class FakeRouter:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.calls = reply, error, []

    def complete(self, role, messages, *, agent, run_id=None, **kwargs):
        self.calls.append(role)
        if self.error:
            raise self.error
        return type("R", (), {"text": self.reply})()


def test_abstention_scoring(questions):
    unanswerable = next(q for q in questions if not q["answerable"])
    assert evals.score_question(unanswerable, result("No lo encuentro", abstained=True))["correct"]
    wrong = evals.score_question(unanswerable, result("Son 5 euros", cited=["2026/09/3759"]))
    assert not wrong["correct"] and "debía abstenerse" in wrong["notes"]
    answerable = by_id(questions, "q01")
    missed = evals.score_question(answerable, result("No lo encuentro", abstained=True))
    assert not missed["correct"] and missed["abstained"]


def test_correct_answer_with_judge(questions):
    router = FakeRouter('{"verdict": "correct", "reason": "coincide"}')
    score = evals.score_question(by_id(questions, "q01"), result("El tipo es del 5 por 100.", cited=["2026/09/3759"]), router)
    assert score["correct"] and score["citation_ok"] and score["judge"] is True
    assert router.calls == ["eval"]


def test_judge_can_veto_but_only_after_automatic_checks(questions):
    q = by_id(questions, "q01")
    vetoed = evals.score_question(q, result("Un 5 por 100 aunque no lo sé", cited=["2026/09/3759"]),
                                  FakeRouter('{"verdict": "incorrect", "reason": "evasiva"}'))
    assert not vetoed["correct"] and vetoed["judge"] is False
    router = FakeRouter('{"verdict": "correct", "reason": ""}')
    failed_auto = evals.score_question(q, result("Un 7 por 100", cited=["2026/09/3759"]), router)
    assert not failed_auto["correct"] and router.calls == []  # el juez no se gasta si ya falla lo automático


def test_judge_unavailable_falls_back_to_automatic_checks(questions):
    from bopv_assistant.llm_router import AllProvidersFailed

    router = FakeRouter(error=AllProvidersFailed("eval", []))
    score = evals.score_question(by_id(questions, "q01"), result("5 por 100", cited=["2026/09/3759"]), router)
    assert score["correct"] and score["judge"] is None and "juez no disponible" in score["notes"]


def test_parse_verdict():
    assert evals.parse_verdict('```json\n{"verdict": "correct", "reason": "ok"}\n```') == (True, "ok")
    assert evals.parse_verdict("no sé")[0] is None


# --- ejecución e informe --------------------------------------------------------------------------

def test_run_with_stub_emits_traces_and_report(questions, tmp_path):
    results = evals.run_eval(questions, evals.stub_answer, trace_dir=tmp_path)
    events = [json.loads(line) for f in tmp_path.glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]
    assert len(events) == len(questions)
    assert all(e["kind"] == "eval_result" and e["agent"] == "evaluator" for e in events)
    assert set(events[0]) >= {"run_id", "ts", "question_id", "correct", "citation_ok", "abstained", "notes"}
    # El stub se abstiene siempre: acierta solo las preguntas sin respuesta.
    assert sum(r["correct"] for r in results) == sum(not q["answerable"] for q in questions)
    report = evals.build_report(questions, results, "stub", judge_used=False)
    assert "Abstención correcta" in report and "100% (10/10)" in report
    validated = sum(q["status"] == "validated" for q in questions)
    assert f"{validated} validadas a mano" in report
    assert "Línea base: un asistente que se abstiene siempre acertaría" in report


def test_oracle_answers_score_perfectly(questions, tmp_path):
    by_text = {q["question"]: q for q in questions}

    def oracle(question, *, run_id=None):
        q = by_text[question]
        if not q["answerable"]:
            return result("No lo encuentro", abstained=True)
        return result(q["reference_answer"], cited=q["act_ids"])

    results = evals.run_eval(questions, oracle, trace_dir=tmp_path)
    assert all(r["correct"] and r["citation_ok"] for r in results)


def test_exception_in_answer_counts_as_failure(questions, tmp_path):
    def broken(question, *, run_id=None):
        raise RuntimeError("sin índice")

    results = evals.run_eval(questions[:2], broken, trace_dir=tmp_path)
    assert [r["correct"] for r in results] == [False, False]
    assert "RuntimeError" in results[0]["notes"]


def test_resolve_answer_fn_stub():
    fn, label = evals.resolve_answer_fn(True)
    assert fn is evals.stub_answer and label == "stub"


def test_must_contain_accepts_thousands_separators():
    from bopv_assistant.evals import check_must_contain
    for text in ("tope de 2.500 euros", "tope de 2 500 €", "tope de 2 500 euros", "tope de 2500 euros"):
        assert check_must_contain(text, ["2500"]) == []
    assert check_must_contain("tope de 25 euros", ["2500"]) == ["2500"]
    assert check_must_contain("hasta 900.000 euros", ["900000|900 000"]) == []


def test_provider_outage_is_waited_out_and_never_counted_as_a_failure(monkeypatch):
    from bopv_assistant.llm_router import AllProvidersFailed
    monkeypatch.setattr(evals.time, "sleep", lambda seconds: None)
    questions = [{"id": "qx", "question": "¿?", "answerable": False, "act_ids": [], "type": "cifra", "must_contain": [],
                  "evidence": [], "absence_check": [], "status": "validated"}]
    calls = {"n": 0}

    def flaky(question, run_id=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise AllProvidersFailed("answer", [], cooling=True)
        return evals.AnswerResult("No lo encuentro.", True, [], run_id or "")

    [result] = evals.run_eval(questions, flaky, trace_dir=None, outage_waits=(1, 1, 1))
    assert result["correct"] is True and not result.get("infra_error") and calls["n"] == 3

    def down(question, run_id=None):
        raise AllProvidersFailed("answer", [], cooling=True)

    [result] = evals.run_eval(questions, down, trace_dir=None, outage_waits=(1, 1))
    assert result["infra_error"] is True and "sin evaluar" in result["notes"]
    report = evals.build_report(questions, [result], "x", False)
    assert "Sin evaluar por fallo del proveedor: 1" in report


def test_batch_stops_after_consecutive_outages_and_saves_progress(monkeypatch):
    from bopv_assistant.llm_router import AllProvidersFailed
    monkeypatch.setattr(evals.time, "sleep", lambda seconds: None)
    questions = [{"id": f"q{i}", "question": "¿?", "answerable": False, "act_ids": [], "type": "cifra", "must_contain": [],
                  "evidence": [], "absence_check": [], "status": "validated"} for i in range(10)]
    saved = []

    def down(question, run_id=None):
        raise AllProvidersFailed("answer", [], cooling=True)

    results = evals.run_eval(questions, down, trace_dir=None, outage_waits=(), on_result=saved.append)
    assert len(results) == evals.MAX_CONSECUTIVE_OUTAGES and len(saved) == len(results)


def test_answering_that_the_text_does_not_say_it_counts_as_abstaining_but_a_fact_does_not():
    question = {"id": "qa", "question": "¿?", "answerable": False, "act_ids": [], "type": "premisa_falsa", "must_contain": [],
                "evidence": [], "absence_check": [], "status": "auto_verified"}
    for text in ("No se especifica el presupuesto total en el texto.", "Según los fragmentos, no consta ninguna plaza de auxiliar.",
                 "El decreto no menciona quién sustituye al director."):
        assert evals.score_question(question, evals.AnswerResult(text, False, [evals.Citation("2026/09/1", "x")], "r"))["correct"], text
    invented = evals.score_question(question, evals.AnswerResult("El presupuesto es de 286.813 euros.", False, [], "r"))
    assert not invented["correct"] and "debía abstenerse" in invented["notes"]
    no_comma = evals.score_question(question, evals.AnswerResult("No, el plazo es de 10 días.", False, [], "r"))
    assert not no_comma["correct"]  # empezar por «No,» no basta: da un dato concreto


def test_must_contain_respects_word_boundaries_and_unicode_folding():
    assert evals.check_must_contain("son 16 euros", ["6 euros"]) == ["6 euros"]            # «6 euros» no está en «16 euros»
    assert evals.check_must_contain("a partir de 2025", ["25"]) == ["25"]
    assert evals.check_must_contain("son 6 euros al mes", ["6 euros|6 €"]) == []
    assert evals.check_must_contain("superficie de 2.000,00 m²", ["2.000,00 m2"]) == []    # NFKD pliega el exponente


def test_a_correct_answer_needs_the_right_citation():
    from bopv_assistant.answer import AnswerResult, Citation
    question = {"id": "t1", "answerable": True, "type": "cifra", "act_ids": ["2026/09/1"], "must_contain": ["10 dias"]}
    wrong = AnswerResult("Son 10 días.", False, [Citation("2026/09/2", "son diez días de plazo")], "r")
    right = AnswerResult("Son 10 días.", False, [Citation("2026/09/1", "son diez días de plazo")], "r")
    assert evals.score_question(question, wrong)["correct"] is False
    assert evals.score_question(question, right)["correct"] is True


def test_absence_must_open_the_answer_and_not_hedge():
    from bopv_assistant.answer import AnswerResult
    question = {"id": "t2", "answerable": False, "type": "fuera_de_corpus", "act_ids": [], "must_contain": []}
    assert evals.score_question(question, AnswerResult("No hay ayudas específicas para eso.", False, [], "r"))["correct"] is True
    assert evals.score_question(question, AnswerResult("No se especifica el plazo, pero la ayuda es de 5.000 euros.", False, [], "r"))["correct"] is False
    assert evals.score_question(question, AnswerResult("El plazo de presentación es de 10 días; no se especifica la hora.", False, [], "r"))["correct"] is False


def test_basque_matching_tolerates_declensions_but_not_wrong_numbers():
    from bopv_assistant.evals import check_must_contain
    assert check_must_contain("532 plazak eskaintzen dira", ["532 plaza"], "eu") == []
    assert check_must_contain("2026ko urriaren 6tik aurrera", ["2026ko urriaren 6an"], "eu") == []
    assert check_must_contain("Kabineteko zuzendaria izango da", ["Kabineteko zuzendari"], "eu") == []
    assert check_must_contain("2026ko urriaren 7an", ["2026ko urriaren 6an"], "eu") == ["2026ko urriaren 6an"]
    assert check_must_contain("532 plazak", ["532 plaza"]) == ["532 plaza"]  # en castellano sigue siendo exacto
