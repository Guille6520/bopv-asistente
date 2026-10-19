import json

import httpx
import pytest

from bopv_assistant.llm_router import AllProvidersFailed, LLMRouter, Provider

PROVIDERS = {
    "a": Provider("a", "https://a.test/v1", "TEST_KEY_A", "TEST_MODEL_A", "model-a"),
    "b": Provider("b", "https://b.test/v1", "TEST_KEY_B", "TEST_MODEL_B", "model-b"),
}
CHAINS = {"answer": ["a", "b"]}
MESSAGES = [{"role": "user", "content": "hola"}]


def ok(text="respuesta"):
    return httpx.Response(200, json={"model": "m", "choices": [{"message": {"content": text}}],
                                     "usage": {"prompt_tokens": 7, "completion_tokens": 3}})


def make_router(handler, tmp_path):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return LLMRouter(chains=CHAINS, providers=PROVIDERS, client=client, trace_dir=tmp_path)


def read_trace(tmp_path):
    return [json.loads(line) for f in tmp_path.glob("*.jsonl") for line in f.read_text(encoding="utf-8").splitlines()]


@pytest.fixture(autouse=True)
def keys(monkeypatch):
    monkeypatch.setenv("TEST_KEY_A", "ka")
    monkeypatch.setenv("TEST_KEY_B", "kb")


def test_primary_provider_answers(tmp_path):
    router = make_router(lambda request: ok(), tmp_path)
    result = router.complete("answer", MESSAGES, agent="test")
    assert (result.provider, result.text, result.prompt_tokens) == ("a", "respuesta", 7)
    assert [e["status"] for e in read_trace(tmp_path)] == ["ok"]


def test_falls_back_on_rate_limit(tmp_path):
    def handler(request):
        return httpx.Response(429) if request.url.host == "a.test" else ok("desde b")

    result = make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test")
    assert result.provider == "b"
    assert result.attempts == [{"provider": "a", "error": "HTTP 429"}]
    assert [e["status"] for e in read_trace(tmp_path)] == ["error", "fallback"]


def test_falls_back_on_network_error_and_empty_reply(tmp_path):
    def handler(request):
        if request.url.host == "a.test":
            raise httpx.ConnectTimeout("lento")
        return ok("ok")

    assert make_router(handler, tmp_path).complete("answer", MESSAGES, agent="test").provider == "b"
    assert make_router(lambda r: ok("   ") if r.url.host == "a.test" else ok(), tmp_path).complete(
        "answer", MESSAGES, agent="test").provider == "b"


def test_skips_provider_without_key(monkeypatch, tmp_path):
    monkeypatch.delenv("TEST_KEY_A")
    seen = []
    router = make_router(lambda r: (seen.append(r.url.host), ok())[1], tmp_path)
    assert router.complete("answer", MESSAGES, agent="test").provider == "b"
    assert seen == ["b.test"]


def test_cooldown_avoids_hammering_a_failed_provider(tmp_path):
    seen = []

    def handler(request):
        seen.append(request.url.host)
        return httpx.Response(429) if request.url.host == "a.test" else ok()

    router = make_router(handler, tmp_path)
    router.complete("answer", MESSAGES, agent="test")
    router.complete("answer", MESSAGES, agent="test")
    assert seen == ["a.test", "b.test", "b.test"]


def test_raises_when_everything_fails(tmp_path):
    router = make_router(lambda request: httpx.Response(503), tmp_path)
    with pytest.raises(AllProvidersFailed) as error:
        router.complete("answer", MESSAGES, agent="test")
    assert len(error.value.attempts) == 2
