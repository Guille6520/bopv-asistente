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


def make_router(tmp_path, content, monkeypatch):
    monkeypatch.setenv("TEST_KEY", "k")
    provider = {"p": Provider("p", "https://p.test/v1", "TEST_KEY", "TEST_MODEL", "m")}
    handler = lambda request: httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": content}}], "usage": {}})
    return LLMRouter(chains={"answer": ["p"]}, providers=provider, client=httpx.Client(transport=httpx.MockTransport(handler)),
                     trace_dir=tmp_path)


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
    assert [e["kind"] for e in events(tmp_path)] == ["retrieval", "llm_call", "verification", "answer"]
    assert [e for e in events(tmp_path) if e["kind"] == "verification"][0]["passed"] is True


def test_answer_abstains_on_fabricated_quote(index, tmp_path, monkeypatch):
    reply = json.dumps({"abstain": False, "answer": "Cien mil euros.",
                        "citations": [{"act_id": ACT_B["id"], "quote": "se concede una beca por importe de 100.000 euros"}]})
    result = answer("¿Qué beca se concede?", index=index, router=make_router(tmp_path, reply, monkeypatch), trace_dir=tmp_path)
    assert result.abstained and result.citations == []
    assert [e for e in events(tmp_path) if e["kind"] == "verification"][0]["passed"] is False
    assert [e for e in events(tmp_path) if e["kind"] == "answer"][0]["abstained"] is True


def test_answer_repairs_a_misquoted_citation_once(index, tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_KEY", "k")
    bad = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                      "citations": [{"act_id": ACT_B["id"], "quote": "se concede una beca de cincuenta mil euros a la universidad"}]})
    good = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                       "citations": [{"act_id": ACT_B["id"], "quote": "beca de investigación a la Universidad del País Vasco por importe de 50.000 euros"}]})
    sent = []

    def handler(request):
        body = json.loads(request.content)
        sent.append(body["messages"])
        return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": bad if len(sent) == 1 else good}}], "usage": {}})

    provider = {"p": Provider("p", "https://p.test/v1", "TEST_KEY", "TEST_MODEL", "m")}
    router = LLMRouter(chains={"answer": ["p"]}, providers=provider,
                       client=httpx.Client(transport=httpx.MockTransport(handler)), trace_dir=tmp_path)
    result = answer("¿Qué beca se concede?", index=index, router=router, trace_dir=tmp_path)
    assert not result.abstained and len(sent) == 2
    assert "no aparecen literalmente" in sent[1][-1]["content"]
    assert [e["passed"] for e in events(tmp_path) if e["kind"] == "verification"] == [False, True]


def test_answer_escalates_to_wider_context_only_after_abstaining(index, tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_KEY", "k")
    good = json.dumps({"abstain": False, "answer": "Cincuenta mil euros.",
                       "citations": [{"act_id": ACT_B["id"], "quote": "beca de investigación a la Universidad del País Vasco por importe de 50.000 euros"}]})
    sizes = []

    def handler(request):
        user = json.loads(request.content)["messages"][1]["content"]
        sizes.append(user.count("[act_id:"))
        reply = good if sizes[-1] > 1 else json.dumps({"abstain": True, "answer": "", "citations": []})
        return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": reply}}], "usage": {}})

    provider = {"p": Provider("p", "https://p.test/v1", "TEST_KEY", "TEST_MODEL", "m")}
    router = LLMRouter(chains={"answer": ["p"]}, providers=provider,
                       client=httpx.Client(transport=httpx.MockTransport(handler)), trace_dir=tmp_path)
    result = answer("beca de investigación", index=index, router=router, trace_dir=tmp_path, top_k=1, escalate_k=4)
    assert not result.abstained and sizes == [1, 4]
    assert [e["top_k"] for e in events(tmp_path) if e["kind"] == "retrieval"] == [1, 4]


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
