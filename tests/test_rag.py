import json

import httpx
import numpy as np
import pytest

from bopv_assistant.answer import Citation, answer, normalize, verify_citations
from bopv_assistant.chunking import chunk_act
from bopv_assistant.llm_router import LLMRouter, Provider
from bopv_assistant.retrieval import HybridIndex, tokenize

ACT_A = {"id": "2026/09/0001", "title": "ORDEN de ayudas al comercio local", "publish_date": "2026-09-01",
         "department": "Turismo", "normative_range": "ORDEN", "section": "I",
         "text": "Preámbulo con contexto general.\nArtículo 1 Objeto.\nSe convocan ayudas para modernizar el comercio local de Euskadi.\n"
                 "Artículo 2 Plazo.\nLas solicitudes se presentarán en el plazo de veinte días hábiles desde la publicación."}
ACT_B = {"id": "2026/09/0002", "title": "RESOLUCIÓN sobre becas de investigación", "publish_date": "2026-09-02",
         "department": "Educación", "normative_range": "RESOLUCION", "section": "I",
         "text": "Se concede una beca de investigación a la Universidad del País Vasco por importe de 50.000 euros."}
ACTS = {a["id"]: a for a in (ACT_A, ACT_B)}


class FakeEmbedder:
    """Embedding por bolsa de palabras hasheada: determinista y sin descargas."""
    name = "fake"

    def embed(self, texts):
        out = np.zeros((len(texts), 64), dtype=np.float32)
        for row, text in enumerate(texts):
            for t in tokenize(text):
                out[row, hash(t) % 64] += 1
        return out / np.linalg.norm(out, axis=1, keepdims=True).clip(min=1e-9)


@pytest.fixture
def index():
    from bopv_assistant.chunking import chunk_acts
    return HybridIndex(chunk_acts(ACTS), ACTS, FakeEmbedder(), cache_dir=None)


def scripted_router(tmp_path, monkeypatch, responder):
    """Router cuyo modelo simulado responde con responder(kind, mensajes), donde kind es answer, support o rewrite."""
    monkeypatch.setenv("TEST_KEY", "k")
    calls, bodies = [], []

    def handler(request):
        messages = json.loads(request.content)["messages"]
        system = messages[0]["content"]
        kind = "support" if "revisor estricto" in system else "rewrite" if "Reescribe" in system else "answer"
        calls.append((kind, messages))
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": responder(kind, messages)}}], "usage": {}})

    provider = {"p": Provider("p", "https://p.test/v1", "TEST_KEY", "TEST_MODEL", "m")}
    router = LLMRouter(chains={"answer": ["p"], "eval": ["p"]}, providers=provider,
                       client=httpx.Client(transport=httpx.MockTransport(handler)), trace_dir=tmp_path)
    router.calls, router.bodies = calls, bodies
    return router


def make_router(tmp_path, content, monkeypatch):
    """El modelo simulado devuelve siempre el mismo contenido (el revisor, al no ser legible, no bloquea)."""
    return scripted_router(tmp_path, monkeypatch, lambda kind, messages: content)


def events(tmp_path):
    return [json.loads(line) for f in tmp_path.glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]


def test_chunking_by_article_keeps_metadata():
    chunks = chunk_act(ACT_A)
    assert [c.heading for c in chunks] == ["Título", "Preámbulo", "Artículo 1 Objeto.", "Artículo 2 Plazo."]
    assert all(c.act_id == ACT_A["id"] and c.metadata["department"] == "Turismo" for c in chunks)
    assert len({c.chunk_id for c in chunks}) == 4


def test_chunking_splits_long_text_and_handles_no_articles():
    long = {**ACT_B, "text": "Frase de relleno. " * 400}
    chunks = chunk_act(long, max_chars=500)
    assert len(chunks) > 5 and all(len(c.text) <= 500 for c in chunks[1:])
    assert [c.text for c in chunk_act({**ACT_B, "text": ""})] == [ACT_B["title"]]


def test_search_finds_relevant_chunk(index):
    hit, _ = index.search("plazo de solicitudes", top_k=1)[0]
    assert hit.heading == "Artículo 2 Plazo."


def test_verify_citations_tolerates_case_accents_and_rejects_invented():
    ok = Citation(ACT_B["id"], "SE CONCEDE UNA BECA de investigación a la Universidad del Pais Vasco")
    invented = Citation(ACT_B["id"], "se concede una beca de 90.000 euros a la fundación")
    wrong_act = Citation(ACT_A["id"], "se concede una beca de investigación a la Universidad")
    unknown = Citation("2026/09/9999", "se concede una beca de investigación")
    supported, total = verify_citations([ok, invented, wrong_act, unknown], ACTS)
    assert supported == [ok] and total == 4
    assert normalize("Ñandú, ¡Sí!") == "nandu si"


def test_answer_with_valid_citation(index, tmp_path, monkeypatch):
    reply = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                        "citations": [{"act_id": ACT_B["id"], "quote": "beca de investigación a la Universidad del País Vasco por importe de 50.000 euros"}]})
    result = answer("¿Qué beca de investigación se concede?", run_id="r1", index=index,
                    router=make_router(tmp_path, reply, monkeypatch), trace_dir=tmp_path)
    assert not result.abstained and result.citations[0].act_id == ACT_B["id"] and result.run_id == "r1"
    assert [e["kind"] for e in events(tmp_path)] == ["retrieval", "llm_call", "verification", "llm_call", "support_check", "answer"]
    assert [e for e in events(tmp_path) if e["kind"] == "verification"][0]["passed"] is True


def test_answer_abstains_on_fabricated_quote(index, tmp_path, monkeypatch):
    reply = json.dumps({"abstain": False, "answer": "Cien mil euros.",
                        "citations": [{"act_id": ACT_B["id"], "quote": "se concede una beca por importe de 100.000 euros"}]})
    result = answer("¿Qué beca se concede?", index=index, router=make_router(tmp_path, reply, monkeypatch), trace_dir=tmp_path)
    assert result.abstained and result.citations == []
    assert [e for e in events(tmp_path) if e["kind"] == "verification"][0]["passed"] is False
    assert [e for e in events(tmp_path) if e["kind"] == "answer"][0]["abstained"] is True


GOOD = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                   "citations": [{"act_id": ACT_B["id"], "quote": "beca de investigación a la Universidad del País Vasco por importe de 50.000 euros"}]})
BAD = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                  "citations": [{"act_id": ACT_B["id"], "quote": "se concede una beca de cincuenta mil euros a la universidad"}]})
ABSTAIN = json.dumps({"abstain": True, "answer": "", "citations": []})
SUPPORTED = json.dumps({"supported": True, "reason": "ok"})


def test_answer_repairs_a_misquoted_citation_once(index, tmp_path, monkeypatch):
    answers = iter([BAD, GOOD])
    router = scripted_router(tmp_path, monkeypatch, lambda kind, m: next(answers) if kind == "answer" else SUPPORTED)
    result = answer("¿Qué beca se concede?", index=index, router=router, trace_dir=tmp_path)
    assert not result.abstained and [k for k, _ in router.calls] == ["answer", "answer", "support"]
    assert "no aparecen literalmente" in router.calls[1][1][-1]["content"]
    assert [e["passed"] for e in events(tmp_path) if e["kind"] == "verification"] == [False, True]


def test_answer_escalates_to_wider_context_only_after_abstaining(index, tmp_path, monkeypatch):
    def responder(kind, messages):
        if kind == "support":
            return SUPPORTED
        if kind == "rewrite":
            return "beca de investigación Universidad del País Vasco"
        return GOOD if messages[1]["content"].count("[act_id:") > 1 else ABSTAIN

    router = scripted_router(tmp_path, monkeypatch, responder)
    result = answer("beca de investigación", index=index, router=router, trace_dir=tmp_path, top_k=1, escalate_k=4)
    assert not result.abstained and [k for k, _ in router.calls] == ["answer", "rewrite", "answer", "support"]
    assert [e["top_k"] for e in events(tmp_path) if e["kind"] == "retrieval"] == [1, 4]
    assert [e["rewritten"] for e in events(tmp_path) if e["kind"] == "rewrite"] == ["beca de investigación Universidad del País Vasco"]


def test_reviewer_rejection_leads_to_repair_then_abstention(index, tmp_path, monkeypatch):
    verdict = json.dumps({"supported": False, "reason": "la pregunta es demasiado vaga"})
    router = scripted_router(tmp_path, monkeypatch, lambda kind, m: verdict if kind == "support" else GOOD if kind == "answer" else "consulta")
    result = answer("¿Cuál es el plazo?", index=index, router=router, trace_dir=tmp_path)
    assert result.abstained and result.citations == []
    repair = [m for k, m in router.calls if k == "answer"][1][-1]["content"]
    assert "revisor ha rechazado" in repair and "demasiado vaga" in repair
    assert [e["passed"] for e in events(tmp_path) if e["kind"] == "support_check"][0] is False


def test_vague_question_is_rejected_even_if_the_quote_supports_the_answer(index, tmp_path, monkeypatch):
    verdict = json.dumps({"concrete": False, "answers_question": True, "quote_supports": True, "reason": "no dice de qué convocatoria habla"})
    router = scripted_router(tmp_path, monkeypatch, lambda kind, m: verdict if kind == "support" else GOOD if kind == "answer" else "consulta")
    assert answer("¿Cuál es el plazo?", index=index, router=router, trace_dir=tmp_path).abstained


def test_reviewer_failure_does_not_block_a_verified_answer(index, tmp_path, monkeypatch):
    router = scripted_router(tmp_path, monkeypatch, lambda kind, m: GOOD if kind == "answer" else "no es json")
    result = answer("¿Qué beca de investigación se concede?", index=index, router=router, trace_dir=tmp_path)
    assert not result.abstained
    check = [e for e in events(tmp_path) if e["kind"] == "support_check"][0]
    assert check["passed"] is True and check["reason"] == "no comprobado"


def test_answer_abstains_when_model_abstains_or_replies_garbage(index, tmp_path, monkeypatch):
    for reply in ('{"abstain": true, "answer": "", "citations": []}', "no sé qué decir",
                  json.dumps({"abstain": False, "answer": "algo", "citations": []})):
        result = answer("¿Beca?", index=index, router=make_router(tmp_path, reply, monkeypatch), trace_dir=tmp_path)
        assert result.abstained and not result.citations


def test_answer_without_hits_skips_the_model(tmp_path):
    from bopv_assistant.chunking import chunk_acts
    bm25_only = HybridIndex(chunk_acts(ACTS), ACTS, None)
    result = answer("zzzz qqqq", index=bm25_only, router=object(), trace_dir=tmp_path)
    assert result.abstained


def test_parse_reply_tolerates_extra_braces_and_surrounding_text():
    from bopv_assistant.answer import parse_reply
    assert parse_reply('{"abstain": false, "citations": [{"a": 1}]}}') == {"abstain": False, "citations": [{"a": 1}]}
    assert parse_reply('Aquí va: {"abstain": true} Espero que sirva.') == {"abstain": True}
    assert parse_reply("```json\n{\"x\": 1}\n```") == {"x": 1}
    assert parse_reply("sin json") is None and parse_reply("{roto") is None and parse_reply("[1, 2]") is None


def test_only_the_repair_attempt_turns_thinking_on(index, tmp_path, monkeypatch):
    answers = iter([BAD, GOOD])
    router = scripted_router(tmp_path, monkeypatch, lambda kind, m: next(answers) if kind == "answer" else SUPPORTED)
    answer("¿Qué beca se concede?", index=index, router=router, trace_dir=tmp_path)
    first, second = [b for b, (k, _) in zip(router.bodies, router.calls) if k == "answer"]
    assert "chat_template_kwargs" not in first and first["max_tokens"] == 1024
    assert second["chat_template_kwargs"] == {"enable_thinking": True} and second["max_tokens"] == 6000


def test_failed_thinking_retry_abstains_instead_of_raising(index, tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_KEY", "k")

    def handler(request):
        body = json.loads(request.content)
        if "chat_template_kwargs" in body:  # el reintento con razonamiento: la infraestructura falla
            return httpx.Response(500)
        system = body["messages"][0]["content"]
        content = SUPPORTED if "revisor estricto" in system else BAD
        return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": content}}], "usage": {}})

    provider = {"p": Provider("p", "https://p.test/v1", "TEST_KEY", "TEST_MODEL", "m")}
    router = LLMRouter(chains={"answer": ["p"], "eval": ["p"]}, providers=provider,
                       client=httpx.Client(transport=httpx.MockTransport(handler)), trace_dir=tmp_path)
    result = answer("¿Qué beca se concede?", index=index, router=router, trace_dir=tmp_path, escalate_k=0)
    assert result.abstained
