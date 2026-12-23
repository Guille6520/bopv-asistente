import json
import logging
import time
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from fastapi.testclient import TestClient

from bopv_assistant import api, stats, trace
from bopv_assistant.answer import AnswerResult, Citation
from bopv_assistant.api import Store, create_app
from bopv_assistant.chunking import chunk_acts
from bopv_assistant.llm_router import AllProvidersFailed, LLMRouter, Provider
from bopv_assistant.metrics import METRICS, Metrics
from bopv_assistant.retrieval import HybridIndex, NoCorpus

QUESTION = "¿Qué plazo hay para mi vecina Maite?"
ACTS = {"1": {"id": "1", "title": "Ayudas al comercio", "text": "Un mes para presentar solicitudes."}}


def read(directory):
    return [json.loads(line) for f in directory.glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]


def ok(question, run_id, lang="es"):
    trace.emit(run_id, "retriever", "retrieval", query=question, degraded=["embeddings"], latency_ms=5)
    trace.emit(run_id, "answerer", "answer", question=question, abstained=False, latency_ms=900)
    return AnswerResult("Un mes.", False, [Citation("1", "un mes para presentar")], run_id)


@pytest.fixture
def make(tmp_path, monkeypatch):
    monkeypatch.setenv("API_TRACE_DIR", str(tmp_path / "trazas"))
    METRICS.reset()

    def build(fn=ok, **env):
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        return TestClient(create_app(fn, Store(tmp_path / "api.sqlite")), raise_server_exceptions=False)
    return build


# --- privacidad ---
def test_the_api_never_writes_what_the_visitor_asked(make, tmp_path, caplog):
    with caplog.at_level(logging.INFO):
        response = make().post("/ask", json={"question": QUESTION})
    events = read(tmp_path / "trazas")
    assert {e["run_id"] for e in events} == {response.headers["x-run-id"]} and len(events) == 2
    assert "Maite" not in json.dumps(events, ensure_ascii=False) and "Maite" not in caplog.text
    fields = next(r.fields for r in caplog.records if r.getMessage() == "ask")
    assert fields["outcome"] == "answered" and "Maite" not in str(fields)


def test_outside_the_api_traces_keep_the_question(tmp_path):
    trace.emit("r", "answerer", "answer", tmp_path, question=QUESTION)
    assert read(tmp_path)[0]["question"] == QUESTION


def test_visitor_id_is_salted_and_groups_an_ipv6_prefix(tmp_path):
    def visitor(ip, salt):
        return api._visitor_id(type("R", (), {"client": type("C", (), {"host": ip}), "headers": {}})(), salt)
    assert visitor("1.2.3.4", "a") != visitor("1.2.3.4", "b")
    assert visitor("2001:db8:1:2::1", "a") == visitor("2001:db8:1:2:ffff::9", "a") != visitor("2001:db8:1:3::1", "a")
    assert visitor("::ffff:1.2.3.4", "a") == visitor("1.2.3.4", "a") != visitor("::ffff:1.2.3.5", "a")
    store = Store(tmp_path / "s.sqlite")
    assert store.salt() == store.salt()


def test_a_new_day_forgets_the_previous_salt_and_counters(tmp_path, monkeypatch):
    store = Store(tmp_path / "s.sqlite")
    monkeypatch.setattr(api, "_today", lambda: "2026-01-01")
    first = store.salt()
    store.take("v", 5, 50)
    monkeypatch.setattr(api, "_today", lambda: "2026-01-02")
    assert store.salt() != first
    assert store._db.execute("SELECT COUNT(*) FROM usage").fetchone()[0] == 0
    assert store._db.execute("SELECT COUNT(*) FROM salts").fetchone()[0] == 1


def test_purge_only_removes_old_daily_files(tmp_path):
    old = (datetime.now(timezone.utc) - timedelta(days=40)).strftime("%Y-%m-%d")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for name in (f"{old}.jsonl", f"{today}.jsonl", "notas.jsonl", "0000.txt"):
        (tmp_path / name).write_text("", encoding="utf-8")
    assert trace.purge(tmp_path, 30) == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted([f"{today}.jsonl", "notas.jsonl", "0000.txt"])
    assert trace.purge(tmp_path / "no-existe", 30) == 0


# --- entradas hostiles ---
@pytest.mark.parametrize("body", [b'{"question":"hola \\ud800 que tal"}', b'{"question":NaN}', b"[]", b"{", b'{"question":"hola que tal","lang":"fr"}'])
def test_malformed_input_is_a_422_with_a_readable_reason(make, body):
    response = make().post("/ask", content=body, headers={"content-type": "application/json"})
    assert response.status_code == 422 and isinstance(response.json()["detail"], str)


def test_a_huge_body_is_cut_even_without_content_length(make):
    client = make()
    assert client.post("/ask", json={"question": "a" * 50_000}).status_code == 413
    assert client.post("/ask", content=(b"a" * 1000 for _ in range(50))).status_code == 413


def test_questions_in_other_alphabets_do_not_share_the_cached_answer(make):
    client = make()
    assert client.post("/ask", json={"question": "привет как дела"}).json()["cached"] is False
    assert client.post("/ask", json={"question": "другой вопрос"}).json()["cached"] is False


def test_a_trace_that_cannot_be_encoded_does_not_break_the_answer(tmp_path):
    trace.emit("r", "a", "k", tmp_path, query="\ud800")
    circular = []
    circular.append(circular)
    trace.emit("r", "a", "k", tmp_path, query=circular)
    assert len(read(tmp_path)) == 1


# --- estado, límites y métricas ---
def test_metrics_need_a_token(make):
    assert make().get("/metrics").status_code == 404
    client = make(METRICS_TOKEN="secreto")
    assert client.get("/metrics").status_code == 401
    assert client.get("/metrics", headers={"authorization": "Bearer otro"}).status_code == 401
    assert client.get("/metrics", headers={"authorization": "Bearer secreto"}).status_code == 200


def test_metrics_count_every_outcome(make):
    def flaky(question, run_id, lang="es"):
        if "caído" in question:
            raise AllProvidersFailed("answer", [])
        if lang == "eu":
            raise NoCorpus("sin datos")
        return ok(question, run_id)
    client = make(flaky, METRICS_TOKEN="s", DAILY_LIMIT_PER_IP="1")
    codes = [client.post("/ask", json=body).status_code for body in (
        {"question": "proveedor caído ahora"}, {"question": "galdera bat euskaraz", "lang": "eu"},
        {"question": QUESTION}, {"question": QUESTION}, {"question": "otra pregunta distinta"}, {"question": "x"})]
    assert codes == [503, 503, 200, 200, 429, 422]
    text = client.get("/metrics", headers={"authorization": "Bearer s"}).text
    for outcome in ("providers_down", "no_corpus", "answered", "cached", "limit_visitor", "invalid"):
        assert f'bopv_http_requests_total{{outcome="{outcome}"}} 1' in text, outcome
    assert 'bopv_retrieval_degraded_total{piece="embeddings"} 1' in text and "bopv_http_in_flight 0" in text
    assert "Maite" not in text


def test_too_many_questions_at_once_are_turned_away_without_spending_quota(make):
    client = None

    def nested(question, run_id):  # mientras se responde la primera llega otra
        if "segunda" not in question:
            nested.inner = client.post("/ask", json={"question": "segunda pregunta a la vez"}).status_code
        return ok(question, run_id)
    client = make(nested, MAX_CONCURRENT="1", DAILY_LIMIT_PER_IP="2")
    assert client.post("/ask", json={"question": "primera pregunta larga"}).status_code == 200
    assert nested.inner == 503
    assert client.post("/ask", json={"question": "tercera, la segunda no contó"}).status_code == 200


def test_ready_reports_the_index_while_health_stays_up(tmp_path, monkeypatch):
    import threading

    from bopv_assistant import answer as answer_module
    release = threading.Event()

    def slow(lang="es"):
        release.wait(5)
        raise NoCorpus("sin datos")
    monkeypatch.setattr(answer_module, "default_index", slow)
    monkeypatch.setenv("API_TRACE_DIR", str(tmp_path / "t"))
    package_logger = logging.getLogger("bopv_assistant")
    before = (list(package_logger.handlers), package_logger.level)
    try:
        with TestClient(create_app(store=Store(tmp_path / "a.sqlite"))) as client:
            assert client.get("/health").status_code == 200
            assert (client.get("/ready").status_code, client.get("/ready").json()) == (503, {"index": "cargando"})
            assert "arrancando" in client.post("/ask", json={"question": QUESTION}).json()["detail"]
            release.set()
            deadline = time.monotonic() + 5
            while client.get("/ready").json()["index"] == "cargando" and time.monotonic() < deadline:
                time.sleep(0.01)
            assert client.get("/ready").json() == {"index": "error"}
    finally:
        release.set()
        package_logger.handlers, package_logger.level = before
        package_logger.setLevel(before[1])


def test_prometheus_text_is_escaped_and_cumulative():
    m = Metrics()
    m.on_event({"kind": "llm_call", "model": 'a"b\n', "role": "answer", "status": "ok", "latency_ms": 700, "prompt_tokens": 1_500_000})
    text = m.render()
    assert 'model="a\\"b\\n"' in text and 'type="prompt"} 1500000' in text
    assert 'le="0.5"} 0' in text and 'le="1"} 1' in text and 'le="+Inf"} 1' in text


def test_json_log_lines_are_valid_json():
    record = logging.LogRecord("bopv_assistant.api", logging.INFO, "", 0, "ask", None, None)
    record.fields = {"run_id": "r", "ms": 3}
    assert json.loads(api.JsonFormatter().format(record))["run_id"] == "r"


# --- piezas que se recuperan ---
def test_an_index_built_during_an_outage_recovers_its_vectors(monkeypatch):
    import numpy as np

    class Flaky:
        name, down = "x", True

        def embed(self, texts):
            if self.down:
                raise RuntimeError("caída")
            return np.ones((len(texts), 2), dtype=np.float32)
    embedder = Flaky()
    index = HybridIndex(chunk_acts(ACTS), ACTS, embedder, cache_dir=None)
    index.search("ayudas")
    assert index.lost_vectors  # aún no toca reintentar
    embedder.down, index._retry_at = False, 0
    index.search("ayudas")
    deadline = time.monotonic() + 5
    while index.lost_vectors and time.monotonic() < deadline:
        time.sleep(0.01)
    assert not index.lost_vectors and index.vectors is not None


def test_retry_after_zero_does_not_cool_the_model_for_a_minute(tmp_path, monkeypatch):
    monkeypatch.setenv("K", "clave")
    provider = Provider("p", "http://x", "K", "M", "m")
    transport = httpx.MockTransport(lambda request: httpx.Response(429, headers={"retry-after": "0"}))
    router = LLMRouter({"answer": ["p"]}, {"p": provider}, httpx.Client(transport=transport), tmp_path)
    with pytest.raises(AllProvidersFailed):
        router.complete("answer", [], agent="x")
    assert router._cooling("p", "m", 0) <= 1


def test_success_and_failure_are_traced_under_the_same_model_name(tmp_path, monkeypatch):
    monkeypatch.setenv("K", "clave")
    provider = Provider("p", "http://x", "K", "M", "m")
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json={"model": "private/m", "choices": [{"message": {"content": "ok"}}]}))
    router = LLMRouter({"answer": ["p"]}, {"p": provider}, httpx.Client(transport=transport), tmp_path)
    router.complete("answer", [], agent="x")
    assert (read(tmp_path)[0]["model"], read(tmp_path)[0]["served_model"]) == ("m", "private/m")


DEGRADED = httpx.Response(400, json={"title": "Bad Request", "detail": "Function id 'x': DEGRADED function cannot be invoked"})


def test_a_degraded_model_is_an_outage_not_a_rejected_text(monkeypatch):
    from bopv_assistant.retrieval import ApiEmbedder, ApiUnavailable
    monkeypatch.setenv("NVIDIA_API_KEYS", "a,b")
    calls = []

    def handler(request):
        calls.append(1)
        return DEGRADED
    embedder = ApiEmbedder(client=httpx.Client(transport=httpx.MockTransport(handler)))
    for _ in range(2):
        with pytest.raises(ApiUnavailable):
            embedder.embed([f"texto {i}" for i in range(200)])
    assert len(calls) == 1  # ni parte el lote en doscientas llamadas ni insiste: abre el circuito


def test_the_router_cools_a_degraded_model_and_uses_the_next(tmp_path, monkeypatch):
    monkeypatch.setenv("K", "clave")
    monkeypatch.setenv("MS", "roto,sano")
    provider = Provider("p", "http://x", "K", "M", "m")

    def handler(request):
        model = json.loads(request.content)["model"]
        return DEGRADED if model == "roto" else httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})
    router = LLMRouter({"answer": ["p"]}, {"p": provider}, httpx.Client(transport=httpx.MockTransport(handler)), tmp_path)
    assert router.complete("answer", [], agent="x").model == "sano" and router._cooling("p", "roto", 0) > 0


# --- resumen de trazas ---
def test_stats_summarises_and_shows_a_run(tmp_path):
    trace.emit("r1", "answerer", "llm_call", tmp_path, model="m", status="error", error="HTTP 429", latency_ms=10)
    trace.emit("r1", "answerer", "llm_call", tmp_path, model="m", status="fallback", latency_ms=2000, prompt_tokens=100, completion_tokens=5)
    trace.emit("r1", "answerer", "answer", tmp_path, question="q", abstained=True, latency_ms=3000)
    with next(tmp_path.glob("*.jsonl")).open("a", encoding="utf-8") as f:
        f.write('{"cortada')
    events = stats.load_events(tmp_path, days=1)
    text = stats.summary(events)
    assert "p50 3.0 s" in text and "1/1 (100%)" in text and "HTTP 429 1" in text and "105" in text
    assert "HTTP 429" in stats.timeline(events, "r1") and "No hay" in stats.timeline(events, "zz")
    assert stats.summary([]).startswith("Eventos: 0")
