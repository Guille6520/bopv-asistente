import json
import random

from bopv_assistant import gen_questions as gen

ACT = {"id": "2026/09/1", "title": "Ayudas de prueba", "text": "El plazo de presentación de solicitudes será de un mes a partir del día siguiente al de la publicación. La ayuda máxima es de 2.500 euros."}


def make(acts=None):
    acts = acts or {ACT["id"]: ACT}
    generator = gen.Generator.__new__(gen.Generator)  # sin router ni índice: solo se prueban las comprobaciones por código
    generator.acts = acts
    generator.norm = {k: gen.normalize(v["title"] + " " + v["text"]) for k, v in acts.items()}
    return generator


def item(**overrides):
    base = {"question": "¿Cuál es la ayuda máxima que se puede conceder en las ayudas de prueba?", "reference_answer": "2.500 euros.",
            "evidence": "La ayuda máxima es de 2.500 euros", "must_contain": ["2.500"], "type": "cifra"}
    base.update(overrides)
    return base


def test_a_good_item_passes_the_code_checks():
    verified, reason = make().verify_item(item(), ACT["id"])
    assert reason is None and verified["answerable"] is True and verified["evidence"][0]["act_id"] == ACT["id"]


def test_evidence_must_be_literal_and_on_whole_words():
    generator = make()
    assert generator.verify_item(item(evidence="La ayuda máxima será de 3.000 euros"), ACT["id"])[1] == "evidencia no literal"
    assert generator.verify_item(item(evidence="a ayuda máxima es de 2.500 euro"), ACT["id"])[1] == "evidencia no literal"   # corta a mitad de palabra


def test_the_required_figures_must_be_in_the_evidence_or_the_reference():
    assert make().verify_item(item(must_contain=["9.999"]), ACT["id"])[1] == "must_contain no está en evidencia/referencia"


def test_questions_that_copy_the_text_or_quote_an_internal_id_are_rejected():
    generator = make()
    assert generator.verify_item(item(question="La ayuda máxima es de 2.500 euros: ¿es cierto lo que dice el texto?"), ACT["id"])[1] == "la pregunta copia el texto"
    assert generator.verify_item(item(question="¿Qué ayuda máxima hay en la disposición 2026/09/1 de ayudas de prueba?"), ACT["id"])[1] == "cita un identificador interno"
    assert generator.verify_item(item(type="otro"), ACT["id"])[1] == "tipo o must_contain inválido"


def test_typos_are_deterministic_for_a_seed_and_change_the_text():
    question = "¿Cuánto tiempo tengo para presentar la solicitud de las ayudas del Gobierno?"
    first = gen.add_typos(question, random.Random(7), 3)
    assert first == gen.add_typos(question, random.Random(7), 3) and first != question


def test_dedupe_skips_known_and_repeated_questions():
    items = [{"question": "¿Cuánto es el plazo?"}, {"question": "cuanto es el plazo"}, {"question": "¿Otra cosa distinta?"}]
    assert [i["question"] for i in gen.dedupe(items, {gen.normalize("¿Otra cosa distinta?")})] == ["¿Cuánto es el plazo?"]


def test_used_act_ids_reads_every_battery_except_results_and_the_expansion(tmp_path):
    (tmp_path / "a.jsonl").write_text(json.dumps({"question": "¿Plazo?", "act_ids": ["2026/09/1"]}) + "\n", encoding="utf-8")
    (tmp_path / "a.results.jsonl").write_text(json.dumps({"question": "¿Otra?", "act_ids": ["2026/09/9"]}) + "\n", encoding="utf-8")
    (tmp_path / "ampliacion.jsonl").write_text(json.dumps({"question": "¿Una más?", "act_ids": ["2026/09/8"]}) + "\n", encoding="utf-8")
    assert gen.used_act_ids(tmp_path) == {"2026/09/1"}


def test_result_files_are_not_read_as_batteries(tmp_path):
    (tmp_path / "bateria.jsonl").write_text(json.dumps({"question": "¿Plazo?", "act_ids": ["2026/09/1"]}) + "\n", encoding="utf-8")
    (tmp_path / "results.jsonl").write_text(json.dumps({"question_id": "q1", "correct": True}) + "\n", encoding="utf-8")   # sin «question»: resultados, no preguntas
    (tmp_path / "otra.results.jsonl").write_text(json.dumps({"question_id": "q2"}) + "\n", encoding="utf-8")
    assert [row["question"] for row in gen.battery_rows(tmp_path)] == ["¿Plazo?"]


def test_false_premise_candidates_are_reserved_and_never_overlap_the_answerable_ones():
    candidates = [f"2026/09/{i}" for i in range(60)]
    answerable, premise = gen.split_candidates(candidates, 200, 10)       # pocas disposiciones para lo pedido: aun así quedan para premisa falsa
    assert premise and not set(answerable) & set(premise) and len(answerable) + len(premise) == 60
    assert gen.split_candidates(candidates, 5, 0) == (candidates[:10], [])
