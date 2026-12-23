import pytest
from fastapi.testclient import TestClient

from bopv_assistant.answer import AnswerResult, Citation
from bopv_assistant.api import Store, create_app
from bopv_assistant.llm_router import AllProvidersFailed

QUESTION = {"question": "¿Qué plazo hay para presentar solicitudes?"}


class Fake:
    def __init__(self):
        self.calls = 0
        self.fail = None

    def __call__(self, question, run_id):
        self.calls += 1
        if self.fail:
            raise self.fail
        return AnswerResult("Un mes.", False, [Citation("2026/09/1", "un mes desde la publicación")], run_id)


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT_PER_IP", "2")
    monkeypatch.setenv("DAILY_LIMIT_GLOBAL", "3")
    monkeypatch.setenv("TRUST_PROXY", "1")
    fake = Fake()
    app = create_app(answer_fn=fake, store=Store(tmp_path / "api.sqlite"))
    return TestClient(app), fake


def ask(client, question, ip="1.1.1.1"):
    return client.post("/ask", json={"question": question}, headers={"x-forwarded-for": ip})


def test_answers_with_citations(setup):
    client, _ = setup
    response = ask(client, QUESTION["question"])
    assert response.status_code == 200
    body = response.json()
    assert body["text"] == "Un mes." and body["citations"][0]["act_id"] == "2026/09/1" and not body["cached"]


def test_repeated_question_is_cached_and_free(setup):
    client, fake = setup
    for _ in range(4):
        assert ask(client, "¿Qué plazo hay para presentar solicitudes?").status_code == 200
        assert ask(client, "que plazo hay para presentar solicitudes").status_code == 200
    assert fake.calls == 1


def test_visitor_limit_then_other_visitor_still_served(setup):
    client, _ = setup
    assert ask(client, "primera pregunta de prueba").status_code == 200
    assert ask(client, "segunda pregunta de prueba").status_code == 200
    assert ask(client, "tercera pregunta de prueba").status_code == 429
    assert ask(client, "cuarta pregunta de prueba", ip="2.2.2.2").status_code == 200


def test_global_cap(setup):
    client, _ = setup
    for i, ip in enumerate(["1.1.1.1", "2.2.2.2", "3.3.3.3"]):
        assert ask(client, f"pregunta número {i} de prueba", ip=ip).status_code == 200
    assert ask(client, "pregunta nueva de prueba", ip="4.4.4.4").status_code == 429


def test_providers_down_gives_503_and_refunds_quota(setup):
    client, fake = setup
    fake.fail = AllProvidersFailed("answer", [])
    assert ask(client, "pregunta con modelos caídos").status_code == 503
    assert ask(client, "otra pregunta con modelos caídos").status_code == 503
    fake.fail = None
    assert ask(client, "ya funciona otra vez, pregunta").status_code == 200


def test_forged_forwarded_header_does_not_bypass_limit_without_proxy(tmp_path, monkeypatch):
    monkeypatch.setenv("DAILY_LIMIT_PER_IP", "2")
    monkeypatch.setenv("DAILY_LIMIT_GLOBAL", "50")
    monkeypatch.delenv("TRUST_PROXY", raising=False)
    client = TestClient(create_app(answer_fn=Fake(), store=Store(tmp_path / "api.sqlite")))
    codes = [ask(client, f"pregunta distinta número {i}", ip=f"9.9.9.{i}").status_code for i in range(4)]
    assert codes == [200, 200, 429, 429]


def test_rejects_bad_input(setup):
    client, _ = setup
    assert client.post("/ask", json={"question": "hola"}).status_code == 422
    assert client.post("/ask", json={"question": "x" * 400}).status_code == 422
    assert client.get("/health").json()["status"] == "ok"


def test_blank_question_is_rejected_after_strip():
    from fastapi.testclient import TestClient

    from bopv_assistant.api import create_app
    client = TestClient(create_app(answer_fn=lambda q, run_id: None))
    assert client.post("/ask", json={"question": "      "}).status_code == 422


def test_language_is_passed_on_and_cached_separately(tmp_path):
    seen = []

    def fake(question, run_id, lang="es"):
        seen.append(lang)
        return AnswerResult("Hilabete bat." if lang == "eu" else "Un mes.", False, [], run_id)

    client = TestClient(create_app(answer_fn=fake, store=Store(tmp_path / "api.sqlite")))
    assert client.post("/ask", json={**QUESTION}).json()["text"] == "Un mes."
    assert client.post("/ask", json={**QUESTION, "lang": "eu"}).json()["text"] == "Hilabete bat."
    assert client.post("/ask", json={**QUESTION, "lang": "eu"}).json()["cached"] is True
    assert seen == ["es", "eu"]
    assert client.post("/ask", json={**QUESTION, "lang": "fr"}).status_code == 422


def test_a_degraded_answer_is_not_cached(tmp_path):
    calls = []

    def fake(question, run_id):
        calls.append(1)
        return AnswerResult("No lo encuentro.", True, [], run_id, degraded=True)

    client = TestClient(create_app(answer_fn=fake, store=Store(tmp_path / "api.sqlite")))
    for _ in range(2):
        assert client.post("/ask", json={"question": "¿Qué plazo hay para presentar solicitudes?"}).json()["cached"] is False
    assert len(calls) == 2  # la segunda vez se vuelve a intentar: la caída pudo ser pasajera
